# W-HASH — exact ordered-count quotient and Pell–Abel norm core

Date: 2026-11-29

Status: **new exact combinatorial reduction and exact genus-one norm representation; production CountHash remains OPEN.** No secp256k1 speedup or finite runtime claim is made.

## 1. Exact semantics

Let \(\mathcal B\subset E(\mathbb F_p)\setminus\{O\}\) be the signed HASH factor base, with a fixed total order on point types. For \(m=24\), define

\[
\mathrm{Gen}(P_1,\ldots,P_m)
\iff
\forall k=0,\ldots,m-2:
S_{k+1}\ne O,\quad x(S_{k+1})\ne x(P_{k+2}),
\]
where \(S_j=P_1+\cdots+P_j\).

The target count is the exact ordered count
\[
C(R,\pi,q)=
\#\{(P_1,\ldots,P_m)\in\mathcal B^m:
\sum_iP_i=R,\ \mathrm{Gen},\
\operatorname{enc}(P_1,\ldots,P_m)\succeq\pi\}\pmod q.
\]

No global distinct-x condition is imposed.

## Relation to the 2026-11-28 exact-DP prototype

The earlier W-HASH-COUNT close-out already implemented the exact dense
group-state recurrence
`D_r(S)=sum_{Q in F} admissible(S,Q) D_{r-1}(S+Q)`, with
`O(m |G| |F|)` transitions and shared suffix layers for prefix extraction.
It was independently checked on E/F_163, but its secp256k1 state space is
about `2^273.99` transitions and is infeasible.

The present result is **not** a claim that the dense DP has become fast.
It factors the same ordered count into (i) a count/enumeration of canonical
signed multisets satisfying the target sum and (ii) an exact per-multiset
Generic-order weight. The new contribution is the bounded multiset-state
weight calculation, its sparse first-bad-edge correction, and the
Pell–Abel representation of the target-sum divisor. The global task of
finding or counting all such divisors remains the central unresolved
problem. This distinction is important: the quotient alone does not reduce
the worst-case cost of the global subset-sum search.

## 2. Quotient ordered tuples by their unique multiset

Every ordered tuple has a unique multiplicity vector
\(a=(a_1,\ldots,a_r)\), where the distinct signed point types are
\(P_1,\ldots,P_r\), \(\sum_i a_i=m\). Its group sum depends only on \(a\).

For each multiset \(a\), let \(W_\pi(a)\) be the number of its distinct value-orderings that satisfy the original Generic predicate and prefix \(\pi\). Then the following is an exact partition, not an approximation:

\[
\boxed{
C(R,\pi,q)=
\sum_{\substack{a\in\mathbb N^r\\
\sum a_i=m\\
\sum [a_i]P_i=R}}
W_\pi(a)\pmod q.
}
\]

Repeated copies are indistinguishable. Thus a path that appends point type \(i\) is counted once, not \(a_i-c_i\) times.

### 2.1 Exact subset/multiset DP

A state is \(c=(c_1,\ldots,c_r)\), \(0\le c_i\le a_i\), with partial sum
\(S(c)=\sum_i[c_i]P_i\). For a complete fixed prefix, initialize at its
multiplicity vector \(c_0\), after checking that the prefix itself is Generic.

The number \(D(c)\) of valid completions satisfies

\[
D(a)=1,
\]

\[
D(c)=
\sum_{\substack{i:c_i<a_i\\
|c|=0\ \lor\
(S(c)\ne O\ \land\ x(S(c))\ne x(P_i))}}
D(c+e_i).
\]

For a partial next label, restrict the first transition to point types whose
encoding begins with the remaining prefix bits. If the prefix is empty, the
first point is unrestricted by Generic, exactly as in the source definition.

The state count is bounded by
\[
\prod_i(a_i+1)\le 2^m=2^{24}.
\]
This replaces explicit enumeration of up to \(24!\) permutations by a
\(2^{24}\)-state dynamic program. It is exact for repeated signed points,
opposite signs with the same x, and arbitrary prefix lengths.

### 2.2 Sparse first-forbidden-transition correction

The full DP has at most \(r2^{24}\) transitions. There is a second exact
form that is much cheaper when only a small number of transitions violate
Generic.

For a state \(c\), call \(c\to c+e_i\) forbidden when \(c\ne0\) and either
\(S(c)=O\) or \(x(S(c))=x(P_i)\). Let \(\mathcal E\) be this set of bad edges.
Every invalid ordering has a unique *first* bad edge.

Let \(T(z)=|z|!/\prod_i z_i!\), the number of distinct orderings of a
multiset \(z\). Let \(V_\pi(c)\) count valid prefixes reaching state \(c\)
without an earlier bad edge. For a complete prefix with multiplicity vector
\(c_0\),

