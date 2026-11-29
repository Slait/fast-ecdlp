#!/usr/bin/env python3
"""Exact toy referee for the ordered HASH-count quotient.

This is a small-field reference, not a production secp256k1 counter.
It verifies:
  (1) ordered Generic tuples = sum over canonical multisets of exact
      Generic-permutation weights;
  (2) the sparse forbidden-prefix correction equals the full subset DP;
  (3) the genus-one Pell-Abel norm identity for divisors whose sum is R,
      including repeated signed points.
"""
from collections import defaultdict
from itertools import combinations_with_replacement, product
from math import comb, factorial
import json
import random


def ec_add(P, Q, p, a):
    if P is None:
        return Q
    if Q is None:
        return P
    x1, y1 = P
    x2, y2 = Q
    if x1 == x2 and (y1 + y2) % p == 0:
        return None
    if P == Q:
        if y1 % p == 0:
            return None
        lam = ((3 * x1 * x1 + a) * pow(2 * y1, -1, p)) % p
    else:
        lam = ((y2 - y1) * pow((x2 - x1) % p, -1, p)) % p
    x3 = (lam * lam - x1 - x2) % p
    y3 = (lam * (x1 - x3) - y1) % p
    return x3, y3


def points_on_curve(p, a, b):
    return [
        (x, y)
        for x in range(p)
        for y in range(p)
        if (y * y - (x * x * x + a * x + b)) % p == 0
    ]


def fixture():
    p, a, b, m = 101, 2, 3, 4
    rng = random.Random(721)
    pts = points_on_curve(p, a, b)
    xs = sorted(rng.sample(sorted({x for x, _ in pts}), 14))
    coeff = [rng.randrange(p) for _ in range(2 * m)]
    Y = 60

    def h(x):
        z = 0
        for c in reversed(coeff):
            z = (z * x + c) % p
        return z

    selected = [P for P in pts if P[0] in xs and h(P[0]) < Y]
    by_x = defaultdict(list)
    for x, y in selected:
        by_x[x].append(y)
    table = [(x, min(ys)) for x, ys in sorted(by_x.items())]
    points = []
    codes = []
    for seed_index, (x, y) in enumerate(table):
        points.append((x, y))
        codes.append((seed_index, 0))
        if y:
            points.append((x, (-y) % p))
            codes.append((seed_index, 1))
    return p, a, b, m, table, points, codes


def sum_points(seq, p, a):
    S = None
    for P in seq:
        S = ec_add(S, P, p, a)
    return S


def is_generic(seq, p, a):
    if not seq:
        return True
    S = seq[0]
    if S is None:
        return False
    for P in seq[1:]:
        if S is None or S[0] == P[0]:
            return False
        S = ec_add(S, P, p, a)
    return True


def multinomial(counts):
    z = factorial(sum(counts))
    for c in counts:
        z //= factorial(c)
    return z


def point_code_map(codes, table_size):
    iw = max(1, (table_size - 1).bit_length())
    width = iw + 1
    enc = []
    for seed, sign in codes:
        enc.append(format((seed << 1) | sign, "0%db" % width))
    return width, enc, {s: i for i, s in enumerate(enc)}


def decode_bit_prefix(prefix_bits, width, enc):
    if any(c not in "01" for c in prefix_bits):
        return None
    full = len(prefix_bits) // width
    rem = len(prefix_bits) % width
    if full > 24 or (full == 24 and rem):
        return None
    chunks = [prefix_bits[i * width:(i + 1) * width] for i in range(full)]
    lookup = {s: i for i, s in enumerate(enc)}
    try:
        prefix_ids = tuple(lookup[s] for s in chunks)
    except KeyError:
        return None
    partial = prefix_bits[full * width:]
    allowed = None if not rem else {
        i for i, s in enumerate(enc) if s.startswith(partial)
    }
    if allowed is not None and not allowed:
        return None
    return prefix_ids, allowed


