import Neo.ProbeSlice

namespace Neo.LossMargin

/-- The quotient density multiplier and the restriction index cancel. -/
theorem retained_multiplier (v n cap f old : ℝ) (hv : 0 < v)
    (hc : 0 ≤ cap) (hf : n * f ≤ v * old) :
    (n * cap / v) * f ≤ cap * old := by
  rw [div_mul_eq_mul_div, div_le_iff₀ hv]
  nlinarith [mul_le_mul_of_nonneg_left hf hc]

/-- Discarding all touched weight still gives a positive mass on many probes. -/
theorem retained_untouched (original touched : ℝ)
    (ho : 2/3 ≤ original) (ht : touched ≤ 1/12) :
    1/2 < original - touched := by linarith

/-- An exceptional part of the entry moment may grow, as long as
the target threshold pays for that growth. -/
theorem retained_moment (m count cap bad target : ℝ)
    (h : target + max 0 (m*count-bad) < m*cap) :
    -m*cap < -target ∧ m*count-bad-m*cap < -target := by
  constructor
  · linarith [le_max_left (0:ℝ) (m*count-bad)]
  · linarith [le_max_right (0:ℝ) (m*count-bad)]

end Neo.LossMargin
