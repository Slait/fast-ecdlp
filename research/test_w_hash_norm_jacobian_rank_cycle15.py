#!/usr/bin/env python3
"""Cycle 15 referee: Jacobian rank of the squarefree y-HASH norm equations.

Pure Python, exact arithmetic over F_1009. Builds a sign-closed y-HASH base,
plants 30 divisors with one point in each of 24 distinct CM orbits, constructs
the normalized Riemann-Roch function, and checks:
  * H = Norm_{X^3=T}(G) is the expected squarefree orbit polynomial;
  * F_T mod H is zero;
  * the 24x23 residual Jacobian has rank 23;
  * forward-mode AD agrees with the independent root-motion derivative;
  * d(F_T mod H) = -Q*dH mod H.

This is a local-rank referee only, not a secp256k1 solver or cost benchmark.
"""
import hashlib
import math
import random
from collections import Counter

P = 1009
Y_BOUND = 250
HASH_SEED = bytes.fromhex(
    "2102ba5d19a2dadbd0fcfde5002f6b6fe57f54a0dcf30088806c6cee669765dc"
)
N_TRIALS = 30
NV = 23


def sample_hash_coefficients(p, seed):
    bits = p.bit_length()
    width = (bits + 7) // 8
    mask = (1 << bits) - 1
    stream = hashlib.shake_256(b"W-HASH-PD2-Y-HASH-v1" + seed)
    buf = stream.digest(48 * width * 2)
    offset = 0
    coeffs = []
    while len(coeffs) < 48:
        if offset + width > len(buf):
            buf = stream.digest(len(buf) * 2)
        z = int.from_bytes(buf[offset:offset + width], "big") & mask
        offset += width
        if z < p:
            coeffs.append(z)
    return coeffs


def poly_trim(a):
    a = a[:]
    while len(a) > 1 and a[-1] % P == 0:
        a.pop()
    return a


def poly_add(a, b, p=P):
    n = max(len(a), len(b))
    return [((a[i] if i < len(a) else 0) +
             (b[i] if i < len(b) else 0)) % p for i in range(n)]


def poly_sub(a, b, p=P):
    n = max(len(a), len(b))
    return [((a[i] if i < len(a) else 0) -
             (b[i] if i < len(b) else 0)) % p for i in range(n)]


def poly_mul(a, b, p=P):
    out = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i + j] = (out[i + j] + x * y) % p
    return out


def poly_divmod(a, b, p=P):
    a = poly_trim(a)
    b = poly_trim(b)
    assert b[-1] % p
    inv = pow(b[-1], -1, p)
    q = [0] * max(1, len(a) - len(b) + 1)
    while len(a) >= len(b) and a != [0]:
        d = len(a) - len(b)
        c = a[-1] * inv % p
        q[d] = c
        for j, z in enumerate(b):
            a[d + j] = (a[d + j] - c * z) % p
        a = poly_trim(a)
    return poly_trim(q), poly_trim(a)


def poly_div_linear(a, root, p=P):
    """Synthetic division by T-root."""
    deg = len(a) - 1
    q = [0] * deg
    q[deg - 1] = a[deg] % p
    for k in range(deg - 1, 0, -1):
        q[k - 1] = (a[k] + root * q[k]) % p
    rem = (a[0] + root * q[0]) % p
    return q, rem


def ec_add(Pt, Qt, p=P):
    if Pt is None:
        return Qt
    if Qt is None:
        return Pt
    x1, y1 = Pt
    x2, y2 = Qt
    if x1 == x2 and (y1 + y2) % p == 0:
        return None
    if Pt == Qt:
        if y1 % p == 0:
            return None
        lam = (3 * x1 * x1 * pow(2 * y1, -1, p)) % p
    else:
        lam = ((y2 - y1) * pow((x2 - x1) % p, -1, p)) % p
    x3 = (lam * lam - x1 - x2) % p
    y3 = (lam * (x1 - x3) - y1) % p
    return x3, y3


def eval_poly(a, x, p=P):
    z = 0
    for c in reversed(a):
        z = (z * x + c) % p
    return z


def eval_poly_derivative(a, x, p=P):
    z = 0
    for j in range(len(a) - 1, 0, -1):
        z = (z * x + j * a[j]) % p
    return z


