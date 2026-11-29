# W-HASH — Cycle 5: CountHash pivot after independent AG/CM audit

Date: 2026-11-29
Branch: w-hash-pd2-sorted-closure
Status: **AG/CM retained as verification only; no solve integration. The production target-only decoder remains OPEN.**

## 1. Independent audit accepted; do not repeat the verifier work

The user independently reviewed the published AG/CM scripts, found and corrected three bugs in separate research copies, and reports that the corrected AG test passes all 143 cases. They also report independent confirmation of the CM identities and rank criterion on actual secp256k1 with repeated points.

This supersedes the earlier Cycle 4 script-level confidence. The published Cycle 4 script is not to be treated as the authoritative referee until the three corrections are merged or independently inspected. Do not rerun the uncorrected script and do not spend another cycle on AG/CM rank verification.

Mathematical status:
- CM identity and divisor/rank criterion: retained as exact witness verification.
- CM six-channel transform: retained as a representation of the linear evaluation map.
- Neither supplies a target-only witness-finding procedure.
- No AG/CM code is to be inserted into solve as an acceleration.

## 2. Factor-base expansion is a hard cost warning

The user reports that, at the expected y-HASH base size, the current enumeration increases by approximately 3.13 million times. Treat this as the current independent source audit, not as a measured runtime.

The available branch reference sorted_edgecore_index_counter_toy.py is not a production counter. Its count_prefix reruns a recursive DFS for every prefix query:
- select 24 strictly increasing factor-base indices;
- branch over signs;
- check sequential Generic conditions;
- test the target only at depth 24;
- do not share work across prefix calls.

For a secp256k1-style base with no rational affine 2-torsion, the unpruned leaf count of that reference DFS is
\[
L(s)=2^{24}\binom{s}{24}.
\]
Under the random nonzero-point model, the probability that a fixed Generic transition is rejected is at most \(3/(n-1)\), so Generic pruning does not change the leading combinatorial scale. At s=5,416 and s=10,821:
\[
\log_2 L(5416)=242.5610,\qquad
\log_2 L(10821)=266.5626,
\]
and
\[
L(10821)/L(5416)=1.67961\cdot10^7.
\]
These figures describe the checked toy DFS extended to those sizes; they are not a replacement for the user's 3.13-million estimate, which refers to a different/current enumeration path and has not been independently reconstructed from production source in this branch. The discrepancy must remain explicit rather than silently mixing two counters.

The reference recovery repeats the entire DFS for every prefix. At the conservative index interface it makes 361 calls, so its total work is another factor 361 above one count call. This confirms that the toy is a correctness oracle only, not the missing CountHash engine.

## 3. Generic-group barrier for any point-list-only decoder

Let G=<B> have prime order n. Collapse each y-HASH CM orbit to one representative F_i=[ell_i]B. Every signed point in that orbit is a known multiple
\[
[\pm1]F_i,\quad[\pm\lambda]F_i,\quad[\pm\lambda^2]F_i,
\qquad \lambda^2+\lambda+1=0\pmod n.
\]
A 24-point target witness is therefore a sparse linear relation
\[
\sum_{i\in I} c_iF_i=R,
\qquad |I|\le24,\quad
c_i\in\{\pm1,\pm\lambda,\pm\lambda^2\},
\]
with the relevant multiplicity/order restrictions.

In the generic-group model, after Q group-oracle operations the algorithm has created at most Q+s+1 formal linear combinations, where s is the number of initially supplied point encodings. For random independent orbit logarithms and a random target logarithm, two distinct formal combinations collide with probability 1/n. A union bound gives
\[
\Pr[\text{a useful collision}]
\le \frac{(Q+s+1)(Q+s)}{2n}
\]
up to the standard constant-factor treatment of trivial formal identities. Thus a constant-success generic-group search requires
\[
Q=\Omega(\sqrt n)=2^{128-o(1)}
\]
for secp256k1. The initial s≈10^4 encodings are negligible relative to \(2^{128}\).

At the W-HASH necessary per-count-call ceiling \(2^{25.18}\), the generic collision probability is at most about \(2^{-205.64}\). Therefore any counter meeting the target must exploit substantial non-generic coordinate/fiber algebra; sorting, CM variable compression, rank tests, group additions and equality checks alone cannot do it.

Scope: this is a generic-group barrier for a point-list-only algorithm. It is not a lower bound against a genuine algebraic algorithm that exploits the explicit curve coordinates and the degree-47 HASH polynomial.

## 4. CM does not create a small additive quotient

The identity 1+lambda+lambda^2=0 is a known relation among the three points in one CM orbit. It reduces the number of independent logarithm variables by a factor of three, but it does not give a homomorphism from the prime-order subgroup to a smaller group. For a character chi of the cyclic group, the orbit contribution to the Fourier transform is
\[
\chi(F_i)+\chi(\lambda F_i)+\chi(\lambda^2 F_i)
+\chi(-F_i)+\chi(-\lambda F_i)+\chi(-\lambda^2 F_i),
\]
which is not identically zero as a function of chi. Hence the CM identity does not make the group-convolution operator low rank.

