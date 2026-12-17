import Mathlib.Tactic

namespace Neo.LossMargin

/-- A positive trace after removing arbitrary extra directions. -/
theorem product_positive (h loss mid base corr w : ℝ) (hh : 0 < h)
    (hl : loss ≤ h/8) (hm : mid ≤ h/8) (hb : base ≤ h/16)
    (hc : corr ≤ h/4) (ht : h ≤ loss+mid+base+corr+w) : h/3 < w := by
  linarith

/-- The complementary compression has negative trace. -/
theorem product_negative (h u w : ℝ) (hh : 0 < h)
    (hb : u ≤ h/16) (hp : h/3 < w) : u-w < -h/4 := by
  linarith

/-- Large negative contributions survive the small eigenvalue cutoff. -/
theorem product_count (h a r x : ℝ) (hh : 0 < h) (ha : 0 < a)
    (hx : h/8 < x) (hs : x^2 ≤ r*(h*a)^2) : 1/(64*a^2) < r := by
  rw [div_lt_iff₀ (by positivity : 0 < 64*a^2)]
  apply lt_of_mul_lt_mul_right _ (sq_nonneg h)
  nlinarith [mul_self_lt_mul_self (by positivity : 0 ≤ h/8) hx]

theorem product_cover (p n w : ℝ) (hp : n/4 ≤ p) (hw : p/3 < w) :
    n/12 < w := by linarith

end Neo.LossMargin
