# W-HASH Cycle 9 — exact one-orbit counter; inter-orbit contraction remains the bottleneck

Date: 2026-11-30
Branch: `w-hash-pd2-sorted-closure`
Status: **local CM-orbit counter reported PASS; full restricted CountHash remains OPEN; no solve integration.**

## 1. New user-reported result

The user reports an exact secp256k1 restricted counter for one CM orbit, preserving the original `Generic` predicate, repeated points, and bit-prefix semantics:

- m=24;
- 1,794 terminal states;
- 1.27e18 admissible tuples counted;
- about 0.05 s versus 0.85 s for an independent coordinate DP in the same Python environment;
- full distributions and prefix answers agree.

The reduction uses a two-dimensional coefficient lattice for one CM orbit. The reported speed ratio is about 17x.

The user also reports that the two-point target tensor has been reduced constructively to a partial permutation matrix.

These are user-reported results in this cycle. The code, input fixture, exact state definition, timing harness, and rank matrices were not available in the current repository snapshot, so this report does not claim independent reproduction.

## 2. What the new results do and do not establish

For a CM orbit represented by F, the six signed point types are
[
{pm F, pmphi(F), pmphi^2(F)},
qquad phi^2+phi+1=0.
]
A tuple confined to this one orbit has sum
[
[a+blambda]F,qquad (a,b)inmathbb Z^2,
]
so its possible sums lie in a two-dimensional coefficient lattice. This explains why an exponential number of ordered tuples can collapse to a small number of exact terminal states. The reported 1,794-state counter is a genuine local quotient of the one-orbit computation, subject to independent source audit.

For distinct orbit representatives F_i, however, the global sum is
[
sum_i (a_i+b_ilambda)F_i.
]
The local coefficient pairs cannot simply be added as integer pairs: each pair is multiplied by a different group point F_i. The one-orbit lattice therefore does not automatically define a fixed-dimensional state space across orbits.

## 3. Distinct-orbit sector is the dominant sector

Using the prior y-HASH scale M=3,607 CM orbits and 6 signed point types per orbit (N=21,642), the uniform 24-subset baseline gives
[
Pr(	ext{all 24 points use distinct CM orbits})
=prod_{j=0}^{23}rac{6(M-j)}{6M-j}
=0.9380734759713923.
]
Thus the repeated-orbit sector is about 6.19% under this baseline, while the distinct-orbit sector is about 93.81%.

This is a combinatorial baseline only; it is not a planted-witness distribution theorem. Nevertheless, it gives the correct prioritization: the one-orbit counter is valuable for exact local semantics and repeated-orbit corrections, but the principal production task is the 24-distinct-orbit sector.

## 4. Meaning of the measured rank growth

The user reports ranks
[
6, 36, 216, 1296=6^q
]
after combining q=1,2,3,4 real HASH layers.

The natural interpretation is that the six choices in each new orbit remain independent in the accumulated sum representation: each additional orbit multiplies the explicit state space by six. The one-layer fiber dimension 141 does not cap the rank of a tensor product of multiple layers.

This is evidence for rank multiplication through four layers, not a theorem that rank is exactly 6^q for all q. The next audit should identify precisely whether the reported rank is:
- number of distinct group sums;
- rank of a matrix of encoded sum states;
- rank of a transfer tensor; or
- rank after target conditioning.

Those quantities are not interchangeable.

## 5. Why the two-point partial permutation is not yet a 24-point compression

For a fixed target R, the two-point relation is
[
T_R(P,Q)=1[P+Q=R].
]
On the full group this is a permutation; restricted to two finite supports it is a partial permutation. Hence, once one side is materialized, each point on that side has at most one complement on the other side.

This makes the final two-point join efficient. It does not generate the partial sums of 11 or 12 orbit choices.

