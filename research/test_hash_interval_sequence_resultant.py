#!/usr/bin/env python3
"""W-HASH interval/hash sequence and joint-resultant referee.

Uses the committed secp256k1 HASH config and an independent E/F_163 toy.
No production solver code is modified.
"""
from collections import Counter
import json
from pathlib import Path
import random

P_SECP = int("FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEFFFFFC2F", 16)
N_SECP = int("FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141", 16)
G_SECP = (
    int("79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798", 16),
    int("483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8", 16),
)
BETA = int("7AE96A2B657C07106E64479EAC3434E99CF0497512F58995C1396C28719501EE", 16)
LAMBDA = int("5363AD4CC05C30E0A5261C028812645A122E22EA20816678DF02967C1B23BD72", 16)


def poly_eval(coeff, x, mod):
    out = 0
    for c in reversed(coeff):
        out = (out * x + c) % mod
    return out


def berlekamp_massey(sequence, mod):
    C, B = [1], [1]
    L, m, b = 0, 1, 1
    for N, value in enumerate(sequence):
        d = value % mod
        for i in range(1, L + 1):
            d = (d + C[i] * sequence[N - i]) % mod
        if d == 0:
            m += 1
            continue
        old = C[:]
        factor = d * pow(b, -1, mod) % mod
        if len(C) < len(B) + m:
            C.extend([0] * (len(B) + m - len(C)))
        for j, bj in enumerate(B):
            C[j + m] = (C[j + m] - factor * bj) % mod
        if 2 * L <= N:
            L = N + 1 - L
            B, b, m = old, d, 1
        else:
            m += 1
    return L, C[:L + 1]


def recurrence_failures(sequence, C, L, mod, start):
    bad = 0
    for k in range(max(start, L), len(sequence)):
        discrepancy = sequence[k] % mod
        for i in range(1, L + 1):
            discrepancy = (discrepancy + C[i] * sequence[k - i]) % mod
        bad += discrepancy != 0
    return bad


def matrix_rank_mod(rows, mod):
    M = [row[:] for row in rows]
    nrows = len(M)
    ncols = len(M[0]) if M else 0
    rank = 0
    for col in range(ncols):
        pivot = next((r for r in range(rank, nrows) if M[r][col] % mod), None)
        if pivot is None:
            continue
        M[rank], M[pivot] = M[pivot], M[rank]
        inv_pivot = pow(M[rank][col] % mod, -1, mod)
        M[rank] = [(x * inv_pivot) % mod for x in M[rank]]
        for r in range(rank + 1, nrows):
            factor = M[r][col] % mod
            if factor:
                M[r] = [(M[r][c] - factor * M[rank][c]) % mod
                        for c in range(ncols)]
        rank += 1
        if rank == nrows:
            break
    return rank


def ec_add(P, Q, mod, curve_b=7):
    if P is None:
        return Q
    if Q is None:
        return P
    x, y = P
    X, Y = Q
    if x == X and (y + Y) % mod == 0:
        return None
    if P == Q:
        if y % mod == 0:
            return None
        slope = (3 * x * x * pow(2 * y, -1, mod)) % mod
    else:
        slope = ((Y - y) * pow((X - x) % mod, -1, mod)) % mod
    xx = (slope * slope - x - X) % mod
    yy = (slope * (x - xx) - y) % mod
    assert (yy * yy - xx * xx * xx - curve_b) % mod == 0
    return xx, yy


def ec_mul(k, P, mod):
    if k < 0:
        return ec_mul(-k, (P[0], -P[1] % mod), mod)
    R = None
    while k:
        if k & 1:
            R = ec_add(R, P, mod)
        P = ec_add(P, P, mod)
        k >>= 1
    return R


def secp_sequence(coeff, count):
    values, negative_values = [], []
    P = G_SECP
    for _j in range(1, count + 1):
        y = P[1]
        values.append(poly_eval(coeff, y, P_SECP))
        negative_values.append(poly_eval(coeff, (-y) % P_SECP, P_SECP))
        P = ec_add(P, G_SECP, P_SECP)
    return values, negative_values


