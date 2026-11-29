#!/usr/bin/env sage
"""Build the W-HASH factor base using a degree-47 hash on y, not x.

The factor base is the sign closure
  B_y = { ±(x,y) : h(y) in {0,...,Y-1}, x^3 = y^2-7 }.
For secp256k1 p == 1 (mod 3), every nonzero rational cube fiber has
three x-roots. They form the CM orbit (x,y),(zeta*x,y),(zeta^2*x,y),
whose elliptic-curve sum is O.

This file is a candidate replacement for hash_factor_base_roots.sage.
It does not replace the x-HASH implementation until full benchmarks and
the CountHash backend are completed.
"""
import argparse
import csv
import hashlib
import json
import os
import secrets
import time
from sage.all import GF, PolynomialRing, EllipticCurve, ZZ


def parse_integer(value):
    if isinstance(value, int):
        return ZZ(value)
    return ZZ(int(value, 0) if isinstance(value, str) else value)


def poly_powmod(base, exponent, modulus):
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
    p = ZZ(p)
    bits = int(p.nbits())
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
            coeffs.append(ZZ(value))
    return coeffs


def build_y_hash_roots(p, coefficients, Y):
    if not p.is_prime():
        raise ValueError("p must be prime")
    if not (0 < Y < p):
        raise ValueError("require 0 < Y < p")
    if len(coefficients) != 48:
        raise ValueError("degree-47 HASH requires exactly 48 coefficients")

    K = GF(p)
    R = PolynomialRing(K, "Z")
    Z = R.gen()
    h = R([K(c) for c in coefficients])
    if h.is_zero() or h.degree() != 47:
        raise ValueError("Y-HASH requires exact degree 47")

    roots = []
    total_gcd_degree = 0
    started = time.perf_counter()
    for t in range(int(Y)):
        fiber = h - K(t)
        zp_mod = poly_powmod(Z, p, fiber)
        root_poly = fiber.gcd(zp_mod - Z).monic()
        if root_poly.degree() <= 0:
            continue
        fiber_roots = root_poly.roots(multiplicities=True)
        if sum(mult for _z, mult in fiber_roots) != root_poly.degree():
            raise ArithmeticError("HASH fiber gcd did not split over F_p")
        for z, mult in fiber_roots:
            if mult != 1 or h(z) != K(t):
                raise ArithmeticError("invalid or repeated Y-HASH root")
            roots.append((ZZ(z), ZZ(t)))
        total_gcd_degree += root_poly.degree()

    roots.sort()
    zs = [z for z, _t in roots]
    if len(zs) != len(set(zs)):
        raise ArithmeticError("duplicate y across distinct HASH fibers")
    return roots, {
        "hash_y_seed_count": len(roots),
        "sum_of_fiber_root_degrees": int(total_gcd_degree),
        "fiber_count": int(Y),
        "hash_y_seconds": time.perf_counter() - started,
        "max_fiber_degree": 47,
    }


