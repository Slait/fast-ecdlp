#!/usr/bin/env sage
"""Build the W-HASH factor base from degree-47 HASH fibers.

Input JSON:
{
  "p": "0x... or decimal",
  "Y": 10821,
  "coefficients": ["0x...", ...]   # low coefficient first, 48 entries
}

For each t in [0,Y), compute G_t = gcd(h(X)-t, X^p-X).
The modular power is performed modulo h(X)-t, so all polynomials handled
have degree at most 47. Since G_t divides the squarefree polynomial X^p-X,
it is squarefree and splits completely into linear factors over F_p.
Only these small degree-<=47 polynomials are factored, not one degree-(47Y)
product.

This is the production-oriented Sage/FLINT implementation. It is not
benchmarked on secp256k1 in the current environment.
"""
import argparse
import csv
import hashlib
import json
import os
import secrets
import time
from sage.all import GF, PolynomialRing, ZZ


def parse_integer(value):
    if isinstance(value, int):
        return ZZ(value)
    return ZZ(int(value, 0) if isinstance(value, str) else value)


def poly_powmod(base, exponent, modulus):
    """Binary polynomial exponentiation with reduction after every product."""
    R = base.parent()
    out = R.one()
    cur = base % modulus
    e = ZZ(exponent)
    while e:
        if e & 1:
            out = (out * cur) % modulus
        e >>= 1
        if e:
            cur = (cur * cur) % modulus
    return out


def sample_hash_coefficients(p, seed):
    """48 independent uniform field elements via SHAKE-256 + rejection."""
    p = ZZ(p)
    bits = int(p.nbits())
    width = (bits + 7) // 8
    mask = (1 << bits) - 1
    stream = hashlib.shake_256(b"W-HASH-PD2-HASH-v1" + seed)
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
            coeffs.append(ZZ(value))
    return coeffs


def build_hash_seed_roots(p, coefficients, Y):
    if not p.is_prime():
        raise ValueError("p must be prime")
    if not (0 < Y < p):
        raise ValueError("require 0 < Y < p")
    if len(coefficients) != 48:
        raise ValueError("degree-47 HASH requires exactly 48 coefficients")

    K = GF(p)
    R = PolynomialRing(K, "X")
    X = R.gen()
    h = R([K(c) for c in coefficients])
    if h.is_zero() or h.degree() != 47:
        raise ValueError("secp256k1 HASH polynomial must have exact degree 47")

    roots = []
    total_gcd_degree = 0
    started = time.perf_counter()

    for t in range(int(Y)):
        fiber = h - K(t)
        xp_mod = poly_powmod(X, p, fiber)
        root_poly = fiber.gcd(xp_mod - X).monic()
        if root_poly.degree() <= 0:
            continue

        # root_poly | X^p-X, hence every root is in F_p and is simple.
        fiber_roots = root_poly.roots(multiplicities=True)
        if sum(mult for _x, mult in fiber_roots) != root_poly.degree():
            raise ArithmeticError("gcd did not split completely over F_p")
        for x, mult in fiber_roots:
            if mult != 1:
                raise ArithmeticError("X^p-X is squarefree; repeated root found")
            if h(x) != K(t):
                raise ArithmeticError("root does not belong to its HASH fiber")
            roots.append((ZZ(x), ZZ(t)))
        total_gcd_degree += root_poly.degree()

    roots.sort()
    xs = [x for x, _t in roots]
    if len(xs) != len(set(xs)):
        raise ArithmeticError("duplicate x across distinct HASH fibers")
    if xs != sorted(xs):
        raise ArithmeticError("HASH seed roots are not sorted by x")
    elapsed = time.perf_counter() - started
    return roots, {
        "fiber_count": int(Y),
        "sum_of_fiber_root_degrees": int(total_gcd_degree),
        "hash_seed_count": len(roots),
        "hash_seed_seconds": elapsed,
        "max_fiber_degree": 47,
        "method": "per-fiber gcd(h(X)-t, X^p-X), degree <= 47",
    }


