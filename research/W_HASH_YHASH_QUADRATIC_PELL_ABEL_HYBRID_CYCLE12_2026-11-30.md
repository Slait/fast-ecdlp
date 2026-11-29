# W-HASH Cycle 12 — quadratic x-Pell–Abel norm over the y-HASH factor base

Date: 2026-11-30  
Branch: w-hash-pd2-sorted-closure  
Status: **exact small-field hybrid referee PASS; production y-HASH table, target-only norm solver, finite CountHash cost, and interval speedup remain OPEN.** No production solver or solve path changed.

## 1. Scope and novelty boundary

Two ingredients already exist in the branch:

1. research/hash_y_factor_base_roots.sage: a sign-closed y-HASH factor-base constructor.
2. research/W_HASH_COUNT_MULTISET_PELL_ABEL_2026-11-29.md: the exact quadratic x-projection Pell–Abel certificate and ordered-multiset quotient, originally audited with the earlier x-HASH fixture.

This cycle does **not** claim a new Pell–Abel identity. The new connection is to retain the y-HASH factor-base construction while using the quadratic x-projection norm as the divisor certificate. The previous y-HASH line used the cubic norm over \(\mathbb F_p(y)\); the x-projection remains available regardless of how the factor base was selected.

The small-field test uses the exact SHAKE-256 domain string W-HASH-PD2-Y-HASH-v1 and the seed from research/secp256k1_y_hash_config.json, resampled at the small test primes.

## 2. Exact hybrid certificate

Let
\[
E:\quad Y^2=X^3+7,\qquad R=(u,v)\ne O,
\]
and let \(D=\sum_P m_P[P]\) be an effective signed divisor of degree 24 with
\[
\sum_Pm_PP=R.
\]
By Abel's theorem there is a function \(\phi\), unique up to scalar, with
\[
\operatorname{div}(\phi)=D-23[O]-[R].
\]
Put \(\psi=(X-u)\phi\). Since
\[
\operatorname{div}(X-u)=[R]+[-R]-2[O],
\]
we obtain
\[
\operatorname{div}(\psi)=D+[-R]-25[O].
\]

The Riemann–Roch space \(L(25O)\) has the unique reduced representation
\[
\psi=A(X)+B(X)Y,\qquad
\deg A\le12,\quad \deg B\le11.
\]
The pole order 25 forces the leading coefficient of \(B\) to be nonzero; normalize \(B\) to be monic. The zero at \(-R=(u,-v)\) gives
\[
A(u)-vB(u)=0.
\]

Taking the quadratic norm to \(\mathbb F_p(X)\),
\[
(A+BY)(A-BY)=A^2-(X^3+7)B^2,
\]
gives the exact identity
\[
\boxed{
A(X)^2-(X^3+7)B(X)^2=-(X-u)G(X),
\qquad
G(X)=\prod_{i=1}^{24}(X-x(P_i)).
}
\]
The identity includes repeated x-coordinates with their full multiplicities. The local zero orders of \(A+BY\) at the two points above a given x split the multiplicity between the two signs.

For the y-HASH base
\[
\mathcal B_y=\{\pm(x,y): h(y)<Y_0,\ x^3=y^2-7\},
\]
the support is sign-closed. Let \(X_{\mathcal B_y}\) be its sorted set of canonical x-seeds and
\[
F_{\mathcal B_y}(X)=\prod_{a\in X_{\mathcal B_y}}(X-a).
\]
The exact support condition is
\[
\boxed{G\mid F_{\mathcal B_y}^{24}.}
\]
Because both signs above every x-seed are in \(\mathcal B_y\), this condition, together with the local branch orders of \(\psi\), recovers the full signed multiset. It does not require that the base itself was selected by hashing x.

Conversely, a normalized pair \(A,B\) satisfying the norm identity, target boundary, and support condition determines the zero divisor of \(\psi\), hence a signed multiset of size 24 supported on \(\mathcal B_y\) whose sum is R. This is the same exact Pell–Abel bijection as in the earlier x-HASH report, with \(F_{\mathcal B_y}\) substituted for the old base polynomial.

The nonzero-target condition is important. For secp256k1 the prime-order subgroup has no rational affine 2-torsion, so \(v\ne0\) for every nonzero R and the x-projection is unramified on the subgroup. The case R=O is an explicit endpoint case and must be handled separately.

## 3. Exact sorted-index and sign decoder

