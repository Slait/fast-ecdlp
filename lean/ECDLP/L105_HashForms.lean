import ECDLP.L105_HashSlots
import ECDLP.L63_Slots

/-!
# L105 / HashForms — explicit quadratic forms for the sorted HASH network

This layer writes the HASH polynomial, strict sorted gaps, and preferred
513-bit modular curve witness as quadratic forms over HashSlot. The old uEq
and curve identities are replaced by their modular-residue versions.
No count engine is assembled here yet.
-/

set_option linter.unusedSectionVars false

namespace ECDLP.L105

open ECDLP.L44 ECDLP.L63 Slot Cst

/-- A quadratic term over the expanded HASH slot type. -/
abbrev HashTerm (n : ℕ) := ℤ × HashSlot n × HashSlot n

/-- Lift a legacy form list without changing coefficients. -/
def liftOldTerms {n : ℕ} (L : T n) : List (HashTerm n) :=
  L.map fun e => (e.1, oldSlot e.2.1, oldSlot e.2.2)

/-- Lifting old terms preserves the form mass. -/
theorem mass_liftOldTerms {n : ℕ} (L : T n) :
    (mkF (liftOldTerms L)).mass = (mkF L).mass := by
  rw [mass_mkF, mass_mkF]
  simp [liftOldTerms]

/-- Previous Horner remainder: a_d at the top step, otherwise r_(j+1). -/
def hornerPrevSlot {n : ℕ} (i : Fin (n + 1)) (j : Fin (2 * n + 1)) : HashSlot n :=
  if hj : j.val = 2 * n then
    hashCoeffSlot ⟨2 * n + 1, by omega⟩
  else
    hornerSlot .rem i ⟨j.val + 1, by omega⟩

/-- The public coefficient a_j consumed at Horner step j. -/
def hornerCoeffSlot {n : ℕ} (j : Fin (2 * n + 1)) : HashSlot n :=
  hashCoeffSlot ⟨j.val, by omega⟩

/-- Only the final Horner remainder is bounded by Y; all earlier ones by p. -/
def hornerBoundSlot {n : ℕ} (j : Fin (2 * n + 1)) : HashSlot n :=
  if j.val = 0 then hashYSlot else hashPSlot

/--
All identities of the sorted HASH network. The old .uEq and .curve cases
are replaced by the modular-residue equations. New identities are:
strict x-gaps, five curve equations per point, and two Horner equations
per point and coefficient step.
-/
def hashFormTerms {n : ℕ} (sg : Fin (n + 1) → Sg) :
    HashCn n → List (HashTerm n)
  | Sum.inl c =>
      match c with
      | .uEq i =>
          [(1, oldSlot (.v (.x i)), oldSlot (.v (.x i))),
           (-1, hashPSlot, oldSlot (.v (.qc i))),
           (-1, oldSlot (.u i), oldSlot (.cst .one))]
      | .curve i =>
          [(1, curveSlot .r3 i, oldSlot (.cst .one)),
           (1, oldSlot (.cst .cb), oldSlot (.cst .one)),
           (-1, curveSlot .ry i, oldSlot (.cst .one)),
           (-1, hashPSlot, curveSlot .q4 i)]
      | _ => liftOldTerms (formL sg c)
  | Sum.inr (Sum.inl i) =>
      [(1, oldSlot (.v (.x i.succ)), oldSlot (.cst .one)),
       (-1, oldSlot (.v (.x i.castSucc)), oldSlot (.cst .one)),
       (-1, oldSlot (.cst .one), oldSlot (.cst .one)),
       (-1, gapSlot i, oldSlot (.cst .one))]
  | Sum.inr (Sum.inr (Sum.inl (k, i))) =>
      match k with
      | .r2Range =>
          [(1, oldSlot (.u i), oldSlot (.cst .one)),
           (1, curveSlot .r2Slack i, oldSlot (.cst .one)),
           (1, oldSlot (.cst .one), oldSlot (.cst .one)),
           (-1, hashPSlot, oldSlot (.cst .one))]
      | .r2Mul =>
          [(1, oldSlot (.u i), oldSlot (.v (.x i))),
           (-1, hashPSlot, curveSlot .q3 i),
           (-1, curveSlot .r3 i, oldSlot (.cst .one))]
      | .r3Range =>
          [(1, curveSlot .r3 i, oldSlot (.cst .one)),
           (1, curveSlot .r3Slack i, oldSlot (.cst .one)),
           (1, oldSlot (.cst .one), oldSlot (.cst .one)),
           (-1, hashPSlot, oldSlot (.cst .one))]
      | .y2 =>
          [(1, oldSlot (.v (.y i)), oldSlot (.v (.y i))),
           (-1, hashPSlot, curveSlot .qy i),
           (-1, curveSlot .ry i, oldSlot (.cst .one))]
      | .ryRange =>
          [(1, curveSlot .ry i, oldSlot (.cst .one)),
           (1, curveSlot .rySlack i, oldSlot (.cst .one)),
           (1, oldSlot (.cst .one), oldSlot (.cst .one)),
           (-1, hashPSlot, oldSlot (.cst .one))]
  | Sum.inr (Sum.inr (Sum.inr (k, i, j))) =>
      match k with
      | .recurrence =>
          [(1, hornerPrevSlot i j, oldSlot (.v (.x i))),
           (1, hornerCoeffSlot j, oldSlot (.cst .one)),
           (-1, hashPSlot, hornerSlot .quot i j),
           (-1, hornerSlot .rem i j, oldSlot (.cst .one))]
      | .range =>
          [(1, hornerSlot .rem i j, oldSlot (.cst .one)),
           (1, hornerSlot .slack i j, oldSlot (.cst .one)),
           (1, oldSlot (.cst .one), oldSlot (.cst .one)),
           (-1, hornerBoundSlot j, oldSlot (.cst .one))]