\[
V_\pi(c)=T(c-c_0)-
\sum_{\substack{(d,i)\in\mathcal E\\d+e_i\le c}}
V_\pi(d)\,T(c-d-e_i).
\]

The exact completion weight is therefore

\[
\boxed{
W_\pi(a)=T(a-c_0)-
\sum_{(d,i)\in\mathcal E}
V_\pi(d)\,T(a-d-e_i).
}
\]

For a partial next-label prefix, replace \(T(c-c_0)\) by the sum over
allowed first point types; the fixed-prefix state has \(V_\pi(c_0)=1\).
The committed reference implements this case as well.

This formula subtracts disjoint classes indexed by the first bad edge.
It does not use inclusion–exclusion over all bad edges and does not double
count orderings.

A production implementation can enumerate the multiset lattice in
mixed-radix Gray-code order, updating \(S(c)\) by one addition or subtraction,
and store only bad edges. If the bad-edge set is small, the correction is
sparse. If it is large, fall back to the full \(O(r\prod(a_i+1))\) DP.
The worst-case exact bound remains \(O(24\cdot2^{24})\) small-integer
transitions plus at most \(2^{24}\) group additions for state-sum discovery.

For a random distinct-point multiset, a fixed transition has probability at
most \(3/(n-1)\) of being bad under the independent-uniform-point model:
\(S(c)=O\) contributes at most \(1/(n-1)\), and
\(x(S(c))=x(P_i)\) contributes at most \(2/(n-1)\).
There are \(r2^{r-1}\) candidate transitions. This is a distributional
estimate only; the implementation checks every candidate transition and
does not rely on the estimate for correctness.

## 3. New symmetric sum certificate: Pell–Abel norm identity

The sequential elliptic addition chain is not necessary to certify the
*unordered divisor sum*. There is a compact exact genus-one representation.

Let \(E:y^2=f(X)=X^3+7\), let \(R=(u,v)\ne O\), and let
\(D=P_1+\cdots+P_{24}\) be an effective divisor of degree 24 supported on
the signed HASH factor base, with multiplicities allowed.

By Abel's theorem,
\[
\sum_iP_i=R
\quad\Longleftrightarrow\quad
D\sim 23[O]+[R].
\]
Thus there is a rational function \(\phi\), unique up to a nonzero scalar,
with
\[
\operatorname{div}(\phi)=D-23[O]-[R].
\]

Set
\[
\psi=(X-u)\phi.
\]
Since \(\operatorname{div}(X-u)=[R]+[-R]-2[O]\),
\[
\operatorname{div}(\psi)=D+[-R]-25[O].
\]

Every function regular away from \(O\) on this Weierstrass model has the
form \(A(X)+B(X)y\). The pole bound 25 at \(O\), where
\(\operatorname{ord}_O(X)=-2\) and \(\operatorname{ord}_O(y)=-3\), gives
\[
\deg A\le12,\qquad \deg B\le11.
\]
The zero at \(-R=(u,-v)\) gives
\[
A(u)-vB(u)=0.
\]
The pole order 25 forces \(\deg B=11\) with nonzero leading coefficient.
Normalize \(B\) to be monic. This makes \(A,B\) unique for the divisor \(D\).

Taking the quadratic norm from \(\mathbb F_p(E)\) to \(\mathbb F_p(X)\),
\[
(A+By)(A-By)=A^2-fB^2,
\]
the x-projection of the zero divisor is exactly
\((X-u)\prod_i(X-x(P_i))\). Since \(B\) is monic of degree 11, the
leading coefficient of \(A^2-fB^2\) is \(-1\). Therefore

\[
\boxed{
A(X)^2-(X^3+7)B(X)^2
=-(X-u)\,G(X),\qquad
G(X)=\prod_{i=1}^{24}(X-x(P_i)).
}
\]

Conversely, a normalized pair \(A,B\) satisfying this identity and
\(A(u)-vB(u)=0\) determines the zero divisor of
\(\phi=(A+By)/(X-u)\), hence a unique signed multiset \(D\) with sum \(R\).
Repeated x-coordinates are represented by repeated factors of \(G\);
the multiplicity is split between the two points above x by the local
orders of vanishing of \(A+By\). For secp256k1 there are no rational
affine 2-torsion points, so the x-map is unramified on the factor base.

Let \(F_{\mathcal B}(X)\) be the squarefree product of all x-seeds in the
HASH factor base. The support condition is exactly
\[
G(X)\mid F_{\mathcal B}(X)^{24}.
\]
Thus normalized Pell–Abel pairs satisfying the norm identity and this
divisibility condition are in bijection with signed HASH multisets of
size 24 summing to R. This is an exact symmetric replacement for the
ordered addition chain; it does not impose distinct x-coordinates.

