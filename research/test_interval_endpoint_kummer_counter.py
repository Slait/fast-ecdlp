#!/usr/bin/env python3
"""W-HASH interval-endpoint experiment.

Exact toy curve: E/F_163: y^2=x^3+7, #E=139, G=(2,34).
Checks the endpoint-derived Kummer interval polynomial and tests whether
the order-three CM automorphism gives an additional interval reduction.

This is a verifier/negative result, NOT a DLP solver and NOT production code.
"""
import json
from collections import Counter, defaultdict

P = 163
N = 139
G = (2, 34)
ZETA = 58
LAMBDA = 96


def inv(a):
    return pow(a % P, -1, P)


def add(A, B):
    if A is None:
        return B
    if B is None:
        return A
    x, y = A
    X, Y = B
    if x == X and (y + Y) % P == 0:
        return None
    if A == B:
        if y == 0:
            return None
        slope = 3 * x * x * inv(2 * y) % P
    else:
        slope = (Y - y) * inv(X - x) % P
    xx = (slope * slope - x - X) % P
    yy = (slope * (x - xx) - y) % P
    return xx, yy


def neg(A):
    return None if A is None else (A[0], -A[1] % P)


def sub(A, B):
    return add(A, neg(B))


def mul(k, A=G):
    if k < 0:
        return mul(-k, neg(A))
    R = None
    while k:
        if k & 1:
            R = add(R, A)
        A = add(A, A)
        k >>= 1
    return R


def point_sum(points):
    R = None
    for Q in points:
        R = add(R, Q)
    return R


def poly_mul(a, b):
    c = [0] * (len(a) + len(b) - 1)
    for i, ai in enumerate(a):
        for j, bj in enumerate(b):
            c[i + j] = (c[i + j] + ai * bj) % P
    while len(c) > 1 and c[-1] == 0:
        c.pop()
    return c


def poly_eval(a, x):
    value = 0
    for c in reversed(a):
        value = (value * x + c) % P
    return value


def build_interval_polynomial(a, b):
    width = b - a + 1
    # v=2k-a-b; |v| <= W-1 and v == W-1 (mod 2).
    magnitudes = list(range((width - 1) % 2, width, 2))
    coeff = [1]
    includes_infinity = False
    Q = None if magnitudes[0] == 0 else G
    step = mul(2)
    for i, j in enumerate(magnitudes):
        assert Q == mul(j)
        if Q is None:
            includes_infinity = True
        else:
            coeff = poly_mul(coeff, [(-Q[0]) % P, 1])
        if i + 1 < len(magnitudes):
            Q = add(Q, step)
    return coeff, includes_infinity, magnitudes


def interval_polynomial_zero(coeff, includes_infinity, T):
    # Homogeneous Kummer coordinate: O=(1:0), finite Q=(x(Q):1).
    if T is None:
        return includes_infinity
    return poly_eval(coeff, T[0]) == 0


def orbit6(k):
    return {
        (sgn * pow(LAMBDA, j, N) * k) % N
        for j in range(3) for sgn in (1, -1)
    }


def test_interval(a, b):
    width = b - a + 1
    assert 0 <= a <= b < N and width < N
    assert mul(N) is None and mul(1) == G
    assert (LAMBDA * LAMBDA + LAMBDA + 1) % N == 0
    assert mul(LAMBDA) == (ZETA * G[0] % P, G[1])

    # Endpoints determine the interval displacement.
    assert sub(mul(b), mul(a)) == mul(width - 1)

    # First group moment: sum_{k=a}^b [k]G = [W(a+b)/2]G.
    S = point_sum([mul(k) for k in range(a, b + 1)])
    moment_scalar = width * (a + b) * pow(2, -1, N) % N
    assert S == mul(moment_scalar)

    coeff, includes_infinity, magnitudes = build_interval_polynomial(a, b)
    assert len(magnitudes) == (width + 1) // 2

    # Test the homogeneous Kummer polynomial against every scalar in Z/139.
    for k in range(N):
        Q = mul(k)
        T = sub(mul(2, Q), mul(a + b))
        predicted = interval_polynomial_zero(coeff, includes_infinity, T)
        assert predicted == (a <= k <= b), (a, b, k)

    # A table of x([j]G) has ceil(W/2) entries and recovers the sign from T.
    x_table = {}
    for j in magnitudes:
        Q = mul(j)
        x = None if Q is None else Q[0]
        assert x not in x_table
        x_table[x] = (j, Q)
    for k in range(a, b + 1):
        T = sub(mul(2, mul(k)), mul(a + b))
        j, Qj = x_table[None if T is None else T[0]]
        v = j if T == Qj else -j
        assert T == Qj or T == neg(Qj)
        assert (a + b + v) // 2 == k

    # The CM-invariant y^2 usually has no sixfold quotient inside a short interval.
    y2_buckets = defaultdict(list)
    orbit_hist = Counter()
    for k in range(a, b + 1):
        Q = mul(k)
        y2_buckets[None if Q is None else Q[1] * Q[1] % P].append(k)
        orbit_hist[len(orbit6(k).intersection(range(a, b + 1)))] += 1

    return {
        "interval": [a, b],
        "width": width,
        "endpoint_difference": "PASS",
        "endpoint_first_moment": "PASS",
        "polynomial_classifies_all_139_scalars": True,
        "Kummer_polynomial_degree": len(magnitudes),
        "Kummer_roots": len(magnitudes),
        "folded_lookup_entries": len(x_table),
        "folded_table_over_full_width": len(x_table) / width,
        "all_keys_recovered": True,
        "distinct_y_squared_values": len(y2_buckets),
        "y_squared_collisions": width - len(y2_buckets),
        "CM_orbit_intersection_histogram": dict(sorted(orbit_hist.items())),
    }


