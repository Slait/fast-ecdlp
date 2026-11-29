# W-HASH Cycle 6 — HASH sequence, adjacent recurrence, joint resultant and Padé audit

Date: 2026-11-30
Branch: w-hash-pd2-sorted-closure
Status: **short linear recurrence / ordinary Padé decoder ruled out by an exact lower bound; adjacent HASH relation is algebraic but multivalued; joint resultant is an exact membership intersection and is overwhelmingly empty on the target intervals; no production acceleration.**

## 1. Configuration provenance correction

The previously present research/secp256k1_hash_config.json has hash id W-HASH-PD2-HASH-v1. Its coefficient sampler uses the domain separator W-HASH-PD2-HASH-v1, whereas research/hash_y_factor_base_roots.sage uses W-HASH-PD2-Y-HASH-v1. Consequently the old config is not a seed-verifiable Y-HASH config: supplying it to the y-HASH builder with its seed should fail the coefficient/seed check.

Created research/secp256k1_y_hash_config.json by applying the y-HASH domain separator to the same 32-byte seed and the existing rejection-sampling rule. It contains 48 coefficients, exact degree 47, Y=10821, and verifies against the y-HASH sampler. The old x-HASH config was not overwritten.

This cycle's secp256k1 sequence tests use the new, correctly domain-separated Y-HASH coefficients.

## 2. Exact CM symmetry and the adjacent-y relation

Let
\[
f(P)=h(y(P)),\qquad s_j=f([j]G).
\]
On secp256k1, \(\phi(x,y)=(\beta x,y)\), \(\phi(G)=[\lambda]G\), and \(\lambda^2+\lambda+1=0\bmod n\). Since \(y(\phi(P))=y(P)\),
\[
\boxed{s_{\lambda j\bmod n}=s_j,\qquad
s_{\lambda^2j\bmod n}=s_j.}
\]
This is exact multiplicative-index CM symmetry. It is not a recurrence in the additive index \(j\mapsto j+1\).

