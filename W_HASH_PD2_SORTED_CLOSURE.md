# W-HASH-PD2 — Sorted EdgeCore semantic closure and full-field correction

Date: 2026-11-29  
Status: probability arithmetic and toy reference checks reproduced; modular curve gadget arithmetically checked; Lean HashEdgeCore and production count integration still OPEN.

## 1. Correct semantics

The source lean/ECDLP/L30_Count.lean defines GenSet as ordered generic tuples. Its sequential GenericF predicate does not impose global pairwise-distinct x-coordinates; a non-adjacent repeated x can be legal.

The W-HASH-PD2 second-moment family U is the pairwise-distinct-x subfamily. Sorted EdgeCore is therefore a canonical representation of a coverage-sufficient subfamily, not an extensional replacement for all of GenSet.

For a set S of m distinct-x nonzero points, define StrongGeneric(S) to mean every one of its m! orders satisfies the existing sequential Generic predicate. If this holds, increasing-x order is generic.

## 2. Strong-genericity bound

For iid uniform nonzero points in a prime-order group of order n, the sum S_k of k independent nonzero points has maximum atom at most 1/(n-1): convolution with a uniform nonzero point gives
Pr[S_(k+1)=g]=(1-Pr[S_k=g])/(n-1).

Therefore:
- Pr[S_k=O] <= 1/(n-1);
- for fixed nonzero S_k, at most two nonzero points share its x-coordinate, so Pr[x(S_k)=x(P_(k+1))] <= 2/(n-1);
- a fixed order fails with probability at most 3(m-1)/(n-1);
- Pr[all x distinct] >= 1-m(m-1)/(n-1).

Union-bound over all m! orders and condition on distinct x:
\[
\epsilon_{\rm strong}\le
\frac{3(m-1)m!}{(n-1)(1-m(m-1)/(n-1))}.
\]

For secp256k1 and m=24, the exact rational expression evaluates to:
\[
\epsilon_{\rm strong}=3.6972249142\cdot10^{-52},
\qquad -\log_2\epsilon_{\rm strong}=170.8538181.
\]
Thus epsilon_strong < 2^-170.85.

The HASH polynomial has degree 47 and 48 independent uniform coefficients. Its evaluation map on any 24 distinct x values has rank 24: the first 24 columns form an invertible Vandermonde matrix. Hence, for a fixed distinct-x tuple, the 24 hash values are independent uniform field elements.

With Y=10,821 and prior good-hash probability q_good >= 0.2761701897, the expected bad-tuple count per uniform target is bounded by:
\[
\frac{\epsilon_{\rm strong}Y^{24}}{nq_{\rm good}}
=7.6813527848\cdot10^{-32}<2^{-103.36}.
\]

If the prior c0=6.38403577e-6 coverage theorem applies to the ordered distinct-x generic family under the same good-hash measure, sorted coverage is at least c0-2^-103.36. This closes the sorted-order transfer at paper level, conditional on that exact prior theorem. It does not assert equality with full ordered GenSet. The source notebook containing the prior c0 proof was not readable through the notebook connector during this audit, so c0 is not independently re-certified here.

## 3. Sorted gaps

For sorted x values add one nonnegative gap slot d_i and identity:
\[
x_{i+1}-x_i-1-d_i=0.
\]
Because x values are in [0,p) and the gap is a natural digit slot, the equation forces 0<=d_i<p and strict increase. The gap is unique; no separate range gate is needed. Add dedicated Slot.gap / Cn.gapEq constructors, not Var.gap, to avoid a redundant range-slack slot.

## 4. Legacy full-field curve bridge (superseded by Section 9)

Existing L30_Final assumes x<X and x^2<=p. HASH factor-base x ranges over all of F_p. The earlier full-field quotient design used:
\[
X=p,\quad O=2p^2,\quad N=4p^2+1.
\]
For 0<=x,y<p, E=y^2-x^3-7 satisfies |E|<=2p^3. Thus E+Op is in [0,4p^3], so the unique curve quotient is in [0,4p^2] and less than N. Also u=x^2<p^2. Since 2p^3<2^769, 769-bit slots suffice.

This requires a generalized Lean toSol_surj / card_int_eq_card_generic bridge with x^2<=p^2 and curve quotient window K=2p^2. The current theorem with x^2<=p cannot be reused unchanged. Section 9 gives the preferred smaller modular-residue replacement.

