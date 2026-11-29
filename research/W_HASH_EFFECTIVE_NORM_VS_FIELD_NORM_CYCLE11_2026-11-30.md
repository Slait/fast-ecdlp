# W-HASH Cycle 11 — local cubic norm tests do not enforce the effective divisor

Date: 2026-11-30
Branch: `w-hash-pd2-sorted-closure`
Status: **a tempting local-norm shortcut is closed as a complete witness test; it may remain a cheap necessary filter. The exact effective norm/divisor condition is still required.**

## 1. The tempting connection

The projection
[
pi:E: X^3=Y^2-7longrightarrowmathbb P^1_Y
]
is a cyclic degree-three cover when p=1 mod 3 and Y^2-7 is not a cube in F_p(Y). Its Galois automorphism is α(X,Y)=(ζX,Y).

For a rational function φ on E,
[
operatorname{div}(N_{pi}φ)=pi_*(operatorname{div}φ).
]
Thus a desired divisor D=P_1+...+P_m with sum R is represented by a function whose divisor is D-(m-1)O-R (or, after multiplying by X-u, by the cubic norm polynomial used in the main branch).

This suggests asking whether a rational function such as
[
f(Y)=G(Y)/(Y-v)
]
is a field norm from F_p(E) to F_p(Y), and using the Hasse norm theorem to replace branch assignment by local cubic-residue tests.

## 2. Why the field-norm condition is weaker

A field norm only fixes the sum of valuations over each fiber:
[
v_y(Nφ)=sum_{Pmid y}v_P(φ).
]
At a split fiber, total valuation zero does not force all three branch valuations to be zero. For example, (1,-1,0) has total zero. Such a vertical divisor is invisible after pushforward but introduces a finite zero and a finite pole.

The exact W-HASH witness needs an **effective** divisor with no such finite poles and with the prescribed pole bound at O. The cubic norm polynomial A^3+(Y^2-7)B^3+(Y^2-7)^2C^3-3(Y^2-7)ABC, with A,B,C in the specified Riemann–Roch degree bounds, enforces this integrality/effectivity. A field-norm test alone does not.

In group terms, vertical differences P-α(P) have pushforward zero but divisor class
[
[P-α(P)]=(1-α)[P]inoperatorname{Pic}^0(E)simeq E(mathbb F_p).
]
On the prime-order secp256k1 subgroup, α acts as λ and 1-λ is invertible because λ≠1. Thus these invisible vertical components can carry nontrivial elliptic-curve class information. They are precisely what the effective-divisor condition must exclude.

## 3. Exact small-field counterexample

Work over F_163 on E: X^3=Y^2-7, which has 139 rational points including O. The primitive cube root is ζ=58.

Take
[
R=(89,1),qquad y_1=13,qquad y_2=16.
]
The three rational points in each split fiber are
[
pi^{-1}(1)={(89,1),(109,1),(128,1)},
]
[
pi^{-1}(13)={(59,13),(105,13),(162,13)},
]
[
pi^{-1}(16)={(42,16),(130,16),(154,16)}.
]
All nine sums of one point over 13 and one point over 16 are
[
(14,44),(59,13),(84,80),(97,80),(105,13),
(145,80),(152,44),(160,44),(162,13).
]
None lies in the target CM fiber over Y=1, namely {(89,1),(109,1),(128,1)}. Therefore no branch assignment on these two fibers sums to R or to either CM conjugate of R.

Nevertheless define
[
f(Y)=rac{(Y-13)(Y-16)}{Y-1}.
]
Let r=√7 in F_{163^2}, represented by r^2=7. Direct calculation gives
[
f(r)=2+31r,qquad f(r)^{(163^2-1)/3}=1.
]
So the residue at the finite ramified place is a cube; the conjugate place -r has the same cube property. At infinity, with t=1/Y and π=tX,
[
π^3=t(1-7t^2),qquad N(π)=t(1-7t^2).
]
Since f=t^{-1}(1+O(t)), after dividing by N(π^{-1}) the remaining unit has residue 1, a cube. At all other places f is a unit or has valuation only at the split fibers Y=1,13,16; the unramified local norm conditions hold.

Hence f is a local norm everywhere. By the Hasse norm theorem for cyclic extensions of global function fields, f is a field norm. But, as the explicit nine-sum check shows, it has no norm preimage with the required effective divisor supported on the two selected fibers and a single pole at the prescribed target branch. Any field-norm preimage must contain additional vertical zero/pole components over fibers where f is a unit.

This is a concrete separation between:
- field norm solvability (local cubic-residue conditions); and
- the exact W-HASH effective divisor / bounded Riemann–Roch norm condition.

## 4. Decision

Do not replace the 23-parameter cubic-norm family or its branch-jet/effectivity constraints by a cubic-residue test at the ramified places. Such a test can be a necessary local filter, but it is not sufficient for the target sum.

Retain the corrected sign-closed support polynomial from Cycle 10 and the exact cubic norm with its degree bounds. The next viable step remains the finite algebraic elimination/count of effective supported norm divisors, not field-norm solvability alone.

No production code, `solve`, `Generic`, factor base, or control points changed.
