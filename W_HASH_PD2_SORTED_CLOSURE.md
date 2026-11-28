# W-HASH-PD2 — Sorted EdgeCore semantic closure and full-field correction

Date: 2026-11-29  
Status: paper-level coverage transfer derived; toy checks PASS; Lean/network/count-engine implementation still OPEN.

## 1. Correct semantics

The reopened source \`lean/ECDLP/L30_Count.lean\` defines \`GenSet\` as ordered generic tuples. Its sequential \`GenericF\` predicate does not impose global pairwise-distinct x-coordinates; a non-adjacent repeated x can be legal.

The W-HASH-PD2 second-moment family \`U\`, however, is the pairwise-distinct-x subfamily. Sorted EdgeCore is therefore a canonical representation of a coverage-sufficient subfamily, not an extensional replacement for all of \`GenSet\`.

For a set \`S\` of \`m\` distinct-x nonzero points, define \`StrongGeneric(S)\` to mean every one of its \`m!\` orders satisfies the existing sequential Generic predicate. If this holds, the increasing-x ordering is generic.

## 2. Strong-genericity bound

For iid uniform nonzero points in a prime-order group of order \`n\`, the sum \`S_k\` of \`k\` independent nonzero points has maximum atom at most \`1/(n-1)\`: for convolution with a uniform nonzero point,
\`Pr[S_(k+1)=g]=(1-Pr[S_k=g])/(n-1)\`.

Therefore:
- \`Pr[S_k=O] <= 1/(n-1)\`;
- for fixed nonzero \`S_k\`, at most two nonzero points share its x-coordinate, so \`Pr[x(S_k)=x(P_(k+1))] <= 2/(n-1)\`;
- a fixed order fails at most \`3(m-1)/(n-1)\`;
- \`Pr[all x distinct] >= 1-m(m-1)/(n-1)\`.

Union-bound over all \`m!\` orders and condition on distinct x:
\[
\epsilon_{strong}\le
\frac{3(m-1)m!}{(n-1)(1-m(m-1)/(n-1))}.
\]

For secp256k1, \`m=24\`:
\[
\epsilon_{strong}<3.698\cdot10^{-52}<2^{-170.85}.
\]

The HASH polynomial has degree 47 and 48 independent uniform coefficients. Its evaluation map on any 24 distinct x values has rank 24, so hash selection \`h(x_i)<Y\` is independent of the point tuple.

With \`Y=10,821\` and prior good-hash probability \`q>=0.2761701897\`, the expected bad-tuple count per uniform target is bounded by:
\[
\epsilon_{strong}Y^{24}/(nq)<2^{-103.36}.
\]

If the prior \`c0=6.38403577e-6\` coverage theorem applies to the ordered distinct-x generic family under the same good-hash measure, sorted coverage is at least \`c0-2^-103.36\`. This closes the sorted-order coverage transfer at paper level, conditional on that exact prior theorem. It does not assert equality with full ordered GenSet.

## 3. Sorted gaps

For sorted x values add one nonnegative gap slot \`d_i\` and identity:
\[
x_{i+1}-x_i-1-d_i=0.
\]
Because x values are already in \`[0,p)\` and the gap is a natural digit slot, the equation itself forces \`0<=d_i<p\`. The gap is unique; no separate range gate is needed. Add dedicated \`Slot.gap\` / \`Cn.gap\` constructors, not \`Var.gap\`, to avoid a redundant range-slack slot.

## 4. Full-field curve bridge

Existing \`L30_Final\` assumes \`x<X\` and \`x^2<=p\`. HASH factor-base x ranges over all of \`F_p\`. For secp256k1 use:
\[
X=p,\quad O=2p^2,\quad N=4p^2+1.
\]
For \`0<=x,y<p\`, \`E=y^2-x^3-7\` satisfies \`|E|<=2p^3\`. Thus \`E+Op=E+2p^3\` is in \`[0,4p^3]\`, so the unique curve quotient is in \`[0,4p^2]\` and is less than \`N\`. Also \`u=x^2<p^2\`. Since \`2p^3<2^769\`, 769-bit slots suffice. Existing addition quotient bounds remain valid with larger \`O,N\`.

This requires a generalized Lean \`toSol_surj\` / \`card_int_eq_card_generic\` bridge with \`x^2<=p^2\` and curve quotient window \`K=2p^2\`. The current theorem with \`x^2<=p\` cannot be reused unchanged.

## 5. m=24 exact structural accounting

Source facts from \`L63_Count\`:
- existing identities: \`18m-6 = 426\`;
- existing source slots: \`24m-1 = 575\`.

Hash polynomial: degree 47, 48 coefficients, 24 points, 47 Horner steps per point. Each step has one recurrence identity and one remainder-range identity, with three auxiliary slots (remainder, quotient, slack). The last remainder uses bound \`Y\`; intermediate remainders use bound \`p\`.

| Component | Identities | New source slots |
|---|---:|---:|
| Existing edge core | 426 | 575 |
| Sorted gaps | 23 | 23 |
| Horner recurrence + range | 2,256 | 3,384 |
| Public hash inputs (48 coeffs, Y, explicit p) | 0 | 50 |
| **Total** | **2,705** | **4,032** |

This is exact structural accounting, not compiled Lean or measured engine cost. New forms have mass at most 4; existing maximum mass bound remains 6.

## 6. Prefix-query count and index interface

Full x-bit strings require \`24*(256+1)=6,168\` bit decisions plus initial nonempty query: **6,169 count calls**.

If a persistent factor-base table is introduced and the witness is encoded by increasing x-seed indices plus one sign bit per point:
- observed sample: 5,416 x-seeds, 13-bit index, 336 output bits, **337 calls** including initial;
- conservative good-hash envelope: at most 10,821 x-seeds, 14-bit index, 360 output bits, **361 calls** including initial.

The 337/361 figures require a new index-to-point lookup interface and persistent factor-base table. Neither is implemented in the current Lean network. They are not achieved query counts.

At the prior \`2^140\` accounting, reducing 6,169 calls to 337/361 would raise the necessary per-count-call ceiling from \`2^21.08\` to about \`2^25.28\` / \`2^25.18\` BSGS group-operation equivalents. This remains a break-even ceiling, not a measured cost.

## 7. Reproducible checks

Artifact: \`sorted_edgecore_closure.py\`.

Checks:
- exact secp256k1 epsilon and bad-target bounds;
- full-field curve integer bounds;
- exhaustive Horner quotient/remainder uniqueness: 27,962 cases over small primes;
- exhaustive sorted-gap reconstruction: 126 four-subsets of a 9-element range;
- exact toy enumeration on \`E/F_101: y^2=x^3+2x+3\`, \`m=4\`: 36,240 ordered generic tuples, 1,532 canonical sorted generic sets, 1,326 sets generic in all 24 orders; all three families cover the same 95 toy targets.

These are reference checks; the large-field probability bound is the mathematical argument above, not an extrapolation from the toy curve.

## 8. Remaining blockers

1. Formalize the StrongGeneric transfer and \`c0-2^-103.36\` coverage inequality in Lean.
2. Generalize the full-field \`L30/L44\` integer bridge.
3. Implement HashEdgeCore forms and prove exact count semantics (including unique Horner quotients/slacks and gap bijection).
4. Implement persistent factor-base index lookup if 337/361-query extraction is desired.
5. Implement and benchmark a real restricted counter / one-modulus residue oracle. The toy DP and precomputed-witness tests do not qualify.
6. Prove a finite per-query cost below the revised \`2^25.18\`–\`2^25.28\` necessary ceiling (or \`2^21.08\` without index lookup), including setup, retries, and matrix costs.

Until items 3–6 close, no \`2^140\` finite speedup or completed ECDLP solver is claimed.