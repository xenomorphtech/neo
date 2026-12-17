import Mathlib.Tactic

namespace Neo.LossMargin

/-- Squaring the response preserves the energy estimate. -/
theorem triple_energy (x p e : ℝ) (hx : 0 ≤ x) (hp : p^2 ≤ 1)
    (h : x*p^2 ≤ e) : x*(p^2)^2 ≤ e := by
  nlinarith [mul_le_mul_of_nonneg_left hp (show 0 ≤ x*p^2 by positivity)]

/-- Dimension loss on a restricted set of columns. -/
theorem triple_restrict (d n m : ℝ) (hn : 0 < n) (hm : m ≤ n/256)
    (h : d-n/8-m ≤ d/4) : d < n/5 := by linarith

/-- If the largest row classes fit the rank test, few columns can survive. -/
theorem triple_hit (m a b good hit : ℝ) (ha : 0 ≤ a)
    (h : m*good ≤ a*hit) (hh : hit ≤ 8*b) :
    m*good ≤ 8*a*b := by
  exact h.trans ((mul_le_mul_of_nonneg_left hh ha).trans_eq (by ring))

theorem triple_count (n good bad₁ bad₂ sparse : ℝ) (ha : bad₁ < n/5)
    (hb : bad₂ < n/5) (h : sparse ≤ good+bad₁+bad₂) :
    sparse < 2*n/5 + good := by linarith

/-- Cubing the normalized width product and clearing denominators. -/
theorem triple_scale (a b g l t : ℝ) (ha : a^3*l^2 = g^2)
    (hb : b^3*l^2 = g^2*t^2) :
    (a*b*g^2)^3*l^4 = g^10*t^2 := by
  calc
    _ = (a^3*l^2)*(b^3*l^2)*g^6 := by ring
    _ = _ := by rw [ha,hb]; ring

end Neo.LossMargin