def nullvector(matrix, p=P):
    a = [row[:] for row in matrix]
    nr, nc = len(a), len(a[0])
    pivots = []
    r = 0
    for c in range(nc):
        pivot = next((i for i in range(r, nr) if a[i][c] % p), None)
        if pivot is None:
            continue
        a[r], a[pivot] = a[pivot], a[r]
        inv = pow(a[r][c], -1, p)
        a[r] = [(z * inv) % p for z in a[r]]
        for i in range(nr):
            if i != r and a[i][c] % p:
                z = a[i][c] % p
                a[i] = [(a[i][j] - z * a[r][j]) % p for j in range(nc)]
        pivots.append(c)
        r += 1
        if r == nr:
            break
    free = [c for c in range(nc) if c not in pivots]
    if len(free) != 1:
        return None
    x = [0] * nc
    x[free[0]] = 1
    for i, c in enumerate(pivots):
        x[c] = (-sum(a[i][j] * x[j] for j in free)) % p
    return x


def pell_certificate(divisor, target):
    """Recover normalized A,B from 24 simple zeros plus the target boundary."""
    u, v = target
    rows = []
    for x, y in divisor:
        rows.append([pow(x, j, P) for j in range(13)] +
                    [(y * pow(x, j, P)) % P for j in range(12)])
    rows.append([pow(u, j, P) for j in range(13)] +
                [(-v * pow(u, j, P)) % P for j in range(12)])
    z = nullvector(rows)
    if z is None:
        return None
    A, B = z[:13], z[13:]
    if B[-1] == 0:
        return None
    inv = pow(B[-1], -1, P)
    A = [(c * inv) % P for c in A]
    B = [(c * inv) % P for c in B]
    assert B[-1] == 1
    assert (eval_poly(A, u) - v * eval_poly(B, u)) % P == 0
    return A, B


def quadratic_and_orbit_norm(A, B, divisor, target, orbit_set):
    u, _v = target
    A2 = poly_mul(A, A)
    B2 = poly_mul(B, B)
    fB2 = [0] * (len(B2) + 3)
    for j, c in enumerate(B2):
        fB2[j] = (fB2[j] + 7 * c) % P
        fB2[j + 3] = (fB2[j + 3] + c) % P
    Nx = poly_trim(poly_sub(A2, fB2))

    G = [1]
    for x, _y in divisor:
        G = poly_mul(G, [(-x) % P, 1])
    rhs = poly_trim([(-c) % P for c in poly_mul([(-u) % P, 1], G)])
    assert Nx == rhs

    # Reduce Nx(X) modulo X^3-T.
    g = [[0] for _ in range(3)]
    for k, c in enumerate(Nx):
        q, r = divmod(k, 3)
        term = [0] * q + [c]
        g[r] = poly_add(g[r], term)
    g0, g1, g2 = g
    T = [0, 1]
    K = poly_add(
        poly_add(poly_mul(poly_mul(g0, g0), g0),
                 poly_mul(T, poly_mul(poly_mul(g1, g1), g1))),
        poly_sub(
            poly_mul(poly_mul(T, T), poly_mul(poly_mul(g2, g2), g2)),
            [3 * z % P for z in poly_mul(T, poly_mul(g0, poly_mul(g1, g2)))]
        )
    )
    Hneg, rem = poly_div_linear(K, pow(u, 3, P))
    assert rem == 0
    H = [(-z) % P for z in Hneg]

    expected = [1]
    for x, _y in divisor:
        expected = poly_mul(expected, [(-(pow(x, 3, P))) % P, 1])
    assert H == expected
    assert len(H) == 25 and H[-1] == 1
    assert len({pow(x, 3, P) for x, _y in divisor}) == 24
    assert all(pow(x, 3, P) in orbit_set for x, _y in divisor)
    return G, H


# Dual numbers: (value, gradient[23]).
def dc(v):
    return (v % P, (0,) * NV)


def da(a, b):
    return ((a[0] + b[0]) % P,
            tuple((x + y) % P for x, y in zip(a[1], b[1])))


def dn(a):
    return ((-a[0]) % P, tuple((-x) % P for x in a[1]))


def ds(a, b):
    return da(a, dn(b))


def dm(a, b):
    return ((a[0] * b[0]) % P,
            tuple((a[1][i] * b[0] + b[1][i] * a[0]) % P
                  for i in range(NV)))


def dscale(a, k):
    return dm(a, dc(k))


def dpa(a, b):
    n = max(len(a), len(b))
    return [da(a[i] if i < len(a) else dc(0),
               b[i] if i < len(b) else dc(0)) for i in range(n)]


def dps(a, b):
    n = max(len(a), len(b))
    return [ds(a[i] if i < len(a) else dc(0),
               b[i] if i < len(b) else dc(0)) for i in range(n)]


