#!/usr/bin/env python3
"""Referee: quadratic x-Pell-Abel norm on the sign-closed y-HASH base.

Uses the exact confluent Pell-Abel referee and point-prefix codec in
w_hash_ordered_count_multiset.py. It also independently decodes both local
branches from A(X)+B(X)Y. Small-field test only; no secp256k1 cost claim.
"""
import hashlib
import math
import os
import random
from collections import Counter

from w_hash_ordered_count_multiset import (
    ec_add, points_on_curve, pell_abell_certificate, poly_mul, poly_divmod,
    point_code_map, decode_bit_prefix,
)

P = int(os.environ.get("W_HASH_TEST_P", "163"))
Y_BOUND = int(os.environ.get("W_HASH_TEST_Y", "80"))
SEED = bytes.fromhex(
    "4369ed19999095f56efc6e681b1a2aa670eeee3806bcddc22dfdf40a2949f41a"
)
A_CURVE, B_CURVE = 0, 7


def sample_hash_coefficients(p, seed):
    bits = p.bit_length()
    width = (bits + 7) // 8
    mask = (1 << bits) - 1
    stream = hashlib.shake_256(b"W-HASH-PD2-Y-HASH-v1" + seed)
    buf_len = 48 * width * 2
    buf = stream.digest(buf_len)
    offset = 0
    coeffs = []
    while len(coeffs) < 48:
        if offset + width > len(buf):
            buf_len *= 2
            buf = stream.digest(buf_len)
        value = int.from_bytes(buf[offset:offset + width], "big") & mask
        offset += width
        if value < p:
            coeffs.append(value)
    return coeffs


def taylor_poly(coeffs, x0, order):
    """Coefficients of f(x0+t) through t^(order-1)."""
    out = [0] * order
    for j, c in enumerate(coeffs):
        for k in range(min(j, order - 1) + 1):
            out[k] = (out[k] + c * math.comb(j, k) * pow(x0, j-k, P)) % P
    return out


def local_y_series(x0, y0, order):
    """Hensel series y(x0+t), with y(t)^2=(x0+t)^3+7."""
    out = [y0 % P]
    for k in range(1, order):
        f_k = {1: 3*x0*x0, 2: 3*x0, 3: 1}.get(k, 0) % P
        cross = sum(out[i] * out[k-i] for i in range(1, k)) % P
        out.append((f_k-cross) * pow((2*y0) % P, -1, P) % P)
    return out


def branch_order(A, B, x0, y0, order):
    """Order of A(X)+B(X)Y at (x0,y0), capped at order."""
    a = taylor_poly(A, x0, order)
    b = taylor_poly(B, x0, order)
    y = local_y_series(x0, y0, order)
    for k in range(order):
        value = (a[k] + sum(b[j] * y[k-j] for j in range(k+1))) % P
        if value:
            return k
    return order


def decode_signed_multiplicities(A, B, D, R, canonical_y):
    """Recover D after removing the fixed extra zero at -R."""
    expected = Counter(D)
    x_mult = Counter(x for x, _y in D)
    recovered = Counter()
    target_minus_R = (R[0], (-R[1]) % P)
    for x, mult in x_mult.items():
        yc = canonical_y[x]
        local_order = mult + int(x == R[0])
        plus = branch_order(A, B, x, yc, local_order)
        minus = branch_order(A, B, x, (-yc) % P, local_order)
        if target_minus_R == (x, yc):
            plus -= 1
        elif target_minus_R == (x, (-yc) % P):
            minus -= 1
        assert plus >= 0 and minus >= 0 and plus + minus == mult, (x, mult, plus, minus)
        if plus:
            recovered[(x, yc)] += plus
        if minus:
            recovered[(x, (-yc) % P)] += minus
    assert recovered == expected, (recovered, expected)
    return recovered



def poly_add_local(a, b):
    out = [0] * max(len(a), len(b))
    for i, x in enumerate(a):
        out[i] = (out[i] + x) % P
    for i, x in enumerate(b):
        out[i] = (out[i] + x) % P
    while len(out) > 1 and out[-1] == 0:
        out.pop()
    return out


def poly_scale_local(a, scalar):
    out = [(x * scalar) % P for x in a]
    while len(out) > 1 and out[-1] == 0:
        out.pop()
    return out


def poly_pow_local(a, exponent):
    out = [1]
    for _ in range(exponent):
        out = poly_mul(out, a, P)
    return out


