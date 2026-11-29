# W-HASH Cycle 10 — CM-orbit rank audit and signed-support correction

Date: 2026-11-30
Branch: `w-hash-pd2-sorted-closure`
Status: **one-orbit result retained as a local module; dominant distinct-orbit join remains OPEN; Cycle 9 support polynomial corrected; no solve integration.**

## 1. Evidence boundary

The user reports an exact secp256k1 one-CM-orbit counter for m=24:
- 1,794 terminal states;
- 1.27e18 admissible tuples;
- about 0.05 s versus 0.85 s for an independent coordinate DP in the same Python environment;
- exact agreement of full distributions and bit-prefix answers;
- original `Generic` predicate and repeated points preserved.

The user also reports multi-orbit sum-space ranks 6,36,216,1296 for 1,2,3,4 real HASH layers, and a two-point target tensor reduced to a partial permutation matrix.

The new implementation, fixtures, precise rank matrices, and timing harness were not present in the inspected branch snapshot. These are therefore recorded as user-reported, not independently reproduced.

## 2. Exact local geometry: the one-orbit state space is an A2 lattice

Let the CM endomorphism act by λ, with λ^2+λ+1=0. The six signed point types in one orbit are
[
{pm F, pmlambda F, pmlambda^2F}.
]
In the integral basis (1,λ), their coefficient vectors are
[
(1,0),(-1,0),(0,1),(0,-1),(-1,-1),(1,1).
]
Thus every q-step sum confined to one orbit is a walk on the A2 root lattice. For q>=2, the unrestricted q-step support is the hexagon
[
H_q={(a,b)inmathbb Z^2:max(|a|,|b|,|a-b|)le q},
]
whose number of lattice points is
[
|H_q|=1+6(1+cdots+q)=1+3q(q+1).
]
At q=24 this is 1,801 possible coefficient pairs before the path-level `Generic` restrictions. The reported 1,794 terminal states are consistent with a seven-state reduction by the exact path constraints, but that attribution requires the source/state definition and is not independently asserted here.

This explains the large local tuple compression: many ordered 24-tuples have the same pair (a,b), hence the same group sum (a+bλ)F. It does not imply a fixed-dimensional state space across different orbit representatives.

## 3. Why the cross-orbit rank grows multiplicatively

For q distinct CM orbits with representatives F_i=[ℓ_i]G, a one-point-per-orbit choice has sum
[
S_sigma=sum_{i=1}^q c_{sigma_i}F_i,
qquad c_{sigma_i}in C:={pm1,pmlambda,pmlambda^2}.
]
The A2 coefficient pairs for different orbits multiply different F_i. They cannot be added into one common (a,b) lattice coordinate.

There is a useful exact probability calculation under the independent-uniform-log model. For two distinct signatures σ≠τ,
[
S_sigma-S_	au=sum_i(c_{sigma_i}-c_{	au_i})ell_i
]
is uniform in ℓ_i if at least one coefficient difference is nonzero. Hence a fixed pair collides with probability 1/n. By a union bound,
[
Pr[	ext{any collision among the }6^q	ext{ sums}]
le inom{6^q}{2}/n.
]
For q=24 and secp256k1 n,
[
log_2inom{6^{24}}2-log_2 napprox -132.92.
]
So under that model, all 6^24 sums for 24 fixed distinct orbit labels are distinct with overwhelming probability. This explains the observed 6,36,216,1296 progression if the reported “rank” means number of distinct group sums. It is **not** a proof about the actual HASH orbit logs. If “rank” means matrix rank or tensor rank, the exact matrix, base field, and rank definition are needed; those notions are not interchangeable.

## 4. The distinct-orbit sector dominates

At the reported y-HASH scale M=3,607 CM orbits and six signed point types per orbit, the uniform 24-subset baseline gives
[
Pr(	ext{24 distinct CM orbits})
=prod_{j=0}^{23}rac{6(M-j)}{6M-j}
=0.9380734759713923.
]
This is a baseline, not a planted-witness theorem. It nevertheless means the one-orbit counter directly covers only a small repeated-orbit sector; the main production problem is the 24-distinct-orbit sector.

