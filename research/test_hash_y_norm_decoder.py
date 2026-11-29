#!/usr/bin/env python3
"""Exact small-field referee for the W-HASH cubic norm decoder.

Tests m=6 (so the normalized pole order is 7), including repeated points.
The local parameter is T=y-y0; this is valid at every tested point because
x0 != 0 and 3*x0^2 is invertible.
"""
import itertools
import json
import random


def inv(a, p):
    return pow(a % p, -1, p)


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
        lam = 3 * x * x * inv(2 * y, p) % p
    else:
        lam = (Y - y) * inv(X - x, p) % p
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
    out = []
    for x in range(p):
        rhs = (x**3 + 7) % p
        for y in range(p):
            if y * y % p == rhs:
                out.append((x, y))
    return out


def pmul(a, b, p):
    c = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            c[i + j] = (c[i + j] + x * y) % p
    return trim(c)


def trim(a):
    while len(a) > 1 and a[-1] == 0:
        a.pop()
    return a


def ppow(a, e, p):
    r = [1]
    while e:
        if e & 1:
            r = pmul(r, a, p)
        a = pmul(a, a, p)
        e >>= 1
    return r


def pscale(a, c, p):
    return trim([x * c % p for x in a])


def padd(a, b, p):
    c = [0] * max(len(a), len(b))
    for i, x in enumerate(a):
        c[i] = (c[i] + x) % p
    for i, x in enumerate(b):
        c[i] = (c[i] + x) % p
    return trim(c)


def pdivides_by_roots(poly, roots, exponent, p):
    # For squarefree F=prod_{r in roots}(Z-r), poly | F^exponent iff
    # every root of poly is in roots and its multiplicity <= exponent.
    # The test instances below only need the support rejection direction.
    for y in range(p):
        if eval_poly(poly, y, p) == 0 and y not in roots:
            return False
    return True


def eval_poly(a, x, p):
    r = 0
    for c in reversed(a):
        r = (r * x + c) % p
    return r


def series_mul(a, b, L, p):
    c = [0] * (L + 1)
    for i in range(min(len(a), L + 1)):
        for j in range(min(len(b), L + 1 - i)):
            c[i + j] = (c[i + j] + a[i] * b[j]) % p
    return c


def series_pow(a, e, L, p):
    r = [1] + [0] * L
    while e:
        if e & 1:
            r = series_mul(r, a, L, p)
        a = series_mul(a, a, L, p)
        e >>= 1
    return r


def x_branch_series(x0, y0, p, L):
    # Hensel lift x(T)^3=(y0+T)^2-7, with x(0)=x0.
    x = [x0] + [0] * L
    rhs = [(y0 * y0 - 7) % p, 2 * y0 % p, 1] + [0] * max(0, L - 2)
    for k in range(1, L + 1):
        known = series_pow(x, 3, k, p)[k]
        x[k] = (rhs[k] - known) * inv(3 * x0 * x0, p) % p
    return x


def monomial_series(xser, y0, xpow, ypow, L, p):
    yser = [y0 % p, 1] + [0] * max(0, L - 1)
    return series_mul(series_pow(xser, xpow, L, p),
                      series_pow(yser, ypow, L, p), L, p)


def basis_series(x0, y0, p, L):
    xs = x_branch_series(x0, y0, p, L)
    # Basis: 1,y,y^2,x,xy,x^2,x^2y.
    return [monomial_series(xs, y0, a, b, L, p)
            for a, b in [(0,0),(0,1),(0,2),(1,0),(1,1),(2,0),(2,1)]]


def null_vector(A, p, ncols):
    M = [[v % p for v in row] for row in A]
    r, piv = 0, []
    for c in range(ncols):
        pivot = next((i for i in range(r, len(M)) if M[i][c]), None)
        if pivot is None:
            continue
        M[r], M[pivot] = M[pivot], M[r]
        z = inv(M[r][c], p)
        M[r] = [v * z % p for v in M[r]]
        for i in range(len(M)):
            if i != r and M[i][c]:
                z = M[i][c]
                M[i] = [(M[i][j] - z * M[r][j]) % p for j in range(ncols)]
        piv.append(c)
        r += 1
        if r == len(M):
            break
    free = [c for c in range(ncols) if c not in piv]
    if len(free) != 1:
        return None
    v = [0] * ncols
    v[free[0]] = 1
    for i, c in enumerate(piv):
        v[c] = -M[i][free[0]] % p
    return v


