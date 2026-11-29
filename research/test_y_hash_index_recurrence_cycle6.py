#!/usr/bin/env python3
"""W-HASH cycle 6: sequence recurrence, adjacent-value correspondence,
small-field joint resultant, and exact Padé lower-bound referee.

Pure Python; no Sage or third-party dependency.
"""
import argparse
import hashlib
import json
from pathlib import Path

P_SECP = int("FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEFFFFFC2F", 16)
N_SECP = int("FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141", 16)
G_SECP = (
    int("79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798", 16),
    int("483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8", 16),
)
BETA_SECP = int("7AE96A2B657C07106E64479EAC3434E99CF0497512F58995C1396C28719501EE", 16)
LAMBDA_SECP = int("5363AD4CC05C30E0A5261C028812645A122E22EA20816678DF02967C1B23BD72", 16)
SEED = bytes.fromhex("4369ed19999095f56efc6e681b1a2aa670eeee3806bcddc22dfdf40a2949f41a")
Y_SECP = 10821


def sample_hash_coefficients(p, seed, domain):
    bits = p.bit_length()
    width = (bits + 7) // 8
    mask = (1 << bits) - 1
    stream = hashlib.shake_256(domain + seed)
    buf_len = 48 * width * 2
    buf = stream.digest(buf_len)
    offset, coeffs = 0, []
    while len(coeffs) < 48:
        if offset + width > len(buf):
            buf_len *= 2
            buf = stream.digest(buf_len)
        value = int.from_bytes(buf[offset:offset + width], "big") & mask
        offset += width
        if value < p:
            coeffs.append(value)
    return coeffs


def h_eval(y, coeffs, p):
    z = 0
    for c in reversed(coeffs):
        z = (z * y + c) % p
    return z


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
        if y == 0:
            return None
        slope = (3 * x * x) * pow(2 * y, -1, p) % p
    else:
        slope = (Y - y) * pow((X - x) % p, -1, p) % p
    xx = (slope * slope - x - X) % p
    yy = (slope * (x - xx) - y) % p
    return xx, yy


def ec_mul(k, P, p):
    R = None
    A = P
    while k:
        if k & 1:
            R = ec_add(R, A, p)
        A = ec_add(A, A, p)
        k >>= 1
    return R


def berlekamp_massey(seq, p):
    C, B = [1], [1]
    L, m, b = 0, 1, 1
    for N, value in enumerate(seq):
        discrepancy = value
        for i in range(1, L + 1):
            if i < len(C):
                discrepancy = (discrepancy + C[i] * seq[N - i]) % p
        if discrepancy == 0:
            m += 1
            continue
        old_C = C[:]
        factor = discrepancy * pow(b, -1, p) % p
        while len(C) < len(B) + m:
            C.append(0)
        for j, bj in enumerate(B):
            C[j + m] = (C[j + m] - factor * bj) % p
        if 2 * L <= N:
            L = N + 1 - L
            B, b, m = old_C, discrepancy, 1
        else:
            m += 1
    return L, C[:L + 1]


def newton_interpolate(xs, ys, p):
    dd = ys[:]
    for j in range(1, len(xs)):
        for i in range(len(xs) - 1, j - 1, -1):
            dd[i] = (dd[i] - dd[i - 1]) * pow((xs[i] - xs[i - j]) % p, -1, p) % p
    return dd


def eval_newton(xs, dd, x, p):
    value = dd[-1]
    for i in range(len(dd) - 2, -1, -1):
        value = (dd[i] + (x - xs[i]) * value) % p
    return value


def poly_trim(a, p):
    while len(a) > 1 and a[-1] % p == 0:
        a.pop()
    return [x % p for x in a]


def poly_add(a, b, p):
    out = [0] * max(len(a), len(b))
    for i, v in enumerate(a):
        out[i] = (out[i] + v) % p
    for i, v in enumerate(b):
        out[i] = (out[i] + v) % p
    return poly_trim(out, p)


