# Branch W — why generic k-tree and standard prime-field index calculus do not close the counter

Date: 2026-11-29

Status: negative audit / STOP for these backends. This is not a lower bound against every non-generic HASH-specific algorithm.

## 1. No nontrivial homomorphic bit filtration on secp256k1

Let G be cyclic of prime order n. If ψ:G→H is a group homomorphism and |H|<n, then |im ψ| divides n and is at most |H|<n. Since n is prime, |im ψ|=1, so ψ is trivial.

Thus secp256k1 has no nontrivial small quotient/subgroup filtration that can expose low bits of partial sums. In particular, the low-bit merge used by Wagner's generalized birthday algorithm for XOR and Z/2^nZ cannot be copied by simply taking low bits of elliptic-curve coordinates: x(P) is not a homomorphism, and x(P)=x(Q) only gives P=±Q. A direct Wagner k-tree over partial EC sums has no sound progressive low-bit condition.

Reference: David Wagner, "A Generalized Birthday Problem", CRYPTO 2002. The paper explicitly explains why the tree transfers to Z/2^nZ: congruence modulo 2^ell is preserved under addition because carries propagate in one direction.

## 2. The recursive DFS toy is the known "sum in F" baseline

McGuire and Mueller, "A New Index Calculus Algorithm for the Elliptic Curve Discrete Logarithm Problem", ePrint 2017/1262, Algorithm 4.1 / Heuristic Result 6.12:
- choose m-1 factor-base points and test all signed sums for membership in the factor base;
- the relation probability is approximately 2^(m-1) s^m/(p m!);
- for m≪s and s≥(m-2)log2(p), the total expected complexity is O(p).

Correction to the earlier size interpretation (2026-11-29): in McGuire–Mueller Algorithm 4.1, s=|F| counts the *unsigned canonical representatives*; the 2^(m-1) independent sign choices are accounted for separately in the relation probability. The current x-HASH table has only 5,416 canonical x-points; its 10,832 signed points are not s=10,832. Thus s=5,416, slightly below the required (m-2)log2(p)=5,632. The expected relation count for a random target under the paper's random-like heuristic is
lambda_x = 2^(m-1) s^m/(p m!) ≈ 2^(-14.365) ≈ 4.74e-5,
not the value obtained by substituting the signed size for s. This invalidates the earlier claim that the x-HASH sample meets the Heuristic Result 6.12 size condition and is a serious obstruction for the full-group shared-c collector.

A new candidate y-HASH construction is recorded in research/W_HASH_PD2_Y_HASH_CM_FIBERS_2026-11-29.md and research/hash_y_factor_base_roots.sage. It hashes y-coordinates, then solves x^3=y^2-7. For random h and Y, the expected number of canonical x-points is about Y (rather than Y/2 for x-HASH, because x-HASH loses the quadratic-residuosity half). At Y=10,821 this gives s≈10,821, above 5,632; the same random-like relation heuristic gives lambda_y≈2^9.599≈775.75. This is only a heuristic comparison: the y-HASH base is structured in CM triples, so its target-sum distribution must be measured and proved separately. It also changes the HASH membership predicate and Lean network; it is not a drop-in replacement. The generic sum-in-F search remains O(p)-scale and is not a speedup over BSGS. The current toy sorted_edgecore_index_counter_toy.py remains a DFS/reference implementation, not the production restricted counter.

The same paper's Semaev/Groebner route is estimated at O(p^(ω-ω/m)); for m=24 and ω=3 this is p^2.875, worse still. Its experiments use m=3 and m=4 and note practical m up to about 10.

## 3. What the HASH polynomial actually contributes

The degree-47 polynomial h and the exact per-fiber gcd construction make the factor base compactly describable and cheaply reproducible. They do not, by themselves, make the selected points a subgroup, a subfield, or a set with an additive quotient structure. For a random 48-coefficient h, the selected x-values should be treated as random-like unless a new theorem proves exploitable correlations.

Thus the one-axis diagonal, factor-base constructor, and Sorted EdgeCore prefix encoding do not yet provide the missing fast decomposition/count oracle. They reduce wrapper and representation costs but leave the hard relation search intact.

## 4. Decision

STOP as production backends:
- recursive DFS / Algorithm 4.1 "sum in F";
- direct 12+12 enumeration;
- direct Wagner k-tree over elliptic-curve points;
- standard Semaev + generic Groebner pipeline.

Retain them only as reference baselines and correctness tests.

The remaining viable W-HASH research target is a genuinely non-generic contraction that uses the *specific low-degree fiber algebra* of h(X)-t together with the elliptic addition circuit, and proves a finite cost. It must not rely on a nonexistent small quotient of the prime-order group. Candidate forms are a fiber-algebra norm/trace contraction or a specialized low-rank tensor contraction of the 24-point addition circuit. Their separator/rank bounds must be derived explicitly before implementation.

No practical speedup is claimed.
