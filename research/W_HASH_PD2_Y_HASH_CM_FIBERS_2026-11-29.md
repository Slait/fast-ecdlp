# W-HASH — 20-minute Cycle 1: y-HASH factor base and CM-fiber audit

Date: 2026-11-29
Branch: w-hash-pd2-sorted-closure

Status: **exact structural candidate + small-field referee PASS; secp256k1 Sage run and fast CountHash remain OPEN.** This cycle does not claim a production solver or a BSGS speedup.

## 1. Critical correction: the x-HASH base is half the size used in the prior audit

The current constructor hashes x:
\[
T_x=\{x\in\mathbb F_p:h(x)\in[0,Y)\},
\qquad
\mathcal B_x=\{\pm(x,y):x\in T_x,\ y^2=x^3+7\}.
\]
The per-fiber root count is about \(Y\), but only about half the x-values have \(x^3+7\) square. The observed secp256k1 run therefore has:
- 10,763 HASH x-roots before curve lifting;
- 5,416 canonical x-points after the quadratic-residue test;
- 10,832 signed points after adding both signs.

In McGuire–Mueller Algorithm 4.1, \(s=|\mathcal F|\) is the number of canonical unsigned factor-base representatives; the \(2^{m-1}\) sign choices are counted separately. Therefore the correct parameter for the current x-HASH table is \(s=5,416\), **not** 10,832.

For \(m=24\), secp256k1 group order \(n\), the paper's random-like relation-count heuristic is
\[
\lambda(s)=\frac{2^{23}s^{24}}{n\,24!}.
\]
At \(s=5,416\):
\[
\log_2\lambda=-14.36537,\qquad
\lambda\approx4.73798\cdot10^{-5}.
\]
Also \(s=5,416 < (m-2)\log_2 n\approx5,632\), so the stated size condition in Heuristic Result 6.12 is not met. The earlier branch note that substituted the signed-point count for \(s\) was incorrect. This is a material blocker for a target-only oracle on full-group-uniform training targets.

The formula is a heuristic for random-like factor bases, not a theorem for the present HASH construction.

## 2. New candidate: hash y, then lift through the cubic map

Replace the x-HASH selection by
\[
T_y=\{y\in\mathbb F_p:h(y)\in[0,Y)\},
\]
and define the sign-closed factor base
\[
\mathcal B_y=
\{\pm(x,y):y\in T_y,\ x^3=y^2-7\}.
\]
Deduplicate by x and retain one canonical sign representative per x.

For a random degree-47 h, every fixed y has h(y) uniform in \(\mathbb F_p\), so \(\mathbb E|T_y|=Y\). On secp256k1:
- \(p\equiv1\pmod3\), so nonzero cubes have either zero or three cube roots;
- \(7\) is a quadratic nonresidue, so the rational ramification case \(x=0,\ y^2=7\) does not occur;
- each rational y-fiber with a point therefore consists of exactly three x-values.

The average number of rational x-roots of \(x^3=y^2-7\), over all y, is approximately one (equivalently, there are about \(p\) affine curve points spread over p y-values). Thus
\[
\mathbb E|\mathcal B_y/\{\pm1\}|\approx Y,
\]
rather than \(Y/2\) for x-HASH. At \(Y=10,821\), the candidate canonical base size is therefore about 10,821, which is above 5,632.

Under the same random-like relation heuristic:
\[
\log_2\lambda(10,821)=9.59945,\qquad
\lambda\approx775.75.
\]
The heuristic relation density changes by a factor of about \(1.6373\cdot10^7\) compared with the observed x-HASH table. This is a factor-base density correction, **not** yet a fast search algorithm. The y-HASH base is structured and its relation distribution must be tested independently.

## 3. Exact CM structure in every nontrivial y-fiber

