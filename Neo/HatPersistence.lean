import Mathlib.Tactic

namespace Neo.LossMargin

/-- The midpoint sits three quarters of the way from the right endpoint
toward the mean, where the chord gap is one. -/
theorem persistent_anchor (y : ℝ) (hy : 3/4 ≤ y) :
    2/9 ≤ y/(27/8) := by linarith

/-- Nonnegative bounded discrepancy coordinates share a positive direction. -/
theorem persistent_coordinate (u b : ℝ) (hu : 0 ≤ u) (hu1 : u ≤ 1)
    (hb : 2/9 ≤ b) : (2/9)*u^2 ≤ b*u := by
  nlinarith [mul_le_mul_of_nonneg_right hb hu]

/-- The allowed rank times the weak-column squared norm fits the trace slack. -/
theorem persistent_charge (a ε r : ℝ) (_ha : 0 < a) (he : 0 < ε)
    (hr : 72*a*r ≤ ε) : r*a^2*(9/2)*(ε/(16*a)) ≤ (ε/16)^2 := by
  field_simp
  nlinarith [mul_le_mul_of_nonneg_right hr he.le]

theorem persistent_close (gap t mid mixed small whole weak tail : ℝ)
    (hg : 0 < gap) (ht : 27*gap/64 ≤ t)
    (hm : mid ≤ gap/16) (hx : mixed ≤ 3*gap/32)
    (hs : small ≤ gap/16) (ho : whole ≤ gap/16)
    (hw : weak ≤ gap/16) (he : tail ≤ gap/16)
    (h : t ≤ mid+mixed+small+whole+weak+tail) : False := by linarith

end Neo.LossMargin
