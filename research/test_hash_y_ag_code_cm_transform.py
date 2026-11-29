#!/usr/bin/env python3
"""W-HASH Cycle 4 referee: AG jet matrix and CM six-channel transform.

Curve: E/F_163: y^2=x^3+7, #E(F_163)=139.
The 25-dimensional space L(25 O) is tested using the basis
  1,x,...,x^12, y,xy,...,x^11 y.
For a degree-25 effective divisor Z, its confluent jet matrix is singular
iff sum(Z)=O. Ordinary point evaluation is intentionally shown to fail
when Z has repeated points.

The second test verifies the exact C3 x C2 Fourier decomposition of
f=A(y)+B(y)x+C(y)x^2 into six univariate polynomial channels in z=y^2.
This is a structural verifier, not a production CountHash benchmark.
"""
import json
import random
import math
from collections import Counter


def ec_add(P, Q, p):
    if P is None:
        return Q
    if Q is None:
        return P
    x, y = P
    X, Y = Q
    if x == X and (y + Y) % p == 0:
        return None
    if P == Q:
        if y % p == 0:
            return None
        lam = 3 * x * x * pow(2 * y, -1, p) % p
    else:
        lam = (Y - y) * pow((X - x) % p, -1, p) % p
    z = (lam * lam - x - X) % p
    w = (lam * (x - z) - y) % p
    return z, w


def ec_mul(k, P, p):
    if k < 0:
        return ec_mul(-k, (P[0], -P[1] % p), p)
    Q = None
    while k:
        if k & 1:
            Q = ec_add(Q, P, p)
        P = ec_add(P, P, p)
        k >>= 1
    return Q


def curve_points(p):
    return [(x, y) for x in range(p) for y in range(p)
            if (y * y - x * x * x - 7) % p == 0]


def point_sum(points, p):
    S = None
    for P in points:
        S = ec_add(S, P, p)
    return S


def neg(P, p):
    return (P[0], -P[1] % p)


def smul(a, b, L, p):
    out = [0] * (L + 1)
    for i, ai in enumerate(a[:L + 1]):
        for j, bj in enumerate(b[:L + 1 - i]):
            out[i + j] = (out[i + j] + ai * bj) % p
    return out


def spow(a, e, L, p):
    out = [1] + [0] * L
    while e:
        if e & 1:
            out = smul(out, a, L, p)
        a = smul(a, a, L, p)
        e >>= 1
    return out


def x_series_at(P, L, p):
    x0, y0 = P
    if x0 % p == 0:
        raise ValueError("y-y0 is not a valid unramified parameter at x=0")
    xser = [x0] + [0] * L
    rhs = [(y0 * y0 - 7) % p, 2 * y0 % p]
    if L >= 2:
        rhs.append(1)
    rhs += [0] * max(0, L + 1 - len(rhs))
    inv_derivative = pow((3 * x0 * x0) % p, -1, p)
    for k in range(1, L + 1):
        known = spow(xser, 3, k, p)[k]
        xser[k] = (rhs[k] - known) * inv_derivative % p
    return xser


def basis_series_at(P, L, p):
    x0, y0 = P
    xser = x_series_at(P, L, p)
    yser = [y0, 1] + [0] * max(0, L - 1)
    cols = [spow(xser, i, L, p) for i in range(13)]
    cols += [smul(yser, spow(xser, j, L, p), L, p)
             for j in range(12)]
    return cols


def jet_matrix(divisor, p):
    rows = []
    for P, mult in Counter(divisor).items():
        cols = basis_series_at(P, mult - 1, p)
        for order in range(mult):
            rows.append([col[order] for col in cols])
    if len(rows) != 25 or any(len(row) != 25 for row in rows):
        raise AssertionError("jet matrix must be 25 x 25")
    return rows


def eval_row(P, p):
    x, y = P
    return [pow(x, i, p) for i in range(13)] + [
        y * pow(x, j, p) % p for j in range(12)
    ]


def ordinary_eval_matrix(divisor, p):
    return [eval_row(P, p) for P in divisor]


def rank_mod(A, p):
    M = [[x % p for x in row] for row in A]
    nr, nc = len(M), len(M[0])
    r = 0
    for c in range(nc):
        pivot = next((i for i in range(r, nr) if M[i][c]), None)
        if pivot is None:
            continue
        M[r], M[pivot] = M[pivot], M[r]
        invp = pow(M[r][c], -1, p)
        M[r] = [v * invp % p for v in M[r]]
        for i in range(nr):
            if i != r and M[i][c]:
                q = M[i][c]
                M[i] = [(M[i][j] - q * M[r][j]) % p
                        for j in range(nc)]
        r += 1
        if r == nr:
            break
    return r


def poly_eval(coeff, x, p):
    ans = 0
    for a in reversed(coeff):
        ans = (ans * x + a) % p
    return ans


def dft3(values, zeta, p):
    inv3 = pow(3, -1, p)
    return [
        sum(pow(zeta, (-k * j) % 3, p) * values[j]
            for j in range(3)) * inv3 % p
        for k in range(3)
    ]


