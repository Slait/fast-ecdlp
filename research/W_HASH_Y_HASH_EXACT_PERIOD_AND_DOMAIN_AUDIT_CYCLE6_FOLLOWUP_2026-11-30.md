# W-HASH Cycle 6.1 — exact recurrence bound and Y-HASH provenance audit

Date: 2026-11-30
Branch: w-hash-pd2-sorted-closure
Timebox: 20 minutes
Relation to prior work: follow-up to research/W_HASH_INTERVAL_HASH_SEQUENCE_RESULTANT_CYCLE6_2026-11-30.md. This report adds an exact global recurrence lower bound, fixes Y-HASH seed provenance, and derives the bounded-branch adjacent-y correspondence. It does not repeat the earlier degree-W joint resultant calculation.

## 1. Configuration provenance correction

The existing research/secp256k1_hash_config.json has hash id W-HASH-PD2-HASH-v1 and is generated using the x-HASH domain separator W-HASH-PD2-HASH-v1. The y-HASH builder research/hash_y_factor_base_roots.sage instead uses W-HASH-PD2-Y-HASH-v1. Thus the old config is a valid saved x-HASH config, but is not seed-verifiable as a y-HASH config.

Added research/secp256k1_y_hash_config.json. It uses the same 32-byte seed but samples coefficients with the correct y-HASH domain separator. All 48 coefficients reproduce exactly under the y-HASH sampler; the leading coefficient is nonzero and the polynomial has exact degree 47. The old config was not overwritten.

The secp256k1 sequence experiments in this follow-up use this corrected Y-HASH polynomial.

## 2. Exact adjacent-coordinate correspondence

