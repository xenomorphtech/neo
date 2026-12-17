import Mathlib.Tactic

namespace Neo.LossMargin

theorem width_product_mass (n b a : ℝ) (hn : 0 < n) (hb : 0 < b)
    (ha : 0 < a) : (n*b)^2 * (a/(8*b^2)) = n^2*a/8 := by
  field_simp
  <;> ring

theorem width_product_loss (r s x : ℝ) (hr : 7/8 ≤ r)
    (hs : s ≤ 5/16) (hx : r-s ≤ x) : 1/2 ≤ x := by linarith

theorem width_product_tail (p r : ℝ) (hp : 0 ≤ p) (hr : 0 ≤ r)
    (h : r ≤ p^2/2) (hb : p ≤ 1/8) : r ≤ p/16 := by
  nlinarith

theorem width_product_trace (n tr l e h : ℝ) (hn : 0 < n)
    (ht : 7*n/8 ≤ tr) (hl : l ≤ n/256) (he : e ≤ n/8)
    (hc : tr-l ≤ e+h) : n/2 < h := by linarith

end Neo.LossMargin