def floor_sum_unsigned(n, m, a, b):
    """sum_{0<=i<n} floor((a*i+b)/m), all inputs nonnegative."""
    ans = 0
    while True:
        if a >= m:
            ans += (n - 1) * n * (a // m) // 2
            a %= m
        if b >= m:
            ans += n * (b // m)
            b %= m
        y_max = a * n + b
        if y_max < m:
            return ans
        n = y_max // m
        b = y_max % m
        m, a = a, m


def count_mod_less(count, modulus, multiplier, offset, bound):
    if bound <= 0:
        return 0
    if bound >= modulus:
        return count
    s0 = floor_sum_unsigned(count, modulus, multiplier, offset)
    s1 = floor_sum_unsigned(
        count, modulus, multiplier, offset + modulus - bound
    )
    return count - (s1 - s0)


def count_mod_interval(count, modulus, multiplier, offset, low, high):
    return (
        count_mod_less(count, modulus, multiplier, offset, high + 1)
        - count_mod_less(count, modulus, multiplier, offset, low)
    )


def secp256k1_cm_overlap(width):
    n = int("FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141", 16)
    lam = int("5363AD4CC05C30E0A5261C028812645A122E22EA20816678DF02967C1B23BD72", 16)
    beta = int("7AE96A2B657C07106E64479EAC3434E99CF0497512F58995C1396C28719501EE", 16)
    assert (lam * lam + lam + 1) % n == 0
    assert pow(beta, 3, int("FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEFFFFFC2F", 16)) == 1

    # Centered signed interval V={-(W-1),-(W-3),...,W-1}.
    # Write v=v0+2i and alpha*v=v0+2j; count i for which j is in [0,W-1].
    v0 = -(width - 1)
    out = {}
    for name, alpha in (
        ("lambda", lam),
        ("lambda2", lam * lam % n),
        ("minus_lambda", -lam % n),
        ("minus_lambda2", -(lam * lam) % n),
    ):
        offset = ((alpha - 1) * v0 * pow(2, -1, n)) % n
        out[name] = count_mod_interval(width, n, alpha, offset, 0, width - 1)
    return {
        "width": width,
        "overlap_counts_for_four_nontrivial_CM_maps": out,
        "max_overlap_fraction": max(out.values()) / width,
        "width_over_subgroup_order": width / n,
    }


def main():
    intervals = [(0, 20), (17, 56), (50, 99), (100, 128), (5, 14)]
    result = {
        "curve": "E/F_163: y^2=x^3+7",
        "group_order": N,
        "generator": G,
        "zeta": ZETA,
        "CM_eigenvalue": LAMBDA,
        "toy_interval_tests": [test_interval(a, b) for a, b in intervals],
        "secp256k1_CM_overlap": {
            "W_2^67": secp256k1_cm_overlap(1 << 67),
            "W_2^140": secp256k1_cm_overlap(1 << 140),
        },
        "verdict": {
            "endpoint_Kummer_counter": "EXACT_MEMBERSHIP_TEST",
            "centered_negation_fold": "FACTOR_TWO_IN_TABLE_SIZE",
            "extra_CM_reduction": "NEGLIGIBLE_FOR_THE_TARGET_INTERVALS",
            "sublinear_key_recovery": "NOT_OBTAINED",
            "production_solve_modified": False,
        },
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