def weight_dp(ids, points, p, a, prefix=(), first_allowed=None):
    """Reference O(r*product(a_i+1)) DP over multiset-count states."""
    mult = defaultdict(int)
    for i in ids:
        mult[i] += 1
    pref = defaultdict(int)
    for i in prefix:
        pref[i] += 1
    if any(pref[i] > mult[i] for i in pref):
        return 0
    if not is_generic([points[i] for i in prefix], p, a):
        return 0
    if len(prefix) == len(ids):
        return 1

    types = sorted(mult)
    caps = tuple(mult[i] for i in types)
    start = tuple(pref.get(i, 0) for i in types)
    sums = {(0,) * len(types): None}

    def get_sum(st):
        if st in sums:
            return sums[st]
        j = next(j for j, v in enumerate(st) if v)
        prev = list(st)
        prev[j] -= 1
        sums[st] = ec_add(get_sum(tuple(prev)), points[types[j]], p, a)
        return sums[st]

    from functools import lru_cache

    @lru_cache(None)
    def ways(st):
        if st == caps:
            return 1
        k = sum(st)
        S = get_sum(st)
        total = 0
        for j, tid in enumerate(types):
            if st[j] >= caps[j]:
                continue
            if st == start and first_allowed is not None and tid not in first_allowed:
                continue
            if k > 0 and (S is None or S[0] == points[tid][0]):
                continue
            nxt = list(st)
            nxt[j] += 1
            total += ways(tuple(nxt))
        return total

    return ways(start)


def weight_sparse(ids, points, p, a, prefix=(), first_allowed=None):
    """Exact sparse correction from the first forbidden Generic transition.

    The implementation enumerates multiset states to find forbidden edges,
    then counts invalid permutations by their unique first forbidden edge.
    It is intended as a small-m reference; production state enumeration should
    use a mixed-radix Gray code and the sparse-edge fallback described in the
    accompanying report.
    """
    mult = defaultdict(int)
    for i in ids:
        mult[i] += 1
    pref = defaultdict(int)
    for i in prefix:
        pref[i] += 1
    if any(pref[i] > mult[i] for i in pref):
        return 0
    if not is_generic([points[i] for i in prefix], p, a):
        return 0
    m = len(ids)
    ell = len(prefix)
    if ell == m:
        return 1

    types = sorted(mult)
    caps = tuple(mult[i] for i in types)
    c0 = tuple(pref.get(i, 0) for i in types)
    states = list(product(*[range(c0[i], caps[i] + 1)
                            for i in range(len(types))]))
    sums = {(0,) * len(types): None}

    def get_sum(st):
        if st in sums:
            return sums[st]
        j = next(j for j, v in enumerate(st) if v)
        prev = list(st)
        prev[j] -= 1
        sums[st] = ec_add(get_sum(tuple(prev)), points[types[j]], p, a)
        return sums[st]

    allowed = set(types) if first_allowed is None else set(first_allowed)
    bad_edges = []
    bad_states = set()
    for st in states:
        k = sum(st)
        if k >= m:
            continue
        S = get_sum(st)
        for j, tid in enumerate(types):
            if st[j] >= caps[j]:
                continue
            if st == c0 and tid not in allowed:
                continue
            # Generic is imposed only when the existing prefix is nonempty.
            if k > 0 and (S is None or S[0] == points[tid][0]):
                bad_edges.append((st, j))
                bad_states.add(st)

    def T(st):
        rem = tuple(st[i] - c0[i] for i in range(len(types)))
        if any(v < 0 for v in rem):
            return 0
        return multinomial(rem)

    def T_first_restricted(st):
        if st == c0:
            return 0
        total = 0
        for j, tid in enumerate(types):
            if tid not in allowed or st[j] <= c0[j]:
                continue
            rem = [st[i] - c0[i] - (1 if i == j else 0)
                   for i in range(len(types))]
            if min(rem, default=0) >= 0:
                total += multinomial(rem)
        return total

    # V(U): valid prefixes (no earlier bad edge) reaching bad state U.
    V = {}
    for U in sorted(bad_states, key=sum):
        if first_allowed is not None:
            base = 1 if U == c0 else T_first_restricted(U)
        else:
            base = T(U)
        correction = 0
        for Vstate, j in bad_edges:
            if sum(Vstate) >= sum(U):
                continue
            W = list(Vstate)
            W[j] += 1
            if all(W[i] <= U[i] for i in range(len(types))):
                vcnt = V.get(Vstate, 0)
                if vcnt:
                    rem = tuple(U[i] - W[i] for i in range(len(types)))
                    correction += vcnt * multinomial(rem)
        V[U] = base - correction

    base = T_first_restricted(caps) if first_allowed is not None else T(caps)
    correction = 0
    for Vstate, j in bad_edges:
        vcnt = V.get(Vstate, 0)
        if not vcnt:
            continue
        rem = tuple(caps[i] - Vstate[i] - (1 if i == j else 0)
                    for i in range(len(types)))
        if min(rem, default=0) >= 0:
            correction += vcnt * multinomial(rem)
    return base - correction