## 5. Preferred m=24 structural accounting

Source facts from L63_Count:
- existing identities: 18m-6 = 426;
- existing source slots: 24m-1 = 575.

Hash polynomial: degree 47, 48 coefficients, 24 points, 47 Horner steps per point. Each step has one recurrence identity and one remainder-range identity, with three auxiliary slots (remainder, quotient, slack). The last remainder uses bound Y; intermediate remainders use bound p.

| Component | Identities | New source slots |
|---|---:|---:|
| Existing edge core | 426 | 575 |
| Sorted gaps | 23 | 23 |
| Horner recurrence + range | 2,256 | 3,384 |
| Public hash inputs (48 coefficients, Y, explicit p) | 0 | 50 |
| Modular curve gadget | 120 | 192 |
| **Total** | **2,825** | **4,224** |

For n=m-1, the preferred formulas are:
\[
K_H=4n^2+30n+19=4m^2+22m-7,
\]
\[
S_H=6n^2+44n+38=6m^2+32m.
\]
At m=24 these give exactly 2,825 identities and 4,224 source slots. Every new form has mass 4 and support at most 7; these are structural counts, not compiled Lean or measured engine cost.

## 6. Prefix-query count and index interface

Full x-bit strings require 24*(256+1)=6,168 bit decisions plus the initial nonempty query: 6,169 count calls.

If a persistent factor-base table is introduced and the witness is encoded by increasing x-seed indices plus one sign bit per point:
- observed sample: 5,416 x-seeds, 13-bit index, 336 output bits, 337 calls including initial;
- conservative good-hash envelope: at most 10,821 x-seeds, 14-bit index, 360 output bits, 361 calls including initial.

The 337/361 figures require a persistent factor-base table and a new index-to-point / prefix interface. Neither is implemented in the current Lean network. The table itself must be constructed from the polynomial (for example, by factoring h(X)-t for t in [0,Y), then testing curve membership); the current toy fixture simply supplies a literal in-memory table. The 337/361 figures are not achieved production query counts.

At the prior 2^140 accounting, reducing 6,169 calls to 337/361 would raise the necessary per-count-call ceiling from 2^21.08 to about 2^25.28 / 2^25.18 BSGS group-operation equivalents. These are break-even ceilings, not measured costs.

## 7. Reproducible reference checks

Artifact: sorted_edgecore_closure.py.

The script reproduces:
- exact secp256k1 epsilon_strong and bad-target arithmetic;
- the 513-bit slot / O,N,cOp integer bounds;
- exhaustive Horner quotient/remainder/slack checks: 1,038,742 triples over p=11,13,17,101;
- exhaustive sorted-gap reconstruction: 126 four-subsets of a 9-element range;
- exhaustive modular curve-witness iff checks for y^2=x^3+7 over p=11,13,17,101;
- exact toy enumeration on E/F_101: y^2=x^3+2x+3, m=4, with the same deterministic 9-seed fixture as the index-counter toy: 36,240 ordered generic tuples, 1,532 canonical sorted generic sets, 1,326 StrongGeneric sets; all three families cover the same 95 toy targets.

These are reference checks. The large-field probability bound is the mathematical argument above, not an extrapolation from the toy curve. None of these checks is a Lean proof.

## 8. Remaining mathematical and implementation blockers

1. Formalize the StrongGeneric transfer and c0-2^-103.36 coverage inequality in Lean; first re-open and match the exact prior c0 theorem's family and good-hash conditioning.
2. Prove the modular HashCurve integer/field semantics and unique q2/q3/qy/q4 witnesses in Lean.
3. Implement HashSlot/HashCn/HashForm and prove exact count semantics, including unique Horner quotients/remainders/slacks and the gap bijection.
4. Build HashEdgeCoreF and its ShapeDataF; prove NRep, cluster, node, total-weight, setting, and expression-bound obligations.
5. Define HashZc / HashEdgeNetValueF and extend the input/frame layer to carry all 48 hash coefficients and Y. The old EdgeInp.len omits these public inputs and cannot be reused unchanged.
6. Implement the factor-base table and index-prefix lookup if the 337/361-query route is desired. Otherwise retain the 6,169 full-x-bit queries.
7. Prove a finite per-query cost below the revised 2^25.18-2^25.28 necessary ceiling (or 2^21.08 without index lookup), including setup, modulus sampling, retries/discards, and matrix costs.