def cm_six_channel_check(p=163, seed=20261129):
    rng = random.Random(seed)
    zeta = next(z for z in range(2, p)
                if pow(z, 3, p) == 1 and z != 1)
    y0 = x0 = None
    for y in range(1, p):
        d = (y * y - 7) % p
        roots = [x for x in range(p) if (x * x * x - d) % p == 0]
        if len(roots) == 3:
            y0, x0 = y, roots[0]
            break
    if y0 is None:
        raise AssertionError("no rational cubic fiber found")

    A = [rng.randrange(p) for _ in range(9)]
    B = [rng.randrange(p) for _ in range(8)]
    C = [rng.randrange(p) for _ in range(8)]

    def f(x, y):
        return (poly_eval(A, y, p)
                + poly_eval(B, y, p) * x
                + poly_eval(C, y, p) * x * x) % p

    raw = {}
    for sign in (1, -1):
        yy = sign * y0 % p
        raw[sign] = [
            f(pow(zeta, j, p) * x0 % p, yy) for j in range(3)
        ]

    plus = dft3(raw[1], zeta, p)
    minus = dft3(raw[-1], zeta, p)
    plus = [
        plus[0],
        plus[1] * pow(x0, -1, p) % p,
        plus[2] * pow(x0 * x0 % p, -1, p) % p,
    ]
    minus = [
        minus[0],
        minus[1] * pow(x0, -1, p) % p,
        minus[2] * pow(x0 * x0 % p, -1, p) % p,
    ]

    inv2 = pow(2, -1, p)
    inv2y = pow(2 * y0 % p, -1, p)
    channels = []
    expected = []
    z = y0 * y0 % p
    for k, coeff in enumerate((A, B, C)):
        even = coeff[0::2]
        odd = coeff[1::2]
        channels.append((
            (plus[k] + minus[k]) * inv2 % p,
            (plus[k] - minus[k]) * inv2y % p,
        ))
        expected.append((
            poly_eval(even, z, p),
            poly_eval(odd, z, p),
        ))
    if channels != expected:
        raise AssertionError("C3 x C2 transform does not match six channels")

    # Degree bounds: A_even <=4, A_odd <=3; all other channels <=3.
    degree_bounds = [4, 3, 3, 3, 3, 3]
    return {
        "field": p,
        "zeta": zeta,
        "test_y": y0,
        "test_x": x0,
        "six_channels_match": True,
        "channel_degree_bounds": degree_bounds,
        "transform_invertible": p not in (2, 3) and x0 != 0 and y0 != 0,
    }


def jet_principal_and_repetition_check(p=163, seed=20261129, trials=50):
    rng = random.Random(seed)
    pts = curve_points(p)
    if len(pts) + 1 != 139:
        raise AssertionError("unexpected curve order")
    if any(x == 0 or y == 0 for x, y in pts):
        raise AssertionError("secp-style unramified local parameter assumption failed")

    principal_pass = 0
    nonprincipal_pass = 0
    repeated_pass = 0
    ordinary_false_positive = False

    for _ in range(trials):
        D = [rng.choice(pts) for _ in range(24)]
        R = point_sum(D, p)
        if R is None:
            continue
        Z = D + [neg(R, p)]
        if point_sum(Z, p) is not None:
            raise AssertionError("constructed divisor is not principal")
        if rank_mod(jet_matrix(Z, p), p) != 24:
            raise AssertionError("principal divisor jet matrix must have rank 24")
        principal_pass += 1

        # A random 25-point divisor is nonprincipal with overwhelming probability.
        Zbad = [rng.choice(pts) for _ in range(25)]
        if point_sum(Zbad, p) is None:
            continue
        if rank_mod(jet_matrix(Zbad, p), p) != 25:
            raise AssertionError("nonprincipal divisor jet matrix must have rank 25")
        nonprincipal_pass += 1

        # Force a repeated point in a nonprincipal divisor.
        Zrep = [rng.choice(pts) for _ in range(24)]
        Zrep[1] = Zrep[0]
        if point_sum(Zrep, p) is None:
            continue
        ordinary_rank = rank_mod(ordinary_eval_matrix(Zrep, p), p)
        confluent_rank = rank_mod(jet_matrix(Zrep, p), p)
        if ordinary_rank >= 25:
            raise AssertionError("ordinary eval should lose rank on a repeated point")
        if confluent_rank != 25:
            raise AssertionError("confluent jets failed to detect nonprincipal repeated divisor")
        ordinary_false_positive = True
        repeated_pass += 1

    if min(principal_pass, nonprincipal_pass, repeated_pass) < trials // 2:
        raise AssertionError("insufficient nondegenerate random trials")
    return {
        "field": p,
        "curve_order": len(pts) + 1,
        "trials_requested": trials,
        "principal_rank24_trials": principal_pass,
        "nonprincipal_rank25_trials": nonprincipal_pass,
        "repeated_nonprincipal_trials": repeated_pass,
        "ordinary_evaluation_false_positive_demonstrated": ordinary_false_positive,
        "jet_matrix_exact": True,
    }


def cm_occupancy_stats(M=3607, m=24):
    N = 6 * M
    p_no_collision = 1.0
    for i in range(m):
        p_no_collision *= (6 * (M - i)) / (N - i)
    expected_full_signed_triples = (
        2 * M * (m * (m - 1) * (m - 2)) / (N * (N - 1) * (N - 2))
    )
    return {
        "cm_orbits_M": M,
        "signed_points_N": N,
        "tuple_length": m,
        "probability_all_24_points_in_distinct_cm_orbits": p_no_collision,
        "probability_at_least_one_orbit_collision": 1 - p_no_collision,
        "expected_same_sign_zero_sum_cm_triples": expected_full_signed_triples,
    }


def main():
    result = {
        "jet_divisor_test": jet_principal_and_repetition_check(),
        "cm_six_channel_transform": cm_six_channel_check(),
        "occupancy": cm_occupancy_stats(),
    }
    print(json.dumps(result, indent=2))
    if not result["jet_divisor_test"]["jet_matrix_exact"]:
        raise SystemExit(1)
    if not result["cm_six_channel_transform"]["six_channels_match"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
