import Neo.ProbeSlice

namespace Neo.LossMargin

/-- Each discarded row is dominated by all the retained rows. -/
theorem scattered_tail {I : Type*} (head tail : Finset I) (w : I → ℝ)
    (h : ∀ i ∈ tail, ∀ j ∈ head, w i ≤ w j) :
    (head.card : ℝ) * ∑ i ∈ tail, w i ≤ (tail.card : ℝ) * ∑ j ∈ head, w j := by
  calc
    _ = ∑ i ∈ tail, ∑ _j ∈ head, w i := by simp [Finset.mul_sum]
    _ ≤ ∑ _i ∈ tail, ∑ j ∈ head, w j :=
      Finset.sum_le_sum fun i hi => Finset.sum_le_sum fun j hj => h i hi j hj
    _ = _ := by simp

theorem scattered_release (old now next : ℝ) (ht : 0 < now)
    (h : 0.45*old ≤ now) (h' : next ≤ 0.71*now) :
    0.34*old/2 < 0.38*now ∧
    next + 0.38*now - 0.68*now < 0.44*now := by
  constructor <;> linarith

theorem scattered_background (old prev now : ℝ) (ho : 0 < old)
    (hp : 0.65*old ≤ prev) (hn : now ≤ 0.47*old) :
    0.80*old + now - old < 0.44*prev := by linarith

/-- Fibonacci growth compensates for decay of the schedule over two steps. -/
theorem scattered_fibonacci (a b x z : ℝ) (ha : 0 ≤ a) (hx : 0 ≤ x)
    (hb : 1.5*a ≤ b) (hz : 0.45*x ≤ z) :
    a*x ≤ (a+b)*z := by
  nlinarith [mul_le_mul_of_nonneg_left hz ha, mul_le_mul_of_nonneg_right hb
    (show 0 ≤ z by linarith), mul_nonneg ha hx]

end Neo.LossMargin