Until these are closed, no 2^140 finite speedup or completed ECDLP solver is claimed.

## 9. Preferred 513-bit modular curve gadget

The 769-bit full-field curve quotient in Section 4 is valid but unnecessarily wide. The preferred secp256k1 gadget computes modular residues and retains the existing addition offset O=2p, N=4p+1.

Per point, reuse old u as r2=x^2 mod p and old qc as q2=floor(x^2/p). Reuse old uEq as:
\[
x^2-pq_2-r_2=0.
\]
Add:
- r2+s2+1-p=0;
- r2*x-p*q3-r3=0;
- r3+s3+1-p=0;
- y^2-p*qy-ry=0;
- ry+sy+1-p=0.

Reuse the old curve identity as:
\[
r_3+7-r_y-pq_4=0.
\]
Since r3,ry are in [0,p), r3+7-ry lies in [-(p-1),p+6]. For secp256k1 p>7, the only multiples of p in this interval are 0 and p. Thus the nonnegative q4 slot is forced to 0 or 1 and is unique; no separate range gate is needed.

The three quotient/remainder pairs are unique Euclidean divisions; the three slacks are uniquely p-1-r. The old qc range gate bounds q2 (<p) by N and its existing slack remains unique.

This adds five identities and eight slots per point. For m=24:
- curve gadget: +120 forms, +192 slots;
- sorted gaps: +23 forms, +23 slots;
- Horner: +2,256 forms, +3,384 slots;
- public hash inputs: +50 slots.

Preferred totals: 2,825 identities / 4,224 source slots / 513-bit slots. Use O=2p,N=4p+1, so cOp=2p^2<2^513. All new remainders, quotients, gaps and Horner values are below p. No x^2<=p assumption is needed.

The old curve QEq and old L30 curve-surjectivity theorem are replaced by this modular residue witness. The addition QEq conditions retain the old hO/hN bounds. The full HashCurve semantics bijection still needs a new Lean proof.

Reference artifact: hash_curve_modular_gadget.py. It exhaustively checks every (x,y) pair on y^2=x^3+7 over p=11,13,17,101; the witness exists iff the curve equation holds and all auxiliary values are unique/in range. Lean integration remains OPEN.

## 10. Recursive index-counter toy

sorted_edgecore_index_counter_toy.py improves on the earlier precomputed-witness toy. Every prefix query reruns a recursive DFS over the factor-base table, enforcing increasing indices, sign choices, generic addition, and target sum. The helper rejects an infinity partial sum at every noninitial addition.

The toy uses 9 x-seeds, 4-bit indices, one sign bit per point, and fixed q=2027:
- 20 witness bits;
- 21 count calls including the initial root query;
- 95/95 covered toy targets recovered;
- zero incorrect witnesses.

The exact target counts are precomputed only to verify the test; no witness list is precomputed or used by the prefix oracle. A second check uses toy prime moduli q=2 and q=7 with D=1: q=2 recovers 52 targets and reports 43 root-zero inconclusive cases; q=7 recovers 85 and reports 10 inconclusive cases. Every nonzero-root path returns a valid witness, and every root-zero case has exact count divisible by q. This confirms that a zero root probe is inconclusive, not a no-solution proof. The fixed q=2027 test asserts every toy count is below q; the small-prime tests do not include production D=deepMult or the large admissible prime interval. The toy remains a tiny brute-force reference with literal in-memory lookup, not the production HASH-COUNT engine.

## 11. Counting-engine reuse and the real blocker

The existing Lean engine has useful reusable pieces:
- L104_VCount.countMF_spec' proves the countM command returns the network count modulo m for a general ShapeDataF.
- L104_VUni.modBodyF_spec' is the generic one-modulus Boolean probe. Its flag increments exactly when 2<=j and j does not divide D*cnt, where D is the engine's deepMult and cnt is the network count modulo j.
- EdgeCoreF / ShapeDataF are generic interfaces for a network supplied with the required representation, clustering, and bounds.

