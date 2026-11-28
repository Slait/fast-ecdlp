import ECDLP.L105_HashForms

/-!
# L105 / HashPad — exact dimension-padding compatibility with the generic L63 shape

At m=24 (n=23), HashSlot has 4,224 elements while Slot 176 has 4,247.
Adding 23 padding slots makes the cardinalities equal.

HashCn has 2,825 identities while Cn 176 has 3,180.
Adding 355 padding identities makes the cardinalities equal.

This is a dimension compatibility result only. To reuse the generic EdgeCore
compiler, the 23 padding slots must be pinned uniquely (one unary zero form
per slot, using the public one constant), and the remaining 332 padding
identities must be empty zero forms. An explicit equivalence and the
HashEdgeCore frame/value bridge are still required.
-/

namespace ECDLP.L105

/-- The HASH slot set with 23 uniquely-pinned padding positions. -/
abbrev HashSlotPad := HashSlot 23 ⊕ Fin 23

/-- The HASH identity set with 355 padding identities. -/
abbrev HashCnPad := HashCn 23 ⊕ Fin 355

theorem card_HashSlotPad :
    Fintype.card HashSlotPad = Fintype.card (ECDLP.L44.Slot 176) := by
  norm_num [HashSlotPad, card_HashSlot, ECDLP.L63.card_Slot]

theorem card_HashCnPad :
    Fintype.card HashCnPad = Fintype.card (ECDLP.L44.Cn 176) := by
  norm_num [HashCnPad, card_HashCn, ECDLP.L63.card_Cn]

example : Fintype.card HashSlotPad = 4247 := by
  norm_num [card_HashSlotPad, ECDLP.L63.card_Slot]

example : Fintype.card HashCnPad = 3180 := by
  norm_num [card_HashCnPad, ECDLP.L63.card_Cn]

end ECDLP.L105
