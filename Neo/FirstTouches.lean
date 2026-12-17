import Neo.RetainedCaps

namespace Neo.LossMargin

/-- Expressing the threshold on the input space at entry cancels the
index when a later input restriction pulls back the missed mass. -/
theorem first_touch_pullback (count entry current finalSize budget : ℝ)
    (hc : 0 < current) (hf : 0 < finalSize)
    (h : count / current ≤ entry / current * budget) :
    count / finalSize ≤ entry / finalSize * budget := by
  rw [div_mul_eq_mul_div, div_le_div_iff_of_pos_right hc] at h
  rw [div_mul_eq_mul_div, div_le_div_iff_of_pos_right hf]
  exact h

/-- Each active site carries at most its original cap in fresh mass. -/
theorem first_touch_width (inputs outputs touched sites cap threshold : ℝ)
    (ho : 0 < outputs) (hc : 0 < cap)
    (ht : inputs * threshold ≤ touched)
    (hs : touched ≤ sites * (cap / outputs)) :
    inputs * outputs * threshold / cap ≤ sites := by
  rw [← mul_div_assoc, le_div_iff₀ ho] at hs
  rw [div_le_iff₀ hc]
  calc
    _ = inputs * threshold * outputs := by ring
    _ ≤ touched * outputs := mul_le_mul_of_nonneg_right ht ho.le
    _ ≤ _ := hs

/-- Two powers of the width loss and one of the mass loss. -/
theorem first_touch_budget (width mass loss bound : ℝ)
    (h : 2 * (width - loss) + (mass - loss) ≤ bound) :
    mass ≤ bound - 2 * width + 3 * loss := by linarith

end Neo.LossMargin
