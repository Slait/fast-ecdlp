# W-HASH-PD2 — Sorted EdgeCore semantic closure and full-field correction

Date: 2026-11-29  
Status: paper-level coverage transfer derived; toy checks PASS; Lean/network/count-engine implementation still OPEN.

## 1. Correct semantics

The reopened source `lean/ECDLP/L30_Count.lean` defines `GenSet` as ordered generic tuples. Its sequential `GenericF` predicate does not impose global pairwise-distinct x-coordinates; a non-adjacent repeated x can be legal.

The W-HASH-PD2 second-moment family `U`, however, is the pairwise-distinct-x subfamily. Sorted EdgeCore is therefore a canonical representation of a coverage-sufficient subfamily, not an extensional replacement for all of `GenSet`.

For a set `S` of `m` distinct-x nonzero points, define `StrongGeneric(S)` to mean every one of its `m!` orders satisfies the existing sequential Generic predicate. If this holds, the increasing-x ordering is generic.

## 2. Strong-genericity bound

For iid uniform nonzero points in a prime-order group of order `n`, the sum `S_k` of `k` independent nonzero points has maximum atom at most `1/(n-1)`: for convolution with a uniform nonzero point,
`Pr[S_(k+1)=g]=(1-Pr[S_k=g])/(n-1)`.

Therefore:
- `Pr[S_k=O] <= 1/(n-1)`;
- for fixed nonzero `S_k`, at most two nonzero points share its x-coordinate, so `Pr[x(S_k)=x(P_(k+1))] <= 2/(n-1)`;
- a fixed order fails at most `3(m-1)/(n-1)`;
- `Pr[all x distinct] >= 1-m(m-1)/(n-1)`.

Union-bound over all `m!` orders and condition on distinct x:
\[
\epsilon_{strong}\le
\frac{3(m-1)m!}{(n-1)(1-m(m-1)/(n-1))}.
\]

For secp256k1, `m=24`:
\[
\epsilon_{strong}<3.698\cdot10^{-52}<2^{-170.85}.
\]

The HASH polynomial has degree 47 and 48 independent uniform coefficients. Its evaluation map on any 24 distinct x values has rank 24, so hash selection `h(x_i)<Y` is independent of the point tuple.

With `Y=10,821` and prior good-hash probability `q>=0.2761701897`, the expected bad-tuple count per uniform target is bounded by:
\[
\epsilon_{strong}Y^{24}/(nq)<2^{-103.36}.
\]

If the prior `c0=6.38403577e-6` coverage theorem applies to the ordered distinct-x generic family under the same good-hash measure, sorted coverage is at least `c0-2^-103.36`. This closes the sorted-order coverage transfer at paper level, conditional on that exact prior theorem. It does not assert equality with full ordered GenSet.

## 3. Sorted gaps

For sorted x values add one nonnegative gap slot `d_i` and identity:
\[
x_{i+1}-x_i-1-d_i=0.
\]
Because x values are already in `[0,p)` and the gap is a natural digit slot, the equation itself forces `0<=d_i<p`. The gap is unique; no separate range gate is needed. Add dedicated `Slot.gap` / `Cn.gap` constructors, not `Var.gap`, to avoid a redundant range-slack slot.

## 4. Legacy full-field curve bridge (superseded by Section 9)

Existing `L30_Final` assumes `x<X` and `x^2<=p`. HASH factor-base x ranges over all of `F_p`. For secp256k1 use:
\[
X=p,\quad O=2p^2,\quad N=4p^2+1.
\]
For `0<=x,y<p`, `E=y^2-x^3-7` satisfies `|E|<=2p^3`. Thus `E+Op=E+2p^3` is in `[0,4p^3]`, so the unique curve quotient is in `[0,4p^2]` and is less than `N`. Also `u=x^2<p^2`. Since `2p^3<2^769`, 769-bit slots suffice. Existing addition quotient bounds remain valid with larger `O,N`.

This requires a generalized Lean `toSol_surj` / `card_int_eq_card_generic` bridge with `x^2<=p^2` and curve quotient window `K=2p^2`. The current theorem with `x^2<=p` cannot be reused unchanged.

## 5. Legacy m=24 structural accounting (769-bit variant; superseded by Section 9)

Source facts from `L63_Count`:
- existing identities: `18m-6 = 426`;
- existing source slots: `24m-1 = 575`.

Hash polynomial: degree 47, 48 coefficients, 24 points, 47 Horner steps per point. Each step has one recurrence identity and one remainder-range identity, with three auxiliary slots (remainder, quotient, slack). The last remainder uses bound `Y`; intermediate remainders use bound `p`.

| Component | Identities | New source slots |
|---|---:|---:|
| Existing edge core | 426 | 575 |
| Sorted gaps | 23 | 23 |
| Horner recurrence + range | 2,256 | 3,384 |
| Public hash inputs (48 coeffs, Y, explicit p) | 0 | 50 |
| **Total** | **2,705** | **4,032** |