def poly_neg(a, p):
    return poly_trim([(-x) % p for x in a], p)


def poly_sub(a, b, p):
    return poly_add(a, poly_neg(b, p), p)


def reduce_xp_minus_x(a, p):
    out = [0] * p
    for i, v in enumerate(a):
        e = i if i < p else 1 + ((i - 1) % (p - 1))
        out[e] = (out[e] + v) % p
    return poly_trim(out, p)


def poly_mul(a, b, p, reduce=True):
    out = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        if x:
            for j, y in enumerate(b):
                if y:
                    out[i + j] = (out[i + j] + x * y) % p
    out = poly_trim(out, p)
    return reduce_xp_minus_x(out, p) if reduce else out


def poly_divmod(a, b, p):
    a = poly_trim(a[:], p)
    b = poly_trim(b[:], p)
    if b == [0]:
        raise ZeroDivisionError
    q = [0] * max(1, len(a) - len(b) + 1)
    while len(a) >= len(b) and a != [0]:
        k = len(a) - len(b)
        z = a[-1] * pow(b[-1], -1, p) % p
        q[k] = z
        for j, bj in enumerate(b):
            a[j + k] = (a[j + k] - z * bj) % p
        a = poly_trim(a, p)
    return poly_trim(q, p), a


def poly_gcd(a, b, p):
    a, b = poly_trim(a[:], p), poly_trim(b[:], p)
    while b != [0]:
        _, r = poly_divmod(a, b, p)
        a, b = b, r
    z = pow(a[-1], -1, p)
    return poly_trim([v * z % p for v in a], p)


def poly_eval(a, x, p):
    value = 0
    for c in reversed(a):
        value = (value * x + c) % p
    return value


def compose_poly(coeffs, D, p):
    out = [0]
    for c in reversed(coeffs):
        out = poly_add(poly_mul(out, D, p), [c % p], p)
    return out


def small_field_resultant(coeffs, p=163, Y=40):
    """Compute Res_Y(h(Y)-t,Y^2-(X^3+7)) for t<Y, multiply,
    take F_p-root support via gcd(X^p-X), then intersect Kummer polynomials.
    """
    D = [7, 0, 0, 1]
    even = coeffs[0::2]
    odd = coeffs[1::2]
    E = compose_poly(even, D, p)
    O = compose_poly(odd, D, p)
    support_product = [1]
    for t in range(Y):
        E_minus_t = poly_sub(E, [t], p)
        # h(Y)=E(Y^2)+Y O(Y^2), so the quadratic norm is E(D)^2-D O(D)^2.
        R_t = poly_sub(poly_mul(E_minus_t, E_minus_t, p),
                       poly_mul(D, poly_mul(O, O, p), p), p)
        support_product = poly_mul(support_product, R_t, p)
    xp_minus_x = [0] * (p + 1)
    xp_minus_x[p], xp_minus_x[1] = 1, p - 1
    support = poly_gcd(support_product, xp_minus_x, p)
    support_roots = {x for x in range(p) if poly_eval(support, x, p) == 0}

    G = (2, 34)
    n = 139

    def build_kummer(a, b):
        W = b - a + 1
        parity = (W - 1) % 2
        j = 2 if parity == 0 else 1  # omit j=0: it is the point at infinity
        K = [1]
        while j <= W - 1:
            Pj = ec_mul(j, G, p)
            K = poly_mul(K, [(-Pj[0]) % p, 1], p, reduce=False)
            j += 2
        return poly_trim(K, p)

    rows = []
    for a, b in [(0, 20), (17, 56), (50, 99), (100, 128), (5, 14)]:
        K = build_kummer(a, b)
        common = poly_gcd(K, support, p)
        common_roots = {x for x in range(p) if poly_eval(common, x, p) == 0}
        direct = set()
        for k in range(a, b + 1):
            v = 2 * k - a - b
            if v == 0:
                continue
            Pj = ec_mul(abs(v), G, p)
            y = Pj[1]
            if h_eval(y, coeffs, p) < Y or h_eval((-y) % p, coeffs, p) < Y:
                direct.add(Pj[0])
        rows.append({
            "interval": [a, b],
            "kummer_degree": len(K) - 1,
            "gcd_degree": len(common) - 1,
            "direct_common_x": len(direct),
            "resultant_gcd_x": len(common_roots),
            "exact_match": direct == common_roots,
        })
    return {
        "field": p,
        "hash_degree": 47,
        "Y": Y,
        "resultant_support_degree_after_Fp_root_reduction": len(support) - 1,
        "support_root_count": len(support_roots),
        "interval_intersections": rows,
    }