Let \(x_i\) be a canonical x-seed from the y-HASH table, with canonical lift \(y_i\). Since the x-projection is unramified, there are formal local branches \(Y_{i,+}(X)\) and \(Y_{i,-}(X)\) satisfying
\[
Y_{i,\pm}(x_i)=\pm y_i,\qquad Y_{i,\pm}(X)^2=X^3+7.
\]
For a normalized Pell–Abel pair define
\[
r_{i,+}=\operatorname{ord}_{X=x_i}
       \big(A(X)+B(X)Y_{i,+}(X)\big),
\]
\[
r_{i,-}=\operatorname{ord}_{X=x_i}
       \big(A(X)+B(X)Y_{i,-}(X)\big).
\]
Write \(m_i=\operatorname{ord}_{X=x_i}G\). Because the norm polynomial contains the additional fixed target factor \((X-u)\), the exact local identity is
\[
r_{i,+}+r_{i,-}=m_i+\mathbf 1_{x_i=u}.
\]
The extra unit of order, when \(x_i=u\), belongs to the known point \(-R=(u,-v)\), not to D. Therefore the signed multiplicities in D are
\[
a_{i,+}=r_{i,+}-\mathbf 1_{(x_i,+y_i)=-R},\qquad
a_{i,-}=r_{i,-}-\mathbf 1_{(x_i,-y_i)=-R}.
\]
In particular \(a_{i,+}+a_{i,-}=m_i\). This subtraction is essential when D itself contains a point with x-coordinate u.

Consequently:
- the sorted index sequence repeats index i exactly \(a_{i,+}+a_{i,-}=m_i\) times;
- the sign multiplicities are \(a_{i,+},a_{i,-}\), after removing the fixed target zero;
- when \(x_i=u\), local series are computed through order \(m_i+1\); otherwise through order \(m_i\);
- repeated x and opposite signs are handled by the same confluent local series, not by a distinct-x assumption.

This gives an exact bridge from a Pell–Abel norm to the existing sorted-index/sign representation. It is a decoder for a candidate norm, not a generator of candidate norms.

## 4. Why the quadratic projection is attractive for y-HASH

The y-HASH builder already returns a permanent x-sorted table. Each nontrivial selected y-fiber contributes all three x-roots, and sign closure supplies both points above each x. Therefore the quadratic x-projection matches the actual table representation:

- one canonical x-seed index;
- one sign bit;
- a degree-24 x-support polynomial G;
- a quadratic norm identity of degree 25.

The y-projection cubic norm uses three x-branches over each y-root and a cubic coefficient expression. The quadratic x-norm instead encodes the chosen sign branches through the two local zeros above each x. Both Riemann–Roch representations have dimension 25; after monic normalization and the target boundary, there are 23 free parameters. The quadratic norm has degree two in the coefficients rather than degree three.

This is a structural simplification, **not yet a complexity theorem**. The candidate-generation/counting problem remains finding or counting the normalized pairs whose degree-24 norm factor is supported on the y-HASH x-table.

## 5. Dual-projection audit and exact common norm

For the same \(\psi\), define the raw projection norms
\[
N_x^{\rm raw}(X)=\operatorname{Res}_Y(A(X)+B(X)Y,\;Y^2-X^3-7),
\]
and
\[
N_y^{\rm raw}(Y)=A(Y)^3+(Y^2-7)B(Y)^3
 +(Y^2-7)^2C(Y)^3
 -3(Y^2-7)A(Y)B(Y)C(Y)
\]
when \(\psi=A(Y)+B(Y)X+C(Y)X^2\) is written in the cubic basis.

Both are norms of the same function through different intermediate fields. With \(T=X^3=Y^2-7\), norm transitivity gives the exact raw identity
\[
\boxed{
\operatorname{Res}_X(N_x^{\rm raw}(X),X^3-T)
=
\operatorname{Res}_Y(N_y^{\rm raw}(Y),Y^2-(T+7)).
}
\]
**Sign correction:** for degree 25, the monic x-projection root polynomial is \(N_x^{\rm monic}=-N_x^{\rm raw}\). If the monic polynomial is used, its cubic resultant has the opposite sign:
\[
-\operatorname{Res}_X(N_x^{\rm monic}(X),X^3-T)
=
\operatorname{Res}_Y(N_y^{\rm raw}(Y),Y^2-(T+7)).
\]
The raw-norm identity is exact as written. A previous conversational summary omitted this normalization sign; this report is the corrected convention.

The common norm to \(\mathbb F_p(T)\) records the selected CM-orbit labels \(t=x^3=y^2-7\); it is not an independent source of branch entropy or a branch decoder. Cycle 14 establishes the stronger statement: when this norm is computed from normalized \(\psi\in L(25O)\) with the target boundary, its exact support condition is sufficient to certify an effective witness divisor. See research/W_HASH_FULL_RIEMANN_ROCH_NORM_BOOLEAN_CYCLE14_2026-11-30.md.

## 6. Exact projection-graph theorem

Given the distinct x- and y-roots of the two projection polynomials, form the **induced** bipartite graph
\[
\Gamma(X,Y)=\{(x,y):x\in X,\ y\in Y,\ y^2=x^3+7\}.
\]
For each orbit label \(t\), put
\[
X_t=\{x\in X:x^3=t\},\qquad
Y_t=\{y\in Y:y^2=t+7\}.
\]
Every pair in \(X_t\times Y_t\) is an edge, and there are no cross-t edges. Thus \(\Gamma\) is a disjoint union of complete bipartite graphs \(K_{a_t,b_t}\), with
\[
a_t=|X_t|,\qquad b_t=|Y_t|.
\]
Its cycle rank is exactly
\[
\boxed{\beta(\Gamma)=\sum_t(a_t-1)(b_t-1).}
\]

