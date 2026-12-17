import Neo.TailEndpoint

namespace Neo.LossMargin

/-- The two first-step surpluses both enter the second width. -/
theorem all_counts_reset (gain labels axis budget : ℝ)
    (hl : gain ≤ labels) (ha : gain ≤ axis)
    (hb : 2 * (labels + axis) + gain ≤ budget) :
    5 * gain ≤ budget := by linarith

/-- The count regime where the six-step first-restriction theorem
supplies the square-root term. -/
theorem all_counts_join (k : ℝ) (hk : 48/49 ≤ k) :
    7/2 + min (1/98 : ℝ) (1/2-k/2) = 4-k/2 := by
  rw [min_eq_right (by linarith : 1/2-k/2 ≤ (1/98 : ℝ))]
  ring

/-- The second width pays the first perturbation with a smaller
second size reduction, and the fourth step repairs the label product. -/
theorem all_counts_perturb (excess saving : ℝ)
    (he : 0 < excess) (hs : 19 * excess ≤ 6 * saving) :
    2 * (2 * excess - saving) + 4 * excess / 3 ≤ -excess ∧
    2 * (2 * (excess - 4 * excess / 3)) ≤ -excess ∧
    2 * (excess - 8 * excess / 3) + excess ≤ -excess ∧
    2 * (excess - 4 * excess / 3 - excess) ≤ -excess := by
  constructor
  · linarith
  constructor
  · linarith
  constructor <;> linarith

end Neo.LossMargin