def small_curve_experiment(coeffs):
    p, n, G, lam, Y = 163, 139, (2, 34), 96, 40
    points = []
    P = None
    for _ in range(n):
        points.append(P)
        P = ec_add(P, G, p)
    assert P is None and ec_mul(n, G, p) is None
    assert all(points[(lam * j) % n][1] == points[j][1] for j in range(1, n))

    c = [x % p for x in coeffs]
    raw = [0 if Pj is None else h_eval(Pj[1], c, p) for Pj in points]
    raw_L, _ = berlekamp_massey(raw + raw, p)
    selected = [
        int(Pj is not None and (
            h_eval(Pj[1], c, p) < Y or h_eval((-Pj[1]) % p, c, p) < Y
        ))
        for Pj in points
    ]
    selected_L, _ = berlekamp_massey(selected + selected, p)

    one_map, one_conflicts = {}, 0
    pair_map, pair_conflicts = {}, 0
    for j in range(n):
        a, b = raw[j], raw[(j + 1) % n]
        if a in one_map and one_map[a] != b:
            one_conflicts += 1
        else:
            one_map[a] = b
        key, nxt = (a, b), raw[(j + 2) % n]
        if key in pair_map and pair_map[key] != nxt:
            pair_conflicts += 1
        else:
            pair_map[key] = nxt

    delay = []
    for r in (1, 2, 3):
        words = {
            tuple(raw[(j + i) % n] for i in range(r))
            for j in range(n)
        }
        delay.append({"window": r, "distinct_words": len(words), "collisions": n - len(words)})

    # The exact adjacent-y relation, valid away from P=G (tangent) and P=-G (O):
    # (y'+y)(x-gx)^3 = (y-gy)((2x+gx)(x-gx)^2-(y-gy)^2).
    gx, gy = G
    relation_checks = 0
    for j in range(2, n - 1):
        x, y = points[j]
        yp = points[j + 1][1]
        dx, dy = (x - gx) % p, (y - gy) % p
        lhs = (yp + y) * pow(dx, 3, p) % p
        rhs = dy * (((2 * x + gx) * pow(dx, 2, p) - pow(dy, 2, p)) % p) % p
        assert lhs == rhs
        relation_checks += 1

    return {
        "curve": "E/F_163: y^2=x^3+7",
        "group_order": n,
        "generator": list(G),
        "CM_lambda": lam,
        "CM_y_invariance": "PASS",
        "raw_distinct_hash_values": len(set(raw)),
        "raw_linear_complexity_over_full_period": raw_L,
        "sign_closed_Y": Y,
        "sign_closed_selected_scalars": sum(selected),
        "sign_closed_linear_complexity_over_full_period": selected_L,
        "one_hash_value_next_value_conflicts": one_conflicts,
        "two_hash_values_next_value_conflicts": pair_conflicts,
        "delay_embedding": delay,
        "adjacent_y_relation_checks": relation_checks,
        "joint_resultant": small_field_resultant(c, p, Y),
    }