Let \(P=(x,y)\), \(G=(g_x,g_y)\), and \(P+G=(x',y')\). For \(P\ne\pm G\), the chord law gives
\[
(y'+y)(x-g_x)^3
=(y-g_y)\left((2x+g_x)(x-g_x)^2-(y-g_y)^2\right),
\]
with \(x^3=y^2-7\). Eliminating x gives
\[
\Psi(Y,Z)=\operatorname{Res}_X\left(
X^3-(Y^2-7),\
(Z+Y)(X-g_x)^3-(Y-g_y)((2X+g_x)(X-g_x)^2-(Y-g_y)^2)
\right)=0.
\]
The second input is cubic in X and linear in Z, hence \(\deg_Z\Psi\le3\). The tangent case P=G and the infinity case P=-G are handled separately.

Since h has degree47, a fixed value \(s=h(y)\) has at most47 y-preimages, and each y has at most three x-lifts. Therefore the induced relation from \(s_j=h(y([j]G))\) to \(s_{j+1}\) has at most141 possible next values. This is an exact bounded-branch correspondence, not a deterministic scalar recurrence.

The CM identity remains exact:
\[
s_{\lambda j}=s_j,\qquad s_{\lambda^2j}=s_j.
\]
It is multiplicative in the index, not additive in j.

## 3. Exact global lower bound for linear recurrences

Put \(f(P)=h(y(P))\). Because y has its unique pole at O of order3 and h has degree47 with nonzero leading coefficient, f has a unique pole at O of order
\[
d_f=141.
\]

Suppose the scalar sequence had a nontrivial period d modulo n. For all \(P\in E(\mathbb F_p)\) except O and \(-[d]G\), periodicity would give
\[
f(P+[d]G)-f(P)=0.
\]
This difference has poles only at O and \(-[d]G\), with total pole degree at most282. It has at least n-2 distinct rational zeros. Since n-2>282, it must be identically zero. Equality of the unique pole divisors then forces \([d]G=O\), contradiction. Thus the sequence has exact period n (the undefined value at O may be assigned any fixed sentinel; the argument uses only the other n-1 points).

For prime n with p not dividing n, any nonconstant \(\mathbb F_p\)-sequence of exact period n has a minimal recurrence polynomial containing an irreducible factor associated with a primitive n-th root of unity. Every such factor has degree \(\operatorname{ord}_n(p)\). Therefore
\[
L\ge\operatorname{ord}_n(p).
\]

For secp256k1,
\[
p\bmod n=\texttt{0x14551231950b75fc4402da1722fc9baee}.
\]
Exact modular iteration checked every exponent \(1\le d\le10^7\), with no \(p^d\equiv1\bmod n\). Hence
\[
\boxed{\operatorname{ord}_n(p)>10^7,\qquad L>10^7.}
\]

This rules out every constant-coefficient linear recurrence of order at most ten million for the full sequence, and therefore every ordinary Padé denominator of degree at most ten million for its periodic generating function. It is a global theorem, stronger than the earlier finite-prefix BM experiments. It does not rule out nonlinear or multivariate algebraic recurrences.

## 4. Independent small-curve referee using the corrected Y-HASH coefficients

Fixture:
\[
E/\mathbb F_{163}:y^2=x^3+7,\quad n=139,\quad G=(2,34),\quad\lambda=96.
\]
The corrected secp256k1 Y-HASH coefficients were reduced modulo163; the threshold was Y=40.

Results:
- CM y-invariance passed over every nonzero subgroup scalar.
- Raw sequence: 38 distinct values; full-period BM complexity 139.
- Sign-closed threshold sequence: 66 selected indices; full-period BM complexity 139.
- One current HASH value had 100 next-value conflicts.
- Two consecutive HASH values had 3 next-value conflicts.
- Three consecutive HASH values uniquely separated all 139 toy indices, but only as a finite lookup fingerprint.
- The adjacent-y identity passed for all 136 nonexceptional positions.

## 5. Independent factor-base-support resultant check

Write
\[
h(Y)=E(Y^2)+Y O(Y^2),\qquad D=X^3+7.
\]
For each threshold value t,
\[
R_t(X)=\operatorname{Res}_Y(h(Y)-t,Y^2-D)
=(E(D)-t)^2-D O(D)^2.
\]
The product over \(0\le t<Y\), followed by gcd with \(X^p-X\), gives the exact rational x-support of the sign-closed HASH factor base.

Intersecting this support polynomial with the centered interval Kummer polynomial is an exact membership test. On E/F_163, Y=40, the support polynomial after reduction modulo \(X^{163}-X\) had degree33 and 33 roots. For intervals [0,20], [17,56], [50,99], [100,128], [5,14], the gcd degrees were 5,13,15,7,3; every root set matched direct centered-interval HASH membership.

This is an independent resultant orientation from the prior Cycle 6 formula. It confirms the membership identity but does not recover the Kummer root index.

For a random degree-47 coefficient vector, h(y) and h(-y) are independent uniform values for every nonzero y. A given centered Kummer x-root is selected with probability \(1-(1-Y/p)^2\). With approximately W/2 roots,
\[
\mathbb E[\#\text{ common roots}]\approx WY/p.
\]
For Y=10821:
- W=2^67: log2 expectation = -175.59845, expectation = 1.3791e-53;
- W=2^140: log2 expectation = -102.59845, expectation = 1.3025e-31.

Thus, under the random-seed model, the probability of even one interval-Kummer / factor-base intersection is bounded by these tiny expectations. The target is a sum of 24 factor-base points and is not expected to lie in the factor base itself. This resultant cannot serve as the requested root-index decoder.

## 6. Decision

1. The prior Cycle 6 already established that the joint HASH/Kummer resultant has degree W and returns HASH values rather than index labels. This follow-up independently confirms the membership interpretation.
2. The adjacent-y law is a degree-at-most-three correspondence; after HASH compression it has at most141 branches. It is not a deterministic short recurrence.
3. Ordinary linear Padé is ruled out globally by the exact lower bound L>10^7.
4. The separate cubic-norm Hermite–Padé problem for finding supported 24-point divisors remains OPEN. It is a CountHash/divisor-generation task, not a decoder of the Kummer scalar index.
5. No production solver change, no Generic relaxation, and no speedup claim.

Artifacts:
- research/secp256k1_y_hash_config.json — corrected domain-separated config.
- research/test_y_hash_index_recurrence_cycle6.py — pure-Python referee for the recurrence, resultant, and modular-order checks.
- research/W_HASH_Y_HASH_EXACT_PERIOD_AND_DOMAIN_AUDIT_CYCLE6_FOLLOWUP_2026-11-30.md — this report.

The mathematical calculations were run in the analysis runtime. The newly committed pure-Python script has not yet been run under GitHub CI. No secp256k1 Sage factor-base build or production CountHash implementation is claimed.


## 7. Exact degree lower bound for a fixed rational interval-index decoder

There is a second obstruction that applies directly to rational formulas in point coordinates or a fixed number of adjacent HASH values.

Let \(I=[A,A+W)\), \(W<n\). Suppose a fixed rational function \(r\in\mathbb F_p(E)\), regular on all interval points, returns the offset:
\[
r([A+j]G)=j,\qquad 0\le j<W,
\]
where \(j\) is embedded in \(\mathbb F_p\) (valid since W<p).

Let d be the degree of the pole divisor of r. The rational function
\[
g(P)=r(P+G)-r(P)-1
\]
has W-1 distinct zeros, one for each \(j=0,\ldots,W-2\). Its pole degree is at most 2d. If \(W-1>2d\), then g is identically zero. Iterating \(r(P+G)-r(P)=1\) around the order-n subgroup gives \(0=n\) in \(\mathbb F_p\), impossible because p does not divide n. Therefore
\[
\boxed{d\ge\left\lceil\frac{W-1}{2}\right\rceil.}
\]

Now each adjacent HASH function \(f_i(P)=h(y(P+[i]G))\) has pole degree141, at \(P=-[i]G\). A polynomial of total degree D in m+1 such adjacent HASH values has pole degree at most \(141D(m+1)\). A quotient of two such polynomials has pole degree at most \(282D(m+1)\). Therefore any fixed rational expression of total degree D in m+1 adjacent HASH values that returns the interval offset for every key must satisfy
\[
\boxed{D\ge\frac{W-1}{564(m+1)}.}
\]

For three consecutive HASH values (m=2), this requires:
- W=2^67: degree \(D>2^{56.27}\);
- W=2^140: degree \(D>2^{129.27}\).

This rules out a fixed low-degree rational/Padé formula in a bounded number of neighboring HASH values as a universal interval-index decoder. Scope is important: it does not rule out a target-dependent computation whose coefficients already encode information obtained by solving the instance, nor a non-rational combinatorial algorithm. It is a lower bound on a fixed algebraic map, not a general ECDLP lower bound.
