import Neo.ProbeSlice

namespace Neo.LossMargin

open Finset

/-- A ranked tail has small squared norm when each remaining value times
the head size is bounded by the total. -/
theorem adaptive_tail {I : Type*} (S : Finset I) (p : I → ℝ) (n D : ℝ)
    (hp : ∀ i ∈ S, 0 ≤ p i) (hd : 0 ≤ D)
    (ht : ∑ i ∈ S, p i ≤ D) (hx : ∀ i ∈ S, n * p i ≤ D) :
    n * ∑ i ∈ S, p i ^ 2 ≤ D ^ 2 := by
  rw [sq D]
  refine le_trans ?_ (mul_le_mul_of_nonneg_left ht hd)
  rw [mul_sum, mul_sum]
  refine sum_le_sum fun i hi => ?_
  rw [sq, ← mul_assoc]
  exact mul_le_mul_of_nonneg_right (hx i hi) (hp i hi)

/-- The contribution of selected columns is bounded on ordinary rows.
Only exceptional rows pay the full column count. -/
theorem adaptive_strip {I K : Type*} (S : Finset I) (P : Finset K)
    (R : I → K → ℝ) (H : ℝ) (bad : I → ℝ)
    (h : ∀ i ∈ S, (∑ j ∈ P, R i j) ≤ H + bad i * P.card) :
    (∑ j ∈ P, ∑ i ∈ S, R i j) ≤ S.card * H + (∑ i ∈ S, bad i) * P.card := by
  rw [sum_comm]
  simpa [sum_add_distrib, sum_mul] using sum_le_sum h

theorem adaptive_gap (t : ℝ) (hl : 0.48943 ≤ t) (hu : t ≤ 0.48945) :
    t - 0.037/2 < 0.471 ∧ 0.94/2 + 0.037/2 + 0.0006 < t := by
  constructor <;> linarith

end Neo.LossMargin