Since \(p\equiv1\pmod3\), choose \(\zeta\in\mathbb F_p\) with
\[
\zeta^3=1,\qquad \zeta\ne1.
\]
For \(E:y^2=x^3+7\), the map
\[
\alpha(x,y)=(\zeta x,y)
\]
is an order-three curve automorphism. If \(x\ne0\) and \(x^3=y^2-7\), the three rational points in the y-fiber are
\[
P,\quad\alpha(P),\quad\alpha^2(P).
\]
As an endomorphism of this j=0 elliptic curve,
\[
1+\alpha+\alpha^2=0,
\]
hence
\[
P+\alpha(P)+\alpha^2(P)=O.
\]

This is an exact zero-sum CM triple, not a statistical observation. The sign-closed y-HASH factor base is invariant under \(\alpha\) and negation. Therefore its canonical x-table is partitioned into triples with a common canonical y-coordinate. On the prime-order secp256k1 subgroup, \(\alpha\) acts as multiplication by a scalar \(\lambda\in\mathbb F_n\) satisfying
\[
\lambda^2+\lambda+1=0.
\]
Consequently, if one orbit representative has unknown logarithm \(\ell\), the other two have known relative logarithms \(\lambda\ell\) and \(\lambda^2\ell\). This gives an exact candidate reduction of the relation-matrix unknowns by a factor of three: store one logarithm per CM orbit and encode each point by coefficient \(1,\lambda,\lambda^2\), with a sign.

This compression is exact for the logarithm system. It does **not** permit dropping orbit members from CountHash: ordered Generic validity and prefix counts still distinguish the individual points and their positions.

## 4. Small-field independent referee

Added:
- research/hash_y_factor_base_roots.sage
- research/test_hash_y_factor_base.py

The Sage constructor uses the same per-fiber degree-47 method as the x-HASH builder:
\[
g_t(Y)=\gcd(h(Y)-t,\;Y^p-Y),\quad 0\le t<Y.
\]
It then solves the cubic \(X^3-(y^2-7)=0\), deduplicates x-values, sorts permanent indices, and checks every nontrivial three-point CM orbit by elliptic addition.

The Python referee was run over 400 deterministic small-field cases:
- \(p\in\{109,127,163,181\}\);
- 100 independent degree-47 coefficient sets per field;
- \(Y=\lfloor p/4\rfloor\).

All y-HASH constructions agreed exactly with an independent direct definition of the sign-closed base. Every nontrivial rational cubic fiber tested formed a zero-sum CM triple. Mean canonical base sizes across the four fields:
- y-HASH: 32.6325;
- x-HASH: 18.3775;
- aggregate ratio: 1.77568.

The finite-field ratio is a sanity check only; it is not a secp256k1 size measurement. The secp256k1 Sage builder has not yet been run.

## 5. New cubic norm representation for the y-HASH support

The old x-HASH Pell–Abel identity uses the quadratic extension \(\mathbb F_p(x,y)/\mathbb F_p(x)\). For the y-HASH base, the matching representation is the cubic extension
\[
\mathbb F_p(E)=\mathbb F_p(y)[x]/(x^3-(y^2-7)).
\]

Let \(R=(u,v)\) and let \(D=P_1+\cdots+P_{24}\) be a signed y-HASH divisor with sum R. As before, Abel gives a function \(\phi\) with
\[
\operatorname{div}(\phi)=D-23[O]-[R].
\]
Set \(\psi=(x-u)\phi\). Then
\[
\operatorname{div}(\psi)=D+[-R]-25[O].
\]
Since \(\operatorname{ord}_O(x)=-2\) and \(\operatorname{ord}_O(y)=-3\), every such \(\psi\) has the unique reduced form
\[
\psi=A(y)+B(y)x+C(y)x^2,
\]
with
\[
\deg A\le8,\qquad\deg B\le7,\qquad\deg C\le7.
\]
The pole order 25 forces the leading coefficient of C to be nonzero; normalize C to be monic.

