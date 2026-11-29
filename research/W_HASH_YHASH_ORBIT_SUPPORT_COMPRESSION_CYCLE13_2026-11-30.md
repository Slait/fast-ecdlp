# W-HASH Cycle 13 — exact CM-orbit support compression for the y-HASH base

Date: 2026-11-30  
Branch: w-hash-pd2-sorted-closure  
Status: **exact support-compression theorem and small-field tests PASS; production orbit table, target-only norm solver, finite CountHash cost, and interval speedup remain OPEN.**

## 1. Exact structure of the y-HASH base

Let
\[
E:\quad y^2=x^3+7,\qquad p\equiv1\pmod3,
\]
and let \(\zeta_3\in\mathbb F_p\) be a primitive cube root of unity. The y-HASH builder selects sign-closed y-values and retains only nonzero cube fibers
\[
t=y^2-7\in(\mathbb F_p^\times)^3.
\]
For every selected orbit label \(t\), the equation \(x^3=t\) has exactly three distinct roots in \(\mathbb F_p\). The builder includes all three x-roots and both signs of y above each root.

Let \(\mathcal T\) be the set of selected orbit labels and
\[
F_T(T)=\prod_{t\in\mathcal T}(T-t).
\]
Let \(\mathcal X\) be the union of all three rational cube roots above every \(t\in\mathcal T\), and
\[
F_X(X)=\prod_{x\in\mathcal X}(X-x).
\]
Grouping the three roots above each t gives the exact identity
\[
\boxed{
F_X(X)=\prod_{t\in\mathcal T}(X^3-t)=F_T(X^3).
}
\]
Thus the x-support polynomial is a composition of a polynomial whose degree is exactly one third as large.

For secp256k1, the model at \(Y_0=10,821\) predicts about 3,607 orbit labels and about 10,821 x-seeds. These remain model values until the actual secp256k1 y-HASH Sage/FLINT builder is run.

## 2. Orbit norm and exact support equivalence

Let G(X) be any monic polynomial of degree m with \(G(0)\ne0\). Define its relative cubic norm
\[
H(T)=\operatorname{Norm}_{\mathbb F_p[X]/(X^3-T)\,/\,\mathbb F_p[T]}G(X).
\]
If \(G(X)=\prod_{i=1}^m(X-\alpha_i)\) over an algebraic closure, then
\[
H(T)=\prod_{i=1}^m(T-\alpha_i^3).
\]
For m=24 this is monic of degree 24. It can be computed by reducing
\[
G(X)\equiv g_0(T)+g_1(T)X+g_2(T)X^2\pmod{X^3-T}
\]
and applying
\[
H(T)=g_0^3+Tg_1^3+T^2g_2^3-3Tg_0g_1g_2.
\]

**Theorem (exact y-HASH support compression).** Under the y-HASH base conditions above, for monic \(G\) of degree m with \(G(0)\ne0\),
\[
\boxed{
G(X)\mid F_X(X)^m
\quad\Longleftrightarrow\quad
H(T)\mid F_T(T)^m.
}
\]

*Proof.*

- Since \(F_X(X)=F_T(X^3)\), if G divides \(F_X^m\), every root \(\alpha_i\) of G satisfies \(\alpha_i^3\in\mathcal T\). Therefore every root of H lies in \(\mathcal T\), with multiplicity at most m, so \(H\mid F_T^m\).
- Conversely, if \(H\mid F_T^m\), every root \(\alpha_i\) of G has \(\alpha_i^3=t\in\mathcal T\). For every \(t\in\mathcal T\), \(X^3-t\) splits into three distinct rational roots because t is a nonzero cube and \(\zeta_3\in\mathbb F_p\). All three roots are in \(\mathcal X\). Hence every root of G belongs to \(\mathcal X\), with multiplicity at most m, so \(G\mid F_X^m\). \(\square\)

The condition \(G(0)\ne0\) is automatic for the y-HASH base on secp256k1: \(t=0\) would require \(y^2=7\), impossible because 7 is a quadratic nonresidue. It also ensures that \(X\mapsto X^3\) is unramified at every root of G, so root multiplicities aggregate correctly in H.

For the dominant distinct-orbit sector, H is squarefree and the support test reduces to \(H\mid F_T\). Repeated CM-orbit sectors use \(H\mid F_T^{24}\), with the existing exact one-orbit multiplicity DP and local branch decoder.

## 3. Compatibility with the quadratic Pell–Abel norm

The Cycle 12 certificate remains
\[
A(X)^2-(X^3+7)B(X)^2=-(X-u)G(X).
\]
The orbit norm H is computed from the resulting G. Thus the new support test is:

1. construct the quadratic norm from A,B;
2. divide by the fixed target factor \(-(X-u)\) to obtain G;
3. compute the cubic relative norm H of G;
4. test \(H\mid F_T^{24}\).

This is an exact replacement for \(G\mid F_X^{24}\). It does **not** replace the quadratic Pell–Abel norm. H records orbit support only; it does not itself list which of the three CM x-branches or which y-sign is selected. Those choices remain encoded in A,B and can be recovered by local zero orders.

