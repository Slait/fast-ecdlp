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