Put \(d(Y)=Y^2-7\). The cubic field norm is
\[
\boxed{
N(Y)=A(Y)^3+d(Y)B(Y)^3+d(Y)^2C(Y)^3
      -3d(Y)A(Y)B(Y)C(Y).
}
\]
It is monic of degree 25. Its zero divisor is the y-projection of \(D+[-R]\), so
\[
\boxed{
N(Y)=(Y+v)\prod_{i=1}^{24}(Y-y(P_i)).
}
\]
The boundary condition is
\[
A(-v)+uB(-v)+u^2C(-v)=0.
\]
The support polynomial must include only **liftable** y-values:
\[
\mathcal S_y=\{y\in T_y\cup(-T_y): y^2-7\in(\mathbb F_p^\times)^3\},
\qquad
F_y(Y)=\prod_{a\in\mathcal S_y}(Y-a).
\]
For secp256k1, \(7\) is a quadratic nonresidue, so \(y^2-7\ne0\) for every rational y; and \(p\equiv1\pmod3\), so every nonzero rational cube has exactly three rational cube roots. The exact support condition is
\[
N(Y)/(Y+v)\mid F_y(Y)^{24}.
\]
Using all of \(T_y\cup(-T_y)\) without the cube-residue filter is insufficient: it can admit norm zeros over y-fibers with no rational x-coordinate, hence points outside the factor base.

Conversely, a normalized triple \(A,B,C\) satisfying this norm factorization, the boundary condition, and the support condition determines the zero divisor of \(\psi\), hence a signed 24-point divisor supported on the y-HASH base whose sum is R. The local branch allocation among the three x-roots is supplied by the zero divisor of \(\psi\); the norm polynomial alone records only the y-multiplicities.

This is an exact candidate HashYNorm certificate. It is not yet a fast candidate generator or a CountHash implementation.

## 6. What this cycle establishes

Established:
1. The previous x-HASH factor-base size used in the generic relation estimate was overstated by a factor of two; the correct unsigned size is 5,416.
2. A y-HASH construction removes the quadratic-residuosity loss and has expected canonical size about Y.
3. On secp256k1, the y-HASH base has an exact order-three CM orbit structure and a factor-three logarithm-variable compression.
4. The matching cubic norm identity has been derived.
5. Small-field root construction and CM-triple identities passed 400 deterministic cases.

Still open:
1. Run the Sage/FLINT y-HASH constructor on secp256k1 and record the actual table size, build time, and orbit count.
2. Independently measure target-sum coverage and multiplicity for the structured CM base; do not substitute the random-base heuristic.
3. Implement and verify the cubic norm coefficient map and local branch recovery.
4. Develop a fast generator/count for supported norm polynomials without enumerating all degree-24 divisors.
5. Prove the actual Generic/prefix-weight transfer and a finite cost below the W=2^140 gate.
6. Revisit the one-axis shared-c collector with the corrected factor-base dimension and CM-compressed variables.

## 7. Next bounded cycle

**Cycle 2 (≤20 minutes):** implement the exact cubic norm referee on small fields, derive the local branch-valuation decoder for the three x-roots over a repeated y-root, and test whether the CM-orbit compression preserves the full ordered Generic count. No production counter claim until this passes.


## 8. Cycle 2 correction and verification

The support condition in §5 has been sharpened: \(F_y\) is the squarefree product only over hashed y-values whose cubic fiber \(X^3-(y^2-7)\) splits into three rational roots. The earlier unfiltered \(T_y\cup(-T_y)\) condition was too weak and is withdrawn.

The local branch decoder is now implemented in the small-field referee. For a rational lift \(P=(x_0,y_0)\) with \(x_0\ne0\), use \(T=Y-y_0\) and the unique Hensel series \(x(T)\) satisfying
\[
x(T)^3=(y_0+T)^2-7,\qquad x(0)=x_0.
\]
For \(\psi=A(Y)+B(Y)x+C(Y)x^2\), the multiplicity at P is
\[
\operatorname{ord}_T\big(A(y_0+T)+B(y_0+T)x(T)+C(y_0+T)x(T)^2\big).
\]
The three branch valuations sum to the multiplicity of \(Y-y_0\) in the cubic norm. Subtract one at \(-R=(u,-v)\) to recover the multiplicity vector of D. Repeated occurrences of the same point are handled by higher Hensel coefficients.

