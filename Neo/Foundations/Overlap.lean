import Mathlib.Logic.Relation

/-! A support-level formulation of the constant statistic question in neo2.
No assumptions on the probabilities within each support are needed. -/

namespace Neo.Overlap

variable {I X Y : Type*}

/-- Two indices can produce at least one common observation. -/
def Shares (possible : I → X → Prop) (i j : I) : Prop :=
  ∃ x, possible i x ∧ possible j x

/-- An observation statistic that is constant at each index gives the same
value across every finite chain of overlapping supports. -/
theorem constant_on_chain {possible : I → X → Prop} {f : X → Y} {value : I → Y}
    (h : ∀ i x, possible i x → f x = value i) {i j : I}
    (path : Relation.ReflTransGen (Shares possible) i j) : value i = value j := by
  induction path with
  | refl => rfl
  | tail _ edge ih =>
    obtain ⟨x, hx, hy⟩ := edge
    exact ih.trans ((h _ x hx).symm.trans (h _ x hy))

/-- When each observation is possible somewhere, agreement on overlaps is
both necessary and sufficient for exact representation by a statistic. -/
theorem exists_statistic_iff {possible : I → X → Prop}
    (cover : ∀ x, ∃ i, possible i x) (value : I → Y) :
    (∃ f : X → Y, ∀ i x, possible i x → f x = value i) ↔
    ∀ i j, Shares possible i j → value i = value j := by
  constructor
  · rintro ⟨f, hf⟩ i j edge
    exact constant_on_chain hf (Relation.ReflTransGen.single edge)
  · intro agree
    refine ⟨fun x => value (Classical.choose (cover x)), ?_⟩
    intro i x hi
    exact agree _ i ⟨x, Classical.choose_spec (cover x), hi⟩

end Neo.Overlap
