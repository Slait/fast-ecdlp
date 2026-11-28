#!/usr/bin/env python3
"""Reproducible reference checks for Sorted EdgeCore closure.

This script checks the stated probability arithmetic, the 513-bit modular
curve witness, Horner quotient/remainder bounds, sorted-gap reconstruction,
and the finite E/F_101 comparison of ordered / sorted / StrongGeneric families.

It is not a Lean proof and does not implement the production HASH-COUNT engine.
"""
from collections import defaultdict
from fractions import Fraction
from itertools import combinations, permutations, product
from math import factorial, log2
import json
import random

P_SECP = int("FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEFFFFFC2F", 16)
N_SECP = int("FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141", 16)
M = 24
Y = 10_821
GOOD_HASH_PROBABILITY = Fraction("0.2761701897")


def epsilon_strong(n=N_SECP, m=M):
    """Conditional union bound for all m! orders, given distinct x."""
    return Fraction(3 * (m - 1) * factorial(m), (n - 1) - m * (m - 1))


def bad_target_bound(n=N_SECP, m=M, y=Y, q=GOOD_HASH_PROBABILITY):
    return epsilon_strong(n, m) * y**m / (n * q)


def ec_add(P, Q, p, a):
    if P is None:
        return Q
    if Q is None:
        return P
    x1, y1 = P
    x2, y2 = Q
    if x1 == x2 and (y1 + y2) % p == 0:
        return None
    if P == Q:
        if y1 % p == 0:
            return None
        lam = ((3 * x1 * x1 + a) * pow(2 * y1, -1, p)) % p
    else:
        lam = ((y2 - y1) * pow((x2 - x1) % p, -1, p)) % p
    x3 = (lam * lam - x1 - x2) % p
    y3 = (lam * (x1 - x3) - y1) % p
    return x3, y3


def points_on_curve(p, a, b):
    return [
        (x, y)
        for x in range(p)
        for y in range(p)
        if (y * y - (x * x * x + a * x + b)) % p == 0
    ]


def toy_fixture():
    p, a, b, m = 101, 2, 3, 4
    rng = random.Random(721)
    pts = points_on_curve(p, a, b)
    xs = sorted(rng.sample(sorted({x for x, _ in pts}), 14))
    coeff = [rng.randrange(p) for _ in range(2 * m)]
    y_bound = 60

    def h(x):
        z = 0
        for c in reversed(coeff):
            z = (z * x + c) % p
        return z

    selected = [P for P in pts if P[0] in xs and h(P[0]) < y_bound]
    by_x = defaultdict(list)
    for x, y in selected:
        by_x[x].append(y)
    table = [(x, min(ys)) for x, ys in sorted(by_x.items())]
    return p, a, b, m, coeff, y_bound, table


def toy_point(entry, sign, p):
    x, y = entry
    if y == 0:
        return (x, 0) if sign == 0 else None
    return (x, y if sign == 0 else (-y) % p)


def is_generic_order(order, p, a):
    S = order[0]
    for P in order[1:]:
        if S is None or S[0] == P[0]:
            return False
        S = ec_add(S, P, p, a)
    return S is not None


def check_toy_sorted_families():
    p, a, _b, m, _coeff, _y_bound, table = toy_fixture()
    ordered_generic = 0
    canonical_sorted = 0
    strong_generic = 0
    covered_ordered = set()
    covered_sorted = set()
    covered_strong = set()
    sets_examined = 0

    for indices in combinations(range(len(table)), m):
        options = []
        for index in indices:
            entry = table[index]
            signs = (0,) if entry[1] == 0 else (0, 1)
            options.append([toy_point(entry, sign, p) for sign in signs])

        for chosen in product(*options):
            sets_examined += 1
            target = None
            for P in chosen:
                target = ec_add(target, P, p, a)
            if target is None:
                continue

            good_orders = []
            for order in permutations(chosen):
                if is_generic_order(order, p, a):
                    ordered_generic += 1
                    good_orders.append(order)

            if good_orders:
                covered_ordered.add(target)

            # chosen is already in increasing-x order because indices are sorted.
            if is_generic_order(chosen, p, a):
                canonical_sorted += 1
                covered_sorted.add(target)

            if len(good_orders) == factorial(m):
                strong_generic += 1
                covered_strong.add(target)

    return {
        "factor_base_x_seeds": len(table),
        "sets_examined": sets_examined,
        "ordered_generic_tuples": ordered_generic,
        "canonical_sorted_generic_sets": canonical_sorted,
        "strong_generic_sets": strong_generic,
        "target_coverage": {
            "ordered": len(covered_ordered),
            "sorted": len(covered_sorted),
            "strong": len(covered_strong),
        },
        "coverage_equal": covered_ordered == covered_sorted == covered_strong,
    }