def dpm(a, b):
    out = [dc(0) for _ in range(len(a) + len(b) - 1)]
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i + j] = da(out[i + j], dm(x, y))
    return out


def dppow(a, n):
    out = [dc(1)]
    for _ in range(n):
        out = dpm(out, a)
    return out


def dpscale(a, k):
    return [dscale(x, k) for x in a]


def dpdivlinear(a, root):
    deg = len(a) - 1
    q = [dc(0) for _ in range(deg)]
    q[deg - 1] = a[deg]
    for k in range(deg - 1, 0, -1):
        q[k - 1] = da(a[k], dm(root, q[k]))
    rem = da(a[0], dm(root, q[0]))
    return q, rem


def dprem_monic(a, b):
    a = a[:]
    db = len(b) - 1
    for k in range(len(a) - 1, db - 1, -1):
        c = a[k]
        shift = k - db
        for j in range(db + 1):
            a[shift + j] = ds(a[shift + j], dm(c, b[j]))
    return a[:db]


def full_norm_H_dual(theta, target):
    u, v = target
    vars_ = []
    for i, val in enumerate(theta):
        g = [0] * NV
        g[i] = 1
        vars_.append((val % P, tuple(g)))

    A = [None] * 13
    for j in range(12):
        A[j + 1] = vars_[j]
    B = vars_[12:] + [dc(1)]

    Bu = dc(pow(u, 11, P))
    for k in range(11):
        Bu = da(Bu, dscale(B[k], pow(u, k, P)))
    a0 = dscale(Bu, v)
    for j in range(1, 13):
        a0 = ds(a0, dscale(A[j], pow(u, j, P)))
    A[0] = a0

    A2 = dpm(A, A)
    B2 = dpm(B, B)
    f = [dc(7), dc(0), dc(0), dc(1)]
    Nx = dps(A2, dpm(f, B2))

    g = [[dc(0)] for _ in range(3)]
    for k, c in enumerate(Nx):
        q, r = divmod(k, 3)
        g[r] = dpa(g[r], [dc(0)] * q + [c])
    g0, g1, g2 = g
    T = [dc(0), dc(1)]
    K = dpa(
        dpa(dppow(g0, 3), dpm(T, dppow(g1, 3))),
        dps(dpm(dppow(T, 2), dppow(g2, 3)),
            dpscale(dpm(T, dpm(g0, dpm(g1, g2))), 3))
    )
    Hneg, rem = dpdivlinear(K, dc(pow(u, 3, P)))
    assert rem[0] == 0 and all(z == 0 for z in rem[1])
    return [dn(z) for z in Hneg], A, B


def rank_mod(matrix):
    a = [[z % P for z in row] for row in matrix]
    nr, nc = len(a), len(a[0])
    r = 0
    for c in range(nc):
        pivot = next((i for i in range(r, nr) if a[i][c]), None)
        if pivot is None:
            continue
        a[r], a[pivot] = a[pivot], a[r]
        inv = pow(a[r][c], -1, P)
        a[r] = [(z * inv) % P for z in a[r]]
        for i in range(nr):
            if i != r and a[i][c]:
                fac = a[i][c]
                a[i] = [(a[i][j] - fac * a[r][j]) % P
                        for j in range(nc)]
        r += 1
        if r == nr:
            break
    return r


def implicit_root_motion_jacobian(divisor, target, A, B):
    u, v = target
    ts = [pow(x, 3, P) for x, _y in divisor]
    columns = []
    for par in range(NV):
        dts = []
        for (x, y), t in zip(divisor, ts):
            if par < 12:
                j = par + 1
                dpsi = (pow(x, j, P) - pow(u, j, P)) % P
            else:
                k = par - 12
                dpsi = (v * pow(u, k, P) +
                        pow(x, k, P) * y) % P
            dTpsi = (
                (eval_poly_derivative(A, x) +
                 eval_poly_derivative(B, x) * y) *
                pow(3 * x * x % P, -1, P) +
                eval_poly(B, x) * pow(2 * y % P, -1, P)
            ) % P
            dts.append((-dpsi * pow(dTpsi, -1, P)) % P)

        col = [0] * 25
        for i, dt in enumerate(dts):
            q = [1]
            for j, t in enumerate(ts):
                if j != i:
                    q = poly_mul(q, [(-t) % P, 1])
            for k, z in enumerate(q):
                col[k] = (col[k] - dt * z) % P
        columns.append(col)
    return [[columns[j][i] for j in range(NV)] for i in range(25)]