There is also an exact bounded-branch adjacent-coordinate relation. Write \(P=(x,y)\), \(G=(g_x,g_y)\), and \(P+G=(x',y')\). Away from the exceptional cases \(P=G\) (tangent formula) and \(P=-G\) (the sum is O), the chord law gives
\[
(y'+y)(x-g_x)^3
=(y-g_y)\left((2x+g_x)(x-g_x)^2-(y-g_y)^2\right),
\]
together with
\[
x^3=y^2-7.
\]
Eliminating x gives
\[
\Psi(Y,Z)=\operatorname{Res}_X\left(
X^3-(Y^2-7),\
(Z+Y)(X-g_x)^3-(Y-g_y)((2X+g_x)(X-g_x)^2-(Y-g_y)^2)
\right)=0.
\]
The second input polynomial is cubic in X and linear in Z, so \(\deg_Z\Psi\le3\).

Now h(Y)=s has at most 47 roots Y, and each such y has at most three x-lifts. Thus the induced adjacent HASH correspondence has at most
\[
47\cdot3=141
\]
possible next HASH values for a fixed current HASH value (with the tangent/infinity exceptions handled separately). This is a finite algebraic correspondence, not a single-valued recurrence.

## 3. Small-curve recurrence experiment

Fixture:
\[
E/\mathbb F_{163}:y^2=x^3+7,\quad \#\langle G\rangle=139,\quad G=(2,34),
\]
with \(\lambda=96\). The secp256k1 Y-HASH coefficient vector was reduced modulo 163; the small-field selection threshold was Y=40.

Results:
- CM y-invariance passed for every nonzero subgroup scalar.
- The raw sequence had 38 distinct values among 139 indices.
- Full-period Berlekamp–Massey complexity was 139.
- The sign-closed threshold sequence had 66 selected indices and full-period linear complexity 139.
- A single current HASH value failed to determine the next value at 100 positions.
- Two consecutive HASH values still failed to determine the next at 3 positions.
- Three consecutive values uniquely identified all 139 cyclic positions in this toy group. This is only a finite lookup property, not a scalable decoder.
- The adjacent-y identity above passed for all 136 nonexceptional tested positions (j=2,...,137).

## 4. secp256k1 sequence and ordinary Padé tests

Using the correctly domain-separated secp256k1 Y-HASH polynomial (degree 47), computed the first 1025 values \(s_j=h(y([j]G))\) by successive elliptic additions.

Berlekamp–Massey results:
| Terms tested | Minimal linear complexity of the finite prefix |
|---:|---:|
| 64 | 32 |
| 128 | 64 |
| 192 | 96 |
| 256 | 128 |
| 320 | 160 |
| 384 | 192 |
| 448 | 224 |
| 512 | 256 |
| 768 | 384 |
| 1024 | 512 |

The first 1024 HASH values were distinct. These are finite-prefix observations, not by themselves a proof about the entire sequence.

Univariate interpolation tests for \(s_{j+1}=F(s_j)\) were also run. A Newton interpolant of each stated degree was fitted to its initial degree+1 pairs, then checked on all 1024 consecutive pairs:
| Candidate degree | Mismatches |
|---:|---:|
| 47 | 976 |
| 94 | 929 |
| 141 | 882 |
| 255 | 768 |
| 511 | 512 |

No low-degree deterministic first-order polynomial recurrence was found.

## 5. Exact lower bound for every linear recurrence / ordinary Padé denominator

This is stronger than the finite-prefix experiment.

The rational function \(f(P)=h(y(P))\) has a unique pole at O of order
\[
d_f=3\deg h=141,
\]
because the leading coefficient \(c_{47}\) is nonzero.

Suppose the sequence \(f([j]G)\), with any arbitrary finite convention at the omitted point \(j=0\), had a period \(d\) with \(0<d<n\). For every \(P\in E(\mathbb F_p)\) except \(O\) and \(-[d]G\), periodicity would imply
\[
f(P+[d]G)-f(P)=0.
\]
This rational function has poles only at \(O\) and \(-[d]G\), with total pole degree at most \(2d_f=282\). It has at least \(n-2>282\) distinct rational zeros, so it must be identically zero. Equality of its unique pole divisors then forces \([d]G=O\), contradiction. Hence the sequence has exact period n.

Now n is prime and p does not divide n. For a sequence over \(\mathbb F_p\) with exact prime period n, the minimal recurrence polynomial must contain at least one irreducible factor corresponding to a primitive n-th root of unity. Every such factor has degree
\[
\operatorname{ord}_n(p).
\]
Therefore its linear complexity L satisfies
\[
\boxed{L\ge\operatorname{ord}_n(p).}
\]

For secp256k1,
\[
p\bmod n=
\texttt{0x14551231950b75fc4402da1722fc9baee}.
\]
A direct exact modular loop checked every exponent \(1\le d\le10^7\) and found no \(p^d\equiv1\bmod n\). Thus
\[
\boxed{\operatorname{ord}_n(p)>10^7,\qquad L>10^7.}
\]

This excludes any constant-coefficient linear recurrence of order at most ten million for the full HASH sequence. Equivalently, the ordinary Padé denominator of its periodic generating function cannot have degree at most ten million. It does not exclude nonlinear recurrences, algebraic correspondences, or Hermite–Padé systems for a different object.

## 6. Exact joint HASH/Kummer resultant

Write the HASH polynomial by parity:
\[
h(Y)=E(Y^2)+Y\,O(Y^2),
\]
and put \(D=X^3+7\). For each \(0\le t<Y_{\max}\), the resultant is explicitly
\[
\boxed{
R_t(X)=\operatorname{Res}_Y(h(Y)-t,Y^2-D)
=(E(D)-t)^2-D\,O(D)^2.
}
\]
The product
\[
R_{\le Y}(X)=\prod_{t=0}^{Y_{\max}-1}R_t(X)
\]
vanishes exactly at x-values whose two y-lifts include a value hashed into \([0,Y_{\max})\). Its rational-root support polynomial is
\[
F_{\rm HASH}(X)=\gcd(R_{\le Y}(X),X^p-X).
\]

For the centered interval, let
\[
J_W=\{j:0\le j\le W-1,\ j\equiv W-1\pmod2\},
\]
and
\[
K_{a,b}(X)=\prod_{\substack{j\in J_W\\j>0}}(X-x([j]G)).
\]
Then
\[
\gcd(K_{a,b},F_{\rm HASH})
\]
is exactly the intersection of the centered interval Kummer points with the sign-closed HASH factor base. It is an exact membership intersection, not an index decoder.

### Small-field resultant verification

On E/F_163, using the Y-HASH coefficients reduced modulo 163 and Y=40:
- the root-support polynomial after reduction modulo \(X^{163}-X\) had degree 33 and 33 rational roots;
- for intervals [0,20], [17,56], [50,99], [100,128], [5,14], the gcd degrees were respectively 5, 13, 15, 7, 3;
- every gcd root set matched direct centered-interval/hash membership exactly.

Thus the resultant identity is verified on the toy curve.

### Why the production intersection is almost surely empty

For a fixed nonzero y and a uniformly random degree-47 coefficient vector, \(h(y)\) and \(h(-y)\) are independent uniform field elements (the two evaluation functionals have rank two). Therefore a given Kummer x-root belongs to the sign-closed HASH base with probability
\[
1-\left(1-\frac{Y_{\max}}p\right)^2.
\]
There are approximately W/2 Kummer roots, so the expected number of common roots is
\[
\mu_W\approx\frac W2\cdot\frac{2Y_{\max}}p
=\frac{WY_{\max}}p.
\]

For Y=10821:
| Interval width | \(\log_2\mu_W\) | Expected intersection |
|---:|---:|---:|
| \(2^{67}\) | -175.59845 | \(1.3791\cdot10^{-53}\) |
| \(2^{140}\) | -102.59845 | \(1.3025\cdot10^{-31}\) |

By Markov's inequality, the probability of even one common root is at most this expectation under the random HASH seed model. Consequently the joint resultant/Kummer gcd is overwhelmingly likely to be 1 on the target intervals. This is expected: the interval target is a sum of 24 factor-base points and is not itself expected to lie in the factor base.

The raw resultant product has degree at most
\[
141Y=1,525,761
\]
for the production Y. The Kummer polynomial still has degree approximately W/2 and cannot be constructed economically. The resultant therefore provides no production root-index decoder.

## 7. Factorization and Padé decision

Factoring \(h(Y)-s_j\) for a known \(s_j\) yields at most 47 y-values; lifting each through \(x^3=y^2-7\) yields at most 141 curve points. This identifies a small HASH fiber, not the scalar index j. In the actual target instance the point coordinates are already known, and the missing operation is their discrete logarithm.

Ordinary Padé for the scalar sequence is ruled out by the exact \(L>10^7\) lower bound.

The cubic norm representation from the previous cycle remains a distinct research object:
\[
N(Y)=A(Y)^3+d(Y)B(Y)^3+d(Y)^2C(Y)^3
-3d(Y)A(Y)B(Y)C(Y),
\]
with
\[
N(Y)=(Y+v)\prod_{i=1}^{24}(Y-y(P_i)),
\qquad N(Y)/(Y+v)\mid F_y(Y)^{24}.
\]
A specialized Hermite–Padé/subresultant method might still generate or count supported 24-point divisors. But that is a divisor-finding/CountHash problem, not a Padé decoder for the Kummer scalar index. No such generator was obtained in this cycle.

## 8. Decision

1. Keep the exact CM symmetry and adjacent-y correspondence as algebraic verification tools.
2. Rule out short linear recurrences and ordinary Padé on \(h(y([j]G))\) as the root-index path.
3. Keep the joint resultant as an exact factor-base membership certificate only; do not build the enormous interval Kummer polynomial.
4. Do not integrate any of these constructions into solve; no production speedup has been shown.
5. Keep the cubic norm/Hermite–Padé divisor-generation problem OPEN as a separate CountHash research direction.
6. Preserve the operational Generic predicate and all prefix semantics.

Artifacts:
- research/secp256k1_y_hash_config.json — domain-separated reproducible Y-HASH config.
- research/test_y_hash_index_recurrence_cycle6.py — pure-Python recurrence/resultant/Padé referee.
- research/W_HASH_Y_HASH_SEQUENCE_RESULTANT_PADE_CYCLE6_2026-11-30.md — this report.

The calculations were independently run in the analysis runtime. The committed script has not yet been run in GitHub CI. No secp256k1 Sage factor-base build, production CountHash implementation, or production solve change is claimed.
