import Neo.Dictionary

namespace Neo.LossMargin

/-- Endpoint counts for walks of length 2, 3 and 4. Returning along
the last edge of a length-3 walk gives s - 1 choices per length-2 walk. -/
theorem walk_cancel {s h r t p f : ℝ} (hs : 1 < s)
    (two : h = s * t + r) (four : p = (s - 1) * r + f) :
    h / s - p / (s * (s - 1)) + f / (s * (s - 1)) = t := by
  have h0 : s ≠ 0 := by linarith
  have h1 : s - 1 ≠ 0 := by linarith
  rw [two, four]
  field_simp
  ring

end Neo.LossMargin
