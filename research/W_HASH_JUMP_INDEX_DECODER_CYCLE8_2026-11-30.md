# W-HASH Cycle 8 — close the HASH jump and pivot to the target-dependent fiber counter

Date: 2026-11-30
Branch: `w-hash-pd2-sorted-closure`
Timebox: <=20 minutes
Status: **HASH translation/jump is STOPPED as an acceleration path; the interval CountHash task remains OPEN. No production solver change.**

## 1. Inputs and evidence boundary

The user reports the following C++ measurements on the target CPU:

| Operation | Time |
|---|---:|
| ordinary secp256k1 jump by a prepared point | about 1.5 us |
| one HASH transition, point already known | about 4.5 us |
| complete HASH-pair jump, point already known | about 9 us |

Thus the HASH route costs about 3x per transition and 6x for the complete pair jump. The user also reports exact agreement for jumps P+[2^r]G through r=255, including agreement with sequential transitions, and no growth in the reduced polynomial degrees with jump size. These timings and implementation checks are user-reported in this cycle; the source, fixtures and CPU harness were not independently re-run here.

The existing Cycle 7 report is:
`research/W_HASH_PAIR_BIRATIONAL_COORDINATE_DECODER_CYCLE7_2026-11-30.md`
(blob `652aff619e457b32aeff11497eefbbfd9b987c85`).

The relevant Y-HASH configuration is `research/secp256k1_y_hash_config.json`, domain `W-HASH-PD2-Y-HASH-v1`. Do not substitute the older x-HASH config.

## 2. Structural reason the HASH jump cannot reveal the iteration index

Let
[
f_0(P)=h(y(P)),qquad f_1(P)=h(y(P+G)),qquad
F(P)=(f_0(P),f_1(P)).
]
The reported bidegree-(141,141) relation and birationality mean that, away from exceptional fibers, F is a coordinate representation of the same elliptic curve E, not a quotient with a smaller orbit. If (
u:E	o C) is the normalization of the image curve, translation by any fixed S is represented on C by
[
widetilde T_S=
ucirc(Pmapsto P+S)circ
u^{-1}.
]
Therefore
[
F(P+[2^r]G)=widetilde T_{[2^r]G}(F(P)).
]
This changes coordinates but not the orbit or its index. A fast coordinate inverse recovers P; it does not recover k from P=[k]G.

The same conclusion applies to the tested polynomial-GCD implementation: once its exact reduction is performed, it implements the same translation. It cannot outperform a prepared-point group addition unless it reduces the number of group transitions by a separate mechanism. The supplied timings show that it does not.

## 3. Pair-specific rational index-decoder obstruction

This is an exact algebraic statement, not a heuristic.

Since h has degree 47 and y has pole order 3 at O, f0 has one pole of order 141 at O. The function f1 has one pole of order 141 at -G. The pole supports are distinct.

Suppose a fixed rational expression
[
r(U,V)=A(U,V)/B(U,V)
]
returns every offset on an interval of width W:
[
r(f_0([A_0+j]G),f_1([A_0+j]G))=j,
quad 0le j<W,
]
where W<n and W<p. Let R=r(f0,f1) and let d be the degree of its pole divisor. Then
[
g(P)=R(P+G)-R(P)-1
]
has W-1 distinct zeros. Translation preserves pole degree, so (deg(g)_inftyle2d). If W-1>2d, g is identically zero. Iterating this identity around the order-n subgroup gives n=0 in Fp, impossible because p does not divide n. Hence
[
dgeleftlceilrac{W-1}{2}ightceil.
]

If A and B have bidegree at most (a,b), their pullbacks have pole degree at most 141(a+b), so the quotient has pole degree at most 282(a+b). Consequently
[
a+bgerac{W-1}{564}.
]
For symmetric bidegree (D,D),
[
oxed{Dgerac{W-1}{1128}.}
]
Numerically:
- W=2^67: log2(D) >= 56.8604486;
- W=2^140: log2(D) >= 129.8604486.