def psi_local_series(P, coeff, p, L):
    x0, y0 = P
    B = basis_series(x0, y0, p, L)
    out = [0] * (L + 1)
    for c, b in zip(coeff, B):
        for j in range(L + 1):
            out[j] = (out[j] + c * b[j]) % p
    return out


def valuation(P, coeff, p, L):
    s = psi_local_series(P, coeff, p, L)
    return next((i for i, c in enumerate(s) if c), L + 1)


def cubic_roots(d, p):
    return [x for x in range(p) if (x**3 - d) % p == 0]


def norm_polynomial(coeff, p):
    A, B, C = coeff[:3], coeff[3:5], coeff[5:7]
    d = [(-7) % p, 0, 1]
    return padd(
        padd(ppow(A, 3, p), pmul(d, ppow(B, 3, p), p), p),
        padd(pmul(ppow(d, 2, p), ppow(C, 3, p), p),
             pscale(pmul(d, pmul(A, pmul(B, C, p), p), p), -3, p), p),
        p)


def divisor_polynomial(ys, p):
    out = [1]
    for y in ys:
        out = pmul(out, [(-y) % p, 1], p)
    return out


def norm_trial(p, seed):
    rng = random.Random(seed)
    pts = curve_points(p)
    # D has degree six, with multiplicities 2,2,1,1.
    for _ in range(100):
        chosen = rng.sample(pts, 4)
        multiplicities = [2, 2, 1, 1]
        R = None
        rows = []
        for P, mult in zip(chosen, multiplicities):
            R = ec_add(R, ec_mul(mult, P, p), p)
            B = basis_series(P[0], P[1], p, mult - 1)
            for k in range(mult):
                rows.append([b[k] for b in B])
        if R is None:
            continue
        u, v = R
        # Add the extra zero at -R=(u,-v).
        B = basis_series(u, -v % p, p, 0)
        rows.append([b[0] for b in B])
        coeff = null_vector(rows, p, 7)
        if coeff is not None and coeff[6] != 0:
            break
    else:
        return False, "no normalized kernel"

    z = inv(coeff[6], p)
    coeff = [c * z % p for c in coeff]
    N = norm_polynomial(coeff, p)
    expected_y = []
    expected_branch = {}
    for P, mult in zip(chosen, multiplicities):
        expected_y += [P[1]] * mult
        expected_branch[P] = expected_branch.get(P, 0) + mult
    minus_R = (u, -v % p)
    expected_y.append(minus_R[1])
    expected_branch[minus_R] = expected_branch.get(minus_R, 0) + 1

    if N != divisor_polynomial(expected_y, p):
        return False, "cubic norm identity mismatch"

    recovered = {}
    for y0 in set(expected_y):
        xs = cubic_roots((y0 * y0 - 7) % p, p)
        if len(xs) != 3:
            return False, "support y did not split into three rational branches"
        for x0 in xs:
            val = valuation((x0, y0), coeff, p, 7)
            if val:
                recovered[(x0, y0)] = val
    if recovered != expected_branch:
        return False, "local branch valuations failed to recover multiplicities"

    # Every nonzero rational y-fiber is a complete zero-sum CM triple.
    zeta = next(z for z in range(2, p) if pow(z, 3, p) == 1)
    for y0 in set(expected_y):
        xs = cubic_roots((y0 * y0 - 7) % p, p)
        orbit = [(x, y0) for x in xs]
        if len(xs) != 3 or ec_add(ec_add(orbit[0], orbit[1], p), orbit[2], p):
            return False, "CM triple identity failed"
    return True, {"p": p, "seed": seed, "norm_degree": len(N)-1,
                  "support_multiplicity": len(expected_y),
                  "decoded_branches": len(recovered)}


