import Neo.Probability
import Neo.Sufficiency
import Mathlib

open scoped Classical

namespace Neo3.T8

-- 2. Uniformity of a parameter-dependent permutation family
theorem uniform_permutation_family
    {B A : Type} [Fintype B] [Nonempty B] [Fintype A] [Nonempty A]
    (π : B → (A ≃ A)) :
    Neo.Uniform (fun z : B × A => π z.1 z.2) := by
  let e : B × A ≃ B × A :=
    { toFun := fun z => (z.1, π z.1 z.2)
      invFun := fun z => (z.1, (π z.1).symm z.2)
      left_inv := by intro z; simp
      right_inv := by intro z; simp }
  have hu : Neo.Uniform (fun z : B × A => z.2) :=
    Neo.Uniform.fst_prod (γ := B) (Neo.uniform_of_equiv (Equiv.refl A))
  exact Neo.Uniform.comp_equiv e hu

-- 3. Sufficiency of the mixture likelihood ratio on the union of supports
theorem mixture_ratio_sufficient
    {Ω : Type} (s : Finset Ω) (p₀ p₁ : Ω → ℝ)
    (h : ∀ z ∈ s, 0 < (p₀ z + p₁ z) / 2) :
    Neo.Sufficiency.Sufficient s
      (fun z => p₁ z / ((p₀ z + p₁ z) / 2))
      p₁ (fun z => (p₀ z + p₁ z) / 2) := by
  apply (Neo.Sufficiency.ratio_iff (s := s) (p := p₁)
    (q := fun z => (p₀ z + p₁ z) / 2)
    (fun z => p₁ z / ((p₀ z + p₁ z) / 2)) h).mpr
  intro x _ y _ he
  exact he

-- 4. Exact fiber size after a triangular change of coordinates (Theorem 8.3)
theorem projected_equiv_fiber
    {X V Y : Type} [Fintype X] [Fintype V] [Fintype Y]
    (e : X ≃ V × Y) (y : Y) :
    (Neo.fibers (fun x => (e x).2) y).card = Fintype.card V := by
  classical
  rw [← Finset.card_univ]
  refine Finset.card_bij (fun x _ => (e x).1)
    (fun _ _ => Finset.mem_univ _) ?_ ?_
  · intro x hx x' hx' h
    apply e.injective
    exact Prod.ext h (((Neo.mem_fibers (fun z => (e z).2) y x).mp hx).trans
      ((Neo.mem_fibers (fun z => (e z).2) y x').mp hx').symm)
  · intro v _
    refine ⟨e.symm (v, y), ?_, ?_⟩
    · apply (Neo.mem_fibers (fun z => (e z).2) y _).mpr
      simp
    · simp

end Neo3.T8