def build_curve_factor_base(roots, p, curve_b=7):
    started = time.perf_counter()
    K = GF(p)
    table = []
    for x_int, t_int in roots:
        x = K(x_int)
        rhs = x**3 + K(curve_b)
        if rhs.is_square():
            y = rhs.sqrt()
            y_neg = -y
            if ZZ(y_neg) < ZZ(y):
                y = y_neg
            if y**2 != rhs:
                raise ArithmeticError("canonical y does not satisfy the curve equation")
            table.append((ZZ(x), ZZ(y), ZZ(t_int)))

    table.sort(key=lambda row: row[0])
    xs = [row[0] for row in table]
    if len(xs) != len(set(xs)):
        raise ArithmeticError("factor-base x coordinates are not unique")
    if xs != sorted(xs):
        raise ArithmeticError("factor-base table is not sorted by x")
    return table, {
        "curve_factor_base_size": len(table),
        "curve_factor_base_seconds": time.perf_counter() - started,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("config", nargs="?", help="JSON with p, Y and 48 HASH coefficients")
    parser.add_argument("--new-config-out", default=None,
                        help="sample and save a fresh public degree-47 HASH polynomial")
    parser.add_argument("--p", default="0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEFFFFFC2F")
    parser.add_argument("--Y", type=int, default=10821)
    parser.add_argument("--seed-hex", default=None,
                        help="optional 32-byte reproducibility seed for --new-config-out")
    parser.add_argument("--out", default="hash_factor_base.json")
    parser.add_argument("--csv-out", default=None,
                        help="optional sorted CSV table with zero-based permanent indices")
    parser.add_argument("--curve-b", default="7")
    parser.add_argument("--max-seeds", type=int, default=-1,
                        help="good-hash cap on curve factor-base size; default Y, 0 disables")
    args = parser.parse_args()

    if args.new_config_out is not None:
        p = parse_integer(args.p)
        Y = ZZ(args.Y)
        seed = bytes.fromhex(args.seed_hex) if args.seed_hex else secrets.token_bytes(32)
        if len(seed) != 32:
            raise ValueError("seed must contain exactly 32 bytes")
        coefficients = sample_hash_coefficients(p, seed)
        cfg = {
            "p": str(p),
            "Y": int(Y),
            "seed_hex": seed.hex(),
            "hash_id": "W-HASH-PD2-HASH-v1",
            "coefficients": [str(c) for c in coefficients],
        }
        with open(args.new_config_out, "w", encoding="utf-8") as f:
            json.dump(cfg, f, indent=2)
            f.write("\n")
        print(json.dumps({
            "config": args.new_config_out,
            "seed_hex": seed.hex(),
            "coefficient_count": len(coefficients),
            "coefficient_width_bits": int(p.nbits()),
            "Y": int(Y),
        }, indent=2))
        return

    if args.config is None:
        parser.error("provide config or --new-config-out")
    with open(args.config, "r", encoding="utf-8") as f:
        cfg = json.load(f)
    p = parse_integer(cfg["p"])
    Y = parse_integer(cfg["Y"])
    coefficients = [parse_integer(c) for c in cfg["coefficients"]]
    curve_b = parse_integer(args.curve_b)
    if cfg.get("seed_hex") is not None:
        seed = bytes.fromhex(cfg["seed_hex"])
        if len(seed) != 32:
            raise ValueError("configured HASH seed must contain exactly 32 bytes")
        if sample_hash_coefficients(p, seed) != coefficients:
            raise ValueError("HASH coefficients do not match the recorded SHAKE-256 seed")

    build_started = time.perf_counter()
    roots, root_stats = build_hash_seed_roots(p, coefficients, Y)
    table, curve_stats = build_curve_factor_base(roots, p, curve_b)
    total_build_seconds = time.perf_counter() - build_started
    if args.csv_out is not None:
        csv_parent = os.path.dirname(os.path.abspath(args.csv_out))
        os.makedirs(csv_parent, exist_ok=True)
        with open(args.csv_out, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["index", "x", "y_canonical", "hash_value"])
            for i, (x, y, t) in enumerate(table):
                writer.writerow([i, str(x), str(y), str(t)])
    cap = Y if args.max_seeds < 0 else args.max_seeds
    if cap > 0 and len(table) > cap:
        raise SystemExit(
            "HASH rejected: curve factor-base size %d exceeds good-hash cap %d"
            % (len(table), cap)
        )

    canonical_config = {
        "p": str(p),
        "Y": int(Y),
        "seed_hex": cfg.get("seed_hex"),
        "hash_id": cfg.get("hash_id", "W-HASH-PD2-HASH-v1"),
        "coefficients": [str(c) for c in coefficients],
    }
    config_sha256 = hashlib.sha256(
        json.dumps(canonical_config, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()
    from sage.env import SAGE_VERSION
    result = {
        **canonical_config,
        "hash_config_sha256": config_sha256,
        "sage_version": SAGE_VERSION,
        "curve_b": str(curve_b),
        "root_statistics": root_stats,
        "curve_statistics": curve_stats,
        "total_build_seconds": total_build_seconds,
        "table_order": "ascending x; index is zero-based and permanent for this config",
        "csv_output": args.csv_out,
        "factor_base": [
            {"index": i, "x": str(x), "y_canonical": str(y), "hash_value": str(t)}
            for i, (x, y, t) in enumerate(table)
        ],
        "sign_convention": "store the smaller of y and -y; sign bit selects its negation",
        "scope": "exact factor-base construction; restricted decomposition counter not included",
    }
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2)
        f.write("\n")
    print(json.dumps({
        "output": args.out,
        "p_bits": int(p.nbits()),
        "Y": int(Y),
        **root_stats,
        **curve_stats,
    }, indent=2))


if __name__ == "__main__":
    main()