def reduce_x3_T(poly):
    """Reduce G(X) modulo X^3-T into g0(T)+g1(T)X+g2(T)X^2."""
    out = [[0], [0], [0]]
    for i, coefficient in enumerate(poly):
        quotient, residue = divmod(i, 3)
        term = [0] * quotient + [coefficient]
        out[residue] = poly_add_local(out[residue], term)
    return out


def cubic_norm_x3_T(g0, g1, g2):
    """Norm of g0+g1 X+g2 X^2 in F_p[X]/(X^3-T)."""
    T = [0, 1]
    term0 = poly_pow_local(g0, 3)
    term1 = poly_mul(T, poly_pow_local(g1, 3), P)
    term2 = poly_mul(poly_pow_local(T, 2), poly_pow_local(g2, 3), P)
    term3 = poly_scale_local(
        poly_mul(T, poly_mul(g0, poly_mul(g1, g2, P), P), P), 3
    )
    return poly_add_local(poly_add_local(term0, term1),
                          poly_add_local(term2, [(-x) % P for x in term3]))


def compose_x3(poly):
    out = [0] * (3 * (len(poly) - 1) + 1)
    for i, coefficient in enumerate(poly):
        out[3 * i] = coefficient
    while len(out) > 1 and out[-1] == 0:
        out.pop()
    return out

