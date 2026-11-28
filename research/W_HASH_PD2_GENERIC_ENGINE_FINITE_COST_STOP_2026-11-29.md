# Branch W — finite-cost audit of the generic EdgeCore counting backend

Date: 2026-11-29

Status: GENERIC EDGECORE BACKEND PAUSED FOR COMPETITIVENESS. The local HashForms and padding work remains useful for semantics and correctness, but the existing L65/L104 universal counting bound does not certify a practical restricted counter.

## 1. Exact finite-width floor

The existing EdgeReq from L65_Fam requires

2^Pb(r,G,n) <= V,

where

Pb(r,G,n) = Ub(r,n)/G + Wm(r,n),
Wm(r,n) = 20,532 * (r+1) * Xs(n)^3,
Xs(n) >= 1.

Therefore Pb >= Wm >= 20,532*(r+1), independently of the value of G.

For the actual m=24 HASH decomposition, r=m-1=23:
- Wm >= 20,532*24 = 492,768 bits;
- hence any V satisfying EdgeReq has V >= 2^492768.

For the dimension-padded r=176 candidate:
- Wm >= 20,532*177 = 3,634,164 bits;
- hence V >= 2^3,634,164.

These are lower bounds on the V parameter required by the existing universal EdgeReq interface. They are not claims about the actual running time of a custom algorithm.

## 2. Existing Lean engine certificate

L104_Engine.engCost_longHF hardcodes DB=200 and gives

Cmd.run cost <= c * (V+1)^4808,

with c = 200 * (4 * 4096^200)^4 and log2(c) approximately 9,615.64.

Combining this certificate with V >= 2^Pb gives a certified upper-bound exponent no smaller than:
- r=23: 4808*492,768 = 2,369,228,544, plus log2(c);
- r=176: 4808*3,634,164 = 17,473,060,512, plus log2(c).

Even the formal DB=100 analogue would still have a constant of order 2^4,816 and exponent 2,408, so it would not yield a finite practical certificate.

The target break-even ceiling for W=2^140 is only 2^25.18 group-operation equivalents per restricted count call. The current generic EdgeCore/L104 bound is therefore unusable as a proof of that finite threshold. This is a failure of the current *certificate*, not a lower bound on every possible implementation of the underlying count.

## 3. Decision

- Keep L105_HashSlots and L105_HashForms as correctness/semantics infrastructure.
- Keep the exact padding cardinality theorem as a possible way to reuse generic frame lemmas.
- Pause the generic L65/L104 universal counting backend as the practical restricted counter. Do not spend the main optimization budget trying to make its existing 4808-degree certificate meet 2^25.18.
- The next main research target is a HASH-specific counter that exploits the exact structure of the 24-point system and has its own finite operation/memory bound, rather than inheriting the universal EdgeReq floor.

## 4. Required new counter properties

A replacement counter must:
1. accept the persistent sorted factor-base index table and a target R;
2. count decompositions modulo a selected small prime, or produce a one-sided verified witness, without enumerating all m-tuples;
3. reuse sorted-prefix state rather than rerunning a full DFS for each of 361 index bits;
4. exploit the 47-step Horner chains, local modular curve equations, strict sorted gaps and the 24-step elliptic addition chain;
5. expose exact query count, field multiplications, curve additions, memory traffic, peak memory and preprocessing;
6. meet the W=2^140 ceiling of 2^25.18 group-operation equivalents per index count call, including all amortized table costs;
7. then be re-optimized for the W=2^67 attempt-count gate.

Potential avenues to test are a direct separator/variable-elimination algorithm specialized to the HashForms incidence graph, a blockwise arithmetic-circuit contraction that fuses the Horner chains with the sorted prefix, and a target-only sparse witness solver. Each must be analyzed from its actual separator sizes and finite state counts; no generic treewidth claim is enough.

No practical speedup is claimed. The production restricted counter remains OPEN.
