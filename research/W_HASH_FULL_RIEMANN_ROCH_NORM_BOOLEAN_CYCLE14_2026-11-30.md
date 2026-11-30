# W-HASH Cycle 14 — full Riemann–Roch norm is an exact target-witness certificate

Date: 2026-11-30  
Branch: w-hash-pd2-sorted-closure  
Status: **exact all-input certificate theorem; small-field forward and converse tests PASS. Target-only search algorithm and finite production cost remain OPEN.**

## 1. The key distinction from the Cycle 11 field-norm obstruction

Cycle 11 correctly showed that a local/global field-norm solvability test for an arbitrary rational function is weaker than an effective-divisor certificate: finite zero and pole valuations can cancel under pushforward.

The present construction is different. We do not ask whether an arbitrary rational function is a norm. We explicitly parameterize
\[
\psi=A(X)+B(X)Y\in L(25O)
\]
on
\[
E:\quad Y^2=X^3+7.
\]
This function has no finite poles and has exactly one pole, of order 25, at O. Its zero divisor is therefore effective of degree 25. The norm of this *already bounded-pole regular function* pushes forward an effective zero divisor; there are no finite poles available to cancel finite zeros.

That pole/effectivity restriction is the essential hypothesis absent from the Cycle 11 counterexample.

## 2. The normalized 23-parameter family

Fix a nonzero target \(R=(u,v)\) in the prime-order subgroup. On secp256k1, \(v\ne0\) because there is no nonzero rational 2-torsion.

For a degree-24 divisor D, Abel's theorem says
\[
\sum_{P\in D}P=R
\quad\Longleftrightarrow\quad
D+[-R]-25[O]\text{ is principal}.
\]
If this holds, let \(\psi\) be the corresponding function, unique up to scalar. Since
\[
\operatorname{div}(X-u)=[R]+[-R]-2[O],
\]
the function \(\psi=(X-u)\phi\) has
\[
\operatorname{div}(\psi)=D+[-R]-25[O].
\]
The Riemann–Roch space \(L(25O)\) gives
\[
\psi=A(X)+B(X)Y,\qquad
\deg A\le12,\quad \deg B\le11.
\]
The pole order 25 forces the leading coefficient of B to be nonzero; set it to 1. The target zero is the linear boundary
\[
\boxed{A(u)-vB(u)=0.}
\]
There are 13 coefficients of A and 11 free coefficients of B after monic normalization. The one boundary equation leaves **23 free field parameters**.

Conversely, any normalized A,B satisfying the boundary defines a nonzero function in L(25O) with exact pole divisor 25O and a zero at -R.

## 3. The full norm and exact Boolean support condition

First take the quadratic norm to \(\mathbb F_p(X)\):
\[
N_x(X)=A(X)^2-(X^3+7)B(X)^2.
\]
The boundary ensures \(X-u\mid N_x(X)\). Define the monic degree-24 polynomial
\[
G(X)=-\frac{N_x(X)}{X-u}.
\]
Now use the degree-three extension \(X^3=T\). Its norm is
\[
H(T)=\operatorname{Norm}_{X^3=T}G(X).
\]
For degree 24, H is monic of degree 24. By transitivity of norms,
\[
\boxed{
K(T):=\operatorname{Norm}_{E/\mathbb F_p(T)}(\psi)
=-(T-u^3)H(T).
}
\]
Equivalently, reduce \(N_x(X)\) modulo \(X^3-T\):
\[
N_x(X)\equiv n_0(T)+n_1(T)X+n_2(T)X^2.
\]
Then
\[
K(T)=n_0^3+Tn_1^3+T^2n_2^3-3Tn_0n_1n_2,
\qquad
H(T)=-\frac{K(T)}{T-u^3}.
\]

Let \(\mathcal T\) be the y-HASH orbit-label set and \(F_T(T)=\prod_{t\in\mathcal T}(T-t)\). The exact target Boolean is
\[
\boxed{
\mathsf{Accept}_R(A,B)
=
\mathbf1\!\left[
A(u)-vB(u)=0
\ \land\
H_{A,B}(T)\mid F_T(T)^{24}
\right],
}
\]
with B monic of degree 11 and A of degree at most 12.

