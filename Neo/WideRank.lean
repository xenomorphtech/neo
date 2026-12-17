import Mathlib.Tactic

namespace Neo.LossMargin

/-- Trace deficit of the squared triple-angle filter at one step. -/
theorem wide_step (p y t : ℝ) (hp : p ≤ 1) (hp0 : 0 ≤ p)
    (hy : 0 ≤ y) (ht : y ≤ t) (hd : 1-p ≤ t) :
    1-p*(1-4*y/3)^2 ≤ 9*t := by
  nlinarith [mul_nonneg hp0 (sq_nonneg y), mul_nonneg (sub_nonneg.mpr hp) hy]

/-- The extra Gram weight fits once the charge is below half the degree. -/
theorem wide_weight (a f k : ℝ) (ha : 0 ≤ a) (hf : 0 < f) (hk : 0 < k)
    (h : 4*a ≤ f*k) : 4*(a/(f*k))^2 ≤ 1/2 := by
  have hl : a/(f*k) ≤ 1/4 := by
    rw [div_le_iff₀ (by positivity : 0 < f*k)]
    linarith
  nlinarith [show 0 ≤ a/(f*k) by positivity]

theorem wide_deficit (e h f : ℝ) (he : 0 ≤ e) (hh : 0 < h) (hf : 0 < f)
    (hs : e ≤ h*f/16) : 4*e^2/(h*f^2) ≤ h/64 := by
  rw [div_le_iff₀ (by positivity : 0 < h*f^2)]
  nlinarith [mul_self_le_mul_self he hs]

theorem wide_close (h loss mid err tail : ℝ) (hh : 0 < h)
    (hl : loss ≤ h/4) (hm : mid ≤ h/8) (he : err ≤ h/8)
    (ht : tail ≤ h/4) (hid : h ≤ loss+mid+err+tail) : False := by
  linarith

end Neo.LossMargin
