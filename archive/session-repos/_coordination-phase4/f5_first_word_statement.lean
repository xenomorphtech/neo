import Mathlib
open scoped BigOperators Classical

namespace FirstWord

variable {Ω β R : Type} [Fintype Ω] [AddGroup R]

noncomputable def mass (p : Ω → ℚ) (X : Ω → β) (y : β) : ℚ :=
  ∑ i, if X i = y then p i else 0

def pair (A B d j : R) : R × R := ((A + B) + j, (d + A) + j)

theorem pair_inj (A B d : R) : Function.Injective (pair A B d) := by
  intro j k h
  exact add_left_cancel (show (d + A) + j = (d + A) + k from congrArg Prod.snd h)

theorem same_law_iff (p : Ω → ℚ) (A B d : R) (X Y : Ω → R) :
    mass p (pair A B d ∘ X) = mass p (pair A B d ∘ Y) ↔
    mass p X = mass p Y := by
  have atom (V : Ω → R) (j : R) :
      mass p (pair A B d ∘ V) (pair A B d j) = mass p V j := by
    simp only [mass, Function.comp_apply, (pair_inj A B d).eq_iff]
  constructor
  · intro h
    funext j
    rw [← atom X j, ← atom Y j, h]
  · intro h
    funext z
    by_cases hz : ∃ j, pair A B d j = z
    · obtain ⟨j, rfl⟩ := hz
      rw [atom, atom, h]
    · have miss : ∀ j, pair A B d j ≠ z := fun j hj => hz ⟨j, hj⟩
      simp [mass, Function.comp_apply, miss]

end FirstWord

#print axioms FirstWord.pair_inj
#print axioms FirstWord.same_law_iff