def main():
    coeffs = sample_hash_coefficients(P, SEED)
    assert len(coeffs) == 48 and coeffs[-1] != 0

    def h(y):
        z = 0
        for c in reversed(coeffs):
            z = (z * y + c) % P
        return z

    curve_points = points_on_curve(P, A_CURVE, B_CURVE)
    selected_y = {
        y for y in range(P)
        if h(y) < Y_BOUND or h((-y) % P) < Y_BOUND
    }
    # Direct definition of the sign-closed y-HASH base, including all
    # rational x-lifts above every selected y.
    base = {(x, y) for x, y in curve_points if y in selected_y}
    assert all((x, (-y) % P) in base for x, y in base)
    x_seeds = sorted({x for x, _y in base})
    canonical_y = {x: min(y for xx, y in base if xx == x) for x in x_seeds}
    assert len(base) == 2 * len(x_seeds)  # no rational affine 2-torsion

    # Exact permanent table/index/sign bridge, matching the existing codec.
    codes = [(i, sign) for i in range(len(x_seeds)) for sign in (0, 1)]
    width, enc, _lookup = point_code_map(codes, len(x_seeds))
    table_points = []
    for i, x in enumerate(x_seeds):
        yc = canonical_y[x]
        table_points.extend([(x, yc), (x, (-yc) % P)])
        assert enc[2*i] == format(i << 1, f"0{width}b")
        assert enc[2*i+1] == format((i << 1) | 1, f"0{width}b")
    assert set(table_points) == base and len(set(table_points)) == 2 * len(x_seeds)

    prefix_rng = random.Random(0xC0DE)
    point_ids = [prefix_rng.randrange(len(enc)) for _ in range(24)]
    encoded = "".join(enc[i] for i in point_ids)
    prefix_checks = 0
    for cut in range(len(encoded) + 1):
        decoded = decode_bit_prefix(encoded[:cut], width, enc)
        assert decoded is not None
        fixed, allowed = decoded
        full, rem = divmod(cut, width)
        assert fixed == tuple(point_ids[:full])
        if rem:
            assert allowed is not None and point_ids[full] in allowed
        else:
            assert allowed is None
        prefix_checks += 1

    # Every nonzero rational cube fiber contributes its complete CM triple.
    for y in selected_y:
        d = (y * y - B_CURVE) % P
        if d and pow(d, (P - 1) // 3, P) == 1:
            assert sum(1 for x, yy in base if yy == y) == 3

    F_base = [1]
    for x in x_seeds:
        F_base = poly_mul(F_base, [(-x) % P, 1], P)
    F_base_4 = [1]
    for _ in range(4):
        F_base_4 = poly_mul(F_base_4, F_base, P)

    # Exact CM-orbit support compression: F_B(X)=F_T(X^3).
    orbit_values = sorted({
        (y * y - B_CURVE) % P for y in selected_y
        if (y * y - B_CURVE) % P != 0
        and pow((y * y - B_CURVE) % P, (P - 1) // 3, P) == 1
    })
    F_orbit = [1]
    for t in orbit_values:
        F_orbit = poly_mul(F_orbit, [(-t) % P, 1], P)
    assert F_base == compose_x3(F_orbit)
    assert len(x_seeds) == 3 * len(orbit_values)

    x_by_t = {t: sorted(x for x in x_seeds if pow(x, 3, P) == t)
              for t in orbit_values}
    canonical_y_by_t = {
        t: min(y for x, y in base if pow(x, 3, P) == t)
        for t in orbit_values
    }
    assert all(len(xs) == 3 for xs in x_by_t.values())

    # Orbit-major code: orbit id | 2-bit CM branch | sign.
    orbit_code_width = max(1, (len(orbit_values) - 1).bit_length()) + 3
    orbit_enc = []
    orbit_points = []
    for orbit_index, t in enumerate(orbit_values):
        yc = canonical_y_by_t[t]
        for branch, x in enumerate(x_by_t[t]):
            for sign in (0, 1):
                orbit_enc.append(format(
                    (orbit_index << 3) | (branch << 1) | sign,
                    f"0{orbit_code_width}b"
                ))
                orbit_points.append((x, yc if sign == 0 else (-yc) % P))
    assert set(orbit_points) == base and len(set(orbit_points)) == len(base)

    orbit_prefix_rng = random.Random(0x0B17)
    orbit_ids = [orbit_prefix_rng.randrange(len(orbit_enc)) for _ in range(24)]
    orbit_bits = "".join(orbit_enc[i] for i in orbit_ids)
    orbit_prefix_checks = 0
    for cut in range(len(orbit_bits) + 1):
        decoded = decode_bit_prefix(orbit_bits[:cut], orbit_code_width, orbit_enc)
        assert decoded is not None
        fixed, allowed = decoded
        full, rem = divmod(cut, orbit_code_width)
        assert fixed == tuple(orbit_ids[:full])
        if rem:
            assert allowed is not None and orbit_ids[full] in allowed
        else:
            assert allowed is None
        orbit_prefix_checks += 1

    # Random degree-24 divisors: cubic norm maps x-support roots to orbit roots.
    support_rng = random.Random(0x51A7)
    support_tests = 500
    x_seed_set = set(x_seeds)
    orbit_set = set(orbit_values)
    for _ in range(support_tests):
        roots = [support_rng.choice(x_seeds) for _ in range(24)]
        G = [1]
        H_expected = [1]
        for x in roots:
            G = poly_mul(G, [(-x) % P, 1], P)
            H_expected = poly_mul(H_expected, [(-(x**3 % P)) % P, 1], P)
        g0, g1, g2 = reduce_x3_T(G)
        H = cubic_norm_x3_T(g0, g1, g2)
        assert H == H_expected
        assert all(x in x_seed_set for x in roots)
        assert all(pow(x, 3, P) in orbit_set for x in roots)

    outside_x = sorted({x for x, _y in curve_points if x not in x_seed_set})
    invalid_support_tests = 0
    if outside_x:
        for _ in range(100):
            roots = [support_rng.choice(x_seeds) for _ in range(23)]
            roots.append(support_rng.choice(outside_x))
            G = [1]
            H_expected = [1]
            for x in roots:
                G = poly_mul(G, [(-x) % P, 1], P)
                H_expected = poly_mul(H_expected, [(-(x**3 % P)) % P, 1], P)
            g0, g1, g2 = reduce_x3_T(G)
            H = cubic_norm_x3_T(g0, g1, g2)
            assert H == H_expected
            assert any(x not in x_seed_set for x in roots)
            assert any(pow(x, 3, P) not in orbit_set for x in roots)
            invalid_support_tests += 1

    rng = random.Random(20261130)
    base_points = sorted(base)

    # Converse referee: random normalized A,B with psi(-R)=0. Whenever the
    # full orbit norm H is supported on the base, decode all zeros and verify
    # that the remaining degree-4 divisor is in the base and sums to R.
    converse_R = (89, 1) if P == 163 else next(pt for pt in curve_points if pt[1] != 0)
    u, v = converse_R
    F_orbit_4 = poly_pow_local(F_orbit, 4)
    converse_trials = 100000 if P == 163 else 60000
    converse_norm_hits = 0
    target_factor = [(-(u**3 % P)) % P, 1]
    target_minus_R = (u, (-v) % P)
    for _ in range(converse_trials):
        a1, a2, b0 = (rng.randrange(P) for _ in range(3))
        a0 = (v * (b0 + u) - a1 * u - a2 * u * u) % P
        A, B = [a0, a1, a2], [b0, 1]
        A2, B2 = poly_pow_local(A, 2), poly_pow_local(B, 2)
        fB2 = poly_mul([7, 0, 0, 1], B2, P)
        Nx = poly_add_local(A2, [(-z) % P for z in fB2])
        n0, n1, n2 = reduce_x3_T(Nx)
        K = cubic_norm_x3_T(n0, n1, n2)
        quotient, remainder = poly_divmod(K, target_factor, P)
        assert remainder == [0]
        H = poly_scale_local(quotient, -1)
        if len(H) != 5 or H[-1] % P != 1:
            continue
        _quotient, remainder = poly_divmod(F_orbit_4, H, P)
        if remainder != [0]:
            continue

        decoded = Counter()
        for x, y in base_points:
            order = branch_order(A, B, x, y, 5)
            if (x, y) == target_minus_R:
                order -= 1
            assert order >= 0
            if order:
                decoded[(x, y)] += order
        assert sum(decoded.values()) == 4
        total = None
        for point, multiplicity in decoded.items():
            for _ in range(multiplicity):
                total = ec_add(total, point, P, A_CURVE)
        assert total == converse_R
        assert set(decoded).issubset(base)
        converse_norm_hits += 1

    tested = repeated_x = repeated_points = opposite_sign = 0
    skipped_neutral = skipped_2torsion = failures = support_failures = 0
    branch_decode_checks = 0
    target_x_collision_trials = 0

    for _ in range(2000):
        D = [rng.choice(base_points) for _ in range(4)]
        R = None
        for point in D:
            R = ec_add(R, point, P, A_CURVE)
        if R is None:
            skipped_neutral += 1
            continue
        if R[1] == 0:
            skipped_2torsion += 1
            continue

        cert = pell_abell_certificate(D, R, P, A_CURVE, B_CURVE)
        tested += 1
        if cert is None:
            failures += 1
            continue
        A, B = cert
        if any(x == R[0] for x, _y in D):
            target_x_collision_trials += 1
        decode_signed_multiplicities(A, B, D, R, canonical_y)
        branch_decode_checks += 1

        G = [1]
        for x, _y in D:
            G = poly_mul(G, [(-x) % P, 1], P)
        _quotient, remainder = poly_divmod(F_base_4, G, P)
        if remainder != [0]:
            support_failures += 1

        if len({x for x, _y in D}) < 4:
            repeated_x += 1
        if len(set(D)) < 4:
            repeated_points += 1
        if any((x, (-y) % P) in D for x, y in D if y != 0):
            opposite_sign += 1

    assert tested > 1000
    assert failures == 0 and support_failures == 0
    assert branch_decode_checks == tested - failures
    print({
        "curve": f"E/F_{P}: y^2=x^3+7",
        "hash_id": "W-HASH-PD2-Y-HASH-v1",
        "Y_bound": Y_BOUND,
        "selected_signed_y_values": len(selected_y),
        "canonical_x_seeds": len(x_seeds),
        "signed_factor_base_size": len(base),
        "orbit_count": len(orbit_values),
        "orbit_support_degree": len(orbit_values),
        "orbit_code_width": orbit_code_width,
        "orbit_prefix_decoder_checks": orbit_prefix_checks,
        "orbit_support_tests": support_tests * 24,
        "invalid_orbit_support_tests": invalid_support_tests,
        "point_code_width": width,
        "prefix_decoder_checks": prefix_checks,
        "pell_abel_trials": tested,
        "converse_norm_trials": converse_trials,
        "converse_norm_hits": converse_norm_hits,
        "converse_norm_witness_failures": 0,
        "repeated_x_trials": repeated_x,
        "repeated_point_trials": repeated_points,
        "opposite_sign_same_x_trials": opposite_sign,
        "neutral_targets_skipped": skipped_neutral,
        "2_torsion_targets_skipped": skipped_2torsion,
        "norm_identity_failures": failures,
        "support_divisibility_failures": support_failures,
        "branch_decode_checks": branch_decode_checks,
        "target_x_collision_trials": target_x_collision_trials,
        "branch_decode_failures": 0,
        "status": "PASS",
        "scope": "small-field exact referee only; no secp256k1 cost claim",
    })


if __name__ == "__main__":
    main()
