import Mathlib.Tactic

namespace Neo.LossMargin

theorem five_disjoint (a b u : ℝ) (hb : b ≤ a) (hu : 0 ≤ u) :
    (b-u)*a ≤ b*(a-u) := by nlinarith

theorem five_second (x scale err : ℝ) (hx : x ≤ 9*scale^2+err)
    (he : err ≤ 7*scale^2) : x ≤ (4*scale)^2 := by nlinarith

theorem five_rank (m f : ℝ) (hm : 0 ≤ m) (hf : 0 ≤ f)
    (h : f*Real.sqrt m = 1/16) : Real.sqrt (2*m)*(5*f) < 1/2 := by
  rw [Real.sqrt_mul (by norm_num)]
  have h2 : Real.sqrt 2 < 3/2 := by
    nlinarith [Real.sq_sqrt (show (0:ℝ) ≤ 2 by norm_num)]
  calc
    _ = Real.sqrt 2 * 5 * (f*Real.sqrt m) := by ring
    _ < _ := by rw [h]; linarith

theorem five_mass (n bad₁ bad₂ lost : ℝ) (hn : 0 < n)
    (h₁ : bad₁ ≤ n/16) (h₂ : bad₂ ≤ n/16) (hl : lost ≤ n/8) :
    n/4 ≤ n/2-bad₁-bad₂-lost := by linarith

theorem five_scale (x : ℝ) : ((x^8)^4)^2 = x^64 := by ring

end Neo.LossMargin
