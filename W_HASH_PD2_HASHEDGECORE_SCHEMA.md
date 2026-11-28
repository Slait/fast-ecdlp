# W-HASH-PD2 — HashEdgeCore Lean schema (next implementation patch)

Date: 2026-11-29
Status: exact type/form schema; not yet Lean-compiled.

## 1. New finite types

Let m=n+1 and d=2m-1=2n+1.

Wrap every old Slot/Cn constructor, then add:
- Slot.gap : Fin n
- Slot.hrem, Slot.hquot, Slot.hslack : Fin m × Fin d
- Slot.hcoef : Fin (d+1), plus Slot.hY and Slot.hP
- Cn.gapEq : Fin n
- Cn.hrec, Cn.hrange : Fin m × Fin d

Do not add gap/remainder/quotient/slack to Var. Their bounds are implied by their defining identities, so separate rng forms/slacks are redundant.

## 2. Four-term forms

For each point i and Horner step j:
\[
r_{prev}x_i+a_j-pq_{i,j}-r_{i,j}=0.
\]
The previous remainder is the top coefficient a_d for the top step, otherwise r(i,j+1). The recurrence has four terms and mass 4.

Range:
\[
r_{i,j}+s_{i,j}+1-B_j=0,\quad
B_j=Y\text{ if }j=0,\text{ else }p.
\]
This gives final h(x_i)<Y and intermediate remainders <p. Four terms, mass 4.

Sorted gap:
\[
x_{i+1}-x_i-1-g_i=0.
\]
The gap is a nonnegative digit slot. Since x_i,x_(i+1)<p, the equation itself implies 0<=g_i<p and strict increase. The gap is unique. Four terms, mass 4.

Horner uniqueness follows from Euclidean division: given 0<=r_prev,x_i,a_j<p, the quotient is <p and the remainder is unique. The range slack is uniquely B_j-1-r. Public coefficients are pinned and <p.

## 3. Full-field curve bridge

For secp256k1 with a=0,b=7, use:
\[
X=p,\quad O=2p^2,\quad N=4p^2+1,\quad W=769.
\]
For 0<=x,y<p, E=y^2-x^3-7 has |E|<=2p^3. Therefore E+Op lies in [0,4p^3], so the unique curve quotient is <N. Also u=x^2<p^2 and Op=2p^3<2^769.

This requires new L30 theorems with x^2<=p^2 and curve quotient window K=2p^2. The current L30_Final theorem assumes x^2<=p and cannot be reused unchanged.

## 4. Exact counts

Old facts: |Cn n|=18n+12; |Slot n|=24n+23.

New identities:
\[
K_H=(18n+12)+n+2(n+1)(2n+1)=4n^2+25n+14.
\]
At m=24,n=23: 2,705.

New slots:
\[
S_H=(24n+23)+n+3(n+1)(2n+1)+(2n+4)=6n^2+36n+30.
\]
At m=24,n=23: 4,032.

Equivalent m-formulas: K_H=4m^2+17m-7 and S_H=6m^2+24m.

Each new slotList has at most 7 entries, so existing slotList_len<=9 and card_UC_le9<=9 remain usable. New forms have mass 4, preserving the old mass cap 6. Shared coefficient slots occur in at most m Horner identities each.

## 5. Semantics theorem

Define HashGenSet to be sorted, distinct-x tuples satisfying curve membership, h(x)<Y, existing GenericF in sorted order, and target sum R. The integer network assignment should be bijective with HashGenSet because old addition witnesses, gaps, and Horner quotients/remainders/slacks are unique and public inputs are pinned.

## 6. Dependency order

1. Prove bound_curve_fullX.
2. Prove toSol_surj_fullX and card_int_eq_card_generic_fullX.
3. Add HashSlot/HashCn/HashForm and slot-list/mass/card lemmas.
4. Prove integer/field semantics bijection.
5. Build HashEdgeCoreF/shape data; reuse generic modBodyR specification/cost lemmas.
6. Define HashEngVal and HashEngCost.
7. Add one-modulus residue-guided prefix extraction.
8. Benchmark real restricted counter and prove finite cost.

No Lean compilation or count-engine implementation is claimed here.

## 8. Preferred 513-bit modular-residue curve gadget

The 769-bit full-field curve quotient in Section 4 is valid but superseded. Retain the existing addition offset O=2p, N=4p+1, so cOp=2p^2<2^513.

Per point:
- reuse old u as r2=x^2 mod p;
- reuse old qc as q2=floor(x^2/p), with its existing range gate;
- reuse old uEq as x^2-p*q2-r2=0;
- reuse old curve identity as r3+7-ry2-p*q4=0;
- add r2+s2+1-p=0, r2*x-p*q3-r3=0, r3+s3+1-p=0, y^2-p*qy-ry2=0, ry2+sy2+1-p=0.

