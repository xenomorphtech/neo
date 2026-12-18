import Neo.Canonical
import Mathlib

namespace Neo3.T7

-- 1. Any two permutations give the same probability to every event.
theorem same_events {Ω : Type*} [Fintype Ω]
    (e₀ e₁ : Ω ≃ Ω) (B : Ω → Prop) :
    Neo.P (fun x => B (e₀ x)) = Neo.P (fun x => B (e₁ x)) :=
  (Neo.P_comp_equiv e₀ B).trans (Neo.P_comp_equiv e₁ B).symm

-- 2. A common map preserves zero distance, even with a larger target.
theorem common_map_zero {X Y : Type*} [DecidableEq Y]
    (s : Finset X) (t : Finset Y) (f : X → Y)
    (hf : ∀ x ∈ s, f x ∈ t) (p q : X → ℚ)
    (h : Neo.Canonical.dist s p q = 0) :
    Neo.Canonical.dist t (Neo.Canonical.push s f p)
      (Neo.Canonical.push s f q) = 0 := by
  apply le_antisymm
  · exact (Neo.Canonical.contraction hf p q).trans h.le
  · unfold Neo.Canonical.dist
    exact div_nonneg (Finset.sum_nonneg fun _ _ => abs_nonneg _)
      (by norm_num)

-- 3. Restriction to any finite subset preserves its cardinality.
theorem restricted_card {X : Type*} [DecidableEq X]
    (e : X ≃ X) (E : Finset X) :
    (E.image (fun x => e x)).card = E.card := by
  exact Finset.card_image_of_injective E e.injective

-- 4. Any three permutations of positions preserve parity under XOR.
theorem parity_three {ι : Type*} [Fintype ι]
    (a b c : ι ≃ ι) (x : ι → ZMod 2) :
    (∑ i, (x (a i) + x (b i) + x (c i))) = ∑ i, x i := by
  rw [Finset.sum_add_distrib, Finset.sum_add_distrib,
      Equiv.sum_comp a x, Equiv.sum_comp b x, Equiv.sum_comp c x]
  have double (z : ZMod 2) : z + z = 0 := by
    rw [← two_mul, show (2 : ZMod 2) = 0 by decide, zero_mul]
  rw [double, zero_add]

end Neo3.T7