def build_y_hash_curve_base(roots, p, curve_b=7, verify_cm=True):
    if p % 3 != 1:
        raise ValueError("CM triple-orbit version requires p == 1 mod 3")
    K = GF(p)
    R = PolynomialRing(K, "X")
    X = R.gen()
    E = EllipticCurve(K, [0, 0, 0, 0, K(curve_b)])
    zeta = K.multiplicative_generator() ** ((p - 1) // 3)
    if zeta == 1 or zeta**2 + zeta + 1 != 0:
        raise ArithmeticError("failed to construct primitive cube root of unity")

    # First quotient the selected y-roots by y ~ -y. The sign-closed
    # factor base contains one canonical y representative per orbit, so CM
    # orbit counts must not double-count when both signs were HASH-selected.
    canonical_y_sources = {}
    for y_int, t_int in roots:
        y = K(y_int)
        y_neg = -y
        y_canon = y if ZZ(y) <= ZZ(y_neg) else y_neg
        canonical_y_sources.setdefault(ZZ(y_canon), []).append((ZZ(y_int), ZZ(t_int)))

    # Each x is inserted once; each non-ramified canonical y contributes
    # either zero or one complete order-three CM orbit.
    sources = {}
    cm_orbits = 0
    cubic_incidences = 0
    zero_cubic_fibers = 0
    started = time.perf_counter()

    for y_canon_int, source_rows in canonical_y_sources.items():
        y = K(y_canon_int)
        d = y**2 - K(curve_b)
        cubic = X**3 - d
        x_roots = cubic.roots(multiplicities=True)
        total_mult = sum(mult for _x, mult in x_roots)
        if total_mult not in (0, 1, 3):
            raise ArithmeticError("unexpected rational cubic root multiplicity")
        if d == 0:
            zero_cubic_fibers += 1
            # x=0 is a ramified singleton; it is handled exactly, not as an orbit.
            if x_roots and (len(x_roots) != 1 or x_roots[0][0] != 0):
                raise ArithmeticError("bad zero cubic fiber")
        elif x_roots:
            if len(x_roots) != 3 or any(mult != 1 for _x, mult in x_roots):
                raise ArithmeticError("nonzero rational cube must have 3 simple roots")
            xs = {x for x, _mult in x_roots}
            if {zeta * x for x in xs} != xs:
                raise ArithmeticError("cubic roots are not a CM orbit")
            if verify_cm:
                orbit_points = [E(x, y) for x in xs]
                if sum(orbit_points, E(0)) != E(0):
                    raise ArithmeticError("CM orbit does not sum to O")
            cm_orbits += 1
            cubic_incidences += 3

        # Store the actual selected source y and its hash value for provenance.
        source_y, source_t = min(source_rows, key=lambda z: (z[1], z[0]))
        for x, mult in x_roots:
            if mult not in (1, 3):
                raise ArithmeticError("unexpected cubic multiplicity")
            key = ZZ(x)
            sources.setdefault(key, []).append((ZZ(y), source_t, source_y))

    table = []
    for x_int, srcs in sources.items():
        x = K(x_int)
        rhs = x**3 + K(curve_b)
        if not rhs.is_square():
            raise ArithmeticError("cubic lift failed the curve equation")
        y0 = rhs.sqrt()
        ycanon = min(ZZ(y0), ZZ(-y0))
        source_y_canon, source_t, source_y = min(srcs, key=lambda z: (z[1], z[2]))
        if K(source_y)**2 != rhs or K(source_y_canon)**2 != rhs:
            raise ArithmeticError("source y does not lift this x")
        if ycanon != source_y_canon:
            raise ArithmeticError("canonical y does not match the CM orbit representative")
        table.append((x_int, ycanon, source_t, source_y))

    table.sort(key=lambda row: row[0])
    xs = [row[0] for row in table]
    if len(xs) != len(set(xs)):
        raise ArithmeticError("duplicate x in Y-HASH factor base")
    if xs != sorted(xs):
        raise ArithmeticError("Y-HASH table is not sorted")
    return table, {
        "selected_y_roots": len(roots),
        "canonical_sign_closed_y_orbits": len(canonical_y_sources),
        "canonical_x_count": len(table),
        "signed_point_count": 2 * len(table),
        "cm_zero_sum_orbits": cm_orbits,
        "cubic_root_incidences": cubic_incidences,
        "ramified_y_fibers": zero_cubic_fibers,
        "curve_lift_seconds": time.perf_counter() - started,
        "membership_rule": "h(y(P))<Y OR h(-y(P))<Y; include both signs",
    }

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("config", nargs="?", help="JSON with p, Y and 48 coefficients")
    parser.add_argument("--new-config-out", default=None)
    parser.add_argument("--p", default="0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEFFFFFC2F")
    parser.add_argument("--Y", type=int, default=10821)
    parser.add_argument("--seed-hex", default=None)
    parser.add_argument("--out", default="hash_y_factor_base.json")
    parser.add_argument("--csv-out", default=None)
    parser.add_argument("--curve-b", default="7")
    parser.add_argument("--max-seeds", type=int, default=-1,
                        help="reject if canonical x count exceeds this; default Y")
    args = parser.parse_args()

    if args.new_config_out is not None:
        p = parse_integer(args.p)
        seed = bytes.fromhex(args.seed_hex) if args.seed_hex else secrets.token_bytes(32)
        if len(seed) != 32:
            raise ValueError("seed must contain exactly 32 bytes")
        coeffs = sample_hash_coefficients(p, seed)
        cfg = {
            "p": str(p), "Y": int(args.Y), "seed_hex": seed.hex(),
            "hash_id": "W-HASH-PD2-Y-HASH-v1",
            "coefficients": [str(c) for c in coeffs],
        }
        with open(args.new_config_out, "w", encoding="utf-8") as f:
            json.dump(cfg, f, indent=2)
            f.write("\n")
        print(json.dumps({"config": args.new_config_out, "Y": int(args.Y),
                          "hash_id": cfg["hash_id"]}, indent=2))
        return

    if args.config is None:
        parser.error("provide config or --new-config-out")
    with open(args.config, "r", encoding="utf-8") as f:
        cfg = json.load(f)
    p = parse_integer(cfg["p"])
    Y = parse_integer(cfg["Y"])
    coeffs = [parse_integer(c) for c in cfg["coefficients"]]
    seed = bytes.fromhex(cfg["seed_hex"]) if cfg.get("seed_hex") else None
    if seed is not None and sample_hash_coefficients(p, seed) != coeffs:
        raise ValueError("HASH seed/coefficient mismatch")

    started = time.perf_counter()
    roots, root_stats = build_y_hash_roots(p, coeffs, Y)
    table, curve_stats = build_y_hash_curve_base(roots, p, parse_integer(args.curve_b))
    total = time.perf_counter() - started
    cap = Y if args.max_seeds < 0 else args.max_seeds
    if cap > 0 and len(table) > cap:
        raise SystemExit("Y-HASH rejected: canonical x count %d exceeds cap %d"
                         % (len(table), cap))

    canonical = {
        "p": str(p), "Y": int(Y), "seed_hex": cfg.get("seed_hex"),
        "hash_id": cfg.get("hash_id", "W-HASH-PD2-Y-HASH-v1"),
        "coefficients": [str(c) for c in coeffs],
    }
    digest = hashlib.sha256(
        json.dumps(canonical, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    from sage.env import SAGE_VERSION
    all_support_y_values = sorted(
        {int(y) for _x, y, _t, _sy in table}
        | {int((-y) % p) for _x, y, _t, _sy in table}
    )
    # The cubic norm decoder below is unramified only for d=y^2-7 != 0.
    # On secp256k1 this filter removes nothing because 7 is a nonsquare.
    support_y_values = [
        y for y in all_support_y_values
        if (y * y - int(curve_b)) % int(p) != 0
        and pow((y * y - int(curve_b)) % int(p), (int(p) - 1) // 3, int(p)) == 1
    ]
    result = {
        **canonical, "hash_config_sha256": digest, "sage_version": SAGE_VERSION,
        "curve_b": str(args.curve_b), "root_statistics": root_stats,
        "curve_statistics": curve_stats, "total_build_seconds": total,
        "table_order": "ascending x; permanent zero-based index",
        "support_y_count": len(support_y_values),
        "support_y_values": [str(y) for y in support_y_values],
        "norm_support_complete_for_factor_base": len(support_y_values) == len(all_support_y_values),
        "support_y_rule": "sign closure of HASH-selected y values with nonzero rational cubic lift",
        "factor_base": [
            {"index": i, "x": str(x), "y_canonical": str(y),
             "hash_value": str(t), "hash_source_y": str(sy)}
            for i, (x, y, t, sy) in enumerate(table)
        ],
        "sign_convention": "canonical y; sign bit selects ±; membership is sign-closed",
        "scope": "Y-HASH factor base constructor; CountHash not included",
    }
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2)
        f.write("\\n")
    if args.csv_out:
        parent = os.path.dirname(os.path.abspath(args.csv_out))
        os.makedirs(parent, exist_ok=True)
        with open(args.csv_out, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["index", "x", "y_canonical", "hash_value", "hash_source_y"])
            for i, row in enumerate(table):
                w.writerow([i, *[str(v) for v in row]])
    print(json.dumps({
        "output": args.out, "p_bits": int(p.nbits()), "Y": int(Y),
        **root_stats, **curve_stats, "total_build_seconds": total,
    }, indent=2))


if __name__ == "__main__":
    main()