For secp256k1 p>7, r3+7-ry2 is in [-(p-1),p+6], so if divisible by p it is either 0 or p. The nonnegative q4 slot is therefore uniquely 0 or 1, without a separate range gate.

This adds five forms and eight slots per point. Preferred m=24 totals are **2,825 identities / 4,224 slots / 513-bit slots**. No x^2<=p premise is required. The old curve QEq theorem is replaced by a modular curve witness iff theorem; addition QEq conditions retain their old O,N bounds.

Arithmetic reference artifact: hash_curve_modular_gadget.py. Exhaustive small-field checks are recorded in W_HASH_PD2_MODULAR_CURVE_GADGET.md. Lean integration remains OPEN.


## 9. Correction: complete preferred 513-bit slot and identity types

The type list in Section 1 was incomplete for the preferred modular-residue curve gadget in Section 8: it omitted the **eight new curve slots per point**. The 4,032-slot count in Section 4 belongs to the earlier 769-bit full-field quotient design. It is not the preferred 513-bit design's final count.

For each point i, reuse the old slots:
- old u_i as r2_i = x_i^2 mod p;
- old qc_i as q2_i = floor(x_i^2/p);
- old uEq_i as x_i^2 - p*q2_i - r2_i = 0;
- old curve_i as r3_i + 7 - ry_i - p*q4_i = 0.

Add these eight curve slots:
1. s2_i (slack for r2_i < p);
2. q3_i;
3. r3_i;
4. s3_i (slack for r3_i < p);
5. qy_i;
6. ry_i;
7. sy_i (slack for ry_i < p);
8. q4_i.

Add five curve identities per point:
- r2_i + s2_i + 1 - p = 0;
- r2_i*x_i - p*q3_i - r3_i = 0;
- r3_i + s3_i + 1 - p = 0;
- y_i^2 - p*qy_i - ry_i = 0;
- ry_i + sy_i + 1 - p = 0.

The old uEq and curve identities are **redefined**, not retained in their old form. The nonnegative quotient q4_i is forced to 0 or 1 by the interval for r3_i+7-ry_i, as in Section 8.

The complete finite types for n=m-1 are therefore:
- HashSlot: old Slot n, n gap slots, 8(n+1) modular-curve slots, 3(n+1)(2n+1) Horner slots, 2n+2 coefficient slots, and two public slots Y,p;
- HashCn: old Cn n, n gap identities, 5(n+1) modular-curve identities, and 2(n+1)(2n+1) Horner identities.

Using |Slot n|=24n+23 and |Cn n|=18n+12 gives:
\[
|HashSlot_n|=(24n+23)+n+8(n+1)+3(n+1)(2n+1)+(2n+2)+2
=6n^2+44n+38,
\]
\[
|HashCn_n|=(18n+12)+n+5(n+1)+2(n+1)(2n+1)
=4n^2+30n+19.
\]
At m=24 (n=23), the exact totals are **4,224 slots and 2,825 identities**, matching W_HASH_PD2_SORTED_CLOSURE.md.

The branch now contains the structural Lean module lean/ECDLP/L105_HashSlots.lean with these finite types, embedding functions, and cardinality statements. It is imported by ECDLPArtifact.lean and its two cardinality theorems are listed in Verify.lean. This is a structural layer only; the form semantics, HashEdgeCoreF, HashZc bridge, and engine cost theorem are still open. CI compilation has not yet been run for this branch.

## 10. Exact factor-base construction by small HASH fibers

Instead of constructing one degree-(47Y) product polynomial and factoring it, process each public HASH fiber separately. For t=0,...,Y-1 set
\[
f_t(X)=h(X)-t,\qquad g_t(X)=\gcd(f_t(X),X^p-X).
\]
Compute X^p mod f_t by binary polynomial modular exponentiation, then take the gcd. Since X^p-X is squarefree and is the product of X-x for all x in F_p, g_t is exactly the squarefree product of the roots x with h(x)=t. Its degree is at most 47 and it splits completely over F_p. Factor only these degree-<=47 polynomials, collect their roots, test x^3+7 for quadratic residuosity, and lift each surviving x to the canonical y representative.

The production-oriented Sage/FLINT script is research/hash_factor_base_roots.sage. It also samples and saves 48 uniform field coefficients using a 32-byte seed and SHAKE-256 rejection sampling, so the public HASH can be reproduced. The factor-base cap defaults to Y, which is required for the 14-bit index and 361-prefix-query envelope; hashes exceeding the cap are rejected and resampled.

