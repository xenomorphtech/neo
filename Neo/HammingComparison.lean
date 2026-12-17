import Mathlib.Tactic

namespace Neo.LossMargin

theorem hamming_gap (a b : ℝ) (ha : 15*a ≤ 4) (hb : 7/16 ≤ b) :
    1/6 < b-a := by linarith

theorem hamming_truncate (a b x y : ℝ) (h : 1/6 < b-a)
    (hx : |x-a| ≤ 1/48) (hy : |y-b| ≤ 1/48) : 1/8 < y-x := by
  rw [abs_le] at hx hy
  linarith

theorem hamming_mesh (s u : ℝ) (hs : 0 ≤ s) (hu : u ≤ 1/2)
    (h : s ≤ 2+u*s) : s ≤ 4 := by
  nlinarith

theorem hamming_degree (s u j : ℝ) (hj : 0 ≤ j) (hu : 0 ≤ u)
    (hs : s ≤ 4) (h : 1/8 < j*u*s) : 1/32 < j*u := by
  nlinarith [mul_le_mul_of_nonneg_left hs (mul_nonneg hj hu)]

end Neo.LossMargin
