import ECDLP.L63_Count

/-!
# L105 / HashSlots — exact finite types for the sorted HASH network

This module is the first formal structural layer for W-HASH-PD2. It wraps the
existing L44 slots/identities and adds:
* one sorted-gap slot per adjacent pair;
* eight modular-curve auxiliary slots per point;
* three Horner slots per point and HASH step;
* 48 public HASH coefficients, Y, and an explicit p input.

The five modular-curve identities per point reuse the old uEq and curve
identities for two of their equations. The additional five forms are added
in the next HashForms layer. The counts below include the eight curve slots
that were absent from the first draft of the HashEdgeCore schema.
-/

set_option linter.unusedSectionVars false

namespace ECDLP.L105

open ECDLP.L44 ECDLP.L63

/-- Eight new slots for the preferred 513-bit modular curve gadget. -/
inductive HashCurveSlotKind
  | r2Slack | q3 | r3 | r3Slack | qy | ry | rySlack | q4
  deriving DecidableEq, Fintype

/-- Three slots per point and Horner step. -/
inductive HashHornerSlotKind
  | rem | quot | slack
  deriving DecidableEq, Fintype

/-- Five extra curve identities per point (uEq and curve are reused). -/
inductive HashCurveConstraintKind
  | r2Range | r2Mul | r3Range | y2 | ryRange
  deriving DecidableEq, Fintype

/-- Two identities per point and Horner step. -/
inductive HashHornerConstraintKind
  | recurrence | range
  deriving DecidableEq, Fintype

/--
The HASH slot type. Here n+1 is the number of summands and 2*n+1 is
the degree-47 Horner step count when n=23 (m=24). The last Fin 2 holds
the two public constants Y and p.
-/
abbrev HashSlot (n : ℕ) :=
  Slot n ⊕ Fin n ⊕
    (HashCurveSlotKind × Fin (n + 1)) ⊕
    (HashHornerSlotKind × Fin (n + 1) × Fin (2 * n + 1)) ⊕
    Fin (2 * n + 2) ⊕ Fin 2

/-- The HASH identity type. -/
abbrev HashCn (n : ℕ) :=
  Cn n ⊕ Fin n ⊕
    (HashCurveConstraintKind × Fin (n + 1)) ⊕
    (HashHornerConstraintKind × Fin (n + 1) × Fin (2 * n + 1))

/-- Embedding of an old L44 slot. -/
def oldSlot {n : ℕ} (s : Slot n) : HashSlot n := Sum.inl s

/-- Sorted-gap slot. -/
def gapSlot {n : ℕ} (i : Fin n) : HashSlot n :=
  Sum.inr (Sum.inl i)

/-- One of the eight modular-curve slots at point i. -/
def curveSlot {n : ℕ} (k : HashCurveSlotKind) (i : Fin (n + 1)) : HashSlot n :=
  Sum.inr (Sum.inr (Sum.inl (k, i)))

/-- One of the three Horner slots at point i and step j. -/
def hornerSlot {n : ℕ} (k : HashHornerSlotKind)
    (i : Fin (n + 1)) (j : Fin (2 * n + 1)) : HashSlot n :=
  Sum.inr (Sum.inr (Sum.inr (Sum.inl (k, i, j))))

/-- Public coefficient a_j, with coefficients indexed low-to-high. -/
def hashCoeffSlot {n : ℕ} (j : Fin (2 * n + 2)) : HashSlot n :=
  Sum.inr (Sum.inr (Sum.inr (Sum.inr (Sum.inl j))))

/-- One of the two final public HASH constants. -/
def hashPublicSlot {n : ℕ} (i : Fin 2) : HashSlot n :=
  Sum.inr (Sum.inr (Sum.inr (Sum.inr (Sum.inr i)))))

/-- Public HASH bound Y. -/
def hashYSlot {n : ℕ} : HashSlot n := hashPublicSlot ⟨0, by decide⟩

/-- Public field prime p. -/
def hashPSlot {n : ℕ} : HashSlot n := hashPublicSlot ⟨1, by decide⟩

/-- Embedding of an old identity. -/
def oldCn {n : ℕ} (c : Cn n) : HashCn n := Sum.inl c

/-- Sorted-gap identity. -/
def gapCn {n : ℕ} (i : Fin n) : HashCn n := Sum.inr (Sum.inl i)

/-- One of the five added modular-curve identities at point i. -/
def curveCn {n : ℕ} (k : HashCurveConstraintKind) (i : Fin (n + 1)) : HashCn n :=
  Sum.inr (Sum.inr (Sum.inl (k, i)))

/-- Horner recurrence/range identity at point i and step j. -/
def hornerCn {n : ℕ} (k : HashHornerConstraintKind)
    (i : Fin (n + 1)) (j : Fin (2 * n + 1)) : HashCn n :=
  Sum.inr (Sum.inr (Sum.inr (Sum.inl (k, i, j))))

theorem card_HashCurveSlotKind : Fintype.card HashCurveSlotKind = 8 := by
  decide

theorem card_HashHornerSlotKind : Fintype.card HashHornerSlotKind = 3 := by
  decide

theorem card_HashCurveConstraintKind : Fintype.card HashCurveConstraintKind = 5 := by
  decide

theorem card_HashHornerConstraintKind : Fintype.card HashHornerConstraintKind = 2 := by
  decide

/--
Exact preferred modular-curve/HASH slot count:
6*n^2 + 44*n + 38. For n=23 this is 4,224 slots.
-/
theorem card_HashSlot (n : ℕ) :
    Fintype.card (HashSlot n) = 6 * n ^ 2 + 44 * n + 38 := by
  simp [HashSlot, Fintype.card_sum, Fintype.card_prod,
    card_HashCurveSlotKind, card_HashHornerSlotKind, ECDLP.L63.card_Slot]
  ring

/--
Exact preferred modular-curve/HASH identity count:
4*n^2 + 30*n + 19. For n=23 this is 2,825 identities.
-/
theorem card_HashCn (n : ℕ) :
    Fintype.card (HashCn n) = 4 * n ^ 2 + 30 * n + 19 := by
  simp [HashCn, Fintype.card_sum, Fintype.card_prod,
    card_HashCurveConstraintKind, card_HashHornerConstraintKind, ECDLP.L63.card_Cn]
  ring

example : Fintype.card (HashSlot 23) = 4224 := by
  norm_num [card_HashSlot]

example : Fintype.card (HashCn 23) = 2825 := by
  norm_num [card_HashCn]

end ECDLP.L105