Added research/test_hash_y_norm_decoder.py. Results:
- 90/90 exact norm trials passed over \(p\in\{127,163,181\}\), with \(7\) a nonsquare and \(p\equiv1\pmod3\);
- every trial used a degree-six divisor with multiplicity pattern \(2,2,1,1\), so repeated points were included;
- the computed norm polynomial exactly equalled \((Y+v)\prod_i(Y-y(P_i))\);
- Hensel branch valuations recovered the full point-by-point multiplicity vector, including the extra \(-R\);
- all tested three-point CM fibers summed to O;
- a selected non-liftable y-root was rejected by the corrected support filter.

The CM-coordinate Generic/prefix check used \(E/\mathbb F_{163}\), subgroup order 139, generator \(G=(2,34)\), \(\zeta=58\), and the matching eigenvalue \(\lambda=96\pmod{139}\). For two orbit representatives, all 12 signed point types and all \(12^4=20,736\) ordered 4-tuples were checked. Direct elliptic-curve Generic counts and scalar-coordinate counts agreed for every target; prefix-restricted counts also agreed. Totals: 15,576 Generic tuples and 5,160 tuples under the selected prefix. This verifies the exact encoding on the toy subgroup; it is not a secp256k1 performance result.

The Sage secp256k1 base builder has also been corrected to quotient selected y-roots by \(y\sim-y\) before counting CM orbits. If both signs are HASH-selected, the orbit is now counted once rather than twice. The permanent x-index table remains sorted and sign-closed.

Cycle 2 status: **local norm decoder and toy CM/Generic transfer PASS; fast supported-norm generator, secp256k1 table benchmark, Lean proof, and finite CountHash cost remain OPEN.**


## 9. Cycle 4 addendum — AG jet matrix and CM six-channel transform

The detailed Cycle 4 audit is in research/W_HASH_PD2_AG_CODE_CM_TRANSFORM_CYCLE4_2026-11-29.md; its standalone referee is research/test_hash_y_ag_code_cm_transform.py.

The exact repeated-point criterion is the rank of the 25-by-25 confluent jet matrix for Z=D+[-R]: rank 24 iff Z~25O, equivalently the 24-point divisor sums to R. Ordinary evaluation rows are insufficient for repeated points.

The full signed CM block of six points admits an invertible C3 x C2 transform into six univariate evaluation channels with degree bounds (4,3,3,3,3,3). This preserves rank but not Hamming sparsity; a one-point support in one CM block becomes dense across all six channels. It is therefore a representation improvement, not a CountHash speedup.

The equivalent small-field referee passed 49 principal, 47 nonprincipal and 47 repeated-point cases over F_163; the six channels matched exactly. Under the uniform 24-subset baseline with M=3607 CM orbits, 93.807% of subsets use 24 distinct orbits and the expected number of complete same-sign CM triples is 8.64e-6. These are baseline combinatorics, not a proof of the planted-witness distribution.

Production CountHash, secp256k1 benchmarking, Lean formalization, and the 2^25.18 query-cost gate remain open.


## 10. Cycle 5 addendum — interval endpoints and Kummer membership counter

Detailed report: research/W_HASH_INTERVAL_ENDPOINT_COUNTER_CYCLE5_2026-11-30.md.
Referee: research/test_interval_endpoint_kummer_counter.py.

For an interval [a,b], width W=b-a+1, normalize R=Q-[a]G=[d]G and form
T=[2]Q-[a+b]G=[2d-(W-1)]G. The scalar v=2d-(W-1) is centered, has |v|<=W-1 and fixed parity. The homogeneous Kummer polynomial
\[
\Pi_W(X,Z)=Z^{[W\ {\rm odd}]}\prod_{0<j<W,\ j\equiv W-1\ (2)}(X-x([j]G)Z)
\]
vanishes at the Kummer coordinate of T iff the discrete logarithm lies in [a,b]. Its degree is ceil(W/2).

Small-field referee on E/F_163, order 139, G=(2,34), zeta=58, lambda=96: intervals [0,20], [17,56], [50,99], [100,128], [5,14] all classified all 139 scalars exactly; every planted key was recovered by the ceil(W/2)-entry Kummer lookup. The endpoint difference and first group-moment identities also passed.