/-- The actual quadratic form attached to one HASH identity. -/
def hashForm {n : ℕ} (sg : Fin (n + 1) → Sg) (c : HashCn n) : Form (HashSlot n) :=
  mkF (hashFormTerms sg c)

/-- Explicit support superset for each HASH identity. -/
def hashSlotList {n : ℕ} (sg : Fin (n + 1) → Sg) : HashCn n → List (HashSlot n)
  | Sum.inl c =>
      match c with
      | .uEq i =>
          [oldSlot (.v (.x i)), oldSlot (.v (.qc i)), oldSlot (.u i),
           oldSlot (.cst .one), hashPSlot]
      | .curve i =>
          [curveSlot .r3 i, oldSlot (.cst .cb), curveSlot .ry i,
           hashPSlot, curveSlot .q4 i, oldSlot (.cst .one)]
      | _ => (ECDLP.L63.slotList sg c).map oldSlot
  | Sum.inr (Sum.inl i) =>
      [oldSlot (.v (.x i.succ)), oldSlot (.v (.x i.castSucc)),
       oldSlot (.cst .one), gapSlot i]
  | Sum.inr (Sum.inr (Sum.inl (k, i))) =>
      match k with
      | .r2Range =>
          [oldSlot (.u i), curveSlot .r2Slack i, oldSlot (.cst .one), hashPSlot]
      | .r2Mul =>
          [oldSlot (.u i), oldSlot (.v (.x i)), hashPSlot,
           curveSlot .q3 i, curveSlot .r3 i, oldSlot (.cst .one)]
      | .r3Range =>
          [curveSlot .r3 i, curveSlot .r3Slack i, oldSlot (.cst .one), hashPSlot]
      | .y2 =>
          [oldSlot (.v (.y i)), hashPSlot, curveSlot .qy i,
           curveSlot .ry i, oldSlot (.cst .one)]
      | .ryRange =>
          [curveSlot .ry i, curveSlot .rySlack i, oldSlot (.cst .one), hashPSlot]
  | Sum.inr (Sum.inr (Sum.inr (k, i, j))) =>
      match k with
      | .recurrence =>
          [hornerPrevSlot i j, oldSlot (.v (.x i)), hornerCoeffSlot j,
           oldSlot (.cst .one), hashPSlot, hornerSlot .quot i j, hornerSlot .rem i j]
      | .range =>
          [hornerSlot .rem i j, hornerSlot .slack i j,
           oldSlot (.cst .one), hornerBoundSlot j]