The independent pure-Python small-field referee is research/test_hash_factor_base_roots.py. It checked 50 random cases over p in {11,13,17,101,139}, with polynomial degree up to 47: all 871 returned HASH roots matched direct evaluation, and all 438 lifted curve points matched direct curve testing. The test-only root extraction scans the small field; the Sage production script factors each small gcd. No secp256k1 timing is claimed.


## 11. Explicit Lean form layer

The branch now contains lean/ECDLP/L105_HashForms.lean. It defines the actual quadratic term lists for:
- strict sorted gaps x_(i+1)-x_i-1-gap_i=0;
- the two Horner equations per point/step, with j indexing coefficient a_j from high to low: the top step j=2n uses a_(2n+1) as its previous remainder, all other steps use r_(i,j+1), and the final remainder j=0 is bounded by Y while j>0 remainders are bounded by p;
- the five extra modular-curve equations;
- replacement modular versions of the old uEq and curve equations;
- all other legacy identities lifted without changing coefficients.

The module proves:
- lifting a legacy form preserves its mass;
- each explicit support list has length at most 9;
- every term endpoint is contained in the support list;
- the used-slot set of every HASH form has cardinality at most 9;
- every HASH form has mass at most 6.

These are the exact local bounds needed by the existing L63 EdgeCore compiler. The module is imported by ECDLPArtifact.lean, and Verify.lean audits hashForm_mass_le, hashUsedS_sub and hashCard_usedS_le9. The branch CI has not yet been run.

## 12. Dimension-padding candidate for reusing the generic EdgeCore shape

At m=24 (n=23), the corrected HASH types are close to the old L63 types at r=176:
- |HashSlot_23|=4,224; |Slot_176|=24*176+23=4,247, a difference of 23;
- |HashCn_23|=2,825; |Cn_176|=18*176+12=3,180, a difference of 355.

Define padded finite types HashSlotPad = HashSlot_23 ⊕ Fin 23 and HashCnPad = HashCn_23 ⊕ Fin 355. Their cardinalities exactly match Slot_176 and Cn_176. The Lean module lean/ECDLP/L105_HashPad.lean proves both cardinality equalities and is imported into ECDLPArtifact/Verify.

A count-preserving padding is available at the form level:
- use 23 of the 355 extra identities to pin each added slot z_j by z_j * one = 0;
- make the remaining 332 identities empty zero forms;
- transport the padded finite types to Slot_176 and Cn_176 by fixed finite equivalences.

The added pin forms have mass 1 and support 2; empty forms have mass/support 0. Thus the local mass<=6 and support<=9 bounds are preserved. This gives an exact dimension match to the generic L63 EdgeCore shape at r=176 and may let the existing frame/cluster compiler be reused rather than proving a wholly new network-size theorem.

This is a **reuse candidate, not yet an engine integration proof**. Still required: construct and freeze explicit finite equivalences, prove the padded form family is transported without changing satisfying-assignment counts, construct the HASH-specific PEx/input frame and value bridge, and show the existing EdgeCoreF/ShapeDataF hypotheses apply to this custom family. The generic engine's finite exponent/cost remains far above any certified 2^25.18 break-even until a separate restricted-counter optimization is proved.


## 13. Finite-cost stop: generic EdgeCore/L104 is not the practical restricted counter

The exact L65 EdgeReq requires 2^Pb(r,G,n) <= V, with
\[
Pb=Ub/G+Wm,\qquad Wm=20,532(r+1)Xs(n)^3,\quad Xs(n)\ge1.
\]
Thus Pb>=20,532(r+1). For the actual m=24 input, r=23 gives Pb>=492,768, so V>=2^492768. For the padded r=176 shape, Pb>=3,634,164, so V>=2^3634164.

L104_Engine.engCost_longHF has the certificate
\[
CmdCost\le c(V+1)^{4808},\qquad c=200(4\cdot4096^{200})^4,
\]
with log2(c) approximately 9,615.64. Combining with the required V gives certificate exponents at least 2,369,228,544 for r=23 and 17,473,060,512 for r=176, plus log2(c). Even the formal DB=100 analogue is far above the 2^25.18 per-index-query break-even target.

This is not a lower bound on all implementations of the HASH counter. It establishes that the existing generic EdgeReq/L104 cost certificate cannot certify a practical speedup. Decision: retain L105 HashSlots/HashForms for correctness and semantic proofs, retain padding as a possible formal frame-lemma reuse route, but **PAUSE the generic L65/L104 backend as the practical restricted counter**. The main line must now build a HASH-specific counter with its own finite operation and memory analysis. See research/W_HASH_PD2_GENERIC_ENGINE_FINITE_COST_STOP_2026-11-29.md.
