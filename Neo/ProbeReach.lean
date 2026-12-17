import Neo.ProbeOccupancy

namespace Neo.LossMargin

/-- After trimming, the collision probability times a difference
weight is bounded by the maximum partner cost. -/
theorem reach_pair (v s r c a m : ℝ) (hv : 0 < v) (hs : 0 ≤ s)
    (hp : c*r ≤ (2*s/v)*m) (hm : m ≤ 8*a) :
    v*(c*r) ≤ 16*s*a := by
  calc
    _ ≤ v*((2*s/v)*m) := mul_le_mul_of_nonneg_left hp hv.le
    _ = 2*s*m := by field_simp
    _ ≤ _ := by nlinarith

/-- Bound the positive excess after smoothing by the absolute
off-diagonal sum. -/
theorem reach_excess (u f r s e : ℝ) (hf : 0 ≤ f)
    (he : 0 ≤ e) (hr : r ≤ 2*s) (hu : u ≤ r*f+e) :
    max (u-2*s*f) 0 ≤ e := by
  exact max_le (by nlinarith) he

/-- Iteration with additive errors measured before amplification. -/
theorem reach_iterate (k m h x r t : ℝ) (hk : 1 ≤ k)
    (ht : 1 ≤ t) (hm : 0 ≤ m) (hh : 0 ≤ h)
    (hx : x ≤ t*r) :
    k*x+m*h ≤ (k*t)*(r+m*h) := by
  have hkt : 1 ≤ k*t := by nlinarith
  nlinarith [mul_le_mul_of_nonneg_left hx (by linarith : 0 ≤ k),
    mul_le_mul_of_nonneg_right hkt (mul_nonneg hm hh)]

end Neo.LossMargin
