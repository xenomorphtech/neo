import Neo.GraphComposition

namespace Neo.LossMargin

/-- A uniform comparison with a bounded function loses at most its cap times TV. -/
theorem probe_transfer {I : Type*} [Fintype I] (p q f : I → ℝ) (b : ℝ)
    (lo : ∀ i, 0 ≤ f i) (hi : ∀ i, f i ≤ b) :
    ∑ i, q i * f i - ∑ i, p i * f i ≤ b * ∑ i, max (q i - p i) 0 := by
  rw [← Finset.sum_sub_distrib, Finset.mul_sum]
  apply Finset.sum_le_sum
  intro i _
  rw [← sub_mul, mul_comm b]
  exact mul_le_mul (le_max_left _ _) (hi i) (lo i) (le_max_right _ _)

/-- In a nontrivial kernel coset each isolated occupied output
can be paired with a distinct missing output. -/
theorem probe_active (v s i : ℝ) (hs : 7*v/8 ≤ s) (hi : i ≤ v-s) :
    3*v/4 ≤ s-i := by linarith

theorem probe_first (r : ℝ) (h : 0 ≤ r) (u : r ≤ 1) :
    r^6 * (1-r)^3 * (r^3+1/4)^2 ≤ 1/512 := by
  have a : r^2*(1-r) ≤ 4/27 := by
    nlinarith [mul_nonneg (sq_nonneg (r-2/3)) (show 0 ≤ r+1/3 by linarith)]
  have b : r^4*(1-r) ≤ 256/3125 := by
    have k : 0 ≤ (r-4/5)^2 * (r^3+3/5*r^2+8/25*r+16/125) := by positivity
    nlinarith
  have t : 0 ≤ 1-r := by linarith
  have ac := pow_le_pow_left₀ (by positivity : 0 ≤ r^2*(1-r)) a 3
  have bc := pow_le_pow_left₀ (by positivity : 0 ≤ r^4*(1-r)) b 3
  have e : 0 ≤ r^6*(1-r)^3*(r^3-1/4)^2 := by positivity
  linarith

end Neo.LossMargin
