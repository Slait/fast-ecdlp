#!/usr/bin/env python3
"""Reference referee for the W-HASH one-axis shared-small-diagonal system.

Curve: E/F_163, y^2=x^3+7, subgroup order 139.
The target-only decomposition oracle is a finite lookup table and is NOT a
production restricted counter. This script tests the algebra, conditioning,
rank bound, target recovery, and interval wrapper on a toy curve.
"""
from collections import Counter
import random

P = 163
N = 139
G = (2, 34)
X_BOUND = 13


def ec_add(Pt, Qt):
    if Pt is None:
        return Qt
    if Qt is None:
        return Pt
    x1, y1 = Pt
    x2, y2 = Qt
    if x1 == x2 and (y1 + y2) % P == 0:
        return None
    if Pt == Qt:
        if y1 % P == 0:
            return None
        lam = (3 * x1 * x1 * pow(2 * y1, -1, P)) % P
    else:
        lam = ((y2 - y1) * pow((x2 - x1) % P, -1, P)) % P
    x3 = (lam * lam - x1 - x2) % P
    y3 = (lam * (x1 - x3) - y1) % P
    return x3, y3


def ec_neg(Pt):
    return None if Pt is None else (Pt[0], (-Pt[1]) % P)


def ec_mul(k, Pt):
    if k < 0:
        return ec_mul(-k, ec_neg(Pt))
    out = None
    while k:
        if k & 1:
            out = ec_add(out, Pt)
        Pt = ec_add(Pt, Pt)
        k >>= 1
    return out


def make_factor_base():
    out = []
    for x in range(1, X_BOUND + 1):
        rhs = (x**3 + 7) % P
        ys = [y for y in range(P) if y * y % P == rhs]
        if ys:
            y = min(ys)
            if y > P // 2:
                y = P - y
            out.append((x, y))
    return out


def make_log_table():
    logs = {}
    point = None
    for k in range(N):
        assert point not in logs
        logs[point] = k
        point = ec_add(point, G)
    assert point is None and len(logs) == N
    return logs


def make_target_only_oracle(F):
    """Return one canonical signed m=2 witness per covered target."""
    dec = {}
    for i, P1 in enumerate(F):
        for j, P2 in enumerate(F):
            if P1[0] == P2[0]:
                continue
            dec.setdefault(ec_add(P1, P2), (i, j))
    return dec


def inv_matrix(A):
    """Toy-only Gauss-Jordan inverse over F_N."""
    n = len(A)
    M = [[v % N for v in row] +
         [1 if i == j else 0 for j in range(n)]
         for i, row in enumerate(A)]
    for col in range(n):
        pivot = next((r for r in range(col, n) if M[r][col] % N), None)
        if pivot is None:
            return None
        M[col], M[pivot] = M[pivot], M[col]
        inv = pow(M[col][col], -1, N)
        M[col] = [(v * inv) % N for v in M[col]]
        for r in range(n):
            if r == col:
                continue
            c = M[r][col] % N
            if c:
                M[r] = [(M[r][j] - c * M[col][j]) % N
                        for j in range(2 * n)]
    return [row[n:] for row in M]


def dot(a, b):
    return sum(x * y for x, y in zip(a, b)) % N


def determinant(A):
    """Toy determinant by elimination; returns an element of F_N."""
    M = [[v % N for v in row] for row in A]
    n = len(M)
    det = 1
    for col in range(n):
        pivot = next((r for r in range(col, n) if M[r][col]), None)
        if pivot is None:
            return 0
        if pivot != col:
            M[col], M[pivot] = M[pivot], M[col]
            det = -det
        pivot_value = M[col][col] % N
        det = det * pivot_value % N
        inv = pow(pivot_value, -1, N)
        for r in range(col + 1, n):
            c = M[r][col] * inv % N
            if c:
                for j in range(col, n):
                    M[r][j] = (M[r][j] - c * M[col][j]) % N
    return det % N


def build_one_axis_batch(F, oracle, rng, c_set):
    """Collect g accepted rows; no unknown target log is used here."""
    g = len(F)
    c = rng.choice(c_set)
    rows, rhs = [], []
    attempts = 0
    for i in range(g):
        while True:
            attempts += 1
            a_i = rng.randrange(N)
            # R_i = [a_i]G + [c]F_i; the oracle receives only R_i.
            target = ec_add(ec_mul(a_i, G), ec_mul(c, F[i]))
            witness = oracle.get(target)
            if witness is None:
                continue
            u, v = witness
            row = [0] * g
            row[u] += 1
            row[v] += 1
            rows.append(row)
            rhs.append(a_i)
            break
    shifted = [
        [(rows[i][j] - (c if i == j else 0)) % N for j in range(g)]
        for i in range(g)
    ]
    return c, shifted, rhs, attempts