Equivalently, the exact dynamic program on group states is convolution by the factor-base measure. On a cyclic group of prime order, its Fourier eigenvalues are the character sums of that measure. There is no systematic zero-mode family induced by the CM triple identity. A generic point-list convolution therefore retains essentially the full n-dimensional state space; the existing dense DP estimate around 2^273.99 remains irrelevant to the target cost.

This rules out treating the CM transform as a hidden Wagner filter or as an automatic separator-rank reduction.

## 5. Main-line decision

PAUSE for solve:
- y-HASH as an acceleration;
- AG/CM six-channel independent decoding;
- generic minimum-distance decoding;
- recursive DFS / sum-in-F;
- direct 12+12 enumeration;
- generic group-state DP and any claimed low-bit k-tree without a homomorphic quotient.

RETAIN only as support:
- exact factor-base construction and audit;
- CM identities for eliminating redundant logarithm variables;
- AG jet matrix as a correctness referee;
- Sorted EdgeCore ordering/prefix semantics;
- exact per-multiset Generic-order weight for verification.

No change to the production solve is justified by these results.

## 6. Next mathematical target: a non-generic fiber-to-addition contraction

The only remaining W-HASH path consistent with the generic-group barrier is a concrete algorithm that uses the degree-47 fiber equations themselves, not merely the resulting point list.

For the y-HASH proposal the local fiber algebra is
\[
A_t=\mathbb F_p[Y,X]/
(h(Y)-t,\ X^3-(Y^2-7)),\qquad 0\le t<Y_{\max},
\]
with dimension at most 3*47=141 before squarefree/liftability reductions. The group-addition map must be contracted with these fiber algebras while retaining the target condition and sorted-index/Generic constraints.

The next investigation must produce one of:
1. an explicit low-rank factorization of the fiber-to-addition transfer tensor, with the actual separator rank and a finite operation/memory bound; or
2. a proof that the relevant transfer has full generic rank, closing this contraction candidate.

A candidate must beat the 2^25.18 per-count-call ceiling after setup, factor-base construction, all 361 prefix queries, retries, memory traffic, and final [k]G=Q verification. A smaller matrix or a faster witness verifier is not enough.

## 7. Outstanding evidence

- User-reported 3.13-million enumeration increase: accepted as a source audit; exact production implementation/formula is not present in the branch snapshot inspected in this cycle.
- The branch's toy DFS scaling formula above is independently derived from its actual code and is a separate reference result.
- No secp256k1 target-only decoder has been implemented or benchmarked.
- No production CountHash finite-cost proof exists.
- No BSGS/Kangaroo speedup is claimed.


## 8. Exact characteristic-zero rank obstruction for group convolution

There is a deterministic strengthening of the generic-group observation.

Identify the prime-order cyclic group with exponents modulo n, only for this proof. Let the signed factor-base measure be
\[
\mu=\sum_{P\in\mathcal B} m_P\,\delta_P,
\]
where the coefficients \(m_P\) are nonnegative integers, the support is a proper subset of G, and not all group elements occur. The corresponding convolution operator on \(\mathbb C[G]\) is diagonalized by the n characters. Its eigenvalue at character \(\chi_k\) is
\[
\widehat\mu(\chi_k)=\sum_{P\in\mathcal B}m_P\chi_k(P).
\]

For \(k\ne0\), \(\chi_k\) is a primitive n-th root character because n is prime. Write \(\zeta\) for a primitive n-th root and
\[
f(X)=\sum_{j=0}^{n-1}m_jX^j,\qquad m_j\in\mathbb Z_{\ge0}.
\]
If \(f(\zeta^k)=0\), the irreducible cyclotomic polynomial
\[
\Phi_n(X)=1+X+\cdots+X^{n-1}
\]
must divide f over \(\mathbb Q[X]\). Since deg f<=n-1, this forces f=c\Phi_n, i.e. all m_j=c. That contradicts sparse proper support unless c=0 and \(\mu=0\). The trivial character eigenvalue is \(\sum m_j>0\). Hence every eigenvalue is nonzero:
\[
\boxed{\operatorname{rank}_{\mathbb C}T_\mu=n.}
\]

Thus for any nonempty proper factor base in a prime-order cyclic group, the exact group-state convolution operator has full rank over characteristic zero. The CM triple support does not change this conclusion. This rules out an exact characteristic-zero low-rank compression of the global group-state DP based solely on the factor-base convolution.

Scope: a particular finite field \(\mathbb F_q\) can have accidental rank loss if q divides the integer convolution determinant; the argument does not exclude a specially engineered modulus-specific algebraic method. It does show that no characteristic-zero low-rank factorization exists and that any claimed finite-field rank drop must be proved for the actual q, not inferred from CM.

This strengthens the cycle decision: do not continue generic group-state DP or a tensor contraction whose only separator is the full factor-base convolution. The remaining candidate must use genuinely coordinate-level algebra of the degree-47 fibers before collapsing to the abstract group.