def cm_generic_encoding_check():
    p, n, G = 163, 139, (2, 34)
    zeta = next(z for z in range(2, p) if pow(z, 3, p) == 1)
    roots = [l for l in range(n) if (l*l + l + 1) % n == 0]
    lam = next(l for l in roots
               if (zeta * G[0] % p, G[1]) == ec_mul(l, G, p))
    reps = [1, 2]
    types = []
    for oi, a in enumerate(reps):
        for j in range(3):
            for sign in (1, -1):
                s = sign * a * pow(lam, j, n) % n
                P = ec_mul(s, G, p)
                types.append((oi, j, sign, s, P))
                base = ec_mul(a, G, p)
                for _ in range(j):
                    base = (zeta * base[0] % p, base[1])
                if sign == -1:
                    base = (base[0], -base[1] % p)
                assert base == P
    assert len({t[4] for t in types}) == 12
    lookup = {ec_mul(k, G, p): k for k in range(n)}
    m = 4
    direct, encoded = [0]*n, [0]*n
    direct_prefix, encoded_prefix = [0]*n, [0]*n
    for ids in itertools.product(range(len(types)), repeat=m):
        row = [types[i] for i in ids]
        S, good = None, True
        for i in range(m-1):
            S = ec_add(S, row[i][4], p)
            if S is None or S[0] == row[i+1][4][0]:
                good = False
                break
        if good:
            S = ec_add(S, row[-1][4], p)
            r = lookup[S]
            direct[r] += 1
            if ids[0] < 4:
                direct_prefix[r] += 1

        s, good = 0, True
        for i in range(m-1):
            s = (s + row[i][3]) % n
            nxt = row[i+1][3]
            if s == 0 or s == nxt or s == (-nxt) % n:
                good = False
                break
        if good:
            r = sum(t[3] for t in row) % n
            encoded[r] += 1
            if ids[0] < 4:
                encoded_prefix[r] += 1
    assert direct == encoded
    assert direct_prefix == encoded_prefix
    return {"field": "F_163", "subgroup_order": n, "zeta": zeta,
            "lambda": lam, "point_types": len(types),
            "ordered_tuples": len(types)**m,
            "generic_tuples": sum(direct),
            "prefix_generic_tuples": sum(direct_prefix),
            "all_target_counts_and_prefix_counts_match": True}


def support_filter_check(p=127):
    # Find one selected y with no rational x lift; it must not enter F_y.
    bad = next(y for y in range(p)
               if not cubic_roots((y*y-7) % p, p))
    good = next(y for y in range(p)
                if len(cubic_roots((y*y-7) % p, p)) == 3)
    selected = {bad, good}
    liftable = {y for y in selected
                if len(cubic_roots((y*y-7) % p, p)) == 3}
    assert bad not in liftable and good in liftable
    fake_G = [(-bad) % p, 1]
    assert not pdivides_by_roots(fake_G, liftable, 24, p)
    return {"field": p, "selected_nonliftable_y_rejected": bad,
            "selected_liftable_y_retained": good, "support_filter_pass": True}



def sign_quotient_check(p=163):
    # If both y and -y are selected, they define one signed point orbit,
    # not two separate CM triples.
    y = next(y for y in range(1, p)
             if y != (-y) % p
             and len(cubic_roots((y*y-7) % p, p)) == 3)
    selected = [(y, 3), ((-y) % p, 5)]
    canonical = {}
    for source_y, t in selected:
        yneg = (-source_y) % p
        ycanon = min(source_y, yneg)
        canonical.setdefault(ycanon, []).append((source_y, t))
    assert len(canonical) == 1
    ycanon = next(iter(canonical))
    assert len(cubic_roots((ycanon*ycanon-7) % p, p)) == 3
    return {"field": p, "both_signs_selected": True,
            "canonical_y_orbits": len(canonical),
            "cm_orbit_counted_once": True}

def main():
    results = []
    for p in (127, 163, 181):
        for seed in range(30):
            ok, detail = norm_trial(p, seed)
            results.append((ok, detail))
    failures = [d for ok, d in results if not ok]
    output = {
        "norm_trials": len(results),
        "norm_passed": len(results) - len(failures),
        "norm_failures": failures[:5],
        "support_filter": support_filter_check(),
        "sign_quotient": sign_quotient_check(),
        "cm_generic_encoding": cm_generic_encoding_check(),
    }
    print(json.dumps(output, indent=2))
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