For that sector, the full candidate count is
[
inom{3607}{24}6^{24},qquad
log_2=266.488819.
]
A fixed balanced split of the 3,607 orbit labels into 1,803 and 1,804 labels has a 12-per-side list size
[
inom{1803}{12}6^{12},qquad
log_2=131.925376.
]
This is already above the generic √ n exponent 128, before other split sizes, disjointness bookkeeping, prefix queries, memory traffic, and verification. If all orbit labels are allowed on either side, the half-list grows to
[
inom{3607}{12}6^{12},qquad log_2=143.956673.
]
The two-point partial-permutation target tensor makes the final complement lookup cheap once one side is materialized; it does not reduce the cost of generating these lists. These are explicit-list cost calculations, not lower bounds against an implicit coordinate-level algorithm.

## 5. Cycle 9 erratum: support polynomial must include sign closure

The Cycle 9 report wrote
[
F_Y(Y)=prod_{t=0}^{Y_0-1}(h(Y)-t).
]
That is the support polynomial for the one-sided set T_y={y:h(y)<Y_0}. It is **not** the support polynomial of the actual sign-closed factor base.

The committed builder `research/hash_y_factor_base_roots.sage` explicitly defines
[
mathcal B_y={pm(x,y): h(y)<Y_0, x^3=y^2-7}
]
and records the membership rule
[
h(y(P))<Y_0quad	ext{OR}quad h(-y(P))<Y_0.
]
Therefore the correct sign-closed hash polynomial is
[
P_{Y_0}(T)=prod_{t=0}^{Y_0-1}(T-t),qquad
S_{Y_0}(Y)=P_{Y_0}(h(Y))P_{Y_0}(h(-Y)).
]
The second factor is h(-Y), not -h(Y).

The exact rational/liftable support can be encoded by
[
C(Y)=(Y^2-7)^{(p-1)/3}-1,qquad R_p(Y)=Y^p-Y,
]
and
[
H(Y)=S_{Y_0}(Y),C(Y),R_p(Y).
]
On secp256k1, 7 is a quadratic nonresidue, so Y^2-7 is never zero for rational Y; C(Y)=0 is exactly the nonzero-cube condition for a rational x-lift. R_p restricts to F_p roots.

For the degree-24 support divisor G, the exact corrected condition is
[
oxed{Gmid H(Y)^{24}.}
]
If G is squarefree, this simplifies to G|H. In the quotient algebra A=F_p[Y]/(G), with M_Y multiplication by Y, the equivalent matrix test is
[
oxed{H(M_Y)^{24}=0;}
]
for squarefree G, H(M_Y)=0. All factors are polynomials in M_Y and commute. This remains a support test for a candidate G, not a generator for finding G. The cubic norm's branch-jet data is still required to recover which x-branch was selected at each y-root.

### Small-field counterexample to the one-sided formula

A direct F_163 test with Y_0=30 and a degree-47 polynomial h gives y=53 with
[
y^2-7=31,qquad 31^{54}=1pmod{163},
]
so the cubic fiber is rationally liftable, while
[
h(53)=76
otin[0,30),qquad h(-53)=25in[0,30).
]
Thus the factor-base sign-closure includes y=53, but P_30(h(53))=29 mod 163 is nonzero; P_30(h(-53))=0. The one-sided Cycle 9 test rejects a valid sign-closed support root, while the corrected product accepts it.

The 48 coefficients (ascending order) for this reproducible test are:
[
(35,149,14,85,89,76,23,43,79,0,52,25,60,87,161,96,67,18,148,131,146,159,6,18,51,101,83,51,47,16,55,51,88,23,66,150,79,70,144,33,17,159,70,114,137,82,32,72).
]

This erratum corrects the global support condition only. It does not invalidate the cubic norm identity or the user-reported local orbit counter.

## 6. Decision and next target

Retain:
- the one-orbit A2-lattice counter as a local exact module, pending source/fixture audit;
- the two-point partial permutation as a final-complement lookup;
- the cubic norm and confluent branch jets as exact witness certificates;
- the corrected sign-closed support matrix condition above.

Do not:
- tensor independent six-state orbit tables and call that a global compression;
- use explicit 12+12 sum lists as the production counter;
- infer a tensor-rank theorem from the four observed values 6,36,216,1296;
- change `solve`, `Generic`, factor-base configuration, or control points.

Next mathematical target: formulate the **squarefree 24-distinct-orbit sector** as a target-constrained cubic-norm image intersected with the corrected sign-closed liftable support divisor. Derive the Jacobian/subresultant rank of the 24 remainder equations in the 23 normalized norm parameters. Establish a finite algebraic elimination cost before implementation. The one-orbit local DP handles repeated-orbit corrections; it cannot substitute for this dominant sector.

Full restricted CountHash, all 361 prefix queries, and the 2^25.18 per-call budget remain OPEN.