**Theorem (full Riemann–Roch norm certificate).** For the split, sign-closed y-HASH base, a normalized pair A,B is accepted by this Boolean if and only if its zero divisor, after removing the fixed point -R, is an effective degree-24 divisor D supported on the y-HASH base and satisfying \(\sum D=R\).

*Proof.*

Let Z be the zero divisor of \(\psi\). Since \(\psi\in L(25O)\) has exact pole divisor \(25O\), Z is effective of degree 25. For the finite morphism
\[
\pi:E\to\mathbb P^1_T,\qquad T=X^3=Y^2-7,
\]
the norm-divisor identity gives
\[
\operatorname{div}_0(K)=\pi_*Z.
\]
The boundary gives \([-R]\le Z\), and \(\pi(-R)=u^3\). The identity \(K=-(T-u^3)H\) and the condition \(H\mid F_T^{24}\) show that every remaining zero of Z lies over a selected orbit label \(t\in\mathcal T\). Every such fiber splits into all six rational points, all included in the sign-closed y-HASH base. Therefore
\[
D=Z-[-R]
\]
is an effective degree-24 divisor supported on the base. Since
\[
\operatorname{div}(\psi)=D+[-R]-25[O]
\]
is principal, its class in \(\operatorname{Pic}^0(E)\simeq E\) gives \(\sum D=R\).

Conversely, any such D with sum R gives a unique \(\phi\) up to scalar, hence a unique normalized \(\psi\). Its norm has finite zero divisor \([u^3]+\pi_*D\), so \(H\mid F_T^{24}\). This proves both directions. \(\square\)

The proof includes repeated points and repeated CM orbits: multiplicities in H are exactly the total zero multiplicities over each orbit fiber. If \(u^3\) itself belongs to \(\mathcal T\), the target zero contributes one extra multiplicity at that orbit; division by \(T-u^3\) removes exactly that fixed zero. No separate target-orbit exception is needed.

The cases R=O and any rational 2-torsion point are separate endpoint cases. Neither occurs for a nonzero secp256k1 prime-subgroup target.

## 4. Why this does not repeat the Cycle 11 counterexample

The Cycle 11 example starts from a rational function with finite zeros and finite poles. Its field norm can hide a vertical zero/pole pair.

Here:
- \(\psi\) is explicitly represented in \(L(25O)\);
- its only pole is the prescribed pole at O;
- all finite zeros form an effective divisor of total degree exactly 25;
- the boundary fixes one of those zeros at -R;
- the full norm has degree exactly 25 and its finite zero divisor is the pushforward of those 25 effective zeros.

Thus support of H is sufficient for support of the actual zero divisor. The norm does not recover the branch choices by itself, but A,B do: evaluate \(A(X)+B(X)Y\) at the six points of each selected orbit and use local orders. The branch choices are recovered after a candidate is found; they need not be separately enumerated to test existence.

## 5. Small-field converse tests

The test harness now checks both directions.

**Forward direction:** for 3,972 random signed degree-4 divisors on E/F_163 and E/F_127, construct the normalized Pell–Abel pair A,B, compute the full norm K, and verify
\[
K(T)=-(T-u^3)\prod_{P\in D}(T-x(P)^3).
\]
All 3,972 identities and signed branch decodes pass, including 248 target-x collisions.

**Converse direction:** sample random normalized A,B satisfying the boundary. For each, compute H from the full norm and accept only if \(H\mid F_T^4\). For every accepted pair, enumerate the six points over each selected orbit, compute local zero orders of \(\psi\), subtract the fixed -R zero, and verify:
- the remaining zero divisor has degree four;
- every zero is in the y-HASH base;
- its elliptic-curve sum is exactly R.

| Field | Random normalized A,B trials | Accepted by full norm | Invalid accepted witnesses |
|---|---:|---:|---:|
| E/F_163, Y0=80 | 100,000 | 840 | 0 |
| E/F_127, Y0=60 | 60,000 | 360 | 0 |