/-- Every listed support has at most nine slots, matching L63's EdgeCore cap. -/
theorem hashSlotList_len {n : ℕ} (sg : Fin (n + 1) → Sg) (c : HashCn n) :
    (hashSlotList sg c).length ≤ 9 := by
  cases c with
  | inl c =>
      cases c with
      | rng a => simpa [hashSlotList] using ECDLP.L63.slotList_len sg (.rng a)
      | uEq i => simp [hashSlotList]
      | curve i => simp [hashSlotList]
      | s0x => simpa [hashSlotList] using ECDLP.L63.slotList_len sg .s0x
      | s0y => simpa [hashSlotList] using ECDLP.L63.slotList_len sg .s0y
      | sRx => simpa [hashSlotList] using ECDLP.L63.slotList_len sg .sRx
      | sRy => simpa [hashSlotList] using ECDLP.L63.slotList_len sg .sRy
      | e0 j => simpa [hashSlotList] using ECDLP.L63.slotList_len sg (.e0 j)
      | e1 j => simpa [hashSlotList] using ECDLP.L63.slotList_len sg (.e1 j)
      | e2 j => simpa [hashSlotList] using ECDLP.L63.slotList_len sg (.e2 j)
      | e3 j => simpa [hashSlotList] using ECDLP.L63.slotList_len sg (.e3 j)
      | sign i => simpa [hashSlotList] using ECDLP.L63.slotList_len sg (.sign i)
  | inr rest =>
      cases rest with
      | inl i => simp [hashSlotList]
      | inr rest =>
          cases rest with
          | inl ki =>
              rcases ki with ⟨k, i⟩
              cases k <;> simp [hashSlotList]
          | inr hij =>
              rcases hij with ⟨k, i, j⟩
              cases k <;> simp [hashSlotList]

/-- Lifting a legacy form does not change its mass. -/
theorem hashForm_mass_le {n : ℕ} (sg : Fin (n + 1) → Sg) (c : HashCn n) :
    (hashForm sg c).mass ≤ 6 := by
  cases c with
  | inl c =>
      cases c with
      | rng a =>
          change (mkF (liftOldTerms (formL sg (.rng a)))).mass ≤ 6
          rw [mass_liftOldTerms]
          exact ECDLP.L44.mass_le sg (.rng a)
      | uEq i => simp [hashForm, hashFormTerms, mass_mkF]
      | curve i => simp [hashForm, hashFormTerms, mass_mkF]
      | s0x =>
          change (mkF (liftOldTerms (formL sg .s0x))).mass ≤ 6
          rw [mass_liftOldTerms]
          exact ECDLP.L44.mass_le sg .s0x
      | s0y =>
          change (mkF (liftOldTerms (formL sg .s0y))).mass ≤ 6
          rw [mass_liftOldTerms]
          exact ECDLP.L44.mass_le sg .s0y
      | sRx =>
          change (mkF (liftOldTerms (formL sg .sRx))).mass ≤ 6
          rw [mass_liftOldTerms]
          exact ECDLP.L44.mass_le sg .sRx
      | sRy =>
          change (mkF (liftOldTerms (formL sg .sRy))).mass ≤ 6
          rw [mass_liftOldTerms]
          exact ECDLP.L44.mass_le sg .sRy
      | e0 j =>
          change (mkF (liftOldTerms (formL sg (.e0 j)))).mass ≤ 6
          rw [mass_liftOldTerms]
          exact ECDLP.L44.mass_le sg (.e0 j)
      | e1 j =>
          change (mkF (liftOldTerms (formL sg (.e1 j)))).mass ≤ 6
          rw [mass_liftOldTerms]
          exact ECDLP.L44.mass_le sg (.e1 j)
      | e2 j =>
          change (mkF (liftOldTerms (formL sg (.e2 j)))).mass ≤ 6
          rw [mass_liftOldTerms]
          exact ECDLP.L44.mass_le sg (.e2 j)
      | e3 j =>
          change (mkF (liftOldTerms (formL sg (.e3 j)))).mass ≤ 6
          rw [mass_liftOldTerms]
          exact ECDLP.L44.mass_le sg (.e3 j)
      | sign i =>
          change (mkF (liftOldTerms (formL sg (.sign i)))).mass ≤ 6
          rw [mass_liftOldTerms]
          exact ECDLP.L44.mass_le sg (.sign i)
  | inr rest =>
      cases rest with
      | inl i => simp [hashForm, hashFormTerms, mass_mkF]
      | inr rest =>
          cases rest with
          | inl ki =>
              rcases ki with ⟨k, i⟩
              cases k <;> simp [hashForm, hashFormTerms, mass_mkF]
          | inr hij =>
              rcases hij with ⟨k, i, j⟩
              cases k <;> simp [hashForm, hashFormTerms, mass_mkF]

