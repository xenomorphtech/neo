import Mathlib.Tactic

namespace Neo.LossMargin

/-- Cost of restoring the identity on a small spectral band. -/
theorem band_restore (n v u err : ℝ) (hv : n/4 ≤ v)
    (hd : |u-v| ≤ n/16) (he : |err| ≤ n/16) :
    n/8 ≤ u+err := by
  linarith [(abs_le.mp hd).1, (abs_le.mp he).1]

/-- A dyadic sweep hits a fixed ratio interval only a bounded number of times. -/
theorem band_dyadic (a b x t y : ℝ) (ht0 : 0 ≤ t) (hx : x < b)
    (ht : b ≤ a*t) (hy : a ≤ y) (hs : y*t = x) : False := by
  linarith [mul_le_mul_of_nonneg_right hy ht0]

/-- Compressing to retained rows keeps both signed tests effective. -/
theorem band_compression (n a x y : ℝ) (ha : 0 < a)
    (hx : n/(8*a) ≤ x) (hy : |x-y| ≤ n/(16*a)) :
    n/(16*a) ≤ y := by
  have he : n/(8*a) = 2*(n/(16*a)) := by field_simp; ring
  linarith [(abs_le.mp hy).2]

theorem band_count (x e r m : ℝ)
    (hs : x^2 ≤ r*e^2) (hm : m*e^2 < x^2) : m < r := by
  exact lt_of_mul_lt_mul_right (hm.trans_le hs) (sq_nonneg e)

end Neo.LossMargin