def recover_target(Q, F, oracle, rng):
    """Recover the target log using only public points and a target-only oracle.

    Q is the public target point. No factor-base logarithm or target logarithm
    is an input to this routine; known toy logs are checked by the caller only.
    """
    c_set = range(1, min(16 * len(F), N - 1) + 1)
    c, A, rhs, attempts = build_one_axis_batch(F, oracle, rng, c_set)
    inv = inv_matrix(A)
    if inv is None:
        return "singular", attempts, None, None
    recovered_logs = [dot(row, rhs) for row in inv]

    # Final target-only row R0=[a0]G+Q; the unknown log of Q is never used.
    while True:
        attempts += 1
        a0 = rng.randrange(N)
        target = ec_add(ec_mul(a0, G), Q)
        witness = oracle.get(target)
        if witness is None:
            continue
        u, v = witness
        b0 = [0] * len(F)
        b0[u] += 1
        b0[v] += 1
        recovered_d = (dot(b0, recovered_logs) - a0) % N
        return "ok", attempts, recovered_d, recovered_logs


def check_oracle_distribution(F, oracle):
    """For each c, a -> [a]G+[c]F_i permutes the full group."""
    support_by_c = []
    for c in range(1, min(16 * len(F), N - 1) + 1):
        support = []
        for i in range(len(F)):
            accepted = Counter()
            for a in range(N):
                R = ec_add(ec_mul(a, G), ec_mul(c, F[i]))
                if R in oracle:
                    accepted[oracle[R]] += 1
            support.append(tuple(sorted(accepted.items())))
        support_by_c.append(tuple(support))
    return all(s == support_by_c[0] for s in support_by_c)


def check_determinant_root_bound(F, oracle, rng, trials=100):
    """Empirically check that each sampled B0 has <=g bad c-values."""
    g = len(F)
    c_set = list(range(1, min(16 * g, N - 1) + 1))
    worst = 0
    for _ in range(trials):
        c, A, _rhs, _attempts = build_one_axis_batch(F, oracle, rng, c_set)
        B0 = [[(A[i][j] + (c if i == j else 0)) % N for j in range(g)]
              for i in range(g)]
        roots = 0
        for z in c_set:
            M = [[(B0[i][j] - (z if i == j else 0)) % N for j in range(g)]
                 for i in range(g)]
            roots += determinant(M) == 0
        assert roots <= g
        worst = max(worst, roots)
    return worst


def main():
    assert ec_mul(N, G) is None
    F = make_factor_base()
    logs_table = make_log_table()
    logs = [logs_table[pt] for pt in F]
    oracle = make_target_only_oracle(F)
    assert len(F) == 9 and len(oracle) == 34

    distribution_independent = check_oracle_distribution(F, oracle)

    rng = random.Random(20261129)
    stats = Counter()
    attempts = []
    for _ in range(2000):
        d = rng.randrange(N)
        status, count, out, recovered_logs = recover_target(ec_mul(d, G), F, oracle, rng)
        if status == "ok":
            if recovered_logs != logs:
                stats["wrong-factor-base-logs"] += 1
            elif out != d:
                stats["wrong-target"] += 1
            else:
                stats["ok"] += 1
        else:
            stats[status] += 1
        attempts.append(count)
    assert stats["wrong-factor-base-logs"] == 0
    assert stats["wrong-target"] == 0
    assert stats["timeout"] == 0

    rng = random.Random(20261130)
    recovered = set()
    max_singular_retries = 0
    for d in range(N):
        for retry in range(100):
            status, _count, out, recovered_logs = recover_target(ec_mul(d, G), F, oracle, rng)
            if status == "ok":
                assert recovered_logs == logs
                assert out == d
                recovered.add(d)
                max_singular_retries = max(max_singular_retries, retry)
                break
            assert status == "singular", (d, status)
        else:
            raise AssertionError(f"failed to recover target log {d}")
    assert recovered == set(range(N))

    A0, W = 40, 32
    interval_rng = random.Random(20261201)
    interval_ok = 0
    interval_retries = 0
    for _ in range(500):
        d = interval_rng.randrange(W)
        Q = ec_mul(A0 + d, G)
        Q_A = ec_add(Q, ec_neg(ec_mul(A0, G)))
        assert Q_A == ec_mul(d, G)
        for retry in range(100):
            status, _count, out, recovered_logs = recover_target(Q_A, F, oracle, interval_rng)
            if status == "ok":
                assert recovered_logs == logs
                assert out == d
                assert A0 + out < A0 + W
                assert ec_mul(A0 + out, G) == Q
                interval_ok += 1
                interval_retries += retry
                break
            assert status == "singular"
        else:
            raise AssertionError("interval target did not recover")

    root_bound_worst = check_determinant_root_bound(
        F, oracle, random.Random(20261202), trials=100
    )

    print({
        "curve": "E/F_163: y^2=x^3+7",
        "subgroup_order": N,
        "factor_base_size": len(F),
        "oracle_support": len(oracle),
        "shared_c_values": min(16 * len(F), N - 1),
        "accepted_transcript_independent_of_c": distribution_independent,
        "random_trials": 2000,
        "random_trial_status": dict(stats),
        "mean_total_target_queries": sum(attempts) / len(attempts),
        "exhaustive_target_logs_recovered": len(recovered),
        "max_singular_retries_in_exhaustive_test": max_singular_retries,
        "interval": {"A": A0, "W": W, "trials": 500, "recovered": interval_ok,
                     "mean_singular_retries": interval_retries / 500},
        "sampled_max_roots_of_det_B_minus_cI": root_bound_worst,
        "determinant_root_bound": f"<=g={len(F)} for every B0 (proved by degree)",
        "scope": "toy algebraic referee only; brute-force target oracle; not production counter",
    })


if __name__ == "__main__":
    main()
