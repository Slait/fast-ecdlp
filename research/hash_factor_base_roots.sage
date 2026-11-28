#!/usr/bin/env sage
"""Build the W-HASH factor base from degree-47 HASH fibers.

Input JSON:
{
  "p": "0x... or decimal",
  "Y": 10821,
  "coefficients": ["0x...", ...]   # low coefficient first, 48 entries
}

For each t in [0,Y), compute
  G_t = gcd(h(X)-t, X^p-X).
The modular power is performed modulo h(X)-t, so all polynomials handled
have degree at most 47. Since G_t divides the squarefree polynomial X^p-X,
it is squarefree and splits completely into linear factors over F_p.
The script factors only these small degree-<=47 polynomials, not one
degree-(47Y) product.

This is the production-oriented Sage/FLINT implementation. It is not
benchmarked on secp256k1 in the current environment.
"""
import argparse
import json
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
    if h.is_zero() or h.degree() > 47:
        raise ValueError("invalid HASH polynomial")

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
            table.append((ZZ(x), ZZ(y), ZZ(t_int)))

    table.sort(key=lambda row: row[0])
    xs = [row[0] for row in table]
    if len(xs) != len(set(xs)):
        raise ArithmeticError("factor-base x coordinates are not unique")
    return table, {"curve_factor_base_size": len(table)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("config", help="JSON with p, Y and 48 HASH coefficients")
    parser.add_argument("--out", default="hash_factor_base.json")
    parser.add_argument("--curve-b", default="7")
    parser.add_argument("--max-seeds", type=int, default=None,
                        help="reject a HASH whose seed count exceeds this good-hash cap")
    args = parser.parse_args()

    with open(args.config, "r", encoding="utf-8") as f:
        cfg = json.load(f)
    p = parse_integer(cfg["p"])
    Y = parse_integer(cfg["Y"])
    coefficients = [parse_integer(c) for c in cfg["coefficients"]]
    curve_b = parse_integer(args.curve_b)

    roots, root_stats = build_hash_seed_roots(p, coefficients, Y)
    if args.max_seeds is not None and len(roots) > args.max_seeds:
        raise SystemExit(
            "HASH rejected: seed count %d exceeds good-hash cap %d"
            % (len(roots), args.max_seeds)
        )
    table, curve_stats = build_curve_factor_base(roots, p, curve_b)

    result = {
        "p": str(p),
        "Y": int(Y),
        "hash_coefficients_low_to_high": [str(c) for c in coefficients],
        "curve_b": str(curve_b),
        "root_statistics": root_stats,
        "curve_statistics": curve_stats,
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
