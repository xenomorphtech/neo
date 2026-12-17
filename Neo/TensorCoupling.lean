import Neo.Dictionary

namespace Neo.LossMargin
open Finset

/-- Orthogonality in a frequency slice recovers the sum on the zero fibre. -/
theorem slice_sum {I J : Type*} [Fintype I] [Fintype J] [DecidableEq I]
    (z : I) (w : I → I → ℝ) (f : I → J → ℝ)
    (hw : ∀ x, ∑ a, w a x = if x = z then (Fintype.card I : ℝ) else 0)
    (hf : ∀ y, f z y = 1) :
    (∑ a, ∑ x, ∑ y, w a x * f x y) =
      (Fintype.card I : ℝ) * Fintype.card J := by
  simp_rw [← mul_sum]
  rw [sum_comm]
  simp_rw [← sum_mul, hw]
  simp [ite_mul, hf]

/-- At least one coefficient reaches the average of the slice. -/
theorem slice_peak {I : Type*} [Fintype I] [Nonempty I]
    (s : I → ℝ) (t : ℝ) (h : (Fintype.card I : ℝ) * t = ∑ i, s i) :
    ∃ i, t ≤ |s i| := by
  by_contra! bad
  have e : ∑ i, s i < ∑ _i : I, t :=
    sum_lt_sum_of_nonempty univ_nonempty fun i _ => lt_of_le_of_lt (le_abs_self _) (bad i)
  rw [sum_const, card_univ, nsmul_eq_mul, h] at e
  exact lt_irrefl _ e

/-- Multiplication by a nonzero field element leaves no nonzero
functional identically zero. -/
theorem coupling_witness {K R : Type*} [Field K] [Zero R]
    (L : K → R) (h : ∃ y, L y ≠ 0) {x : K} (hx : x ≠ 0) :
    ∃ y, L (x*y) ≠ 0 := by
  obtain ⟨a, ha⟩ := h
  exact ⟨a/x, by rwa [mul_div_cancel₀ _ hx]⟩

end Neo.LossMargin
