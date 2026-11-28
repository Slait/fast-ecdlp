# W-HASH-PD2 — implementation step: one-axis relation collector and per-fiber HASH base

Date: 2026-11-29

Status: toy algebra PASS; small-field HASH-root identity PASS; structural Lean types committed but not CI-compiled; production restricted counter still OPEN. No secp256k1 speedup is claimed.

## 1. One-axis shared-small-diagonal derivation

Let G generate a prime-order group of order n, and let factor-base points satisfy F_j=[ell_j]G. Fix a public target-only decomposition oracle. Choose one shared scalar c uniformly from a set S of L distinct residues, and choose independent uniform a_i in F_n. For each i query the oracle on

R_i=[a_i]G+[c]F_i.

If the oracle returns a signed decomposition R_i=sum_j b_ij F_j, then

sum_j b_ij ell_j = a_i + c ell_i (mod n),

so with B_0=(b_ij),

(B_0-cI) ell = a.

For every fixed c, a_i -> R_i is a bijection of the group. Thus the vector of targets is uniform and independent of c. A target-only oracle with independent coins produces B_0 independently of c, including after conditioning on accepted rows and retries.

For fixed B_0, det(B_0-zI) is a polynomial of degree exactly g with leading coefficient (-1)^g. Therefore

Pr[det(B_0-cI)=0 | B_0] <= g/L.

If g<=Y and L=16Y<n, rank failure is <=1/16; c needs only 18 bits for Y=10,821. The new system solves the g factor-base logarithms directly. One final target-only query on R_0=[a_0]G+Q_A returns b_0 and gives

k_A = b_0 dot ell - a_0 (mod n).

Range-check 0<=k_A<W and independently verify [A+k_A]G=Q. The matrix has at most m+1 nonzeros per row (m signed witness entries plus the diagonal shift).

Relative to the earlier two-axis training row [a_i]G+[v_i]Q_A+[c]F_i, this removes one full-width variable-base scalar multiplication per training row; [c]F_i uses a short scalar. It does not reduce the number of accepted decompositions or the current target-probe bound.

## 2. Toy implementation and verification

Committed reference implementation: research/toy_w_hash_one_axis_shared_c.py.

Curve: E/F_163, y^2=x^3+7, prime subgroup order 139, generator (2,34), one-sided factor base size g=9, deterministic target-only pair-decomposition oracle support 34/139.

Reproduced results:
- 2,000 random target logs: 1,960 recovered in one batch; 40 singular batches retried; zero wrong factor-base logs; zero wrong target logs.
- Exhaustive check: all 139 possible target logarithms recovered; at most one singular retry.
- Interval wrapper A=40, W=32: 500/500 random interval secrets recovered, all final [A+x]G=Q checks passed.
- For every c in the 138-element toy tag set, the accepted witness-output histogram was identical; this verifies the target-only transcript distribution is c-independent in the toy model.
- Across 100 sampled witness matrices, the largest observed number of roots of det(B_0-zI) on the tag set was 6, below g=9. The universal <=g root bound is the degree argument, not the sample.

The toy oracle is a brute-force lookup table and does not test the production restricted counter.

## 3. HASH factor-base construction: per-fiber roots

For a public polynomial h(X) of degree <=47 and Y<p, do not build and factor one degree-(47Y) product. For each t=0,...,Y-1 compute

f_t(X)=h(X)-t,
g_t(X)=gcd(f_t(X), X^p-X).

Compute X^p mod f_t by binary polynomial modular exponentiation. Because X^p-X is squarefree and is the product of X-x for every x in F_p, g_t is exactly the squarefree product of all roots x with h(x)=t. Its degree is <=47 and it splits completely over F_p. Factor each small g_t, collect and sort x, test x^3+7 for quadratic residuosity, and lift to the canonical y representative.

This is a more implementation-friendly form of the same exact root-polynomial identity: all factorizations are bounded by degree 47 rather than one degree-508,587 polynomial.

Committed production-oriented Sage/FLINT script: research/hash_factor_base_roots.sage. It:
- samples 48 uniform coefficients from a 32-byte seed using SHAKE-256 plus rejection sampling;
- stores the seed and public coefficients in a reproducible JSON config;
- computes the per-fiber modular gcds and extracts their linear roots;
- builds the canonical one-point-per-x factor base;
- rejects a factor base larger than Y by default, preserving the 14-bit index / 361-prefix-call envelope.

The Sage script has not yet been run on secp256k1 in this environment.

Independent pure-Python referee: research/test_hash_factor_base_roots.py. It uses direct scanning only for small test fields. Across 50 random cases over p in {11,13,17,101,139}, with polynomial degree up to 47:
- all 871 computed HASH roots matched direct h(x)<Y evaluation;
- all 438 curve lifts matched direct y^2=x^3+7 testing;
- no duplicate x roots appeared across distinct fibers.