The semantic bridge is not yet reusable unchanged:
- L104_Engine.EdgeNetValueF is stated in terms of the old Inst and Zc.
- engVal'_longHF invokes that old Zc bridge.
- A sorted HASH network needs a new Hash input type, HashZc, HashEdgeNetValueF, and a proof that the new network value equals HashZc modulo every modulus.
- The 48 coefficients and Y must be part of the formal input/frame and its length. Treating them as uncounted constants would invalidate the input-size argument.

The cost side is also conditional:
- L104_Engine.engCost_longHF uses the existing edgeFamily r requirements and gives a polynomial upper bound with exponent 24*200+8=4,808, after a suitable EdgeCoreF and ShapeDataF have been supplied.
- The new core must be proved to satisfy those existing EdgeReq bounds, or a new HashFamily / HashReq and corresponding size proof must be introduced.
- The theorem has an unspecified constant and an abstract V satisfying the UniReq inequalities. It is an asymptotic/structural bound, not a measured finite runtime or a certificate below 2^25.18 group-operation equivalents.
- modBodyF_spec' proves one-modulus semantics, not a finite implementation cost for the new Hash network.

For the residue-guided extraction, a prime modulus q must not divide D*cnt at the root. If the root probe is nonzero, additive splitting guarantees a nonzero child at every prefix; the final full encoding has count 1 and is a valid witness. If the root probe is zero, the result is inconclusive, not proof that the target has no decomposition. A random-prime analysis must bound the chance that q divides D*cnt, including prime divisors of D. The current fixed-q toy does not establish that production bound.

Conclusion: the general one-modulus engine machinery can be reused after the HashEdgeCore value and frame proofs are supplied. The missing work is the HASH-specific network/core/value bridge, the input and index interfaces, and a finite cost analysis. The production restricted counter is not implemented in this branch.


## 2026-11-30 Cycle 6 — HASH sequence and interval resultant

Detailed report: [research/W_HASH_INTERVAL_HASH_SEQUENCE_RESULTANT_CYCLE6_2026-11-30.md](research/W_HASH_INTERVAL_HASH_SEQUENCE_RESULTANT_CYCLE6_2026-11-30.md)  
Referee: [research/test_hash_interval_sequence_resultant.py](research/test_hash_interval_sequence_resultant.py)

Exact secp256k1 HASH configuration (degree 47, 48 coefficients, Y=10821) was used. BM on 512 consecutive values of h(y([j]G)) has order 256 but fails at all 512 next positions; BM on 1024 values has order 512. The odd-index sequence has the same result. A one-step rational recurrence A(s_j)/B(s_j), deg A,B<=47, is excluded on 511 adjacent pairs by rank 96 of a 511x96 system.

For even interval width W, the joint resultant with the Kummer interval polynomial is exactly
Res_X(Pi_W(X), H_T(X)) = product_{j=1,3,...,W-1}(h(y([j]G))-T)(h(-y([j]G))-T),
hence degree W in T. It records HASH values but not scalar-index labels. On E/F_163, #E=139, the degree-40 toy resultant for [1,40] has 25 distinct roots and gcd degree 1 with the Y=12 bucket polynomial. A single HASH fiber has <=47 y-roots and <=141 rational x-lifts, but factorization does not decode their scalar indices.

No compressed root-index decoder or interval speedup was obtained. Production solve is unchanged; Generic remains unchanged. Next bounded cycle: derive the multivariable algebraic correspondence among h(y(P)), h(y(P+G)), h(y(P+2G)) and test whether it gives a single-valued inverse and scalar-index decoder.


## 2026-11-30 Cycle 7 — birational adjacent-HASH coordinate decoder

Detailed audit: [research/W_HASH_PAIR_BIRATIONAL_COORDINATE_DECODER_CYCLE7_2026-11-30.md](research/W_HASH_PAIR_BIRATIONAL_COORDINATE_DECODER_CYCLE7_2026-11-30.md).

The user reports that the corrected adjacent pair \((h(y(P)),h(y(P+G)))\) has a minimal relation of bidegree (141,141), is birational in general position, and supports candidate-list coordinate recovery (40 secp256k1 and 417 toy checks; reported 25–40 ms). These implementation results have not yet been independently reproduced from source. The component remains outside production solve; Generic and the factor base are unchanged.

