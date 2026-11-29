# W-HASH — 20-minute Cycle 1: shared diagonal collector audit

Date: 2026-11-29

## Scope
Only the first bounded work unit was addressed: audit the shared small diagonal shift and determine whether it is integrated into a real decomposition collector.

## Finding: no production collector is present in this branch
The W-HASH-related executable sources currently present in the branch are Python/Sage research references. There is no production C++/CUDA/Rust decomposition collector or target-only decomposition backend to patch. In particular:
- `research/toy_w_hash_one_axis_shared_c.py` is a toy referee with a lookup-table oracle;
- `sorted_edgecore_index_counter_toy.py` is a recursive DFS-per-prefix counter;
- `research/hash_factor_base_roots.sage` constructs the factor base, but does not collect decompositions.

Therefore, the shared shift cannot honestly be marked as integrated into the production collector yet. The missing dependency is the actual target-only decomposition backend.

## Concrete improvement made to the one-axis reference
The old toy referee formed each training target by using the known discrete logarithm:
`ec_mul((a_i + c * logs[i]) % N, G)`.
That is acceptable as a toy identity check but is not an acceptable collector interface.

Patched `research/toy_w_hash_one_axis_shared_c.py` so the algorithmic path now uses only public points:
- training target: `R_i = [a_i]G + [c]F_i`, computed by EC scalar multiplication and point addition;
- final target: `R_0 = [a_0]G + Q`, where Q is the public target point;
- `recover_target` now receives Q, not its unknown logarithm;
- known toy logarithms are retained only in the external referee assertions after recovery.

The one-axis row equation remains
[
(B_0-cI)\ell=a,
]
and the determinant argument is unchanged: for fixed B0, `det(B0-zI)` is monic of degree g, so uniform c over L distinct values gives singular probability at most g/L, provided the accepted witness matrix B0 is independent of c. The latter follows because each `a_i -> [a_i]G+[c]F_i` is a bijection and the decomposition oracle is target-only with independent coins.

## Independent check after the refactor
On E/F_163, y^2=x^3+7, subgroup order 139, factor-base size 9, checked for every factor-base point, every a in F_139 and all 144 values c=1,...,144:
[
[a]G+[c]F_i=[a+c\ell_i]G.
]
All **180,144** point identities passed. This verifies the new public-point target construction against the toy discrete-log identity. The full 2,000-trial/exhaustive wrapper script has not yet been rerun after the refactor; the earlier full-run results belong to the pre-refactor version.

## Exact production collector contract
The eventual collector must expose the following interface without any secret/log inputs:
1. Choose one shared c uniformly from L=16Y distinct residues for the whole g-row batch.
2. For each row i, sample a_i uniformly and independently; compute R_i=[a_i]G+[c]F_i from public points.
3. Query the target-only restricted decomposition oracle on R_i; validate its returned signed factor-base witness against R_i.
4. Convert the witness to row b_i and store a_i; form A=B_0-cI.
5. Solve A ell=a over F_n; if singular, discard the whole batch and resample c.
6. For target Q_A, sample a_0 and query the same oracle on R_0=[a_0]G+Q_A; recover k_A=b_0·ell-a_0 mod n, range-check and independently verify [A+k_A]G=Q.

The production cost must separately account for [a_i]G, the short-scalar [c]F_i, point addition, oracle/count cost, rejected rows, singular-batch retries, matrix solve, and final verification. The one-axis shift removes the second full-width variable-base scalar multiplication used by the prior two-axis training target; it does not reduce the number of accepted decompositions or make the oracle fast.

## Cycle result
- Shared-shift algebra: derived and toy-checked.
- Public-point-only reference path: patched.
- Point identity check: 180,144/180,144.
- Full refactored toy regression: pending.
- Production collector integration: BLOCKED — no production target-only decomposition backend exists in this branch.
- Next bounded cycle should focus on the HASH-specific restricted counter / oracle, not on pretending a wrapper is a production collector.
