import Neo.RankedRows

namespace Neo.LossMargin

/-- The two new factors and the existing label surplus pay for the
following interval, even after the survivor spends its allowance. -/
theorem tail_gain_next (gain budget labels survivor : ℝ)
    (hp : 6 * budget ≤ labels) (hs : 0 ≤ survivor) :
    4 * gain ≤ 2 * (2 * gain - 3 * budget) + labels + survivor := by
  linarith

/-- The old density term contracts far enough to pay for a square-root
count even with two consecutive smoothing losses. -/
theorem tail_count_slack (old newSize loss k : ℝ)
    (hs : newSize ≤ 0.48 * old) (hl : loss ≤ 0.015 * old)
    (hk : k ≤ old) (ho : 0 ≤ old) :
    newSize - old + loss + k ≤ k/2 := by
  linarith

/-- On a direct step the excess in the axis size costs half as much
in the indicator norm as it contributes to the width surplus. -/
theorem tail_direct_slack (old newSize gain loss saving extra : ℝ)
    (ho : 0 < old) (hn : 0.45 * old ≤ newSize)
    (hg : 0.10 * old ≤ gain) (he : extra ≤ gain)
    (hl : loss ≤ 0.015 * old) (hd : saving ≤ 0.017 * old) :
    (old + extra)/2 + saving < newSize + 2 * gain - 3 * loss := by
  linarith

/-- A polynomial envelope decreases relative to the schedule once
its step ratio is smaller than the geometric gain times the schedule ratio. -/
theorem tail_envelope (a b r s : ℝ)
    (ha : a < r) (hb : 4*b ≤ 2.6*a) (hs : 0.65*r ≤ s) : b < s := by
  linarith

end Neo.LossMargin
