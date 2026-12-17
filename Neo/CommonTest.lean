import Neo.WeightSweep

namespace Neo.LossMargin

/-- Spectral multiplier for the square root of the positive test. -/
theorem common_multiplier (u h : ℝ) (hu : 0 ≤ u) (he : u*h^2 ≤ 1) :
    u*(u*h^4) ≤ 1 := by
  have h0 : 0 ≤ u*h^2 := by positivity
  rw [show u*(u*h^4) = (u*h^2)^2 by ring]
  nlinarith

/-- Trace loss allowed for all middle replacements and the compression. -/
theorem common_trace (n e small middle loss : ℝ)
    (he : n/4 < e) (hs : small ≤ n/32)
    (hm : middle ≤ n/16) (hl : loss ≤ n/32) :
    small-e+middle+loss < -(n/8) := by linarith

/-- Large negative trace at bounded rank and energy needs many directions. -/
theorem common_count (n r k a b mass : ℝ) (hn : 0 < n) (hb : 0 < b)
    (hl : n/8 ≤ r*a+mass) (hr : r*a ≤ n/16)
    (he : mass^2 ≤ k*b) :
    n^2/(256*b) ≤ k := by
  rw [div_le_iff₀ (by positivity : 0 < 256*b)]
  have h : n/16 ≤ mass := by linarith
  nlinarith [mul_self_le_mul_self (show 0 ≤ n/16 by positivity) h]

/-- Scalar trace comparison for a filter with a small low-frequency part. -/
theorem common_replace (a b c d : ℝ) (ha : |a| ≤ c) (hb : |b| ≤ d) :
    |a-b| ≤ c+d :=
  (abs_sub a b).trans (add_le_add ha hb)

end Neo.LossMargin
