# W-HASH Cycle 15 — full-rank Jacobian of the squarefree orbit-norm equations

Date: 2026-11-30  
Branch: w-hash-pd2-sorted-closure  
Status: **the Cycle 10 Jacobian-rank subproblem is proved on the generic squarefree 24-distinct-orbit locus and checked on 30 planted 24-point witnesses over F_1009. The global target-only solver and finite CountHash cost remain OPEN.**

## 1. Exact system being differentiated

Use
\[
E:\ y^2=x^3+7,\qquad T=x^3=y^2-7,
\]
and the sign-closed y-HASH orbit set \(\mathcal T\), with
\[
F_T(T)=\prod_{t\in\mathcal T}(T-t).
\]
For a nonzero target \(R=(u,v)\), \(v\ne0\), write
\[
\psi=A(X)+B(X)Y\in L(25O),\quad
\deg A\le12,\quad\deg B\le11,\quad B_{11}=1,
\]
and impose the target boundary
\[
A(u)-vB(u)=0.
\]
The 13 coefficients of A and 11 free coefficients of B, subject to this one boundary equation, give 23 affine parameters
\[
\theta=(a_1,\ldots,a_{12},b_0,\ldots,b_{10}).
\]

Define
\[
N_x(X)=A(X)^2-(X^3+7)B(X)^2=-(X-u)G(X),
\]
where G is monic of degree 24. Its cubic relative norm is
\[
H_\theta(T)=\operatorname{Norm}_{X^3=T}G(X).
\]
For the squarefree 24-distinct-orbit sector, the exact support condition is
\[
H_\theta\mid F_T.
\]
Equivalently, the 24-component residual vector is
\[
\mathcal R(\theta)=F_T(T)\bmod H_\theta(T)=0.
\]
This is the correct squarefree system. The repeated-orbit sector still uses \(H\mid F_T^{24}\) and the local multiplicity corrections; it is not silently folded into this result.

## 2. Theorem: Jacobian rank is exactly 23 at every generic squarefree witness

Let
\[
D=P_1+\cdots+P_{24},\qquad \pi(P_i)=t_i,
\]
be a witness with the following conditions:

1. the \(t_i\) are 24 distinct elements of \(\mathcal T\);
2. every \(P_i\ne -R\);
3. \(\pi:E\to\mathbb P^1_T\), \(T=x^3=y^2-7\), is unramified at every \(P_i\);
4. \(D+[-R]-25[O]\) is the divisor of the normalized \(\psi\).

Then \(H_\theta=\prod_{i=1}^{24}(T-t_i)\) is squarefree, \(H_\theta\mid F_T\), and
\[
\boxed{\operatorname{rank}_{\mathbb F_p}
\left(\frac{\partial \mathcal R_j}{\partial\theta_k}\right)=23.}
\]
Thus the 24 remainder equations have zero-dimensional tangent space at this witness: it is an isolated solution of the squarefree target system.

### Proof

The tangent space of the normalized family consists of
\[
\delta\psi=\delta A(X)+\delta B(X)Y
\]
with \(\deg\delta A\le12\), \(\deg\delta B\le10\), fixed leading \(Y X^{11}\)-coefficient zero, and \(\delta\psi(-R)=0\). It has dimension 23. Since the \(X^{11}Y\) term is fixed, every \(\delta\psi\) has pole order at most 24 at O.

Consider the evaluation map
\[
\mathcal E:\delta\psi\longmapsto
(\delta\psi(P_1),\ldots,\delta\psi(P_{24})).
\]
If all 24 values vanish, then \(\delta\psi\) also vanishes at \(-R\) by the fixed boundary. It therefore has at least 25 zeros, while its pole divisor has degree at most 24. A nonzero rational function cannot have more zeros than poles. Hence \(\delta\psi=0\), so \(\mathcal E\) is injective and has rank 23.

Because each \(P_i\) is a simple zero and \(\pi\) is unramified there, \(T\) is a local parameter and implicit differentiation gives
\[
\delta t_i=
-\frac{\delta\psi(P_i)}
{\partial_T\psi(P_i)}.
\]
Every denominator is nonzero. Thus the map from \(\theta\)-variations to the 24 root motions \((\delta t_i)\) also has rank 23.