New deduction: the image curve in \(\mathbb P^1\times\mathbb P^1\), if irreducible of bidegree (141,141) and birationally normalized by E, has arithmetic genus 19600 and total singularity delta invariant 19599. The birational map conjugates translation by G to an automorphism on the normalization, so the orbit-index problem is unchanged.

For a fixed rational expression \(A(U,V)/B(U,V)\) of bidegree at most (D,D) in the adjacent HASH pair that returns every offset on an interval of width W, the pole-divisor argument gives \(D\ge(W-1)/1128\). Thus log2 D >=56.8604 for W=2^67 and >=129.8604 for W=2^140. This rules out a fixed low-degree rational/Padé index decoder in the pair, not target-dependent or general combinatorial methods.

Next bounded question: derive and cost the induced translation/jump map on the HASH image; stop if it merely reconstructs P, adds G, and re-encodes at higher cost.


## 2026-11-30 Cycle 8 — stop HASH-only jumps; pivot to target-dependent CountHash

Detailed report: [research/W_HASH_JUMP_INDEX_DECODER_CYCLE8_2026-11-30.md](research/W_HASH_JUMP_INDEX_DECODER_CYCLE8_2026-11-30.md).

The HASH coordinate/jump route was stopped as an acceleration path: the reported HASH transition costs about 3x a prepared-point addition and the pair jump about 6x; a birational coordinate change preserves the elliptic-curve orbit index. The viable target is a target-dependent fiber/decomposition counter. The required W=2^140 per-index-query ceiling is 2^25.18 group-operation equivalents for 361 prefix calls; the full-bit path's earlier ceiling is 2^21.08. No finite counter at either ceiling exists yet.

## 2026-11-30 Cycles 9–11 — global CM join, support correction, and effective norm

- Cycle 9 global orbit join: [research/W_HASH_CM_ORBIT_GLOBAL_JOIN_CYCLE9_2026-11-30.md](research/W_HASH_CM_ORBIT_GLOBAL_JOIN_CYCLE9_2026-11-30.md).
- Cycle 10 rank/support erratum: [research/W_HASH_CM_ORBIT_RANK_AND_SIGN_SUPPORT_ERRATUM_CYCLE10_2026-11-30.md](research/W_HASH_CM_ORBIT_RANK_AND_SIGN_SUPPORT_ERRATUM_CYCLE10_2026-11-30.md).
- Cycle 11 field-norm/effective-divisor audit: [research/W_HASH_EFFECTIVE_NORM_VS_FIELD_NORM_CYCLE11_2026-11-30.md](research/W_HASH_EFFECTIVE_NORM_VS_FIELD_NORM_CYCLE11_2026-11-30.md).

The one-orbit A2-lattice counter is a useful local module, but its reported 1,794 terminal states do not compress the independent multi-orbit join: the observed sum-space ranks grow 6, 36, 216, 1,296. The distinct-orbit sector is about 93.8% under the uniform 24-subset baseline. Explicit 12+12 lists remain above the √n exponent. The earlier generic field-norm test was not sufficient for effective support; the later full Riemann–Roch construction fixes this by restricting psi to L(25O) with no finite poles.

## 2026-11-30 Cycles 12–14 — y-HASH Pell–Abel hybrid and exact full-norm Boolean

- Cycle 12: [research/W_HASH_YHASH_QUADRATIC_PELL_ABEL_HYBRID_CYCLE12_2026-11-30.md](research/W_HASH_YHASH_QUADRATIC_PELL_ABEL_HYBRID_CYCLE12_2026-11-30.md).
- Cycle 13: [research/W_HASH_YHASH_ORBIT_SUPPORT_COMPRESSION_CYCLE13_2026-11-30.md](research/W_HASH_YHASH_ORBIT_SUPPORT_COMPRESSION_CYCLE13_2026-11-30.md).
- Cycle 14: [research/W_HASH_FULL_RIEMANN_ROCH_NORM_BOOLEAN_CYCLE14_2026-11-30.md](research/W_HASH_FULL_RIEMANN_ROCH_NORM_BOOLEAN_CYCLE14_2026-11-30.md).