For a fixed set of 24 distinct orbit labels, a direct 12+12 split has up to
[
6^{12}=2,176,782,336
]
partial sums per side, with
[
log_2(6^{12})=31.01955.
]
That is about 57.26 times the current (2^{25.18}) per-count-call ceiling, even before the much larger task of selecting the 24 orbit labels from the full factor base. This is a cost warning for explicit sum-list generation, not a lower bound against implicit algebraic algorithms.

A partial permutation at the final join cannot by itself remove the exponential cost of producing the two partial-sum sets.

## 6. Exact global formulation to retain

Let (F_Y(Y)) denote the global y-support polynomial
[
F_Y(Y)=prod_{t=0}^{Y_0-1}(h(Y)-t),
qquad Y_0=10,821.
]
For an affine target R=(u,v), the cubic norm certificate gives
[
N(Y)=A(Y)^3+(Y^2-7)B(Y)^3+(Y^2-7)^2C(Y)^3
-3(Y^2-7)A(Y)B(Y)C(Y),
]
with the previously established degree bounds and target boundary condition, and
[
N(Y)=(Y+v)G(Y),qquad deg G=24.
]
The support condition is
[
G(Y)mid F_Y(Y)^{24},
]
with the exact liftable-root filter and branch multiplicities retained.

The local orbit counter is a restriction of this global divisor/norm problem to one CM orbit. A true inter-orbit contraction must use the common global polynomial (F_Y) and the low-dimensional norm parameterization, rather than tensoring independent six-state orbit tables in the group algebra.

Equivalent exact test formulation: write P_{Y_0}(T)=product_{t=0}^{Y_0-1}(T-t), so F_Y(Y)=P_{Y_0}(h(Y)). In the quotient algebra (mathbb F_p[Y]/(G)), let M_h be multiplication by h(Y). Then
[
Gmid F_Y^{24}
quadLongleftrightarrowquad
P_{Y_0}(M_h)^{24}=0.
]
For squarefree G, P_{Y_0}(M_h)=0 suffices. This is an exact support test for a candidate G, not a method to find G. Its value is that it turns support membership into a 24-dimensional multiplication-matrix condition which can be combined with the cubic norm equations without enumerating the roots one by one.

## 7. Next research cycle — one precise target

Do not spend another cycle optimizing the already successful one-orbit DP. Do not attempt a naive tensor product of local counters or an explicit 12+12 sum-list join.

The next target is a **global norm-image / support-divisor contraction**:

1. Parameterize the target-constrained cubic norm family by its 23 free coefficients (after the monic normalization and boundary condition).
2. Express (Gmid F_Y^{24}) through the multiplication matrix (M_h) modulo G.
3. Determine whether the combined equations admit a sparse elimination, low-rank Jacobian, or subresultant representation whose cost is polynomial in 24 and (log p), rather than exponential in the number of selected CM orbits.
4. Preserve the exact branch-choice multiplicities and the original `Generic`/prefix semantics. The norm polynomial alone does not remember which of the three x-branches was selected at each y-root.
5. Prove a rank or degree bound before implementing. If the only representation still has rank (6^q), stop that route and record the obstruction.
6. Charge all 361 prefix queries, setup, retries, memory, and final ([k]G=Q) verification against the (2^{25.18}) gate for W=2^140; separately resolve the W=2^67 BSGS deficit.

## 8. Status

- One-CM-orbit exact counter: **USER-REPORTED PASS; source audit pending**.
- One-orbit two-dimensional coefficient-lattice compression: **USER-REPORTED PASS**.
- Two-point target tensor partial permutation: **USER-REPORTED PASS**.
- Multi-orbit rank growth 6,36,216,1296: **USER-REPORTED OBSERVATION; exact rank notion needs source-level clarification**.
- Full inter-orbit restricted count: **OPEN**.
- Full 361-query budget and production competitiveness: **OPEN**.
- x-HASH factor base with complete CM orbits: **not present per user report**.
- `solve` unchanged.

The user-reported code and rank fixtures should be added to the branch before any independent PASS label or solve integration.
