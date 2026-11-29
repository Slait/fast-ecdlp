# W-HASH Cycle 7 — bivariate coordinate decoder and scalar-index obstruction

Date: 2026-11-30  
Branch: \`w-hash-pd2-sorted-closure\`  
Timebox: <=20 minutes  
Status: **coordinate-decoder result received; scalar-index gain not established. This audit adds a pair-specific rational degree lower bound.**

## 1. Reported implementation result (not independently reproduced in this cycle)

The user reports the following completed result for the adjacent HASH pair:
\[
F(P)=\big(h(y(P)),h(y(P+G))\big).
\]

- The elimination formula was corrected by removing the extraneous factor \((Y-g_y)^3\).
- The minimal relation of the HASH pair has bidegree \((141,141)\), total degree 282.
- In general position, the pair map is birational onto its image; exceptional collisions remain, so coordinate recovery returns a candidate list.
- Coordinate recovery without a scalar-index table passed 40 secp256k1 checks and 417 small-field checks.
- Reported prototype recovery time: approximately 25–40 ms.
- The component was not added to production \`solve\`; Generic, factor base and control points were preserved.

The code, exact coefficient/configuration digest, test fixtures and timing environment were not included in the supplied summary. Therefore these measurements are recorded as user-reported, not as independently reproduced evidence. For the y-HASH construction, the relevant existing domain-separated configuration is \`research/secp256k1_y_hash_config.json\` (\`W-HASH-PD2-Y-HASH-v1\`), not the older x-HASH configuration \`secp256k1_hash_config.json\`.

## 2. Geometric meaning of birationality

Let \(C\subset\mathbb P^1\times\mathbb P^1\) be the closure of the image of \(F\). If the reported bidegree is indeed \((141,141)\), then its arithmetic genus is
\[
p_a(C)=(141-1)(141-1)=19600.
\]
If \(F\) is birational and the normalization is the original elliptic curve \(E\), then \(g(\widetilde C)=1\), and the total delta invariant of the singularities is
\[
\boxed{\sum_{P\in C}\delta_P=p_a(C)-g(\widetilde C)=19599.}
\]
This is a highly singular genus-one model, not a lower-genus replacement.

Write \(\nu:E\to C\) for the normalization map. Translation \(T_G(P)=P+G\) induces on the normalization the conjugate action
\[
\widetilde T_G=\nu\circ T_G\circ\nu^{-1}.
\]
Consequently
\[
F([k]G)=\widetilde T_G^{\,k}(F(O))
\]
where the expressions are defined. Thus the orbit-index problem on the HASH image is exactly conjugate to the original ECDLP. Birational coordinate recovery changes the representation of the point; it does not itself shorten the orbit index.

## 3. New pair-specific lower bound for a rational scalar-index decoder

Set
\[
f_0(P)=h(y(P)),\qquad f_1(P)=h(y(P+G)).
\]
Each function has one pole of order 141:
- \(f_0\) at \(O\);
- \(f_1\) at \(-G\).

The pole supports are distinct.

Suppose a fixed rational expression in the pair returns every interval offset:
\[
r(f_0([A+j]G),f_1([A+j]G))=j,
\qquad 0\le j<W,
\]
with \(W<n\) and \(W<p\). Regard \(r\circ F\) as a rational function \(R\in\mathbb F_p(E)\), regular on the interval. Let \(d=\deg (R)_\infty\).

The function
\[
g(P)=R(P+G)-R(P)-1
\]
has the \(W-1\) distinct zeros \(P=[A+j]G\), \(0\le j<W-1\). Translation preserves pole degree, so
\[
\deg(g)_\infty\le2d.
\]
If \(W-1>2d\), then \(g\) is identically zero. Iterating around the order-\(n\) subgroup would give \(0=n\) in \(\mathbb F_p\), impossible because \(p\nmid n\). Therefore
\[
\boxed{d\ge\left\lceil\frac{W-1}{2}\right\rceil.}
\]

Now let
\[
r(U,V)=\frac{A(U,V)}{B(U,V)}
\]
where numerator and denominator each have bidegree at most \((a,b)\). Since \(f_0\) and \(f_1\) have their order-141 poles at distinct points, both \(A(f_0,f_1)\) and \(B(f_0,f_1)\) have pole degree at most \(141(a+b)\). The poles of their quotient have degree at most the pole degree of the numerator plus the zero degree of the denominator, hence
\[
d\le282(a+b).
\]
Combining the bounds gives
\[
\boxed{a+b\ge\frac{W-1}{564}.}
\]
For symmetric bidegree \((D,D)\), and also for a rational expression of total degree at most \(D\), this implies
\[
\boxed{D\ge\frac{W-1}{1128}.}
\]

Numerically:
- \(W=2^{67}\): \(D\ge (W-1)/1128\), so \(\log_2 D\gtrsim56.8604\);
- \(W=2^{140}\): \(\log_2 D\gtrsim129.8604\).

This is stronger for a two-value decoder than the earlier three-neighbor bound. It rules out a fixed low-degree rational/Padé expression in the adjacent HASH pair as a universal interval-index decoder. It does **not** rule out target-dependent algorithms, structured high-degree expressions, non-rational combinatorial procedures, or general ECDLP algorithms.

## 4. Consequences

1. The reported pair decoder is useful as a point-coordinate normalization/inversion tool.
2. The image curve has the same normalized function field and genus as the original elliptic curve.
3. A universal scalar-index formula in the two HASH coordinates must have degree growing at least linearly with \(W\).
4. Factoring the bidegree-282 relation to recover \(P\) is not a scalar-index algorithm.
5. No production integration, Generic change, factor-base change, or search speedup is justified by the current result.

## 5. Next useful test — and stop condition

Do not spend another cycle improving coordinate recovery. The remaining potentially useful question is whether the conjugated translation
\[
\widetilde T_G:C\dashrightarrow C
\]
has a representation whose *evaluation cost* or *multi-step jump cost* is materially below ordinary elliptic-curve addition/scalar multiplication.

A bounded follow-up should:
1. derive the explicit induced map on the normalization/image using the corrected pair relation;
2. measure its exact field-operation count, degree growth under composition, and peak memory;
3. compare one step and \(2^r\)-step jumps against standard secp256k1 scalar multiplication;
4. reject the direction if it merely reconstructs \(P\), adds \(G\), and re-encodes at a higher cost.

Even a faster translation map would not by itself solve the index problem; it would only be useful if it supports a demonstrably faster orbit-search strategy.

## 6. Evidence boundary

The bidegree, birationality, 40 secp256k1 tests, 417 small-field tests and 25–40 ms timing are recorded from the user's supplied summary. They have not yet been independently inspected or rerun from source code in this cycle. The algebraic-genus calculation, conjugacy interpretation and pair-specific rational degree lower bound are deductions in this report.