Now
\[
H(T)=\prod_i(T-t_i),\qquad
\delta H(T)=-\sum_i\delta t_i
\prod_{j\ne i}(T-t_j).
\]
Since the \(t_i\) are distinct, evaluating \(\delta H\) at each \(t_i\) shows that \(\delta H=0\) iff every \(\delta t_i=0\). Therefore the coefficient Jacobian \(dH/d\theta\) has rank 23.

Finally write \(F_T=H Q\). Since \(F_T\) is squarefree and H is a squarefree divisor, \(\gcd(H,Q)=1\). Perturb H to \(H+\varepsilon\delta H\). Modulo this perturbed polynomial,
\[
F_T=HQ\equiv-\varepsilon\,\delta H\,Q
\pmod{H+\varepsilon\delta H}.
\]
Consequently
\[
\boxed{\delta(F_T\bmod H)=-Q\,\delta H\bmod H.}
\]
Multiplication by Q is invertible in \(\mathbb F_p[T]/(H)\), so the derivative from H-coefficients to the 24 remainder coefficients is an isomorphism. The residual Jacobian therefore has the same rank as \(dH/d\theta\), namely 23. \(\square\)

The theorem is local and exact. It does not assert a global elimination complexity or a fast method for finding the isolated solutions.

## 3. Independent derivative formula used by the referee

At \(P_i=(x_i,y_i)\), the orbit coordinate satisfies
\[
\frac{dx}{dT}=(3x_i^2)^{-1},\qquad
\frac{dy}{dT}=(2y_i)^{-1}.
\]
Hence
\[
\partial_T\psi(P_i)=
\frac{A'(x_i)+B'(x_i)y_i}{3x_i^2}
+\frac{B(x_i)}{2y_i}.
\]
For the 23 parameter directions:
\[
\delta\psi(P_i)=
\begin{cases}
x_i^j-u^j,&\delta a_j=1,\quad 1\le j\le12,\\
v u^k+x_i^k y_i,&\delta b_k=1,\quad 0\le k\le10.
\end{cases}
\]
These formulas give \(\delta t_i\), and then \(\delta H\) by the root-motion formula above. The referee compares this independent root-motion Jacobian with forward-mode differentiation of the full quadratic-plus-cubic norm calculation. It also checks the remainder derivative identity \(\delta\mathcal R=-Q\delta H\bmod H\).

## 4. Exact small-field referee

A new deterministic 24-point test uses
\[
E/\mathbb F_{1009}:\ y^2=x^3+7,\qquad Y_0=250,
\]
with the y-HASH domain W-HASH-PD2-Y-HASH-v1 and seed
2102ba5d19a2dadbd0fcfde5002f6b6fe57f54a0dcf30088806c6cee669765dc.

The resulting sign-closed base has:
- 414 signed points;
- 207 distinct x-seeds;
- 69 complete CM orbit labels;
- exactly six signed points in every selected orbit fiber.

For 30 deterministic planted divisors, one point was selected from each of 24 distinct orbit labels. Each divisor was summed to its target R; its normalized Pell–Abel A,B certificate was recovered from the 25-by-25 evaluation system. All tests checked the exact norm identity, the full cubic norm H, and \(H\mid F_T\).

Results:

| Check | Result |
|---|---:|
| Planted 24-distinct-orbit witnesses | 30 |
| Full norm identities | 30/30 |
| \(H=\prod_i(T-t_i)\) | 30/30 |
| \(H\mid F_T\) | 30/30 |
| Rank of \(dH/d\theta\) | 23 in 30/30 |
| Rank of the 24-by-23 remainder Jacobian | 23 in 30/30 |
| AD Jacobian = independent root-motion Jacobian | 30/30 |
| Remainder derivative = \(-Q\,dH\bmod H\) | 30/30 |
| Witnesses containing \(-R\) as an extra divisor point | 0 |
| Targets with \(u^3\in\mathcal T\) | 8 |

The eight target-orbit collisions are included; the fixed factor \(T-u^3\) is removed before forming H. The test points all have \(x_i y_i\ne0\), so the orbit map is unramified as required.

These are exact finite-field checks over a toy curve. They do not measure secp256k1 runtime.

## 5. What this closes — and what it does not