The quadratic x-Pell–Abel norm works with the sign-closed y-HASH base. The CM support polynomial compresses exactly from the x-seed degree (~10,821) to the orbit-label degree (~3,607). The normalized full Riemann–Roch norm gives an exact target-only witness predicate:
\[
\psi=A(X)+B(X)Y\in L(25O),\quad
A(u)-vB(u)=0,\quad
H(T)\mid F_T(T)^{24}.
\]
This predicate is a correct certificate for a degree-24 divisor supported on the y-HASH base and summing to R. It is not a search algorithm. The 23-dimensional coefficient space has about p^23 points; random coefficient sampling is hopeless. The target-only solver and restricted CountHash remain OPEN.

Independent CI rerun of the Cycle 12/14 toy harness passed:
- F_163: 1,986 Pell–Abel trials; 129 target-x collisions; 100,000 converse coefficient trials; 840 accepted candidates; zero invalid witnesses.
- F_127: 1,986 Pell–Abel trials; 119 target-x collisions; 60,000 converse coefficient trials; 360 accepted candidates; zero invalid witnesses.
Combined: 3,972 exact signed-divisor decodes, including 248 target-x collisions. Older report counts 3,971 / 223 and converse-hit totals were stale and have been corrected.

## 2026-11-30 Cycle 15 — squarefree norm Jacobian rank proved

Detailed report: [research/W_HASH_SQUAREFREE_NORM_JACOBIAN_CYCLE15_2026-11-30.md](research/W_HASH_SQUAREFREE_NORM_JACOBIAN_CYCLE15_2026-11-30.md). Referee: [research/test_w_hash_norm_jacobian_rank_cycle15.py](research/test_w_hash_norm_jacobian_rank_cycle15.py).

For the dominant squarefree 24-distinct-orbit sector, the 24 equations
\[
F_T(T)\bmod H_\theta(T)=0
\]
in the 23 normalized Riemann–Roch parameters have Jacobian rank exactly 23 at every generic witness satisfying the stated simple-zero/unramified conditions. The proof uses injectivity of the tangent evaluation map (24 divisor zeros plus the fixed target zero versus pole degree at most 24), then the root-motion map and the invertibility of multiplication by \(Q=F_T/H\) modulo H.

The independent F_1009 referee built 69 complete six-point CM fibers and checked 30 planted 24-distinct-orbit witnesses:
- rank(dH/dtheta)=23 in 30/30;
- rank(d(F_T mod H)/dtheta)=23 in 30/30;
- forward-mode AD matched the independent root-motion derivative in 30/30;
- the remainder derivative identity passed in 30/30.

GitHub Actions run [46386623984](https://github.com/Slait/fast-ecdlp/actions/runs/46386623984) passed the Cycle 15 test and both Cycle 12/14 toy tests.

The rank result also shows that the coefficient map \(\theta\mapsto H_\theta\) has 23-dimensional image in 24 coefficient coordinates, hence an implicit norm-image hypersurface \(P_R(H)=0\). Since each H coefficient has degree at most six in theta, the crude degree-of-image bound is \(6^{23}\approx2^{59.45}\) (degree, not runtime). A candidate global operator is a saturated resultant/Chow-form representation of \(P_R\), contracted against the factorized divisor set of \(F_T\) without enumerating \(\binom{3607}{24}\) divisors. This is only a research direction: projective base-locus, compact representation size, divisor contraction, and the \(2^{25.18}\) per-query cost remain unproved.

**What is now closed:** the local Jacobian-rank lemma requested in Cycle 10, and the exact toy certificate/decode referees.

**What is still open and decisive:**
1. A global solver for the isolated squarefree roots without enumerating \(\binom{3607}{24}\) orbit subsets or \(6^{24}\) branch assignments.
2. A target-only restricted CountHash with the original sequential Generic semantics, all repeated-orbit cases, exact \(W_\pi(D)\), and prefix extraction.
3. A finite bit/time/memory proof below 2^25.18 group-operation equivalents per index-prefix count call for W=2^140, charging all 361 calls, setup, retries, matrix costs, and final verification.
4. A separate W=2^67 improvement. The current 3.27e10 target-attempt baseline exceeds the 0.38*sqrt(W)=4.616e9 BSGS reference.

No production solve change and no BSGS/Kangaroo speedup are claimed. The current W status remains OPEN at the global CountHash/search stage.
