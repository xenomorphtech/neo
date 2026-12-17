import Mathlib.Tactic

namespace Neo.LossMargin

theorem gap_pigeonhole (s n a : ℝ) (hs : 0 < s)
    (h : 2*s*a ≤ s*n) : a ≤ n/2 := by
  nlinarith

theorem gap_trace (d mid tail p q loss : ℝ)
    (hm : mid ≤ d) (ht : tail ≤ d)
    (hp : loss ≤ mid+tail) (hq : p ≤ q+loss) : p ≤ q+2*d := by
  linarith

theorem gap_budget (a b k x : ℝ)
    (hk : 0 < k) (hx : a*b ≤ k*x/32) : a*(b/k) ≤ x/32 := by
  rw [← mul_div_assoc, div_le_iff₀ hk]
  linarith

theorem gap_rank (m f : ℝ) (hm : 0 ≤ m) (h : f*Real.sqrt m = 1/16) :
    Real.sqrt (2*m)*(4*f) < 3/8 := by
  rw [Real.sqrt_mul (by norm_num)]
  have h2 : Real.sqrt 2 < 3/2 := by
    nlinarith [Real.sq_sqrt (show (0:ℝ) ≤ 2 by norm_num)]
  calc
    _ = Real.sqrt 2 * 4 * (f*Real.sqrt m) := by ring
    _ < _ := by rw [h]; linarith

theorem gap_contradiction (x p loss e mid low : ℝ) (hx : 0 < x)
    (hp : x/2 ≤ p) (hl : loss ≤ x/32) (he : e ≤ x/32)
    (hm : mid ≤ x/32) (ht : low ≤ 3*x/8)
    (h : p ≤ loss+e+mid+low) : False := by linarith

end Neo.LossMargin