This is only an interval-membership polynomial. Since Q is promised to be in the interval, its value is zero by construction; recovering the index j still needs a linear-size root table or an equivalent decoder. Root generation is Theta(W) group additions; a dense polynomial has Theta(W) coefficients. No production solve or CountHash code was changed.

A Euclidean floor-sum count of CM-orbit intersections on the centered parity interval gives, for secp256k1:
- W=2^67: zero intersections for each of lambda, lambda^2, -lambda, -lambda^2;
- W=2^140: 16,777,212 intersections per map, fraction 1.2037059283e-35.
Thus the extra order-three CM action does not reduce the target interval by a useful factor. The negation/reflection fold is the only systematic interval-preserving symmetry found.

Cycle 5 decision: retain as an exact verifier only; do not integrate into solve. The remaining research question is a compressed decoder for the Kummer root index j using HASH support, with full preprocessing/query/recovery cost. W-HASH production acceleration remains OPEN.


## 11. Cycle 6 addendum — HASH sequence and interval resultant

Detailed report: research/W_HASH_INTERVAL_HASH_SEQUENCE_RESULTANT_CYCLE6_2026-11-30.md. Referee: research/test_hash_interval_sequence_resultant.py.

Using the exact saved secp256k1 configuration (48 coefficients, degree 47, Y=10821), 2048 consecutive multiples were generated. For h(y([j]G)), BM order on 512 values was 256, but that recurrence failed on all next 512 values; the full 1024-value sequence had order 512. The negative-y sequence, trace, norm and odd-index sequence likewise had order 512 on 1024 values. A one-step rational map A(s_j)/B(s_j), deg A,B<=47, was ruled out on 511 adjacent pairs by a full-rank 511x96 coefficient matrix (rank96).

On E/F_163, #E=139, five random degree-47 hashes had full-cycle BM order139 over four repetitions. A one-cycle fit (order70) did not represent the full periodic sequence. Three consecutive hash values uniquely fingerprinted the 139 toy indices, but the mapping still requires a 139-entry lookup or a separate inverse.

For h(Y)=E(Y^2)+Y O(Y^2), define H_T(X)=(E(X^3+7)-T)^2-(X^3+7)O(X^3+7)^2. For even W and J_W={1,3,...,W-1},
Res_X(Pi_W(X),H_T(X)) = product_{j in J_W}(h(y([j]G))-T)(h(-y([j]G))-T), hence degree exactly W. The resultant's roots are hash values, not scalar-index labels. Toy interval [1,40]: degree40, 25 distinct roots, multiplicity histogram 12x1, 11x2, 2x3; gcd with product_{t=0}^{11}(T-t) has degree1; all 40 interval keys hit, with 56 hash-collision false positives among 98 tested outside points.

A single h(Y)-t fiber has at most47 y-roots and at most141 rational x-lift points, but factorization does not recover their scalar indices. No Padé/factorization decoder or speedup over interval Kangaroo obtained. Production solve unchanged; Generic predicate unchanged. Committed referee CI not run in this cycle.


## 12. Cycle 6.1 follow-up — exact period and Y-HASH domain audit (2026-11-30)

This follow-up does not repeat the prior Cycle 6 finite-prefix BM or degree-W resultant result. It adds:

1. **Y-HASH config provenance:** the existing secp256k1_hash_config.json uses domain W-HASH-PD2-HASH-v1, while the y-HASH builder uses W-HASH-PD2-Y-HASH-v1. Added a separate seed-verifiable research/secp256k1_y_hash_config.json using the latter domain and the same seed; old x-HASH config was preserved.
2. **Adjacent-y correspondence:** the chord law plus x^3=y^2-7 yields an exact resultant relation of degree at most 3 in y(P+G). Since h has degree47 and each y has at most three x-lifts, one current HASH value has at most 141 possible next HASH values. This is bounded branching, not a deterministic recurrence. Toy E/F163 check passed on 136 nonexceptional transitions.
3. **Global ordinary-Padé obstruction:** f(P)=h(y(P)) has a unique pole of order141 at O. Any nontrivial period d<n would force f(P+[d]G)-f(P) to have at least n-2 zeros while its total pole degree is at most282, contradiction. Hence the scalar HASH sequence has exact period n. For prime n, linear complexity is at least ord_n(p). Exact modular iteration checked ord_n(p)>10^7 for secp256k1; therefore no constant-coefficient linear recurrence or ordinary Padé denominator of degree <=10^7 exists for the full sequence.
4. **Independent support resultant:** for h(Y)=E(Y^2)+Y O(Y^2), Res_Y(h(Y)-t,Y^2-(X^3+7))=(E(D)-t)^2-D O(D)^2, D=X^3+7. Product over t<Y followed by gcd with X^p-X gives exact sign-closed HASH x-support. Toy interval/Kummer gcds matched direct membership. Expected interval/factor-base intersection is WY/p: 1.3791e-53 at W=2^67 and 1.3025e-31 at W=2^140 for Y=10821, so this cannot be a useful root-index decoder.
5. Corrected Y-HASH coefficients reduced mod163 gave raw BM order139 over the full toy period; one-value and two-value histories still had 100 and 3 conflicts respectively, while three values separated the 139 toy positions only via finite lookup.

Decision: short linear Padé is ruled out globally; adjacent HASH transition is multivalued; resultant is retained only as membership verification. The cubic-norm Hermite–Padé divisor generator remains OPEN as a separate CountHash task. No solve change; Generic semantics preserved. Full follow-up: research/W_HASH_Y_HASH_EXACT_PERIOD_AND_DOMAIN_AUDIT_CYCLE6_FOLLOWUP_2026-11-30.md. Referee: research/test_y_hash_index_recurrence_cycle6.py. CI has not been run.


Additional exact bound in Cycle 6.1: if a fixed rational function r on E returns every interval offset j on [A,A+W), then r(P+G)-r(P)-1 has W-1 zeros and pole degree <=2 deg(poles(r)); iterating a hypothetical identity around the order-n subgroup contradicts n!=0 in F_p. Hence deg(poles(r)) >= ceil((W-1)/2). A fixed rational expression of total degree D in m+1 adjacent degree-47 HASH values has pole degree <=282D(m+1), so D >= (W-1)/(564(m+1)). For three consecutive HASH values this is D>2^56.27 at W=2^67 and D>2^129.27 at W=2^140. This excludes fixed low-degree rational/Padé formulas as universal interval-index decoders, but not target-dependent algorithms or general combinatorial methods. Details in the Cycle 6.1 follow-up report.


## 2026-11-30 Cycle 7 — birational adjacent-HASH coordinate decoder

Detailed audit: [research/W_HASH_PAIR_BIRATIONAL_COORDINATE_DECODER_CYCLE7_2026-11-30.md](research/W_HASH_PAIR_BIRATIONAL_COORDINATE_DECODER_CYCLE7_2026-11-30.md).

The user reports that the corrected adjacent pair \((h(y(P)),h(y(P+G)))\) has a minimal relation of bidegree (141,141), is birational in general position, and supports candidate-list coordinate recovery (40 secp256k1 and 417 toy checks; reported 25–40 ms). These implementation results have not yet been independently reproduced from source. The component remains outside production solve; Generic and the factor base are unchanged.

New deduction: the image curve in \(\mathbb P^1\times\mathbb P^1\), if irreducible of bidegree (141,141) and birationally normalized by E, has arithmetic genus 19600 and total singularity delta invariant 19599. The birational map conjugates translation by G to an automorphism on the normalization, so the orbit-index problem is unchanged.

For a fixed rational expression \(A(U,V)/B(U,V)\) of bidegree at most (D,D) in the adjacent HASH pair that returns every offset on an interval of width W, the pole-divisor argument gives \(D\ge(W-1)/1128\). Thus log2 D >=56.8604 for W=2^67 and >=129.8604 for W=2^140. This rules out a fixed low-degree rational/Padé index decoder in the pair, not target-dependent or general combinatorial methods.

Next bounded question: derive and cost the induced translation/jump map on the HASH image; stop if it merely reconstructs P, adds G, and re-encodes at higher cost.
