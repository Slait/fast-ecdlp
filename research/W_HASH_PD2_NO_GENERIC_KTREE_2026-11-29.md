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

For W-HASH, m=24, p≈2^256, and the full signed factor-base size is approximately s≈Y=10,821. The expected x-seed table is about 5,416 in the observed sample, which corresponds to about 10,832 signed curve points (at most 2Y=21,642 under the Y cap). Thus the paper's condition s≥22*256=5,632 holds for the observed sample and is expected for a typical good hash. The corresponding generic sum-in-factor-base search is therefore on the O(2^256) scale, not below BSGS 2^128. The current toy sorted_edgecore_index_counter_toy.py is exactly a DFS/reference realization of this family, with repeated DFS per prefix. It must remain a toy verifier and must not be promoted as the production restricted counter.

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