def direct_count(points, p, a, m, prefix_bits, enc):
    counts = defaultdict(int)
    repeated_x = 0
    distinct_x = 0
    for seq in product(range(len(points)), repeat=m):
        bits = "".join(enc[i] for i in seq)
        if not bits.startswith(prefix_bits):
            continue
        pts = [points[i] for i in seq]
        if not is_generic(pts, p, a):
            continue
        R = sum_points(pts, p, a)
        counts[R] += 1
        if len({P[0] for P in pts}) == m:
            distinct_x += 1
        else:
            repeated_x += 1
    return counts, distinct_x, repeated_x


def canonical_count(points, p, a, m, prefix_bits, width, enc):
    decoded = decode_bit_prefix(prefix_bits, width, enc)
    if decoded is None:
        return {}
    prefix_ids, allowed = decoded
    counts = defaultdict(int)
    for ids in combinations_with_replacement(range(len(points)), m):
        w = weight_sparse(ids, points, p, a, prefix_ids, allowed)
        if w:
            counts[sum_points([points[i] for i in ids], p, a)] += w
    return counts


# --- Pell-Abel certificate on a small Weierstrass curve --------------------

def inv_mod(x, p):
    return pow(x % p, -1, p)


def solve_nullvector(matrix, p):
    A = [row[:] for row in matrix]
    nr, nc = len(A), len(A[0])
    pivots = []
    r = 0
    for c in range(nc):
        pivot = next((i for i in range(r, nr) if A[i][c] % p), None)
        if pivot is None:
            continue
        A[r], A[pivot] = A[pivot], A[r]
        z = inv_mod(A[r][c], p)
        A[r] = [(v * z) % p for v in A[r]]
        for i in range(nr):
            if i != r and A[i][c] % p:
                z = A[i][c] % p
                A[i] = [(A[i][j] - z * A[r][j]) % p for j in range(nc)]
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
        x[c] = (-sum(A[i][j] * x[j] for j in free)) % p
    return x


def local_sqrt_series(x0, y0, degree, p, a, b):
    # y(t)^2 = f(x0+t), y(0)=y0, with y0 != 0.
    c = [y0 % p]
    inv2y = inv_mod(2 * y0, p)
    for k in range(1, degree):
        fk = 0
        if k == 1:
            fk = (3 * x0 * x0 + a) % p
        elif k == 2:
            fk = (3 * x0) % p
        elif k == 3:
            fk = 1
        conv = sum(c[i] * c[k - i] for i in range(1, k)) % p
        c.append(((fk - conv) * inv2y) % p)
    return c


def jet_rows(x0, y0, mult, da, db, p, a, b):
    ys = local_sqrt_series(x0, y0, mult, p, a, b)
    rows = []
    for k in range(mult):
        row = []
        for j in range(da + 1):
            row.append((comb(j, k) * pow(x0, j - k, p)
                        if j >= k else 0) % p)
        for j in range(db + 1):
            coeff = 0
            for r in range(min(j, k) + 1):
                coeff += comb(j, r) * pow(x0, j - r, p) * ys[k - r]
            row.append(coeff % p)
        rows.append(row)
    return rows


def poly_mul(A, B, p):
    C = [0] * (len(A) + len(B) - 1)
    for i, x in enumerate(A):
        for j, y in enumerate(B):
            C[i + j] = (C[i + j] + x * y) % p
    return C


def poly_sub(A, B, p):
    n = max(len(A), len(B))
    return [((A[i] if i < len(A) else 0) -
             (B[i] if i < len(B) else 0)) % p for i in range(n)]


def poly_scale(A, c, p):
    return [(c * x) % p for x in A]


def poly_divmod(A, B, p):
    A = poly_trim(A[:])
    B = poly_trim(B[:])
    assert B[-1] % p
    inv_lead = inv_mod(B[-1], p)
    Q = [0] * max(1, len(A) - len(B) + 1)
    while len(A) >= len(B) and not (len(A) == 1 and A[0] == 0):
        d = len(A) - len(B)
        c = A[-1] * inv_lead % p
        Q[d] = c
        for j in range(len(B)):
            A[d + j] = (A[d + j] - c * B[j]) % p
        A = poly_trim(A)
    return poly_trim(Q), poly_trim(A)


def poly_trim(A):
    while len(A) > 1 and A[-1] == 0:
        A.pop()
    return A


