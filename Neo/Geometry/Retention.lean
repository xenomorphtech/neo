module

public import Mathlib.Data.Fintype.Card

@[expose] public section

namespace Neo.Geometry

variable {X Y Z : Type*}

/-- A decoder is required to be correct only on observations that occur. -/
def Recovers (f : X → Y) (g : X → Z) : Prop :=
  ∃ d : Y → Z, ∀ x, d (f x) = g x

theorem recovery_iff [Nonempty Z] (f : X → Y) (g : X → Z) :
    Recovers f g ↔ ∀ x x', f x = f x' → g x = g x' := by
  classical
  constructor
  · rintro ⟨d, hd⟩ x y e
    rw [← hd x, ← hd y, e]
  · intro h
    refine ⟨fun y => if p : ∃ x, f x = y then g p.choose else Classical.arbitrary Z, ?_⟩
    intro x
    dsimp
    rw [dite_eq_left (show ∃ a, f a = f x from ⟨x,rfl⟩)]
    exact h _ _ (Exists.choose_spec (show ∃ a, f a = f x from ⟨x,rfl⟩))

theorem lossless_iff [Nonempty X] (f : X → Y) :
    Recovers f id ↔ Function.Injective f := by
  rw [recovery_iff]
  exact ⟨fun h _ _ => h _ _, fun h _ _ e => h e⟩

theorem compression_loss [Fintype X] [Fintype Y] [Nonempty X] (f : X → Y)
    (h : Fintype.card Y < Fintype.card X) : ¬ Recovers f id :=
  fun r => (Nat.not_le_of_lt h) (Fintype.card_le_of_injective f ((lossless_iff f).mp r))

theorem postprocess (f : X → Y) (t : Y → Z) {W : Type*} (g : X → W)
    (h : Recovers (t ∘ f) g) : Recovers f g := by
  obtain ⟨d,hd⟩ := h
  exact ⟨d ∘ t, hd⟩

theorem projection_example :
    Recovers (Prod.fst : (Bool × Bool) × Bool → Bool × Bool)
      (fun p => xor p.1.1 p.1.2) ∧
    ¬ Recovers (Prod.fst : (Bool × Bool) × Bool → Bool × Bool) Prod.snd := by
  refine ⟨⟨fun p => xor p.1 p.2, fun _ => rfl⟩, ?_⟩
  intro h
  have bad : false = true := (recovery_iff _ _).mp h
    ((false,false),false) ((false,false),true) rfl
  contradiction

end Neo.Geometry