This is exact structural accounting for the legacy 769-bit curve variant, not compiled Lean or measured engine cost. The preferred modular-residue curve gadget is in Section 9.

## 6. Prefix-query count and index interface

Full x-bit strings require `24*(256+1)=6,168` bit decisions plus initial nonempty query: **6,169 count calls**.

If a persistent factor-base table is introduced and the witness is encoded by increasing x-seed indices plus one sign bit per point:
- observed sample: 5,416 x-seeds, 13-bit index, 336 output bits, **337 calls** including initial;
- conservative good-hash envelope: at most 10,821 x-seeds, 14-bit index, 360 output bits, **361 calls** including initial.

The 337/361 figures require a new index-to-point lookup interface and persistent factor-base table. Neither is implemented in the current Lean network. They are not achieved query counts.

At the prior `2^140` accounting, reducing 6,169 calls to 337/361 would raise the necessary per-count-call ceiling from `2^21.08` to about `2^25.28` / `2^25.18` BSGS group-operation equivalents. This remains a break-even ceiling, not a measured cost.

## 7. Reproducible checks

Artifact: `sorted_edgecore_closure.py`.

Checks:
- exact secp256k1 epsilon and bad-target bounds;
- full-field curve integer bounds;
- exhaustive Horner quotient/remainder uniqueness: 27,962 cases over small primes;
- exhaustive sorted-gap reconstruction: 126 four-subsets of a 9-element range;
- exact toy enumeration on `E/F_101: y^2=x^3+2x+3`, `m=4`: 36,240 ordered generic tuples, 1,532 canonical sorted generic sets, 1,326 sets generic in all 24 orders; all three families cover the same 95 toy targets.

These are reference checks; the large-field probability bound is the mathematical argument above, not an extrapolation from the toy curve.

## 8. Remaining blockers

1. Formalize the StrongGeneric transfer and `c0-2^-103.36` coverage inequality in Lean.
2. Prove the modular HashCurve integer/field bridge using unique q2/q3/qy remainders; the old curve QEq bridge is not reused.
3. Implement HashEdgeCore forms and prove exact count semantics (including unique Horner quotients/slacks and gap bijection).
4. Implement persistent factor-base index lookup if 337/361-query extraction is desired.
5. Implement and benchmark a real restricted counter / one-modulus residue oracle. The toy DP and precomputed-witness tests do not qualify.
6. Prove a finite per-query cost below the revised `2^25.18`–`2^25.28` necessary ceiling (or `2^21.08` without index lookup), including setup, retries, and matrix costs.

Until items 3–6 close, no `2^140` finite speedup or completed ECDLP solver is claimed.

## 9. Preferred full-field curve gadget: modular residues (513-bit slots)

The 769-bit curve quotient in Section 4 is valid but unnecessarily wide. The preferred secp256k1 gadget uses modular residues and retains the existing addition offset O=2p, N=4p+1.

Per point, reuse old u as r2=x^2 mod p and old qc as q2=floor(x^2/p). Reuse old uEq as x^2-p*q2-r2=0. Add:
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

The three quotient/remainder pairs are unique Euclidean divisions; the three slacks are uniquely p-1-r. The old qc range gate bounds q2 (<p) by N and its slack remains unique.

This adds five identities and eight slots per point. For m=24:
- curve gadget: +120 forms, +192 slots;
- sorted gaps: +23 forms, +23 slots;
- Horner: +2,256 forms, +3,384 slots;
- public hash inputs: +50 slots.

Preferred totals: **2,825 identities / 4,224 source slots / 513-bit slots**. Use O=2p,N=4p+1, so cOp=2p^2<2^513. All new remainders, quotients, gaps and Horner values are below p. No x^2<=p assumption is needed.

The old curve QEq and old L30 curve-surjectivity theorem are replaced by this modular residue witness. The addition QEq conditions retain the old hO/hN bounds. The full HashCurve semantics bijection still needs a new Lean proof.

Reference artifact: hash_curve_modular_gadget.py (committed in this branch). It exhaustively checks every (x,y) pair on y^2=x^3+7 over p=11,13,17,101; the witness exists iff the curve equation holds and all auxiliary values are unique/in range.

## 10. Recursive index-counter toy

sorted_edgecore_index_counter_toy.py (committed in this branch) improves on the earlier precomputed-witness toy. Every prefix query reruns a recursive DFS over the factor-base table, enforcing increasing indices, sign choices, generic addition, and target sum. It uses 9 x-seeds, 4-bit indices, one sign bit per point, and a fixed toy modulus q=2027:
- 20 witness bits;
- 21 count calls including the initial root query;
- 95/95 covered toy targets recovered;
- zero incorrect witnesses.

This validates the recursive-counter / one-modulus index-bisection interface only. It remains a tiny brute-force toy with literal in-memory lookup, not the production HASH-COUNT engine.
