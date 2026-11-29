#!/usr/bin/env python3
"""Small-field referee for the W-HASH y-coordinate factor-base proposal."""
import random
import json


def ec_add(P, Q, p):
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
        lam = (3 * x1 * x1 * pow(2 * y1, -1, p)) % p
    else:
        lam = ((y2 - y1) * pow((x2 - x1) % p, -1, p)) % p
    x3 = (lam * lam - x1 - x2) % p
    y3 = (lam * (x1 - x3) - y1) % p
    return x3, y3


def roots_cubic(z, p):
    return [x for x in range(p) if (x**3 - z) % p == 0]


def trial(p, Y, seed):
    rng = random.Random(seed)
    coeff = [rng.randrange(p) for _ in range(48)]

    def h(z):
        out = 0
        for c in reversed(coeff):
            out = (out * z + c) % p
        return out

    T = {y for y in range(p) if h(y) < Y}
    # Construct from y roots by solving x^3 = y^2 - 7.
    x_from_y = set()
    cm_orbits = 0
    for y in T:
        xs = roots_cubic((y * y - 7) % p, p)
        x_from_y.update(xs)
        if len(xs) == 3:
            assert len(set(xs)) == 3
            pts = [(x, y) for x in xs]
            assert ec_add(ec_add(pts[0], pts[1], p), pts[2], p) is None
            cm_orbits += 1

    # Independent direct definition: include x iff either y-sign is hashed.
    x_direct = set()
    for x in range(p):
        rhs = (x**3 + 7) % p
        ys = [y for y in range(p) if y * y % p == rhs]
        if any(y in T or (-y) % p in T for y in ys):
            x_direct.add(x)
    assert x_from_y == x_direct

    # Original x-HASH comparator, including only points that lift to E.
    x_hash = {
        x for x in range(p)
        if h(x) < Y and any(y * y % p == (x**3 + 7) % p for y in range(p))
    }
    return {
        "hash_y_roots": len(T),
        "y_hash_canonical_x": len(x_from_y),
        "x_hash_canonical_x": len(x_hash),
        "cm_zero_sum_orbits": cm_orbits,
    }


def main():
    cases = []
    for p in (109, 127, 163, 181):
        for seed in range(100):
            cases.append(trial(p, max(2, p // 4), seed))
    total_y = sum(x["y_hash_canonical_x"] for x in cases)
    total_x = sum(x["x_hash_canonical_x"] for x in cases)
    result = {
        "cases": len(cases),
        "fields": [109, 127, 163, 181],
        "all_y_hash_constructions_match_direct_definition": True,
        "all_nontrivial_cubic_fibers_form_zero_sum_cm_triples": True,
        "mean_y_hash_canonical_x": total_y / len(cases),
        "mean_x_hash_canonical_x": total_x / len(cases),
        "aggregate_size_ratio_y_over_x": total_y / total_x,
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
