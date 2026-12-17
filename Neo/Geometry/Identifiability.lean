module

public import Neo.Geometry.Existence
public import Neo.Geometry.Retention
public import Mathlib.Data.Fintype.Pi
public import Mathlib.Data.Fintype.Prod

@[expose] public section

namespace Neo.Geometry

open scoped Classical

/-- Number of equally likely input sequences on which a test accepts. -/
noncomputable def accepts {X : Type} [Fintype X] {n : Nat}
    (f : X → X) (test : (Fin n → X) → Prop) : Nat :=
  Fintype.card {s : Fin n → X // test (f ∘ s)}

theorem equal_counts {X : Type} [Fintype X] {n : Nat}
    (f : X → X) (hf : Function.Involutive f) (test : (Fin n → X) → Prop) :
    accepts f test = accepts id test := by
  have inv (s : Fin n → X) : f ∘ (f ∘ s) = s := funext fun i => hf (s i)
  apply Fintype.card_congr
  exact {
    toFun := fun s => ⟨f ∘ s.val, s.property⟩
    invFun := fun s => ⟨f ∘ s.val, by rw [inv]; exact s.property⟩
    left_inv := fun s => Subtype.ext (inv s.val)
    right_inv := fun s => Subtype.ext (inv s.val)
  }

/-- Even the entire family of test counts does not identify edge preservation. -/
theorem edges_unidentifiable :
    ¬ Recovers (fun f : Cube → Cube => fun n : Nat =>
      fun t : (Fin n → Cube) → Prop => accepts f t) PreservesEdges := by
  rintro ⟨d, hd⟩
  have e : PreservesEdges twist = PreservesEdges id := by
    rw [← hd twist, ← hd id]
    exact congrArg d (funext fun _ => funext fun t => equal_counts twist twist_inverse t)
  exact twist_stretches (e.symm ▸ (show PreservesEdges id from fun _ _ h => h))

/-- A labeled observation suffices for the two specified candidates. -/
theorem labeled_decision (f : Cube → Cube) (h : f = id ∨ f = twist) :
    PreservesEdges f ↔ dist (f (false,true,false)) (f (true,true,false)) = 1 := by
  constructor
  · exact fun hp => hp _ _ rfl
  · rcases h with rfl | rfl
    · exact fun _ _ _ e => e
    · decide

end Neo.Geometry