The nested norm is the common norm to the orbit parameter:
\[
\operatorname{Norm}_{X^3=T}\big(A(X)^2-(T+7)B(X)^2\big)
=-(T-u^3)H(T).
\]
The distinction established in Cycle 14 is important: H detached from its Riemann–Roch preimage and target boundary is not a branch decoder. But the **complete certificate** consisting of normalized \(A,B\in L(25O)\), the boundary \(A(u)-vB(u)=0\), and \(H\mid F_T^{24}\) is sufficient for existence of a valid effective witness divisor. No separate branch-jet condition is needed for acceptance; local orders are used only to recover the signed points after a candidate \(A,B\) has been found. See research/W_HASH_FULL_RIEMANN_ROCH_NORM_BOOLEAN_CYCLE14_2026-11-30.md.

## 4. Orbit-major point-code representation

The y-HASH table can be represented by orbit rows. Each row contains:
- orbit label t;
- its three sorted x-roots;
- one canonical y representative;
- the two sign choices.

For orbit index i, CM branch j in {0,1,2}, and sign sigma in {0,1}, define
\[
c(i,j,\sigma)=(i\ll3)\;|\;(j\ll1)\;|\;\sigma.
\]
Here sigma=0 means canonical y and sigma=1 means its negative. The bit width is
\[
w=3+\max\!\left(1,\lceil\log_2|\mathcal T|\rceil\right).
\]
At the expected secp256k1 size \(|\mathcal T|\approx3607\), w=15. This is the same width as the x-seed-plus-sign encoding (14+1), but groups the six point types of each CM orbit contiguously. It aligns naturally with the existing one-orbit DP.

This is an alternative canonical encoding, not yet a replacement for the current x-sorted EdgeCore order. The Generic-order weight and prefix semantics must be checked under whichever order is selected.

## 5. Exact small-field tests

Extended research/test_w_hash_yhash_pell_abel.py with:
- direct construction of the orbit support set \(\mathcal T\);
- exact verification \(F_X(X)=F_T(X^3)\);
- cubic-norm computation of H from G;
- orbit-major encoding and all bit-prefix checks;
- random degree-24 support tests and deliberately invalid supports.

Results:

| Test curve | x-seeds | orbit labels | x-support degree | orbit-support degree | orbit code width | orbit prefix cuts |
|---|---:|---:|---:|---:|---:|---:|
| E/F_163, Y0=80 | 51 | 17 | 51 | 17 | 8 | 193 |
| E/F_127, Y0=60 | 39 | 13 | 39 | 13 | 7 | 169 |

On each curve:
- 500 random degree-24 root multisets (12,000 roots) passed the cubic-norm identity \(H(T)=\prod_i(T-x_i^3)\);
- 100 deliberately invalid supports, each with one x outside the y-HASH table, were rejected by the orbit-support condition;
- the exact composition \(F_X=F_T(X^3)\) passed;
- the orbit-major point table was injective and reproduced the complete sign-closed base;
- every bit-prefix length of a random 24-point sequence decoded correctly.

Together with Cycle 12, the same harness retains the 3,971 exact Pell–Abel signed-multiset decodes, including the 223 target-x-collision cases and the corrected subtraction of the fixed \(-R\) zero.

These are exact finite-field tests, not a secp256k1 benchmark or a fast-solver proof.

## 6. Complexity interpretation and remaining work

The support polynomial degree is reduced exactly by a factor of three:
\[
\deg F_X=3|\mathcal T|,\qquad \deg F_T=|\mathcal T|.
\]
For the expected production parameters this is about 10,821 versus 3,607. Given a candidate G, the degree-24 orbit polynomial H is obtained by a cubic norm of a degree-24 polynomial. A naive support gcd/remainder against F_T costs about one third of the analogous operation against F_X. This is a support-check improvement only; it does not solve the search over A,B.

Still OPEN:
1. run the actual secp256k1 y-HASH builder and measure \(|\mathcal T|\), table build time, memory, and digest;
2. add a parallel orbit table to the y-HASH builder and formally specify the orbit-major index/branch/sign codec;
3. integrate H(A,B) support checks with the quadratic Pell–Abel target-only solver or exact restricted counter;
4. integrate the exact Generic-order weight \(W_\pi(D)\), repeated-orbit cases, and all prefix queries;
5. prove the full finite cost below the W=2^140 per-query ceiling, including all 361 prefixes if used, setup, retries, memory, and final verification; separately pass W=2^67 competitiveness.

Decision: keep **W-YHASH-ORBIT-SUPPORT-COMPRESSED-PELLABEL** as an OPEN priority candidate. Do not change production solve, do not promote proof statuses, and do not claim a BSGS/Kangaroo speedup.


## 7. Reproducibility references

GitHub branch w-hash-pd2-sorted-closure:
- report commit: e43da79fc7d2d70c3bc5755521b87ba6353992f1
- extended test harness commit: 756963821358edf554cadabaaac2b83a3c8c6c05
- harness path: research/test_w_hash_yhash_pell_abel.py
