# Branch W — competitiveness and one-axis small-diagonal reduction

Date: 2026-11-29

Status: paper-level derivation only. No production counter or speedup is claimed.

## Competitive target

A generic-group algorithm for an interval of width W needs Omega(sqrt(W)) group queries: after t queries, every computed point is a formal aG+bQ; each pair of distinct expressions collides for at most one k in the interval, so O(t^2) pairs give success O(t^2/W). A speedup must use non-generic curve-coordinate/field structure.

The current m=24 W-HASH record has Y=10,821 and 3.27e10=2^34.929 target-oracle attempts. The W-audit BSGS references are 0.38*sqrt(W):
- W=2^67: 4.616e9=2^32.104. Current target-attempt cap is already 7.084 times larger; no speedup is certified for this workload.
- W=2^140: 4.486e20=2^68.604. With 361 index-prefix calls per target, total count calls are 1.18047e13=2^43.424; each call must average below 2^25.180 group-operation equivalents, before setup and all other costs. With 6,169 full-bit calls the threshold is 2^21.085. These are necessary break-even ceilings, not measured costs.

## One-axis shared-small-diagonal system

Fix canonical factor-base points F_1,...,F_g with unknown logs ell_j. Choose one shared c uniformly from S={1,...,L}, and independent uniform a_i in F_n. Set R_i=[a_i]G+[c]F_i. For every fixed c, a_i -> R_i is a bijection, so the full target vector is uniform and independent of c. A target-only witness oracle using fresh independent coins returns B_0=(b_ij) independently of c, even after conditioning on accepted rows.

Each decomposition R_i=sum_j b_ij F_j gives
(B_0-cI) ell = a mod n.

For fixed B_0, det(B_0-cI) is a nonzero polynomial in c of degree exactly g with leading coefficient (-1)^g. Thus a uniform c in any L-element set gives rank failure at most g/L. Since g<=Y=10,821:
- L=4Y=43,284: c is 16-bit; rank failure <=1/4.
- L=16Y=173,136: c is 18-bit; rank failure <=1/16 and expected rank-batch retries <=16/15.

This replaces g independent full-field diagonal tags and removes the per-row [v_i]Q term of the two-axis construction. The matrix is a sparse signed witness matrix shifted by cI; a matvec is B_0 x - c x. Rows have at most m+1 nonzeros.

After solving ell, use one fresh a_0 and a final target-only query R_0=[a_0]G+Q_A, where Q_A=Q-[A]G. If b_0 is the witness, k_A=b_0 dot ell-a_0 mod n. Range-check 0<=k_A<W and verify [A+k_A]G=Q.

The construction still needs g training decompositions plus one target decomposition. It does not reduce the current target-attempt bound and does not remove the restricted-count bottleneck. It is a constant/bit-cost optimization, not yet a demonstrated BSGS speedup.

## Exact HASH factor-base root polynomial

For h(X) of degree 47 and Y<p, define
H_Y(T)=product_{t=0}^{Y-1}(T-t),
F_Y(X)=H_Y(h(X)),
R_Y(X)=gcd(F_Y(X),X^p-X).

Because X^p-X is the squarefree product of X-x over x in F_p, R_Y is exactly the squarefree product of HASH-selected x values satisfying h(x) in {0,...,Y-1}. It divides X^p-X and splits completely. Factor R_Y, sort the roots, test x^3+7 for quadratic residuosity, and lift to canonical curve points/signs.

At m=24, deg F_Y<=47Y=508,587. Product-tree construction, modular exponentiation X^p mod F_Y, gcd, and complete splitting give an exact route to build the persistent factor-base table without scanning all p values. Expected fast-arithmetic complexity is O(M(47Y) log p) plus factorization/lifting terms; the best implementation versus separate degree-47 fiber factoring still requires benchmarking.

## Required next gates

1. Formalize the shared-c proof, including independence after target-only oracle acceptance.
2. Implement and benchmark the one-axis sparse relation collector and residual-verified solve.
3. Implement the factor-base root-polynomial constructor and persistent index table.
4. Replace the recursive DFS toy with a production HASH restricted counter.
5. Prove/measure the 2^25.180 per-index-query ceiling for W=2^140.
6. Derive a genuinely interval-sensitive improvement for W=2^67; the current m=24 bound fails its BSGS comparison.

No Lean certification, production implementation, or speedup claim is made.
