# W-HASH Cycle 5 — interval endpoints and an exact Kummer membership counter

Date: 2026-11-30
Branch: w-hash-pd2-sorted-closure
Status: **exact endpoint counter PASS on toy curve; no sublinear key recovery; no production solver change.**

## 1. Question

Given a prime-order subgroup \(\langle G\rangle\) and a promised interval ECDLP instance
\[
Q=[k]G,\qquad a\le k\le b,\qquad W=b-a+1,
\]
can the known endpoints \(a,b\) be combined into a counter that avoids enumerating all \(W\) scalar candidates?

This cycle isolates what the endpoints determine algebraically, tests an exact interval polynomial on a small curve, and checks whether the order-three CM action supplies any further reduction on secp256k1.

## 2. Endpoint identities

Normalize the interval:
\[
R=Q-[a]G=[d]G,\qquad 0\le d<W.
\]
The endpoint difference is known:
\[
[b]G-[a]G=[W-1]G.
\]
The endpoint sum gives the centered point
\[
T=[2]Q-[a+b]G=[2d-(W-1)]G.
\]
Writing \(v=2d-(W-1)\), we have
\[
|v|\le W-1,\qquad v\equiv W-1\pmod2.
\]
The first group moment is also known without enumerating the interval:
\[
\sum_{j=a}^{b}[j]G
=\left[\frac{W(a+b)}2\right]G,
\]
where division by 2 is modulo the odd subgroup order.

These identities are exact, but the first moment alone does not identify the unknown scalar.

## 3. Exact endpoint-derived Kummer polynomial

Let
\[
J_W=\{j:0\le j\le W-1,\ j\equiv W-1\pmod2\},
\qquad r=|J_W|=\lceil W/2\rceil.
\]
On the Kummer line \(E/\{\pm1\}\), use projective coordinate
\[
\kappa(P)=(x(P):1)\quad(P\ne O),\qquad \kappa(O)=(1:0).
\]
Define
\[
\boxed{
\Pi_W(X,Z)=
Z^{\epsilon_W}
\prod_{\substack{j\in J_W\\j>0}}
\bigl(X-x([j]G)Z\bigr),
}
\]
where \(\epsilon_W=1\) exactly when \(W\) is odd (then \(0\in J_W\)).

Then for every \(Q=[k]G\), \(0\le k<n\),
\[
\boxed{
\Pi_W\!\left(\kappa([2]Q-[a+b]G)\right)=0
\iff a\le k\le b.
}
\]

Proof:
- If \(k\in[a,b]\), then \(v=2k-a-b\) has the prescribed parity and \(|v|\le W-1\). Thus \(|v|\in J_W\), and \(x([v]G)=x([|v|]G)\), so one factor vanishes. If \(v=0\), the projective \(Z\)-factor vanishes at \(O\).
- Conversely, a vanishing factor gives \(x([v]G)=x([j]G)\), hence \([v]G=\pm[j]G\). Since the subgroup order is odd, 2 is invertible, and the corresponding scalar is
\[
k\equiv (a+b\pm j)/2\pmod n.
\]
For \(j\in J_W\), these are exactly the two reflected integers in \([a,b]\).

Thus the endpoints give an **exact interval-membership polynomial of degree \(r=\lceil W/2\rceil\)**.

### Critical distinction: membership is not decoding

For a promised interval instance, this polynomial evaluates to zero by construction. It does not say which factor vanished and does not output \(k\).

To recover \(k\), one must identify the root \(x([j]G)\), then recover the sign of \(v\). A direct lookup table has \(r\) entries. Constructing the polynomial also requires generating those \(r\) roots.

The exact counter therefore verifies interval membership, but it is not yet a key-recovery algorithm.

## 4. Small-curve experiment

Curve:
\[
E/\mathbb F_{163}: y^2=x^3+7,\qquad \#E(\mathbb F_{163})=139,
\]
with generator \(G=(2,34)\). The CM parameters are \(\zeta=58\), \(\lambda=96\pmod{139}\).

For each interval, the polynomial was built from the roots \(x([j]G)\), and then evaluated against **all 139 subgroup scalars**, including values outside the interval. The test also recovered every planted key from the half-size Kummer lookup table.

| Interval | Width \(W\) | Polynomial degree | Lookup entries | All 139 classified |
|---|---:|---:|---:|---|
| [0,20] | 21 | 11 | 11 | PASS |
| [17,56] | 40 | 20 | 20 | PASS |
| [50,99] | 50 | 25 | 25 | PASS |
| [100,128] | 29 | 15 | 15 | PASS |
| [5,14] | 10 | 5 | 5 | PASS |

All endpoint-difference and first-moment identities passed. Every interval key was recovered using the Kummer lookup plus the sign of the full point \(T\).

This confirms the exact factor-two quotient. It does not show a sublinear algorithm.

## 5. Does the order-three CM action provide a further interval reduction?