/-- Legacy lifted terms use exactly the old support, mapped through oldSlot. -/
theorem oldTerm_endpoints_mem {n : ℕ} (sg : Fin (n + 1) → Sg) (c : Cn n)
    {e : HashTerm n} (he : e ∈ liftOldTerms (formL sg c)) :
    e.2.1 ∈ (ECDLP.L63.slotList sg c).map oldSlot ∧
      e.2.2 ∈ (ECDLP.L63.slotList sg c).map oldSlot := by
  simp only [liftOldTerms, List.mem_map] at he
  rcases he with ⟨e0, he0, rfl⟩
  have hleft : e0.2.1 ∈ usedS (formF sg c) := by
    change e0.2.1 ∈ usedS (mkF (formL sg c))
    rw [ECDLP.L63.mem_usedS_mkF]
    exact ⟨e0, he0, Or.inl rfl⟩
  have hright : e0.2.2 ∈ usedS (formF sg c) := by
    change e0.2.2 ∈ usedS (mkF (formL sg c))
    rw [ECDLP.L63.mem_usedS_mkF]
    exact ⟨e0, he0, Or.inr rfl⟩
  constructor
  · exact List.mem_map.2 ⟨e0.2.1, ECDLP.L63.usedS_sub sg c e0.2.1 hleft, rfl⟩
  · exact List.mem_map.2 ⟨e0.2.2, ECDLP.L63.usedS_sub sg c e0.2.2 hright, rfl⟩

/-- Every term endpoint is present in the explicit per-identity support list. -/
theorem hashTerm_endpoints_mem {n : ℕ} (sg : Fin (n + 1) → Sg)
    (c : HashCn n) {e : HashTerm n} (he : e ∈ hashFormTerms sg c) :
    e.2.1 ∈ hashSlotList sg c ∧ e.2.2 ∈ hashSlotList sg c := by
  cases c with
  | inl c =>
      cases c with
      | uEq i => simp [hashFormTerms, hashSlotList] at he ⊢
      | curve i => simp [hashFormTerms, hashSlotList] at he ⊢
      | _ =>
          change e ∈ liftOldTerms (formL sg c) at he
          simpa [hashSlotList] using oldTerm_endpoints_mem sg c he
  | inr rest =>
      cases rest with
      | inl i => simp [hashFormTerms, hashSlotList] at he ⊢
      | inr rest =>
          cases rest with
          | inl ki =>
              rcases ki with ⟨k, i⟩
              cases k <;> simp [hashFormTerms, hashSlotList] at he ⊢
          | inr hij =>
              rcases hij with ⟨k, i, j⟩
              cases k <;> simp [hashFormTerms, hashSlotList] at he ⊢

/-- The explicit support list covers every slot read by the HASH form. -/
theorem hashUsedS_sub {n : ℕ} (sg : Fin (n + 1) → Sg) (c : HashCn n)
    {s : HashSlot n} (hs : s ∈ usedS (hashForm sg c)) :
    s ∈ (hashSlotList sg c).toFinset := by
  change s ∈ usedS (mkF (hashFormTerms sg c)) at hs
  rw [ECDLP.L63.mem_usedS_mkF] at hs
  rcases hs with ⟨e, he, hside⟩
  rcases hside with hside | hside
  · have hmem := (hashTerm_endpoints_mem sg c he).1
    rw [hside] at hmem
    exact List.mem_toFinset.2 hmem
  · have hmem := (hashTerm_endpoints_mem sg c he).2
    rw [hside] at hmem
    exact List.mem_toFinset.2 hmem

/-- The HASH form has at most nine used slots, as required by the EdgeCore compiler. -/
theorem hashCard_usedS_le9 {n : ℕ} (sg : Fin (n + 1) → Sg) (c : HashCn n) :
    (usedS (hashForm sg c)).card ≤ 9 := by
  refine (card_le_card (t := (hashSlotList sg c).toFinset) ?_).trans
    ((List.toFinset_card_le _).trans (hashSlotList_len sg c))
  intro s hs
  exact hashUsedS_sub sg c hs

end ECDLP.L105
