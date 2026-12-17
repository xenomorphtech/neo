import Neo.Dictionary

namespace Neo.LossMargin
open Matrix
variable {I J K : Type*} [Fintype J] [Fintype K]

/-- One telescoping step, with unnormalized incidence matrices. -/
theorem gram_step (X : Matrix J I ℝ) (G : Matrix K J ℝ) (t : ℝ) :
    (t • X.transpose - (G * X).transpose * G) * X +
      (G * X).transpose * (G * X) = t • (X.transpose * X) := by
  rw [Matrix.sub_mul, Matrix.smul_mul, Matrix.mul_assoc, sub_add_cancel]

/-- The off-diagonal overlap count bounds a single entry of the left factor. -/
theorem overlap_bound [DecidableEq J] (x h : J → ℝ) (j : J)
    (A L t : ℝ) (hx : ∀ i, 0 ≤ x i) (ha : ∀ i, x i ≤ A)
    (hh : ∀ i, 0 ≤ h i) (hd : h j = t)
    (hl : ∑ i ∈ (Finset.univ.erase j), (if x i = 0 then 0 else h i) ≤ L) :
    |t * x j - ∑ i, x i * h i| ≤ A * L := by
  have hn := (hx j).trans (ha j)
  rw [← Finset.add_sum_erase Finset.univ (fun i => x i * h i) (Finset.mem_univ j),
    hd, mul_comm t, sub_add_cancel_left, abs_neg,
    abs_of_nonneg (Finset.sum_nonneg fun i _ => mul_nonneg (hx i) (hh i))]
  apply le_trans _ (mul_le_mul_of_nonneg_left hl hn)
  rw [Finset.mul_sum]
  apply Finset.sum_le_sum
  intro i _
  split
  · next e => simp [e]
  · exact mul_le_mul_of_nonneg_right (ha i) (hh i)

/-- The next width and column mass exponents stay on the stated curve
when the degree exponent is chosen to equalize block costs. -/
theorem cascade_balance (p z : ℝ) (hp : p^2 + p = 4) :
    let n := p/2 + (1-p/2)*z
    let s := p/2*(1-z)
    let t := (2-p)*z
    2*n-t = p ∧ s+2*t = p/2 + (1-p/2)*((2-p)*z) ∧
      s+t = p/2*(1-(2-p)*z) := by
  dsimp
  refine ⟨by ring, ?_, ?_⟩
  · linear_combination -z/2 * hp
  · linear_combination -z/2 * hp

end Neo.LossMargin
