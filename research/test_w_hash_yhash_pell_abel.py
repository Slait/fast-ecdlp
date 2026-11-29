#!/usr/bin/env python3
"""Referee: quadratic x-Pell-Abel norm on the sign-closed y-HASH base.

Uses the existing exact confluent Pell-Abel referee in
w_hash_ordered_count_multiset.py. Small-field test only; no production
secp256k1 performance claim.
"""
import hashlib
import os
import random
from collections import Counter

from w_hash_ordered_count_multiset import (
    ec_add, points_on_curve, pell_abell_certificate, poly_mul, poly_divmod,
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
    assert len(base) == 2 * len(x_seeds)  # no rational affine 2-torsion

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

    rng = random.Random(20261130)
    base_points = sorted(base)
    tested = repeated_x = repeated_points = opposite_sign = 0
    skipped_neutral = skipped_2torsion = failures = support_failures = 0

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

        # This checks the exact divisor norm, target boundary, and all
        # confluent local branches, including repeated signed points.
        cert = pell_abell_certificate(D, R, P, A_CURVE, B_CURVE)
        tested += 1
        if cert is None:
            failures += 1
            continue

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
    print({
        "curve": f"E/F_{P}: y^2=x^3+7",
        "hash_id": "W-HASH-PD2-Y-HASH-v1",
        "Y_bound": Y_BOUND,
        "selected_signed_y_values": len(selected_y),
        "canonical_x_seeds": len(x_seeds),
        "signed_factor_base_size": len(base),
        "pell_abel_trials": tested,
        "repeated_x_trials": repeated_x,
        "repeated_point_trials": repeated_points,
        "opposite_sign_same_x_trials": opposite_sign,
        "neutral_targets_skipped": skipped_neutral,
        "2_torsion_targets_skipped": skipped_2torsion,
        "norm_identity_failures": failures,
        "support_divisibility_failures": support_failures,
        "status": "PASS",
        "scope": "small-field exact referee only; no secp256k1 cost claim",
    })


if __name__ == "__main__":
    main()