def build_fixture():
    coeffs = sample_hash_coefficients(P, HASH_SEED)

    def h(y):
        z = 0
        for c in reversed(coeffs):
            z = (z * y + c) % P
        return z

    selected_y = {
        y for y in range(P)
        if h(y) < Y_BOUND or h((-y) % P) < Y_BOUND
    }
    curve_points = [
        (x, y) for x in range(P) for y in range(P)
        if (y * y - (x * x * x + 7)) % P == 0
    ]
    base = {(x, y) for x, y in curve_points if y in selected_y}
    orbit_set = sorted({
        (y * y - 7) % P for y in selected_y
        if (y * y - 7) % P != 0 and
        pow((y * y - 7) % P, (P - 1) // 3, P) == 1
    })
    points_by_t = {
        t: sorted((x, y) for x, y in base if pow(x, 3, P) == t)
        for t in orbit_set
    }
    assert len(curve_points) + 1 == 1029  # include the point at infinity
    assert len(base) == 414
    assert len({x for x, _y in base}) == 207
    assert len(orbit_set) == 69
    assert all(len(points_by_t[t]) == 6 for t in orbit_set)
    assert all(x != 0 and y != 0
               for pts in points_by_t.values() for x, y in pts)

    F_T = [1]
    for t in orbit_set:
        F_T = poly_mul(F_T, [(-t) % P, 1])
    return base, orbit_set, points_by_t, F_T


def main():
    _base, orbit_set, points_by_t, F_T = build_fixture()
    rng = random.Random(1516)
    rank_H = Counter()
    rank_R = Counter()
    target_orbit_collisions = 0
    root_motion_matches = 0
    remainder_derivative_matches = 0

    for _ in range(N_TRIALS):
        while True:
            chosen_t = rng.sample(orbit_set, 24)
            D = [rng.choice(points_by_t[t]) for t in chosen_t]
            R = None
            for Pnt in D:
                R = ec_add(R, Pnt)
            if R is None or R[1] == 0:
                continue
            cert = pell_certificate(D, R)
            if cert is not None:
                break

        A, B = cert
        _G, H = quadratic_and_orbit_norm(A, B, D, R, set(orbit_set))
        Hdual, _Adual, _Bdual = full_norm_H_dual(
            list(A[1:]) + list(B[:-1]), R
        )
        Hvals = [z[0] for z in Hdual]
        assert Hvals == H
        assert H[-1] == 1 and len(H) == 25

        rem_dual = dprem_monic([dc(c) for c in F_T], Hdual)
        assert all(z[0] == 0 for z in rem_dual)
        Jrem = [list(z[1]) for z in rem_dual]
        rank_R[rank_mod(Jrem)] += 1

        JH = [list(z[1]) for z in Hdual]
        rank_H[rank_mod(JH[:-1])] += 1

        Jimplicit = implicit_root_motion_jacobian(D, R, A, B)
        assert Jimplicit == JH
        root_motion_matches += 1

        Q, rem0 = poly_divmod(F_T, H)
        assert rem0 == [0]
        for j in range(NV):
            dH = [Hdual[i][1][j] for i in range(24)]
            prod = poly_mul(Q, dH)
            _q, expected = poly_divmod(prod, H)
            expected += [0] * (24 - len(expected))
            expected = [(-z) % P for z in expected]
            got = [rem_dual[i][1][j] for i in range(24)]
            assert expected == got
        remainder_derivative_matches += 1

        if pow(R[0], 3, P) in orbit_set:
            target_orbit_collisions += 1
        assert (R[0], (-R[1]) % P) not in D

    assert rank_H == Counter({23: N_TRIALS})
    assert rank_R == Counter({23: N_TRIALS})
    assert root_motion_matches == N_TRIALS
    assert remainder_derivative_matches == N_TRIALS

    print({
        "curve": "E/F_1009: y^2=x^3+7",
        "Y_bound": Y_BOUND,
        "hash_seed": HASH_SEED.hex(),
        "signed_base_points": 414,
        "x_seeds": 207,
        "CM_orbits": 69,
        "planted_24_distinct_orbit_witnesses": N_TRIALS,
        "rank_dH_dtheta": dict(rank_H),
        "rank_dR_dtheta": dict(rank_R),
        "root_motion_jacobian_matches": root_motion_matches,
        "remainder_derivative_matches": remainder_derivative_matches,
        "target_orbit_collisions": target_orbit_collisions,
        "status": "PASS",
        "scope": "exact toy-field Jacobian referee; no secp256k1 cost claim",
    })


if __name__ == "__main__":
    main()
