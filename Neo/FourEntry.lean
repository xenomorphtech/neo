import Mathlib.Tactic

namespace Neo.LossMargin

theorem four_prefix (h n m : ℝ) (hn : 0 < n) (hm : m ≤ n/256)
    (ht : h-n/8-m ≤ 5*h/32) : h < n/6 := by linarith

theorem four_pair_trace (h r m : ℝ)
    (ht : h-h/2-2*r-2*m ≤ h/4) : h ≤ 8*(r+m) := by linarith

theorem four_two_targets (a m : ℝ) (hm : 2 ≤ m) (ha : m ≤ a) :
    (m/(2*a))^2 ≤ m*(m-1)/(a*(a-1)) := by
  have ha' : 0 < a := by linarith
  have ha1 : 0 < a-1 := by linarith
  rw [div_pow, div_le_div_iff₀ (by positivity) (by positivity)]
  have h : 0 ≤ m*a*((3*m-4)*a+m) := by
    have hm' : 0 < m := by linarith
    have hm'' : 0 < 3*m-4 := by linarith
    positivity
  linarith

theorem four_fraction (n s e₀ e₁ single pairs : ℝ)
    (h₀ : e₀ ≤ n/6) (h₁ : e₁ ≤ n/6) (hs : single ≤ n/8)
    (h : s ≤ e₀+e₁+single+pairs) : s ≤ 11*n/24+pairs := by linarith

theorem four_scale (a b g l t : ℝ) (ha : a^3*l^2 = g^2)
    (hb : b^3*l^2 = g^2*t^2) :
    (a^2*b*g^4)^3*l^6 = g^18*t^2 := by
  calc
    _ = (a^3*l^2)^2*(b^3*l^2)*g^12 := by ring
    _ = _ := by rw [ha,hb]; ring

end Neo.LossMargin