def check_horner_divisions(primes=(11, 13, 17, 101)):
    """Exhaust all (previous remainder, x, coefficient) triples."""
    cases = 0
    for p in primes:
        for previous in range(p):
            for x in range(p):
                for coefficient in range(p):
                    numerator = previous * x + coefficient
                    quotient, remainder = divmod(numerator, p)
                    assert numerator == p * quotient + remainder
                    assert 0 <= remainder < p
                    assert 0 <= quotient < p
                    assert divmod(numerator, p) == (quotient, remainder)
                    slack = p - 1 - remainder
                    assert remainder + slack + 1 == p and slack >= 0
                    cases += 1
    return cases


def check_sorted_gaps(range_size=9, m=4):
    cases = 0
    for xs in combinations(range(range_size), m):
        gaps = tuple(xs[i + 1] - xs[i] - 1 for i in range(m - 1))
        assert all(gap >= 0 for gap in gaps)
        rebuilt = [xs[0]]
        for gap in gaps:
            rebuilt.append(rebuilt[-1] + 1 + gap)
        assert tuple(rebuilt) == xs
        assert all(xs[i + 1] > xs[i] for i in range(m - 1))
        cases += 1
    return cases


def check_modular_curve_small_fields(primes=(11, 13, 17, 101)):
    results = []
    for p in primes:
        on_curve = 0
        off_curve = 0
        for x in range(p):
            for y in range(p):
                q2, r2 = divmod(x * x, p)
                q3, r3 = divmod(r2 * x, p)
                qy, ry = divmod(y * y, p)
                difference = r3 + 7 - ry
                has_witness = difference % p == 0 and difference // p in (0, 1)
                on_curve_equation = (y * y - (x * x * x + 7)) % p == 0
                assert has_witness == on_curve_equation

                if has_witness:
                    q4 = difference // p
                    s2, s3, sy = p - 1 - r2, p - 1 - r3, p - 1 - ry
                    assert x * x == p * q2 + r2
                    assert r2 * x == p * q3 + r3
                    assert y * y == p * qy + ry
                    assert r3 + 7 == ry + p * q4 and q4 in (0, 1)
                    assert r2 + s2 + 1 == p
                    assert r3 + s3 + 1 == p
                    assert ry + sy + 1 == p
                    assert all(0 <= z < p for z in (q2, r2, q3, r3, qy, ry))
                    on_curve += 1
                else:
                    off_curve += 1
        results.append({"p": p, "on_curve_pairs": on_curve, "off_curve_pairs": off_curve})
    return results


def main():
    epsilon = epsilon_strong()
    bad = bad_target_bound()
    O = 2 * P_SECP
    N = 4 * P_SECP + 1
    cOp = O * P_SECP

    assert P_SECP.bit_length() == 256
    assert N_SECP.bit_length() == 256
    assert cOp < 2**513 and N < 2**513
    assert 2 * P_SECP <= O and O + 2 * P_SECP < N
    assert epsilon < Fraction(1, 2**170)
    assert bad < Fraction(1, 2**103)

    forms = 4 * M * M + 22 * M - 7
    source_slots = 6 * M * M + 32 * M
    assert (forms, source_slots) == (2_825, 4_224)

    result = {
        "secp256k1": {
            "p_bits": P_SECP.bit_length(),
            "n_bits": N_SECP.bit_length(),
            "epsilon_strong": float(epsilon),
            "minus_log2_epsilon": -log2(float(epsilon)),
            "bad_target_bound": float(bad),
            "minus_log2_bad_bound": -log2(float(bad)),
            "good_hash_probability_lower_bound": float(GOOD_HASH_PROBABILITY),
        },
        "modular_curve_gadget": {
            "slot_width_bits": 513,
            "O_bits": O.bit_length(),
            "N_bits": N.bit_length(),
            "cOp_bits": cOp.bit_length(),
            "small_field_checks": check_modular_curve_small_fields(),
        },
        "sorted_edgecore_m24": {
            "forms": forms,
            "source_slots": source_slots,
        },
        "finite_checks": {
            "horner_division_cases": check_horner_divisions(),
            "sorted_gap_subsets": check_sorted_gaps(),
            "toy_sorted_families": check_toy_sorted_families(),
        },
        "scope": (
            "reproducible arithmetic/reference checks only; "
            "not a Lean proof or production HASH-COUNT"
        ),
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
