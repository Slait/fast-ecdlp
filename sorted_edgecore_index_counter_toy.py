#!/usr/bin/env python3
"""Toy Sorted EdgeCore: recursive restricted counter + one-modulus index bisection.

Each prefix query reruns a DFS over the factor-base table; no witness list is
precomputed. This is a tiny reference test, not a production counter.
"""
from itertools import combinations
from collections import defaultdict
import random, json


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


def generic_append(S, P, p, a, last):
    # This helper is only called for slots > 0. An infinity partial sum is
    # therefore invalid; the first point is handled separately by the caller.
    if S is None:
        return False
    if S[0] == P[0]:
        return False
    T = ec_add(S, P, p, a)
    return last or T is not None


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
    return p, a, b, m, coeff, Y, table


def point(entry, sign, p):
    x, y = entry
    if y == 0:
        return (x, 0) if sign == 0 else None
    return (x, y if sign == 0 else (-y) % p)


def count_prefix(target, prefix, q, table, p, a, m, width):
    total = 0
    bits = []

    def prefix_ok():
        k = len(bits)
        return tuple(bits[:min(k, len(prefix))]) == prefix[:min(k, len(prefix))]

    def dfs(slot, next_idx, S):
        nonlocal total
        if slot == m:
            if S == target:
                total = (total + 1) % q
            return

        last_start = len(table) - (m - slot)
        for idx in range(next_idx, last_start + 1):
            entry = table[idx]
            old = len(bits)
            bits.extend((idx >> k) & 1 for k in range(width - 1, -1, -1))
            if not prefix_ok():
                del bits[old:]
                continue

            signs = (0,) if entry[1] == 0 else (0, 1)
            for sign in signs:
                bits.append(sign)
                if not prefix_ok():
                    bits.pop()
                    continue
                P = point(entry, sign, p)
                if P is None or (slot > 0 and not generic_append(S, P, p, a, slot == m - 1)):
                    bits.pop()
                    continue
                dfs(slot + 1, idx + 1, ec_add(S, P, p, a))
                bits.pop()
            del bits[old:]

    dfs(0, 0, None)
    return total


def exact_target_counts(table, p, a, m):
    # Verification-only target enumeration; no witness list is retained.
    counts = defaultdict(int)
    for indices in combinations(range(len(table)), m):
        entries = [table[i] for i in indices]
        for mask in range(1 << m):
            signs = [(mask >> (m - 1 - j)) & 1 for j in range(m)]
            if any(e[1] == 0 and s for e, s in zip(entries, signs)):
                continue
            S = None
            ok = True
            for j, (entry, sign) in enumerate(zip(entries, signs)):
                P = point(entry, sign, p)
                if P is None or (j > 0 and not generic_append(S, P, p, a, j == m - 1)):
                    ok = False
                    break
                S = ec_add(S, P, p, a)
            if ok and S is not None:
                counts[S] += 1
    return counts


def recover(target, table, p, a, m, width, q):
    root = count_prefix(target, (), q, table, p, a, m, width)
    if root == 0:
        return None, 0, root

    prefix = []
    calls = 1
    for _ in range(m * (width + 1)):
        z = count_prefix(target, tuple(prefix + [0]), q, table, p, a, m, width)
        calls += 1
        prefix.append(0 if z else 1)

    indices = []
    signs = []
    k = 0
    for _ in range(m):
        idx = 0
        for _ in range(width):
            idx = (idx << 1) | prefix[k]
            k += 1
        signs.append(prefix[k])
        k += 1
        indices.append(idx)

    if indices != sorted(set(indices)):
        raise AssertionError("index order")

    S = None
    for j, (idx, sign) in enumerate(zip(indices, signs)):
        P = point(table[idx], sign, p)
        if P is None or (j > 0 and not generic_append(S, P, p, a, j == m - 1)):
            raise AssertionError("genericity")
        S = ec_add(S, P, p, a)
    if S != target:
        raise AssertionError("wrong target")
    return (indices, signs), calls, root


def check_small_prime_moduli(counts, table, p, a, m, width, primes=(2, 7)):
    """Show one-sided root behavior with toy primes; D=1 in this reference."""
    results = []
    for q in primes:
        recovered = 0
        inconclusive = 0
        for target, exact_count in counts.items():
            witness, _calls, residue = recover(target, table, p, a, m, width, q)
            if exact_count % q == 0:
                assert witness is None and residue == 0
                inconclusive += 1
            else:
                assert witness is not None and residue == exact_count % q
                recovered += 1
        results.append({
            "prime_modulus": q,
            "root_nonzero_and_recovered": recovered,
            "root_zero_inconclusive": inconclusive,
        })
    return results


def main():
    p, a, b, m, coeff, Y, table = fixture()
    width = (len(table) - 1).bit_length()
    counts = exact_target_counts(table, p, a, m)
    q = 2027
    assert all(c < q for c in counts.values())
    assert not generic_append(None, point(table[0], 0, p), p, a, False)

    recovered = 0
    total = 0
    failed = 0
    for target, count in counts.items():
        witness, calls, residue = recover(target, table, p, a, m, width, q)
        if witness is None or residue != count:
            failed += 1
        else:
            recovered += 1
            total += calls

    print(json.dumps({
        "curve": "E/F_101: y^2=x^3+2x+3",
        "m": m,
        "Y": Y,
        "x_seed_table_size": len(table),
        "index_width": width,
        "witness_bits": m * (width + 1),
        "count_calls_including_initial": m * (width + 1) + 1,
        "fixed_modulus": q,
        "covered_targets": len(counts),
        "recovered": recovered,
        "failed": failed,
        "mean_queries": total / recovered if recovered else None,
        "small_prime_modulus_checks": check_small_prime_moduli(
            counts, table, p, a, m, width
        ),
        "counter": "recursive DFS per prefix; no precomputed witness list",
        "verification": "exact target counts are precomputed for checking only",
        "scope": "toy brute-force reference; literal in-memory table; not production HASH-COUNT"
    }, indent=2))


if __name__ == "__main__":
    main()