For secp256k1, the order-three automorphism acts on the subgroup scalar by
\[
k\mapsto\lambda k,\qquad \lambda^2+\lambda+1=0\pmod n.
\]
Together with negation, the invariant \(y^2\) identifies the six exponents
\[
\{\pm k,\ \pm\lambda k,\ \pm\lambda^2k\}.
\]

However, a short scalar interval is preserved by reflection after centering, but is **not** preserved by multiplication by \(\lambda\). Thus the other four orbit maps do not provide a sixfold reduction in the number of candidates in a short interval.

To quantify this, use the centered parity set
\[
V_W=\{-(W-1),-(W-3),\ldots,W-3,W-1\}.
\]
For each \(\alpha\in\{\lambda,\lambda^2,-\lambda,-\lambda^2\}\), count exactly
\[
C_\alpha(W)=\#\{v\in V_W:\alpha v\bmod n\in V_W\}.
\]
This count can be computed with a logarithmic-time Euclidean floor-sum algorithm, without enumerating \(V_W\).

The secp256k1 constants were checked:
\[
\lambda^2+\lambda+1\equiv0\pmod n,\qquad \beta^3\equiv1\pmod p,
\]
and the endomorphism maps the standard generator to \([\lambda]G\).

Exact floor-sum results for the normalized interval are:

| Width | \(C_\lambda\) | \(C_{\lambda^2}\) | \(C_{-\lambda}\) | \(C_{-\lambda^2}\) |
|---|---:|---:|---:|---:|
| \(2^{67}\) | 0 | 0 | 0 | 0 |
| \(2^{140}\) | 16,777,212 | 16,777,212 | 16,777,212 | 16,777,212 |

For \(W=2^{140}\), the maximum fraction per map is
\[
1.2037059283\cdot10^{-35}.
\]
For \(W=2^{67}\), there are no nontrivial CM-orbit intersections in the centered interval.

So the order-three CM action gives no meaningful additional quotient for the target ranges. The factor-two reflection is the only systematic interval-preserving symmetry found.

## 6. Cost comparison

The exact Kummer polynomial has \(r=\lceil W/2\rceil\) roots.

- Generating the roots by repeated addition of \(2G\): \(\Theta(W)\) group additions.
- Storing a scalar-recovery lookup: \(\Theta(W)\) time and memory.
- Evaluating the dense polynomial by Horner: \(\Theta(W)\) field operations per target.
- Naive polynomial construction: \(O(W^2)\) field operations; fast multiplication improves polynomial arithmetic but cannot remove the \(\Theta(W)\) coefficient/output size.
- A precomputed hash table gives \(O(1)\) query lookup, but requires \(\Theta(W)\) preparation and memory.

Against the heuristic \(1.36\sqrt W\) interval-DLP benchmark for methods using fast inversion, the linear-size Kummer table is worse by:
- \(4.4661772\cdot10^9\) at \(W=2^{67}\) (ratio \(2^{32.0564}\));
- \(4.3404104\cdot10^{20}\) at \(W=2^{140}\) (ratio \(2^{68.5564}\)).

The \(1.36\sqrt W\) figure is a published heuristic interval-DLP result, not a measured result from this repository. Classical Pollard kangaroo is usually quoted with a larger constant. Either way, the Kummer polynomial is not competitive for one target.

## 7. W-HASH decision

1. Keep the endpoint identity and Kummer polynomial as an exact mathematical certificate and small-curve referee.
2. Do not integrate it into the production solver: it does not recover the scalar without a linear-size root table.
3. Do not replace CountHash: the polynomial checks whether the already-known target is in the promised interval; it does not find a HASH decomposition.
4. Preserve the operational Generic predicate unchanged. This experiment neither relaxes nor uses it.
5. No production code or solver path was changed.

## 8. Next research question

The only remaining way this endpoint construction could become useful is if W-HASH supplies a **compressed decoder for the index \(j\)** of a Kummer root, without building the \(r\)-entry table. The precise next question is:

Can the HASH polynomial/support constraints yield a direct relation between the known coordinate \(x([j]G)\) and the integer index \(j\), or a low-cost elimination that identifies \(j\) from the Kummer root?

Any proposed method must be tested against the exact interval polynomial above and charged for preprocessing, all CountHash queries, root identification, and final scalar verification. Until then, this cycle yields an exact membership counter, not an acceleration over kangaroo.


## 9. Cycle 6 continuation — HASH sequence/resultant audit

The follow-up study is in research/W_HASH_INTERVAL_HASH_SEQUENCE_RESULTANT_CYCLE6_2026-11-30.md, with referee research/test_hash_interval_sequence_resultant.py.

The exact joint resultant with the y-HASH polynomial is degree W for an even interval width W. Its roots are the HASH values along the interval and do not retain the scalar indices. On the saved secp256k1 HASH configuration, 1024 sequence samples have BM order512; a 256-order recurrence fitted on the first512 samples fails on all next512. No one-step rational recurrence with numerator and denominator degrees<=47 exists on the 511 tested adjacent pairs. No compressed Kummer-root index decoder was obtained.