This excludes a fixed low-degree rational/Padé expression in the adjacent HASH pair as a universal interval-index decoder. It does **not** exclude target-dependent algorithms, high-degree structured elimination, or non-rational combinatorial algorithms. It is not a general ECDLP lower bound.

## 4. Why further work on this jump representation is not justified

1. Coordinate recovery and scalar-index recovery are different tasks.
2. The adjacent-pair map is birational, so it preserves the full elliptic-curve function field and the order-n orbit.
3. A fixed rational index formula must have degree linear in W.
4. The measured HASH transition is 3x slower than a prepared-point addition; the complete pair jump is 6x slower.
5. Increasing the jump from G to [2^r]G changes the translation element, not the cost advantage: the ordinary curve already performs P+[2^r]G with one prepared-point addition.

Decision: **STOP** further optimization of HASH-only translation, polynomial-GCD jump, adjacent-pair coordinate recurrence, and fixed rational/Padé index decoding. Keep the pair decoder only as a coordinate/referee utility if it remains useful elsewhere. Do not change `solve`, `Generic`, the factor base, or control points.

## 5. The viable pivot: target-dependent HASH-fiber contraction

The rational-index obstruction leaves open exactly the class of methods that the main Branch W task requires: a target-dependent decomposition/counting algorithm using the special HASH factor base.

For each HASH value t, the geometric fiber algebra is
[
mathcal A_t=
mathbb F_p[Y,X]/(h(Y)-t, X^3-(Y^2-7)),
]
of dimension at most 47*3=141 before accounting for sign closure and exceptional/repeated roots. The CM triple is internal to this algebra; it is not a small quotient of the prime-order group.

The target-specific relation condition already has an exact symmetric certificate. For E:y^2=x^3+7, R=(u,v), and a 24-point signed divisor D with sum R, the Pell-Abel form gives
[
A(X)^2-(X^3+7)B(X)^2=-(X-u)G(X),
quad G(X)=prod_{i=1}^{24}(X-x(P_i)),
]
with deg A<=12, deg B<=11, B monic, and A(u)-vB(u)=0. The y-HASH counterpart is the cubic norm
[
N(Y)=A(Y)^3+(Y^2-7)B(Y)^3+(Y^2-7)^2C(Y)^3
-3(Y^2-7)A(Y)B(Y)C(Y),
]
where deg A<=8, deg B,C<=7, C monic, and
[
N(Y)=(Y+v)prod_{i=1}^{24}(Y-y(P_i)).
]
The support condition requires the quotient N(Y)/(Y+v) to divide the 24th power of the exact liftable, sign-closed Y-HASH support polynomial.

These are exact candidate certificates, not candidate generators. The unresolved object is a **target-dependent contraction of the HASH-fiber algebras with elliptic addition**, with explicit separator/tensor rank and finite cost. The next cycle must not enumerate 24-tuples, run 12+12 MITM, or materialize a witness list. It should:
1. construct the exact fiber-to-addition transfer operator from Τ_s⊗Τ_t (including all sign/CM branches and exceptional fibers);
2. derive a rank/separator bound before implementation;
3. connect the resulting target-specific contraction to the existing Sorted EdgeCore prefix/count semantics;
4. charge all 361 prefix queries, setup, retries, memory, decoding and final [k]G=Q verification;
5. stop immediately if the best exact rank/cost cannot beat the W=2^140 ceiling of 2^25.18 group-operation equivalents per restricted count call, and separately address the W=2^67 competitiveness failure.

The active Supabase task remains OPEN:
`ECDLP-INTERVAL-W-OPEN / W-HASH-PD2-SORTED-EDGECORE-INTERVAL-COUNT-ENGINE`.
This cycle closes only the HASH-jump subdirection; it does not close the Branch W algorithm.

## 6. Scope correction

A speculative Frobenius/p-adic direction mentioned in an interim conversational message was not actually tested in this cycle and is not evidence. It is excluded from this report and must not be treated as a completed experiment.

No production code, `solve`, `Generic`, factor-base configuration, or control points were changed.