The x- and y-projection multiplicities are the row and column sums of the unknown nonnegative integer edge-multiplicity matrix in each block. If every block is a forest (in particular, if the divisor uses one point from each distinct CM orbit, so \(a_t=b_t=1\)), the incidence matrix has full column rank and the two projections uniquely recover the point support. Ambiguity is confined to blocks with \(a_t,b_t\ge2\); these are precisely the repeated-orbit sectors for which the existing local CM/jet referee remains necessary.

This corrects the weaker informal formulation “the unknown support graph is a forest”: the graph used in the theorem is the full induced graph on all possible point pairs between the observed coordinate supports.

## 7. Small-field referee

Added research/test_w_hash_yhash_pell_abel.py. It uses the existing confluent Pell–Abel implementation in research/w_hash_ordered_count_multiset.py, the exact y-HASH SHAKE domain, and the seed from the secp256k1 y-HASH config.

Results:

| Test curve | Y bound | x-seeds | Signed base | Norm trials | Repeated x | Repeated points | Norm/support failures |
|---|---:|---:|---:|---:|---:|---:|---:|
| E/F_163: y²=x³+7 | 80 | 51 | 102 | 1,986 | 249 | 128 | 0 |
| E/F_127: y²=x³+7 | 60 | 39 | 78 | 1,985 | 316 | 161 | 0 |

Across both tests:
- the existing point-code map (index<<1 | sign) round-trips every signed table entry, and all 169 prefix lengths are checked per toy table (small-table code width 7);
- the y-HASH base is checked against the direct sign-closed definition \(h(y)<Y_0\) or \(h(-y)<Y_0\);
- every selected nonzero rational cubic fiber contributes all three x-roots;
- the Pell–Abel norm and target boundary are checked using confluent local jets;
- the local branch-order decoder subtracts the fixed -R zero when x_i=u and recovers the **entire original signed multiset exactly** in all 3,971 valid trials (223 target-x collisions included);
- \(G\mid F_{\mathcal B_y}^{4}\) is checked exactly;
- repeated x, repeated signed points, and opposite signs at the same x are included;
- neutral targets are skipped as the separate R=O case.

The two test commands are:
\`\`\`bash
python research/test_w_hash_yhash_pell_abel.py
W_HASH_TEST_P=127 W_HASH_TEST_Y=60 python research/test_w_hash_yhash_pell_abel.py
\`\`\`

These are exact small-field checks, not a secp256k1 benchmark or a proof of a fast generator.

## 8. Important implementation boundary

The existing lean/ECDLP/L105_HashForms.lean Horner recurrence evaluates the hash at the x-slot \(x_i\). It therefore formalizes x-HASH membership; it must **not** be silently reused as a y-HASH membership proof.

For this hybrid, the y-HASH table must be treated as a persistent public indexed input. The formal and operational bridge still needs to specify:
1. the exact sorted x-seed table and canonical y representative;
2. the index-to-point mapping and sign-bit convention;
3. the table digest/config/seed provenance;
4. the exact support equivalence between table indices and \(G\mid F_{\mathcal B_y}^{24}\);
5. the prefix decoder for index bits and branch-sign bits.

The secp256k1 y-HASH Sage/FLINT table build has not yet been run in this cycle. The previously observed 5,416 canonical seeds / 10,832 signed points belong to the **x-HASH** table. The y-HASH estimate is about \(Y_0=10,821\) canonical x-seeds and about 3,607 CM orbits, but those are expected/model values until the actual secp256k1 builder is executed.

## 9. Complexity gate and decision

The existing ordered-multiset quotient and exact Generic-order weight \(W_\pi(D)\) remain applicable. The quadratic norm does not change the ordered semantics; it provides a symmetric divisor certificate for the unordered multiset. It also removes the need to carry the sequential elliptic addition chain inside the certificate network.

Still OPEN:
1. a target-only solver or exact restricted counter for normalized Pell–Abel pairs with \(G\mid F_{\mathcal B_y}^{24}\), without enumerating all degree-24 divisors;
2. integration of \(W_\pi(D)\), including all repeated-point and prefix cases;
3. the y-HASH index/table bridge and a measured secp256k1 factor-base build;
4. a custom finite time/memory bound below the \(2^{25.18}\) group-operation-equivalent per-index-query ceiling for the W=2^140 route, including all 361 queries, preprocessing, retries, and final verification;
5. a separate W=2^67 competitiveness proof.

Decision: retain **W-YHASH-XQUADRATIC-PELLABEL** as an OPEN priority candidate for the next research cycle. Do not change production solve, do not promote proof statuses, and do not claim a BSGS/Kangaroo speedup. The generic L65/L104 EdgeCore cost certificate remains paused; the missing work is a HASH-specific norm-divisor counter, not another universal EdgeCore proof.
