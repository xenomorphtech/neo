import Neo.Dictionary

namespace Neo.LossMargin
open Finset

/-- The entrywise error on a quadratic form is charged against the
square of the absolute column sum. -/
theorem quadratic_charge {I : Type*} [Fintype I] (v : I → ℝ) (E : I → I → ℝ)
    (f : ℝ) (he : ∀ i j, |E i j| ≤ f) :
    |∑ i, ∑ j, v i * E i j * v j| ≤ f * (∑ i, |v i|)^2 := by
  rw [sq, sum_mul_sum]
  simp_rw [mul_sum]
  apply le_trans (abs_sum_le_sum_abs _ _)
  apply sum_le_sum
  intro i _
  apply le_trans (abs_sum_le_sum_abs _ _)
  apply sum_le_sum
  intro j _
  rw [abs_mul, abs_mul, ← mul_assoc f, mul_comm f]
  exact mul_le_mul_of_nonneg_right
    (mul_le_mul_of_nonneg_left (he i j) (abs_nonneg _)) (abs_nonneg _)

/-- A trace lower bound forces a row with a large residual per unit mass. -/
theorem row_witness {I : Type*} [Fintype I] (mass residual : I → ℝ)
    (r D : ℝ) (hr : 0 ≤ r) (hm : ∑ i, mass i ≤ D)
    (ht : r*D < ∑ i, residual i) :
    ∃ i, r*mass i < residual i := by
  by_contra! h
  have hi := sum_le_sum (s := univ) (fun i _ => h i)
  rw [← mul_sum] at hi
  exact (not_lt_of_ge (hi.trans (mul_le_mul_of_nonneg_left hm hr))) ht

end Neo.LossMargin