def pell_abell_certificate(multiset, R, p, a, b):
    """Return normalized A,B if A^2-fB^2=-(X-x_R)G(X)."""
    m = len(multiset)
    if R is None or R[1] % p == 0:
        return None
    u, v = R
    da = (m + 1) // 2
    db = (m - 2) // 2
    mults = defaultdict(int)
    for P in multiset:
        mults[P] += 1
    rows = []
    for (x, y), multiplicity in mults.items():
        if y % p == 0:
            return None
        rows += jet_rows(x, y, multiplicity, da, db, p, a, b)
    # psi(-R)=A(x_R)-y_R B(x_R)=0
    rows.append([pow(u, j, p) for j in range(da + 1)] +
                [(-v * pow(u, j, p)) % p for j in range(db + 1)])
    vec = solve_nullvector(rows, p)
    if vec is None:
        return None
    A = vec[:da + 1]
    B = vec[da + 1:]
    if B[-1] == 0:
        return None
    z = inv_mod(B[-1], p)
    A, B = poly_scale(A, z, p), poly_scale(B, z, p)

    A2 = poly_mul(A, A, p)
    B2 = poly_mul(B, B, p)
    fB2 = [0] * (len(B2) + 3)
    for j, c in enumerate(B2):
        fB2[j + 3] = (fB2[j + 3] + c) % p
        fB2[j + 1] = (fB2[j + 1] + a * c) % p
        fB2[j] = (fB2[j] + b * c) % p
    norm = poly_trim(poly_sub(A2, fB2, p))

    G = [1]
    for x, _y in multiset:
        G = poly_mul(G, [(-x) % p, 1], p)
    rhs = poly_trim(poly_scale(poly_mul([(-u) % p, 1], G, p), -1, p))
    return (A, B) if norm == rhs else None


def main():
    p, a, b, m, table, points, codes = fixture()
    width, enc, _lookup = point_code_map(codes, len(table))

    direct, distinct_x, repeated_x = direct_count(points, p, a, m, "", enc)
    canonical = canonical_count(points, p, a, m, "", width, enc)
    assert dict(direct) == dict(canonical)

    prefix_tests = [
        "",
        enc[0],
        enc[0][:1],
        enc[0] + enc[1][:1],
        enc[0] + enc[1],
    ]
    prefix_results = []
    for prefix in prefix_tests:
        d, _, _ = direct_count(points, p, a, m, prefix, enc)
        c = canonical_count(points, p, a, m, prefix, width, enc)
        assert dict(d) == dict(c)
        for q in (2, 7, 2027, 65537):
            assert all(d.get(R, 0) % q == c.get(R, 0) % q
                       for R in set(d) | set(c))
        prefix_results.append({
            "prefix_bits": prefix,
            "covered_targets": len(d),
            "exact_match": True,
        })

    # Check the Pell-Abel norm identity for every toy multiset with y != 0
    # and a non-2-torsion affine target.
    x_support = sorted({P[0] for P in points if P[1] != 0})
    F_base = [1]
    for x in x_support:
        F_base = poly_mul(F_base, [(-x) % p, 1], p)
    F_power = [1]
    for _ in range(m):
        F_power = poly_mul(F_power, F_base, p)

    pell_tested = 0
    pell_repeated = 0
    support_divisibility_checks = 0
    for ids in combinations_with_replacement(
            [i for i, P in enumerate(points) if P[1] != 0], m):
        multiset = [points[i] for i in ids]
        R = sum_points(multiset, p, a)
        if R is None or R[1] == 0:
            continue
        cert = pell_abell_certificate(multiset, R, p, a, b)
        assert cert is not None
        G = [1]
        for x, _y in multiset:
            G = poly_mul(G, [(-x) % p, 1], p)
        _quotient, remainder = poly_divmod(F_power, G, p)
        assert remainder == [0]
        support_divisibility_checks += 1
        pell_tested += 1
        if len(set(multiset)) < m:
            pell_repeated += 1

    result = {
        "curve": "E/F_101: y^2=x^3+2x+3",
        "m": m,
        "factor_base_x_seeds": len(table),
        "signed_point_types": len(points),
        "ordered_generic_tuples": sum(direct.values()),
        "distinct_x_ordered_tuples": distinct_x,
        "repeated_x_ordered_tuples": repeated_x,
        "covered_targets": len(direct),
        "multiset_quotient_exact": True,
        "prefix_tests": prefix_results,
        "moduli_checked": [2, 7, 2027, 65537],
        "pell_abell": {
            "certificates_checked": pell_tested,
            "certificates_with_repeated_signed_points": pell_repeated,
            "support_divisibility_checks_G_divides_Fbase_pow_m": support_divisibility_checks,
            "failures": 0,
        },
        "scope": (
            "small-field exact reference only; no production CountHash "
            "or secp256k1 performance claim"
        ),
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
