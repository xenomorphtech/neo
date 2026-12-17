import Mathlib.Tactic

namespace Neo.LossMargin

/-- The five charges leave a signed deficit for the residual. -/
theorem hat_deficit (gap t a b c d e z : ℝ)
    (hg : 0 < gap) (ht : 27*gap/64 ≤ t)
    (ha : a ≤ gap/16) (hb : b ≤ 3*gap/32)
    (hc : c ≤ gap/16) (hd : d ≤ gap/16) (he : e ≤ gap/32)
    (hid : t ≤ a+b+c+d+e-z) : z < -gap/32 := by
  linarith

/-- A concentrated trace forces a lower bound on the residual energy. -/
theorem hat_energy (gap y e r : ℝ) (hg : 0 < gap)
    (hy : y < -gap/32) (hb : y^2 ≤ r*e) :
    gap^2 < 1024*r*e := by
  nlinarith [mul_self_lt_mul_self (by positivity : 0 ≤ gap/32) (show gap/32 < -y by linarith)]

theorem hat_cutoff (z t r ε : ℝ) (ht : 0 < t) (hz : 32*z*r ≤ ε*t^2) :
    z*r/t^2 ≤ ε/32 := by
  rw [div_le_iff₀ (by positivity : 0 < t^2)]
  linarith

end Neo.LossMargin
