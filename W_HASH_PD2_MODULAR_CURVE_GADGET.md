# W-HASH-PD2 — Preferred 513-bit modular curve gadget

Date: 2026-11-29
Status: exhaustive small-field arithmetic PASS; Lean integration OPEN.

The earlier full-field curve quotient with O=2p^2,N=4p^2+1 needed 769-bit slots. It is valid but unnecessarily large. The preferred design computes modular residues and uses 513-bit slots while retaining the existing addition offset O=2p,N=4p+1.

For each point, reuse old u as r2=x^2 mod p and old qc as q2=floor(x^2/p). Reuse old uEq as x^2-p*q2-r2=0. Add:
- r2+s2+1-p=0;
- r2*x-p*q3-r3=0;
- r3+s3+1-p=0;
- y^2-p*qy-ry=0;
- ry+sy+1-p=0.

Reuse the old curve identity as:
\[
r_3+7-r_y-pq_4=0.
\]
Since r3,ry are in [0,p), r3+7-ry lies in [-(p-1),p+6]. For secp256k1 p>7, the only multiples of p in this interval are 0 and p. Thus the nonnegative q4 slot is forced to 0 or 1 and is unique; it needs no separate range gate.

All quotient/remainder pairs are unique Euclidean divisions; all slacks are uniquely p-1-r. The old qc range gate bounds q2 (<p) by N and its existing slack remains unique.

The curve gadget has seven forms per point. It adds five identities and eight slots per point. For m=24:
- curve gadget: +120 forms, +192 slots;
- sorted gaps: +23 forms, +23 slots;
- Horner: +2,256 forms, +3,384 slots;
- public hash inputs: +50 slots.

Preferred totals: **2,825 identities / 4,224 source slots / 513-bit slots**.

Use O=2p,N=4p+1, so the old addition QEq conditions hO:2p<=O and hN:O+2p<N remain valid. The largest old constant cOp=2p^2<2^513 because p<2^256. All new remainders, quotients, gaps, and Horner values are below p. No x^2<=p assumption is needed.

The old curve QEq and old L30 curve-surjectivity theorem are replaced by the modular residue witness. The full HashCurve integer/field bijection still needs a new Lean proof.

Reference artifact: hash_curve_modular_gadget.py. Exhaustively checks all (x,y) pairs on y^2=x^3+7 over p=11,13,17,101: modular witness exists iff the curve equation holds, and every quotient/remainder/slack is unique and in range. This is not Lean compilation.

Remaining:
1. Add the eight new per-point slots and five new identities to source types.
2. Prove modular curve witness iff curve membership in Lean.
3. Prove the full HashEdgeCore assignment bijection.
4. Integrate the family with EdgeCoreF/modBodyR and define HashEngVal/HashEngCost.
5. Build and benchmark the real restricted counter.