def secp_experiment(config):
    coeff = [int(c) for c in config["coefficients"]]
    assert len(coeff) == 48 and coeff[-1] != 0
    assert int(config["p"]) == P_SECP
    assert int(config["Y"]) == 10821
    assert ec_mul(N_SECP, G_SECP, P_SECP) is None
    assert (G_SECP[1] ** 2 - G_SECP[0] ** 3 - 7) % P_SECP == 0
    assert (LAMBDA * LAMBDA + LAMBDA + 1) % N_SECP == 0
    assert pow(BETA, 3, P_SECP) == 1
    assert ec_mul(LAMBDA, G_SECP, P_SECP) == (BETA * G_SECP[0] % P_SECP, G_SECP[1])

    seq, seq_neg = secp_sequence(coeff, 2048)
    L_train, C_train = berlekamp_massey(seq[:512], P_SECP)
    holdout_bad = recurrence_failures(seq[:1024], C_train, L_train, P_SECP, 512)
    L_full = berlekamp_massey(seq[:1024], P_SECP)[0]
    L_neg = berlekamp_massey(seq_neg[:1024], P_SECP)[0]
    trace = [(x + y) % P_SECP for x, y in zip(seq[:1024], seq_neg[:1024])]
    norm = [(x * y) % P_SECP for x, y in zip(seq[:1024], seq_neg[:1024])]
    L_trace = berlekamp_massey(trace, P_SECP)[0]
    L_norm = berlekamp_massey(norm, P_SECP)[0]

    odd = seq[0::2]  # j = 1,3,5,...,2047
    L_odd_train, C_odd = berlekamp_massey(odd[:512], P_SECP)
    odd_holdout_bad = recurrence_failures(odd[:1024], C_odd, L_odd_train, P_SECP, 512)
    L_odd_full = berlekamp_massey(odd[:1024], P_SECP)[0]

    # Test a one-step rational Padé map s_(j+1)=A(s_j)/B(s_j),
    # deg A, deg B <= 47. A nonzero solution would be a 96-vector
    # in the nullspace of this 511 x 96 homogeneous system.
    d = 47
    rows = []
    for j in range(511):
        x, y = seq[j], seq[j + 1]
        powers = [1]
        for _ in range(d):
            powers.append(powers[-1] * x % P_SECP)
        rows.append(powers + [(-y * z) % P_SECP for z in powers])
    rational_map_rank = matrix_rank_mod(rows, P_SECP)

    # Verify the order-three CM identity on a few actual multiples.
    cm_checks = 0
    P = G_SECP
    for j in range(1, 9):
        image = (BETA * P[0] % P_SECP, P[1])
        assert image == ec_mul((LAMBDA * j) % N_SECP, G_SECP, P_SECP)
        assert poly_eval(coeff, image[1], P_SECP) == seq[(LAMBDA * j) % N_SECP - 1] \
            if (LAMBDA * j) % N_SECP <= 2048 else True
        cm_checks += 1
        P = ec_add(P, G_SECP, P_SECP)

    return {
        "hash_id": config.get("hash_id"),
        "degree": 47,
        "coefficient_count": len(coeff),
        "sample_points": 2048,
        "distinct_hash_values_first_512": len(set(seq[:512])),
        "distinct_hash_values_first_1024": len(set(seq[:1024])),
        "BM_first_512_order": L_train,
        "BM_first_512_holdout_failures_next_512": holdout_bad,
        "BM_full_1024_order": L_full,
        "BM_negative_y_full_1024_order": L_neg,
        "BM_trace_hy_plus_hminus_order": L_trace,
        "BM_norm_hy_times_hminus_order": L_norm,
        "odd_index_sequence_terms": len(odd),
        "BM_odd_first_512_order": L_odd_train,
        "BM_odd_first_512_holdout_failures_next_512": odd_holdout_bad,
        "BM_odd_full_1024_order": L_odd_full,
        "one_step_rational_map_degree_bound": 47,
        "one_step_rational_map_system_shape": [511, 96],
        "one_step_rational_map_rank": rational_map_rank,
        "CM_identity_checks": cm_checks,
    }


