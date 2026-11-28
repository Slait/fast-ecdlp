#!/usr/bin/env python3
"""Small-field referee for the HASH fiber-root polynomial constructor.

For each t < Y this checks
    gcd(h(X)-t, X^p-X)
is exactly the product of the linear factors X-x with h(x)=t.
The root extraction below scans x only because this is a tiny-field test.
The production Sage implementation factors the degree-<=47 gcd directly.
"""
import random


def trim(a):
    while len(a) > 1 and a[-1] == 0:
        a.pop()
    return a


def p_add(a, b, p):
    out = [0] * max(len(a), len(b))
    for i, x in enumerate(a):
        out[i] = (out[i] + x) % p
    for i, x in enumerate(b):
        out[i] = (out[i] + x) % p
    return trim(out)


def p_sub(a, b, p):
    out = [0] * max(len(a), len(b))
    for i, x in enumerate(a):
        out[i] = (out[i] + x) % p
    for i, x in enumerate(b):
        out[i] = (out[i] - x) % p
    return trim(out)


def p_mul(a, b, p):
    out = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i + j] = (out[i + j] + x * y) % p
    return trim(out)


def p_divmod(a, b, p):
    a = a[:]
    b = trim(b[:])
    if b == [0]:
        raise ZeroDivisionError
    inv_lc = pow(b[-1], -1, p)
    if len(a) < len(b):
        return [0], trim(a)
    q = [0] * (len(a) - len(b) + 1)
    while a != [0] and len(a) >= len(b):
        shift = len(a) - len(b)
        c = a[-1] * inv_lc % p
        q[shift] = c
        for j, bj in enumerate(b):
            a[shift + j] = (a[shift + j] - c * bj) % p
        trim(a)
    return trim(q), trim(a)


def p_mod(a, b, p):
    return p_divmod(a, b, p)[1]


def p_gcd(a, b, p):
    a, b = trim(a[:]), trim(b[:])
    while b != [0]:
        a, b = b, p_mod(a, b, p)
    if a == [0]:
        return a
    inv_lc = pow(a[-1], -1, p)
    return [(c * inv_lc) % p for c in a]


def p_powmod(base, exponent, modulus, p):
    out = [1]
    cur = p_mod(base, modulus, p)
    e = exponent
    while e:
        if e & 1:
            out = p_mod(p_mul(out, cur, p), modulus, p)
        e >>= 1
        if e:
            cur = p_mod(p_mul(cur, cur, p), modulus, p)
    return trim(out)


def p_eval(a, x, p):
    out = 0
    for c in reversed(a):
        out = (out * x + c) % p
    return out


def hash_fiber_seed_roots(coeffs, p, Y):
    """Return sorted (x,t) roots, using a degree-d modular gcd per t."""
    Xpoly = [0, 1]
    roots = []
    for t in range(Y):
        f = coeffs[:]
        f[0] = (f[0] - t) % p
        trim(f)
        if len(f) == 1:
            if f[0] == 0:
                raise ValueError("h(X)-t is the zero polynomial")
            continue
        xp_mod = p_powmod(Xpoly, p, f, p)
        g = p_gcd(f, p_sub(xp_mod, Xpoly, p), p)
        for x in range(p):
            if p_eval(g, x, p) == 0:
                roots.append((x, t))
    roots.sort()
    return roots


def curve_factor_base(roots, p, b=7):
    table = []
    for x, t in roots:
        rhs = (x**3 + b) % p
        ys = [y for y in range(p) if y * y % p == rhs]
        if ys:
            y = min(ys)
            y = min(y, (-y) % p)
            table.append((x, y, t))
    table.sort()
    assert len({x for x, _, _ in table}) == len(table)
    return table


def check_case(p, degree, Y, seed):
    rng = random.Random(seed)
    coeffs = [rng.randrange(p) for _ in range(degree + 1)]
    if coeffs[-1] == 0:
        coeffs[-1] = 1
    roots = hash_fiber_seed_roots(coeffs, p, Y)
    expected = []
    for x in range(p):
        t = p_eval(coeffs, x, p)
        if t < Y:
            expected.append((x, t))
    assert roots == expected, (p, degree, Y, roots, expected)

    for t in range(Y):
        f = coeffs[:]
        f[0] = (f[0] - t) % p
        trim(f)
        if len(f) == 1 and f[0] != 0:
            continue
        xp_mod = p_powmod([0, 1], p, f, p)
        g = p_gcd(f, p_sub(xp_mod, [0, 1], p), p)
        roots_t = [x for x in range(p) if p_eval(g, x, p) == 0]
        assert len(roots_t) == max(0, len(g) - 1)
        assert len(set(roots_t)) == len(roots_t)

    table = curve_factor_base(roots, p)
    brute_table = []
    for x, t in expected:
        rhs = (x**3 + 7) % p
        ys = [y for y in range(p) if y * y % p == rhs]
        if ys:
            y = min(ys)
            y = min(y, (-y) % p)
            brute_table.append((x, y, t))
    assert table == brute_table
    return {
        "p": p,
        "degree": degree,
        "Y": Y,
        "hash_seed_roots": len(roots),
        "curve_factor_base_size": len(table),
    }


def main():
    results = []
    for p in (11, 13, 17, 101, 139):
        for trial in range(10):
            degree = min(47, p + 3)
            Y = 1 + (trial * 7 + 3) % (p - 1)
            results.append(check_case(p, degree, Y, p * 100 + trial))
    print({
        "cases": len(results),
        "all_exact": True,
        "total_hash_roots": sum(r["hash_seed_roots"] for r in results),
        "total_curve_points": sum(r["curve_factor_base_size"] for r in results),
        "max_degree": max(r["degree"] for r in results),
        "field_sizes": sorted({r["p"] for r in results}),
    })


if __name__ == "__main__":
    main()
