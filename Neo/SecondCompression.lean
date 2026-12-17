import Neo.HeavySites

namespace Neo.LossMargin

/-- An entry of a trimmed agreement Gram is bounded by the full agreement. -/
theorem second_entry (x y cap : ℝ) (hx : 0 ≤ x) (hy : x ≤ y)
    (hc : y ≤ cap) : x^2 ≤ cap*x := by
  nlinarith

/-- The off-diagonal bound plus the diagonal contribution. -/
theorem second_square (off diag cap μ d : ℝ) (ho : off ≤ cap*μ)
    (hd : diag ≤ d) : off + diag ≤ d + cap*μ := by linarith

/-- A restricted input and an output of size at least the reciprocal
collision scale give the claimed exponent in the spectral bound. -/
theorem second_rank (b a z : ℝ) (hb : 0.561856 ≤ b) (ha : z ≤ a)
    (hz : 0.621978 ≤ z) : 0.805812 ≤ b+a-1+z := by linarith

theorem second_budget (t z m : ℝ) (ht : 0.499979 ≤ t)
    (hz : 0.621978 ≤ z) (hm : 0.805812 ≤ m) :
    3.50002 < 2*(t+z)+1.56155*m := by linarith

end Neo.LossMargin