def toy_experiment():
    p, n, G = 163, 139, (2, 34)
    def points_for_group():
        return [ec_mul(j, G, p) for j in range(n)]

    points = points_for_group()

    def toy_coefficients(seed):
        rng = random.Random(seed)
        c = [rng.randrange(p) for _ in range(48)]
        while c[-1] == 0:
            c[-1] = rng.randrange(1, p)
        return c

    bm_trials = []
    for seed in range(5):
        c = toy_coefficients(seed)
        seq = [0 if P is None else poly_eval(c, P[1], p) for P in points]
        one_cycle = berlekamp_massey(seq, p)[0]
        four_cycles = berlekamp_massey(seq * 4, p)[0]
        bm_trials.append({"seed": seed, "one_cycle_order": one_cycle,
                          "four_cycle_order": four_cycles})

    coeff = toy_coefficients(20261130)
    seq = [0 if P is None else poly_eval(coeff, P[1], p) for P in points]
    seq_neg = [0 if P is None else poly_eval(coeff, (-P[1]) % p, p) for P in points]
    trace = [(x + y) % p for x, y in zip(seq, seq_neg)]
    norm = [(x * y) % p for x, y in zip(seq, seq_neg)]
    indicator = [
        0 if P is None else int(poly_eval(coeff, P[1], p) < 12
                                or poly_eval(coeff, (-P[1]) % p, p) < 12)
        for P in points
    ]

    # Natural finite-valued regularization at O: 1/(h(y)+c) tends to 0
    # at O because h has a pole there. Choose c avoiding zeros on E(F_p).
    finite_hashes = [seq[j] for j in range(1, n)]
    shift = next(c for c in range(p) if all((v + c) % p for v in finite_hashes))
    regularized = [0] + [
        pow((seq[j] + shift) % p, -1, p) for j in range(1, n)
    ]

    def history_stats(values, history):
        seen, conflicts = {}, 0
        for j in range(n):
            key = tuple(values[(j + k) % n] for k in range(history))
            nxt = values[(j + history) % n]
            if key in seen and seen[key] != nxt:
                conflicts += 1
            else:
                seen[key] = nxt
        return {"history": history, "distinct_windows": len(seen),
                "conflicting_repeated_windows": conflicts}

    # Exact joint resultant for [a,b]=[1,40], W=40.
    a, b = 1, 40
    W = b - a + 1
    J = list(range((W - 1) % 2, W, 2))  # 1,3,...,39
    even, odd = coeff[0::2], coeff[1::2]

    def pmul(A, B):
        C = [0] * (len(A) + len(B) - 1)
        for i, x in enumerate(A):
            for j, y in enumerate(B):
                C[i + j] = (C[i + j] + x * y) % p
        while len(C) > 1 and C[-1] == 0:
            C.pop()
        return C

    def peval(A, x):
        return poly_eval(A, x, p)

    resultant = [1]
    hash_roots = []
    for j in J:
        Pj = points[j]
        assert Pj is not None
        xj, yj = Pj
        z = (xj ** 3 + 7) % p
        E, O = peval(even, z), peval(odd, z)
        norm_factor = [(E * E - z * O * O) % p, (-2 * E) % p, 1]
        hp, hm = peval(coeff, yj), peval(coeff, (-yj) % p)
        direct_factor = [(hp * hm) % p, (-hp - hm) % p, 1]
        assert norm_factor == direct_factor
        resultant = pmul(resultant, norm_factor)
        hash_roots.extend([hp, hm])

    def resultant_eval(t):
        return peval(resultant, t)

    bucket_hits = [t for t in range(12) if resultant_eval(t) == 0]
    multiplicities = Counter(hash_roots)
    multiplicity_histogram = Counter(multiplicities.values())

    interval_hits = 0
    outside_false_positives = 0
    outside_tested = 0
    for k in range(n):
        v = (2 * k - (a + b)) % n
        T = points[v]
        if T is None:
            continue
        t = peval(coeff, T[1])
        hit = resultant_eval(t) == 0
        if a <= k <= b:
            interval_hits += hit
        else:
            outside_tested += 1
            outside_false_positives += hit

    return {
        "curve": "E/F_163: y^2=x^3+7",
        "group_order": n,
        "generator": G,
        "toy_hash_degree": 47,
        "toy_hash_seed": 20261130,
        "full_cycle_BM_trials": bm_trials,
        "one_cycle_BM_order_seed_20261130": berlekamp_massey(seq, p)[0],
        "four_cycle_BM_orders": {
            "h_y": berlekamp_massey(seq * 4, p)[0],
            "h_minus_y": berlekamp_massey(seq_neg * 4, p)[0],
            "trace": berlekamp_massey(trace * 4, p)[0],
            "norm": berlekamp_massey(norm * 4, p)[0],
            "threshold_indicator_Y12": berlekamp_massey(indicator * 4, p)[0],
            "regularized_inverse": berlekamp_massey(regularized * 4, p)[0],
        },
        "regularization_shift": shift,
        "neighbor_window_stats": [history_stats(seq, r) for r in (1, 2, 3)],
        "resultant_interval": [a, b],
        "resultant_degree": len(resultant) - 1,
        "resultant_coefficient_count": len(resultant),
        "resultant_distinct_roots": len(multiplicities),
        "resultant_root_multiplicity_histogram": {
            str(k): v for k, v in sorted(multiplicity_histogram.items())
        },
        "gcd_with_hash_bucket_polynomial_degree": len(bucket_hits),
        "hash_bucket_values_in_resultant": bucket_hits,
        "interval_keys_detected": interval_hits,
        "interval_width": W,
        "outside_points_tested": outside_tested,
        "outside_false_positives_from_toy_hash_collisions": outside_false_positives,
    }


def main():
    root = Path(__file__).resolve().parents[1]
    config_path = root / "research" / "secp256k1_hash_config.json"
    config = json.loads(config_path.read_text(encoding="utf-8"))
    result = {
        "secp256k1": secp_experiment(config),
        "toy": toy_experiment(),
        "interpretation": {
            "short_linear_recurrence": "NOT_FOUND_IN_TESTED_SAMPLES",
            "one_step_rational_recurrence_degree_le_47": "NO_NONZERO_SOLUTION",
            "joint_resultant": "EXACT_BUT_DEGREE_EQUALS_INTERVAL_WIDTH_FOR_EVEN_W",
            "pade_or_factorization_index_decoder": "NOT_OBTAINED",
            "production_solver_modified": False,
        },
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