These are finite checks of the converse, not a replacement for the proof above. The accepted pairs are exactly the toy target witnesses in the tested sample.

The same harness also retains:
- exact \(F_X(X)=F_T(X^3)\);
- 500 random degree-24 orbit-support tests per field (12,000 roots per field);
- 100 invalid support tests per field;
- injective orbit-major code and all prefix cuts;
- the Cycle 12 signed-multiset and target-collision tests.

## 6. Algorithmic consequence: a much smaller target-only system

This replaces the earlier explicit-G product recurrence as the *search representation*.

Instead of searching over:
- 24 x-index variables;
- 300 intermediate coefficients for the product G;
- 300 product recurrence constraints;
- 25 norm coefficient constraints;

the exact target condition is now expressed using:
- 23 free coefficients of A,B;
- the quadratic norm \(N_x=A^2-(X^3+7)B^2\);
- one cubic relative norm to form H;
- the divisibility condition \(H\mid F_T^{24}\) against the degree-\(\approx3607\) orbit polynomial.

Given a candidate A,B, the arithmetic to construct H is small (degree-25 polynomial operations). In the distinct-orbit sector, H is squarefree and the support condition reduces to \(H\mid F_T\). Repeated-orbit cases retain \(H\mid F_T^{24}\).

This is an exact **target-only witness predicate** and an exact Boolean contraction of all six CM branches over each selected orbit. It does not require 361 prefix queries merely to validate a candidate; after a candidate is found, its signed point multiset is recovered by local zero orders.

However, it does **not** yet provide a fast way to find A,B. Under the current y-HASH estimate of about 775 witnesses per target, a uniformly random point in the 23-dimensional coefficient space succeeds with probability roughly
\[
775/p^{23}\approx 2^{-5878}
\]
for a 256-bit prime field. Random coefficient sampling is therefore not a production algorithm.

Still OPEN:
1. an algebraic solver/counting engine for the 23-variable full-norm Boolean;
2. a finite cost for \(H\mid F_T^{24}\), including fast support checking and repeated-orbit cases;
3. the actual secp256k1 y-HASH orbit table and its digest;
4. integration of the recovered multiset with the exact Generic-order weight \(W_\pi(D)\);
5. total time/memory below the W=2^140 BSGS ceiling and a separate W=2^67 competitiveness proof.

Decision: promote **W-YHASH-FULL-RIEMANN-ROCH-NORM-BOOLEAN** to the highest-priority OPEN research candidate for Branch W. Do not change production solve or claim a BSGS/Kangaroo speedup.

## 7. Reproducibility

GitHub branch w-hash-pd2-sorted-closure:
- report: research/W_HASH_FULL_RIEMANN_ROCH_NORM_BOOLEAN_CYCLE14_2026-11-30.md
- extended test: research/test_w_hash_yhash_pell_abel.py


GitHub branch w-hash-pd2-sorted-closure:
- report commit: 824d42e03a4dc6259d66e8421cbad24e54cf7065
- extended test harness commit: 208388fba57b8afbc139fb907fc292fe9ea05677


## 8. Independent CI rerun (2026-11-30)

The corrected branch harness was run in GitHub Actions together with the Cycle 15 Jacobian referee. Both Cycle 12/14 toy-field jobs passed:
- F_163: 1,986 Pell–Abel trials, 129 target-x collisions, 100,000 converse coefficient trials, 840 accepted full-norm candidates, zero invalid witnesses.
- F_127: 1,986 Pell–Abel trials, 119 target-x collisions, 60,000 converse coefficient trials, 360 accepted full-norm candidates, zero invalid witnesses.
- Combined: 3,972 exact signed-divisor decodes and 248 target-x collisions, zero norm/support/branch-decoder failures.

The earlier report's 3,971 / 223 and converse-hit figures were stale relative to the committed harness; the values above are the current reproducible CI output.

Workflow run: https://github.com/Slait/fast-ecdlp/actions/runs/46386623984
