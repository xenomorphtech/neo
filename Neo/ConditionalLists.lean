import Neo.LossMargin

namespace Neo.LossMargin

/-- Split a list success bound into a diagonal cost and a pair cost. -/
theorem list_split (s n p d h : ℝ) (hs : 0 ≤ s) (hn : 0 ≤ n)
    (hp : 0 ≤ p) (hd : 0 ≤ d) (hh : 0 ≤ h)
    (hc : s^2 ≤ n*(p*d+p^2*h)) :
    s ≤ Real.sqrt (n*p*d) + p*Real.sqrt (n*h) := by
  have h₁ := Real.sq_sqrt (show 0 ≤ n*p*d by positivity)
  have h₂ := Real.sq_sqrt (show 0 ≤ n*h by positivity)
  have h₃ : s^2 ≤ (Real.sqrt (n*p*d))^2 + (p*Real.sqrt (n*h))^2 := by
    rw [mul_pow, h₁, h₂]
    linarith
  by_contra! hbad
  have hsq := pow_lt_pow_left₀ hbad (by positivity) (show (2:ℕ) ≠ 0 by decide)
  nlinarith [show 0 ≤ Real.sqrt (n*p*d)*(p*Real.sqrt (n*h)) by positivity]

theorem list_width (b c n : ℝ) (hb : 0 ≤ b)
    (hc : 2*(b+c+0.4928)+1.56155*(0.9152-b) ≤ 3.5008)
    (hn : 2*n ≤ 3.5008+c) : n < 2.022-0.105*b := by
  linarith

theorem list_rank (b : ℝ) (hb : 0 ≤ b) :
    2*(b+0.4992)+1.56155*(1.603-1.27*b) > 3.5008 ∧
    (1.603-1.27*b)+(0.395+0.27*b)+b+0.0016 < 2 := by
  constructor <;> linarith

theorem list_gap (b : ℝ) :
    2*(0.629-0.375*b)+0.501-(0.939+0.25*b)+0.180+b-1 = 0 := by
  ring

theorem list_second (b : ℝ) (hb : 0 ≤ b) :
    2*(b+0.992)+1.56155*(0.9722-1.25*b) > 3.5008 ∧
    0.5264+(0.448+0.25*b) < 0.975+0.25*b := by
  constructor <;> linarith

end Neo.LossMargin
