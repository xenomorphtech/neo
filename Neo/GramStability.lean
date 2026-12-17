import Neo.Dictionary

namespace Neo.LossMargin
open Finset

/-- A row restricted to the large coordinates of a nearly orthogonal
family. The last hypothesis is the Gram estimate on that restriction. -/
theorem heavy_row {I : Type*} (s : Finset I) (z : I → ℝ) (f w : ℝ)
    (hf : 0 ≤ f) (hw : w ≤ 1)
    (large : ∀ i ∈ s, 2*f ≤ (z i)^2)
    (bound : (∑ i ∈ s, (z i)^2) ≤ w * (1 + f * s.card)) :
    (∑ i ∈ s, (z i)^2) ≤ 2*w := by
  have he := Finset.sum_le_sum large
  rw [sum_const, nsmul_eq_mul] at he
  have hk : 0 ≤ f * s.card := by positivity
  nlinarith [mul_le_mul_of_nonneg_right hw hk]

/-- Convert the large-coordinate estimate to a lower bound on the
absolute column sum, with an allowance for the alignment error. -/
theorem gram_mass {d l r h e : ℝ} (hd : 0 < d)
    (hh : h ≤ d/4) (he : e ≤ d/4)
    (htrace : 3*d/4 ≤ h + e + r*d*l) :
    1/4 ≤ r*l := by
  apply le_of_mul_le_mul_left _ hd
  nlinarith

/-- One eigenvector contribution in the square-root perturbation bound. -/
theorem root_energy {a b : ℝ} (ha : 0 ≤ a) (hb : 0 ≤ b) :
    (a-b)^2 ≤ |a-b| * (a+b) := by
  rcases le_total a b with h | h
  · rw [abs_of_nonpos (sub_nonpos.mpr h)]
    nlinarith
  · rw [abs_of_nonneg (sub_nonneg.mpr h)]
    nlinarith

end Neo.LossMargin
