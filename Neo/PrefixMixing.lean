import Mathlib.Tactic

namespace Neo.LossMargin

/-- A weighted row error costs a quadratic trace deficit. -/
theorem prefix_deficit (e n t : ℝ) (hn : 0 < n) (ht : 0 < t)
    (he : 0 ≤ e) (hb : e ≤ t*n/4) : e^2/(n*t^2) ≤ n/16 := by
  rw [div_le_iff₀ (by positivity : 0 < n*t^2)]
  nlinarith [mul_self_le_mul_self he hb]

/-- Charge from the smaller of the two projected columns. -/
theorem prefix_side (a b t : ℝ) (ht : min |a| |b| ≤ t) :
    |a| ≤ t+|a+b| := by
  rcases min_le_iff.mp ht with h | h
  · linarith [abs_nonneg (a+b)]
  · have h1 := abs_sub (a+b) b
    rw [add_sub_cancel_right] at h1
    linarith

/-- Dimension loss and the four trace charges cannot exhaust the gap. -/
theorem prefix_close (n r s gap loss a b c d : ℝ) (hg : 0 < gap)
    (hr : r+s ≤ n-gap) (hl : loss ≤ r+s+gap/4)
    (ha : a ≤ gap/8) (hb : b ≤ gap/8) (hc : c ≤ gap/8)
    (hd : d ≤ gap/8) (h : n ≤ loss+a+b+c+d) : False := by
  linarith

end Neo.LossMargin
