import Neo.ProbeSlice

namespace Neo.LossMargin

open Finset

/-- Add the annihilator tests over the rotations. The origin contributes
once per rotation, while every other cone point contributes just once. -/
theorem rotation_count {I : Type*} [Fintype I] (f g : I → ℝ) (b T Z : ℝ)
    (h : ∀ i, b * f i = 1 + g i) (ht : (Fintype.card I : ℝ) = T+1)
    (hz : ∑ i, g i = Z-1) :
    b * ∑ i, f i = T+Z := by
  rw [mul_sum, sum_congr rfl (fun i _ => h i), sum_add_distrib, hz]
  simp [ht]

/-- The two possible nontrivial cone character sums determine the
annihilator multiplicities. -/
theorem rotation_hits (b Q T Z n : ℝ) (hb : 0 < b) (ht : T = b*Q)
    (hz : Z = -(Q-1)*b ∨ Z = b) (hn : b*n = T+Z) :
    n = 1 ∨ n = Q+1 := by
  rcases hz with h | h
  · left
    apply mul_left_cancel₀ hb.ne'
    linarith
  · right
    apply mul_left_cancel₀ hb.ne'
    linarith

theorem rotation_sites (b v : ℝ) (hv : 1 ≤ v) :
    1+(b-1)*v ≤ b*v := by linarith

/-- Strict separation of the first charge from the Walsh power. -/
theorem rotation_gap (r : ℝ) (hr : 4.91728 ≤ r) :
    337/96 < r-2/r-1 := by
  have hp : 0 < r := by linarith
  have h : 2/r < r-1-337/96 := by
    rw [div_lt_iff₀ hp]
    nlinarith [sq_nonneg (r-4.91728)]
  linarith

end Neo.LossMargin