### 3.1 Fast support verification for a candidate norm

For a candidate normalized pair \\(A,B\\), first compute the monic degree-24
polynomial
\\[
G(X)=-\\frac{A(X)^2-(X^3+7)B(X)^2}{X-u}.
\\]
The boundary equation guarantees divisibility by \\(X-u\\). The support
condition (G\mid F_{\mathcal B}^{24}) can be checked without enumerating
24-tuples and without expanding (F_{\mathcal B}^{24}):

1. Compute the squarefree decomposition of \\(G\\) using
   \\(\\gcd(G,G')\\).
2. Factor its squarefree factors over \\(\\mathbb F_p\\) (degree at most 24).
3. Check that every resulting root is in the sorted HASH x-seed table.
4. Retain the multiplicity from the squarefree decomposition; it is at most
   24 automatically.

Since (F_{\mathcal B}) is squarefree and splits into exactly the HASH
x-seeds, this is equivalent to (G\mid F_{\mathcal B}^{24}), including
repeated roots. For secp256k1 no rational affine 2-torsion point occurs, so
every table x-seed has two signed lifts.

This is a fast *candidate verifier* (small-degree factorization plus at most
24 table lookups), not a candidate generator. Finding the normalized
\\(A,B\\) remains the hard problem.

### 3.2 Candidate network structure

A possible HashNormEdgeCore can use:
- nondecreasing x-seeds \(x_1\le\cdots\le x_{24}\), with zero gaps allowed;
- a product recurrence for \(G=\prod_i(X-x_i)\) (300 nonconstant
  coefficient variables and 300 local recurrence equations);
- 13 coefficients of \(A\), 11 free coefficients of monic \(B\);
- a quadratic multiplication circuit for \(A^2\) and \(B^2\), followed by
  26 coefficient equations for the norm identity;
- one boundary equation \(A(u)-vB(u)=0\);
- the existing HASH membership and modular curve-lift gadgets.

This removes the 24-step generic addition chain and its intermediate
slope/partial-sum witnesses. The actual incidence width and compiled cost
must still be measured; no speedup follows merely from the smaller
algebraic description.

## 4. Exact toy verification

Committed reference:
research/w_hash_ordered_count_multiset.py.

Fixture: \(E/\mathbb F_{101}:y^2=x^3+2x+3\), \(m=4\), deterministic
9-seed HASH table, 17 signed point types.

Checks:
- direct ordered enumeration agrees exactly with canonical multiset
  enumeration plus permutation DP;
- repeated signed points and opposite signs at the same x are included;
- full point prefixes and partial bit prefixes are checked;
- sparse first-forbidden-edge correction agrees with the full DP;
- exact equality is checked before reducing modulo q, and residues are
  also checked for \(q\in\{2,7,2027,65537\}\);
- Hermite-jet construction recovers normalized \(A,B\) and verifies
  \(A^2-fB^2=-(X-u)G\) for every tested degree-4 multiset whose target is
  affine and not a 2-torsion point, including repeated signed points.

These are small-field reference checks, not a Lean proof or a production
secp256k1 benchmark.

## 5. What this solves and what remains open

Solved exactly:
1. The ordered Generic count is a weighted sum over canonical signed
   multisets; no distinct-x assumption is needed.
2. The exact permutation weight can be computed by a bounded multiset DP,
   with a sparse correction based on first forbidden transitions.
3. The elliptic sum condition has a symmetric Pell–Abel norm certificate
   that handles multiplicities and removes the sequential addition chain.

Still open — the main CountHash bottleneck:
1. A fast exact method to count/find normalized Pell–Abel pairs whose
   degree-24 norm factor \(G\) divides \(F_{\mathcal B}^{24}\), without
   enumerating all degree-24 divisors or all 24-tuples.
2. Integration of the signed-divisor extraction (local branch valuations)
   and \(W_\pi(D)\) into the modular count engine.
3. A finite operation and memory bound below the W=2^140 per-query
   break-even ceiling, including setup and all prefix queries.
4. A separate W=2^67 competitiveness proof.

The Pell–Abel form points to a concrete next target: a specialized
function-field Padé/subresultant or norm-sieve counter for the 24-degree
divisor condition. The universal L65/L104 EdgeCore backend remains paused
for competitiveness; it is not being relabelled as the fast counter.

## References

- Abel's theorem identifies \(E(k)\) with \(\operatorname{Pic}^0(E)(k)\);
  Riemann–Roch on an elliptic curve gives
  \(\dim L(D)=\deg D\) for positive-degree divisors. See Thomas Krämer,
  Lectures on Elliptic Curves, Theorems 5.5 and 5.7.