## 4. Lean structural correction

The first draft of W_HASH_PD2_HASHEDGECORE_SCHEMA.md omitted eight modular-curve slots per point. The corrected preferred 513-bit types have

| Object | Exact count at n=m-1 |
|---|---:|
| HashSlot | 6n^2 + 44n + 38 |
| HashCn | 4n^2 + 30n + 19 |
| HashSlot at m=24 (n=23) | 4,224 |
| HashCn at m=24 (n=23) | 2,825 |

The eight slots are s2,q3,r3,s3,qy,ry,sy,q4. The five additional curve identities are r2 range, r2*x multiplication, r3 range, y^2 quotient, and ry range. Existing uEq and curve forms are replaced by the modular residue equations. The previous 4,032-slot total belongs to the superseded 769-bit full-field quotient design.

Added lean/ECDLP/L105_HashSlots.lean with the finite type aliases, embeddings, and exact cardinality theorems. Added it to ECDLPArtifact.lean and added its cardinality theorems to Verify.lean. This is only the type/cardinality layer: no HashForm semantics, HashEdgeCoreF, HashZc, or engine-value bridge has been completed. The branch's Lean CI has not yet been run.

## 5. Competitiveness remains the governing gate

The current m=24 record still has 3.27e10=2^34.93 target-oracle attempts. For W=2^140, the 361-index-query route still requires an average restricted count call below 2^25.18 group-operation equivalents, before setup, table construction, matrix solve, memory traffic, retries and final verification. The new one-axis construction reduces scalar-generation cost but does not change that count.

For W=2^67, the current attempt cap already exceeds the stated BSGS reference 2^32.104. A new interval-sensitive coverage bound is still required.

The existing EdgeCore engine theorem has exponent 4,808 with unspecified constants. It is not a finite certificate below 2^25.18 and cannot be presented as a practical speedup.

## 6. Next implementation gates

1. Run branch CI for L105_HashSlots and fix any elaboration/cardinality issues.
2. Add HashForms: explicit form lists for sorted gaps, Horner recurrence/range, and the five modular curve constraints; prove mass<=6 and at most nine slots per identity.
3. Prove the integer/field semantics bijection for the HASH polynomial and modular curve witness.
4. Build HashEdgeCoreF and prove its frame, representation, cluster, node, total-weight and expression-bound obligations.
5. Extend the input/frame and value bridge to HashZc/HashEdgeNetValueF, including all 48 coefficients and Y in the input-length accounting.
6. Implement the persistent factor-base index table and a real restricted count backend. The recursive DFS toy remains only a reference.
7. Obtain a finite measured/proved per-query cost and compare end-to-end against optimized BSGS/Kangaroo.

No completed algorithm or practical speedup is claimed.


## 7. Lean form layer added after the initial implementation report

Added lean/ECDLP/L105_HashForms.lean and imported it into ECDLPArtifact.lean. It defines explicit quadratic term lists for sorted gaps, the degree-47 Horner recurrence/range, five modular curve equations, and the two replaced legacy identities (uEq and curve). Horner indices follow the schema: j=2n is the top step using a_(2n+1); subsequent steps use r_(j+1); j=0 is the final remainder and is bounded by Y, while intermediate remainders are bounded by p.

The Lean layer proves:
- legacy form lifting preserves mass;
- explicit support-list length <=9;
- every term endpoint is covered by the listed support;
- used-slot cardinality <=9;
- each HASH form mass <=6.

Verify.lean now lists axioms for hashForm_mass_le, hashUsedS_sub, and hashCard_usedS_le9. This closes the local form/support budget needed by the generic EdgeCore compiler, subject to actual CI compilation. The module has not yet been compiled in the branch CI.

## 8. New dimension-padding connection to generic L63 EdgeCore

At m=24:
- HashSlot_23 has 4,224 elements; old Slot_176 has 4,247, difference 23.
- HashCn_23 has 2,825 identities; old Cn_176 has 3,180, difference 355.

Added lean/ECDLP/L105_HashPad.lean proving exact cardinality equalities for HashSlot_23⊕Fin23 and HashCn_23⊕Fin355 against Slot_176 and Cn_176.

Candidate count-preserving padding:
- 23 extra identities pin the 23 extra slots to zero using one unary form z_j*one=0 each;
- 332 remaining identities are empty zero forms.
These additions preserve mass<=6 and support<=9. If fixed finite equivalences and the custom HASH PEx/frame/value bridge can be built, this may permit reuse of the generic L63 EdgeCore shape at r=176 instead of proving an unrelated network-size theorem.

This is not yet a constructed EdgeCoreF or a proof that the generic frame compiler accepts the transported Hash family. It is an exact dimension match and a concrete next route for the integration.