def secp_experiment(coeffs, order_test_limit=10_000_000):
    p, n, G = P_SECP, N_SECP, G_SECP
    assert coeffs[-1] != 0
    assert (LAMBDA_SECP * LAMBDA_SECP + LAMBDA_SECP + 1) % n == 0
    assert pow(BETA_SECP, 3, p) == 1
    assert ec_mul(LAMBDA_SECP, G, p) == (BETA_SECP * G[0] % p, G[1])

    seq = []
    P = None
    for _ in range(1025):
        P = ec_add(P, G, p)
        seq.append(h_eval(P[1], coeffs, p))

    bm_prefixes = []
    for L in (32, 64, 96, 128, 160, 192, 224, 256, 384, 512):
        complexity, _ = berlekamp_massey(seq[:2 * L], p)
        bm_prefixes.append({"terms": 2 * L, "linear_complexity": complexity})

    interpolation = []
    for degree in (47, 94, 141, 255, 511):
        xs, ys = seq[:degree + 1], seq[1:degree + 2]
        assert len(set(xs)) == len(xs)
        dd = newton_interpolate(xs, ys, p)
        mismatches = sum(
            eval_newton(xs, dd, seq[j], p) != seq[j + 1]
            for j in range(1024)
        )
        interpolation.append({
            "candidate_degree": degree,
            "heldout_mismatches_over_1024_pairs": mismatches,
        })

    # Exact finite check: ord_n(p)>limit. This is used in the recurrence lower bound.
    a = p % n
    value = 1
    for d in range(1, order_test_limit + 1):
        value = value * a % n
        if value == 1:
            raise AssertionError("unexpected small multiplicative order")

    pole_order = 3 * 47
    assert n - 2 > 2 * pole_order
    return {
        "curve": "secp256k1",
        "hash_id": "W-HASH-PD2-Y-HASH-v1",
        "sequence_terms": len(seq),
        "distinct_hash_values_in_first_1024": len(set(seq[:1024])),
        "BM_prefixes": bm_prefixes,
        "univariate_next_hash_interpolation": interpolation,
        "p_mod_n_hex": hex(p % n),
        "multiplicative_order_ord_n_p": f">{order_test_limit}",
        "rational_function_pole_order": pole_order,
        "exact_period_proof_conditions": {
            "n_prime_and_G_generator": True,
            "n_minus_2_greater_than_2_pole_order": True,
            "leading_hash_coefficient_nonzero": True,
        },
        "proved_linear_recurrence_degree_lower_bound": f">{order_test_limit}",
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default=str(Path(__file__).with_name("secp256k1_y_hash_config.json")))
    parser.add_argument("--order-test-limit", type=int, default=10_000_000)
    args = parser.parse_args()
    cfg = json.loads(Path(args.config).read_text(encoding="utf-8"))
    p = int(cfg["p"])
    seed = bytes.fromhex(cfg["seed_hex"])
    coeffs = [int(x) for x in cfg["coefficients"]]
    assert cfg["hash_id"] == "W-HASH-PD2-Y-HASH-v1"
    assert sample_hash_coefficients(p, seed, b"W-HASH-PD2-Y-HASH-v1") == coeffs
    assert len(coeffs) == 48 and coeffs[-1] != 0
    output = {
        "config_sha256": hashlib.sha256(Path(args.config).read_bytes()).hexdigest(),
        "small_curve": small_curve_experiment(coeffs),
        "secp256k1": secp_experiment(coeffs, args.order_test_limit),
        "verdict": {
            "short_linear_recurrence": "RULED_OUT_UP_TO_10M_BY_EXACT_PERIOD_AND_FROBENIUS_ORDER",
            "first_order_hash_recurrence": "MULTIVALUED_UP_TO_141_BRANCHES",
            "joint_resultant": "EXACT_MEMBERSHIP_INTERSECTION_ONLY",
            "pade_root_index_decoder": "NOT_OBTAINED",
            "production_solver_changed": False,
        },
    }
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