**Closed by this cycle**
- The specific Cycle 10 request to determine the Jacobian/subresultant rank of the 24 squarefree support-remainder equations in the 23 normalized norm parameters.
- The generic squarefree witness is locally isolated; the full-rank claim is proved, not extrapolated from the 30 tests.
- The derivative calculation has two independent implementations: coefficient-level forward AD and root-motion differentiation.
- The dominant distinct-orbit sector is now expressed by a regular zero-dimensional target system.

**Still OPEN**
1. A global solver for all isolated roots of this system without enumerating \(\binom{3607}{24}\) orbit subsets or \(6^{24}\) branch assignments.
2. A finite bit-operation and memory bound for that solver below the W=2^140 per-query ceiling \(2^{25.18}\), including all 361 prefix queries and setup.
3. Integration of exact Generic-order weights \(W_\pi(D)\), all repeated-orbit sectors, and prefix semantics.
4. A separate W=2^67 competitiveness proof; the current 3.27e10 target-attempt baseline already exceeds its BSGS comparison.

Full rank proves local isolation, not efficient global enumeration. A generic Bézout/Groebner bound from the high-degree remainder equations is far above the required budget and is not a solution. No production solve change or BSGS/Kangaroo speedup is claimed.

## 7. New global-elimination candidate: implicit hypersurface of the norm map

The rank theorem gives more than local isolation. Let
\[
\Phi_R:\mathbb A^{23}\longrightarrow\mathbb A^{24},\qquad
\theta\longmapsto\operatorname{coefficients}(H_\theta).
\]
Every coefficient of \(H_\theta\) has total degree at most six in \(\theta\): the quadratic x-norm is degree two in A,B, and the cubic relative norm is degree three in its coefficients. At a generic squarefree witness, \(d\Phi_R\) has rank 23. Therefore the Zariski closure of the image has dimension 23 in 24-space and is an irreducible hypersurface
\[
\mathcal V_R=\{c\in\mathbb A^{24}:P_R(c)=0\}.
\]
A standard degree-of-image bound gives the crude estimate
\[
\deg P_R\le6^{23}
=789\,730\,223\,053\,602\,816
\approx2^{59.454}.
\]
This is a degree bound, **not** a runtime bound. It is also far above the per-query \(2^{25.18}\) budget if one simply expands or evaluates the implicit polynomial naively.

The equivalent global search problem is now:
\[
\text{find a degree-24 divisor }H\mid F_T
\quad\text{such that}\quad P_R(\operatorname{coeffs}H)=0.
\]
There are \(\binom{3607}{24}\) squarefree divisors, so evaluating P_R one divisor at a time is still hopeless. The only potentially useful route is a compact straight-line/determinantal representation of P_R (e.g. a saturated multivariate resultant/Chow form) whose restriction to the factorized divisor set can be contracted without enumerating those divisors.

This is a concrete candidate for the missing joint operator:
1. derive the exact saturated implicit resultant for \(\Phi_R\), including its projective base locus;
2. prove its degree and a compact representation size;
3. contract that representation against \(F_T\)'s linear factors with a separator/state dimension independent of \(\binom{3607}{24}\);
4. charge all 361 prefix queries and all setup/memory costs.

No such compact contraction is known or proved yet. If the implicit form necessarily expands to \(\Omega(6^{23})\) data or the divisor intersection still requires explicit subset enumeration, this route fails the W=2^140 budget and must be stopped. The degree bound alone is not a speedup.

## 6. Next research operation

The next step is now sharply specified: construct a **global elimination/contraction algorithm for the squarefree norm image** that uses the 23-dimensional parameterization and the factorized orbit polynomial \(F_T\), while avoiding explicit enumeration of 24-orbit subsets. Any proposal must report its actual separator/state dimension and finite cost before implementation. The one-orbit A2 counter remains only a local correction module; it does not solve the distinct-orbit join.

Reproducible referee: research/test_w_hash_norm_jacobian_rank_cycle15.py.


## 8. Reproducibility and CI

- Report commit: 15ed75d445cbe140b48bdae8ffc9276c3fdfc7b7
- Referee script commit: a2b943fd7c8dd82596610368ee055a47d35ccb32
- Workflow commit: 45baca2aed81a3b34d1e07004d8eb25ba2b33c7b
- CI run: https://github.com/Slait/fast-ecdlp/actions/runs/46386623984
- CI result: PASS (Cycle 15 Jacobian test, Cycle 12/14 on F_163, Cycle 12/14 on F_127).
