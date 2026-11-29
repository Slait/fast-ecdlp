# W-HASH — Cycle 4: elliptic AG jet matrix and the exact CM six-channel transform

Date: 2026-11-29
Branch: w-hash-pd2-sorted-closure
Status: **exact algebraic characterization and small-field referee PASS; no fast CountHash obtained.**

## Executive result

The AG-code direction is mathematically exact after two refinements:

1. For 25 distinct points, a W-HASH relation is a weight-25 word in the **dual** elliptic AG code (equivalently, a primal codeword with 25 prescribed zero coordinates and weight N-25).
2. Since the operational CountHash permits repeated points, ordinary evaluation is insufficient. The exact object is a 25-by-25 **confluent jet matrix** for the degree-25 divisor D+[-R].

The CM order-three action together with negation gives an exact C3 x C2 Fourier transform. It decomposes the transformed evaluation matrix into six univariate Reed–Solomon evaluation channels of dimensions 5,4,4,4,4,4. This is useful for exact linear algebra, but the transform is not Hamming-weight preserving. A one-point support in a six-point CM block becomes nonzero in all six Fourier channels. Consequently, this decomposition alone does not reduce the 24-point sparse search.

## 1. The 25-dimensional Riemann–Roch space

For E: y^2=x^3+7, the pole orders at O are
\[
ord_O(x)=-2,\qquad ord_O(y)=-3.
\]
A basis of L(25O) is
\[
1,x,x^2,\ldots,x^{12},\quad
y,xy,x^2y,\ldots,x^{11}y.
\]
There are 13+12=25 basis functions, with distinct pole orders
\[
0,2,4,\ldots,24,\quad 3,5,7,\ldots,25.
\]
Equivalently, in the cubic extension basis,
\[
\psi=A(y)+B(y)x+C(y)x^2,
\]
where deg A<=8 and deg B,deg C<=7. The two bases span the same space.

## 2. Exact divisor test, including repeated points

Let D=sum_P m_P[P], degree D=24, and suppose R=sum_P m_P P in the elliptic-curve group. Put Z=D+[-R], degree Z=25. Then
\[
Z\sim25[O]\quad\Longleftrightarrow\quad
\sum_Pm_PP+(-R)=O.
\]
By Riemann–Roch for a genus-one curve,
\[
dim L(25O-Z)=
\begin{cases}
1,&Z\sim25O,\\
0,&Z\not\sim25O.
\end{cases}
\]

For every affine rational point P=(x0,y0) on secp256k1, x0!=0: otherwise y0^2=7, contradicting that 7 is a quadratic nonresidue. Thus T=y-y0 is an unramified local parameter, and there is a unique Hensel series
\[
x_P(T)^3=(y_0+T)^2-7,\qquad x_P(0)=x_0.
\]

For each point P of multiplicity m_P, insert the m_P rows
\[
\left(
[T^j]\,b_1(x_P(T),y_0+T),\ldots,
[T^j]\,b_{25}(x_P(T),y_0+T)
\right),
\quad 0\le j<m_P,
\]
where b_1,...,b_25 is the displayed basis of L(25O). The resulting confluent matrix J_Z is 25-by-25 and satisfies
\[
\boxed{rank J_Z=24
\iff Z\sim25O
\iff \sum_Pm_PP=R.}
\]
If the divisor is not principal, the rank is 25.

This is the correct exact replacement for ordinary evaluation when points repeat. Repeating the ordinary evaluation row does not impose a higher-order zero and can produce a false rank deficiency. A jet row is required for every additional occurrence.

If R is affine and -R is also in the factor base, its multiplicity is incremented: the target zero and factor-base occurrence must be represented by consecutive jet rows. The neutral target R=O is a separate endpoint case and is not covered by the affine row construction in this cycle.

## 3. Distinct-point AG-code interpretation

Let S be a set of N distinct affine evaluation points, with -R appended as a tagged point if it is not already in S. The evaluation code
\[
C_L(S,25O)=\{(f(P))_{P\in S}:f\in L(25O)\}
\]
has dimension 25 when |S|>25, and minimum distance at least N-25.

A 25-point subset Z subset S with sum O gives a nonzero codeword vanishing on Z and therefore of weight N-25. Equivalently, the 25 evaluation columns indexed by Z are dependent, giving a weight-25 word in the dual code. The direct relation-search object is therefore a minimum-weight-25 dual codeword, not an independent generic low-weight problem.

The dual Goppa bound gives d_perp>=25; hence any nonzero dependency on exactly 25 distinct columns has all 25 coefficients nonzero. The jet matrix above extends the divisor criterion to multisets, but it should not be mislabeled as an ordinary Hamming-code minimum-distance test.

## 4. Exact C3 x C2 transform

