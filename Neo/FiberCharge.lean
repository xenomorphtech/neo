import Neo.GramStability

namespace Neo.LossMargin
open Finset

/-- Symmetry controls a squared entry by the product of the two column caps. -/
theorem fiber_square {I : Type*} [Fintype I] (D : I → I → ℝ) (m : I → ℝ)
    (sym : ∀ i j, D i j = D j i) (cap : ∀ i j, |D i j| ≤ m j) :
    ∑ i, ∑ j, (D i j)^2 ≤ (∑ i, m i)^2 := by
  classical
  rw [sq, sum_mul]
  apply sum_le_sum
  intro i _
  rw [mul_sum]
  apply sum_le_sum
  intro j _
  rw [← sq_abs, sq]
  exact mul_le_mul (by rw [sym i j]; exact cap j i) (cap i j)
    (abs_nonneg _) ((abs_nonneg _).trans (cap i i))

/-- Interpolate the nuclear bound by rank with the bounded trace norm. -/
theorem fiber_interpolate (z n a : ℝ)
    (hr : z^2 ≤ n*a^2) (ht : z ≤ 2) :
    z^3 ≤ 2*n*a^2 := by
  calc
    _ = z * z^2 := by ring
    _ ≤ 2 * (n*a^2) := mul_le_mul ht hr (sq_nonneg _) (by norm_num)
    _ = _ := by ring

/-- A rank cutoff proportional to the cost share keeps the sum linear. -/
theorem fiber_share (N w m a W : ℝ) (hw : 0 < w) (hm : 0 < m)
    (hn : w*m ≤ N) (hc : N^2*a = W*w^3) :
    N*a^2*m^3 ≤ W^2*w^3 := by
  have hp : 0 < N := lt_of_lt_of_le (by positivity) hn
  apply le_of_mul_le_mul_left _ (show 0 < w^3 by positivity)
  calc
    _ = N*a^2*(w*m)^3 := by ring
    _ ≤ N*a^2*N^3 := mul_le_mul_of_nonneg_left
      (pow_le_pow_left₀ (by positivity) hn 3) (by positivity)
    _ = (N^2*a)^2 := by ring
    _ = _ := by rw [hc]; ring
end Neo.LossMargin