Choose zeta^3=1, zeta!=1, and a lift x^3=y^2-7. A full signed CM block consists of
\[
P_{j,sigma}=(zeta^j x,sigma y),
\qquad j in {0,1,2}, sigma in {+1,-1}.
\]
Write z=y^2 and split each coefficient polynomial into parity parts:
\[
A(y)=A_e(z)+yA_o(z),\quad
B(y)=B_e(z)+yB_o(z),\quad
C(y)=C_e(z)+yC_o(z),
\]
with deg A_e<=4 and all five other channel degrees <=3.
For f(x,y)=A(y)+B(y)x+C(y)x^2, the six values in one CM block are
\[
f_{j,sigma}=A(sigma y)+zeta^j xB(sigma y)+zeta^{2j}x^2C(sigma y).
\]
Apply the normalized three-point Fourier transform:
\[
\begin{aligned}
U_{0,sigma}&=\frac13\sum_{j=0}^2 f_{j,sigma}=A(sigma y),\\
U_{1,sigma}&=\frac1{3x}\sum_{j=0}^2zeta^{-j}f_{j,sigma}=B(sigma y),\\
U_{2,sigma}&=\frac1{3x^2}\sum_{j=0}^2zeta^{-2j}f_{j,sigma}=C(sigma y).
\end{aligned}
\]
Then apply the parity transform:
\[
\begin{aligned}
A_e(z)&=(U_{0,+}+U_{0,-})/2,&
A_o(z)&=(U_{0,+}-U_{0,-})/(2y),\\
B_e(z)&=(U_{1,+}+U_{1,-})/2,&
B_o(z)&=(U_{1,+}-U_{1,-})/(2y),\\
C_e(z)&=(U_{2,+}+U_{2,-})/2,&
C_o(z)&=(U_{2,+}-U_{2,-})/(2y).
\end{aligned}
\]
Thus the transformed evaluation matrix is a direct sum of six univariate evaluation matrices at z_i=y_i^2:
\[
RS_{M,5}\oplus RS_{M,4}^{\oplus5}.
\]
The transform is invertible because p!=2,3 and xy!=0 on the rational secp256k1 points.

This is an exact block decomposition of the linear evaluation map.

## 5. Why this does not yet accelerate sparse witness search

The Fourier transform is a general invertible 6-by-6 transformation inside each orbit block. It preserves matrix rank, but not Hamming support.

A witness selecting one point from a CM block has a one-hot vector in the original six coordinates. Its Fourier transform has six nonzero coordinates. Thus a typical 24-point witness supported on 24 different CM orbits becomes supported in all six transformed channels on each of those 24 blocks. The six Reed–Solomon channels cannot be searched independently without losing the coupling that encodes the selected point type.

For scale, take the expected y-HASH values s≈10,821, M=s/3≈3,607 CM orbits and N=6M=21,642 signed points. Under the uniform 24-subset baseline:
\[
Pr(\text{all 24 points in distinct CM orbits})
=\prod_{i=0}^{23}\frac{6(M-i)}{N-i}
\approx0.9380735.
\]
So approximately 93.8% of 24-subsets have one selected point per CM block. The expected number of complete same-sign zero-sum CM triples in a uniform 24-subset is only
\[
2M\frac{(24)_3}{(N)_3}\approx8.64\cdot10^{-6}.
\]
These are combinatorial baseline values, not a proof that planted W-HASH witnesses have the uniform distribution. Nevertheless, they show why the CM transform by itself does not expose a large supply of local triple structure in a typical sparse witness.

A full same-sign triple P,alpha(P),alpha^2(P) is a zero-sum divisor and corresponds to a factor y-y0 of psi: if f vanishes at all three distinct roots of X^3-(y0^2-7), then the quadratic A(y0)+B(y0)X+C(y0)X^2 is identically zero, so y-y0 divides A, B and C. This is exact, but the uniform-subset estimate says such triples are rare in a 24-point witness.

## 6. Referee results

Added research/test_hash_y_ag_code_cm_transform.py.

The equivalent referee implementation was executed in the analysis runtime on E/F_163, where #E(F_163)=139, x!=0, y!=0 for all affine points, and zeta=58:
- principal degree-25 divisors: 49 nondegenerate trials, all jet matrices had rank 24;
- nonprincipal degree-25 divisors: 47 trials, all jet matrices had rank 25;
- repeated nonprincipal divisors: 47 trials, ordinary evaluation lost rank because of repeated rows, while the confluent jet matrix had rank 25;
- the six Fourier/parity channels matched the six coefficient-polynomial evaluations exactly;
- channel degree bounds were (4,3,3,3,3,3).

The committed standalone script has not yet been run by CI. The Sage secp256k1 factor-base constructor was not run in this cycle.

## 7. Cycle 4 decision

Keep: the confluent AG jet matrix as an exact witness referee; the six-channel decomposition as a fast representation for matrix construction, rank tests and norm calculations.

Do not claim: that six independent Reed–Solomon decoders solve CountHash, that the Fourier transform preserves sparse support, or that this gives a BSGS speedup.

Do not pursue as the production counter: a generic minimum-distance decoder for the transformed code. The sparse coupling remains the hard problem.

The production search still needs a HASH-specific mechanism that exploits the restricted root set of the degree-47 polynomial and the coupled six-channel syndrome, with a finite query cost. No such mechanism is established here.

## 8. Next bounded cycle

Cycle 5 should investigate the coupled syndrome directly:
1. Express each factor-base point as its six-channel block character vector and derive the exact 25-syndrome equations for a 24-point target decomposition.
2. Determine whether the six RS moment equations admit a joint Prony/Padé elimination that uses the known HASH support F_y without enumerating all 24-subsets.
3. Derive an explicit operation/memory count for the best resulting elimination.
4. If the elimination does not beat the 2^25.18 per-query gate, stop it and record the obstruction rather than presenting it as a speedup.

The W-HASH production counter and the interval speedup remain OPEN.
