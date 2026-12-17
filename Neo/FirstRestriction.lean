import Neo.ProbeSlice

namespace Neo.LossMargin

open Finset

/-- The high degree rows have small cardinality and the other degrees
have a controlled second moment, with the same total budget. -/
theorem first_split {I : Type*} [Fintype I] (p : I → ℝ) (T D : ℝ)
    (hp : ∀ i, 0 ≤ p i) (hT : 0 ≤ T) (hs : ∑ i, p i ≤ D) :
    ((univ.filter fun i => T ≤ p i).card : ℝ) * T ≤ D ∧
    (∑ i, (if p i < T then p i else 0)^2) ≤ T*D := by
  constructor
  · have h : (∑ i ∈ univ.filter (fun i => T ≤ p i), T) ≤ ∑ i, p i := by
      refine le_trans (sum_le_sum (g := p) ?_) ?_
      · exact fun i hi => (mem_filter.mp hi).2
      · exact sum_le_sum_of_subset_of_nonneg (subset_univ _) fun i _ _ => hp i
    simpa using h.trans hs
  · refine le_trans ?_ (mul_le_mul_of_nonneg_left hs hT)
    rw [mul_sum]
    refine sum_le_sum fun i _ => ?_
    split_ifs with h
    · rw [sq]
      exact mul_le_mul_of_nonneg_right h.le (hp i)
    · simpa using mul_nonneg hT (hp i)

/-- Width surplus dominates the square-root test at an equality step. -/
theorem first_surplus (a b : ℝ) (ha : 1 ≤ a) (hb : 1 ≤ b) :
    a ≤ (a*b)^4 := by
  have hab : a ≤ a*b := by nlinarith
  have h : 1 ≤ a*b := ha.trans hab
  exact hab.trans (by simpa using pow_le_pow_right₀ h (show 1 ≤ 4 by decide))

/-- The third alternating drop just pays for a full indicator at the endpoint. -/
theorem first_third (w t u v : ℝ) (ht : t = 4-w)
    (hu : u = 2*(2*t+1)-w) (hv : v = 4*(t+u)-w) :
    v - t/2 = (172-49*w)/2 := by linarith

theorem first_gain : (344:ℝ)/221 - 14/9 = 2/1989 := by norm_num

end Neo.LossMargin
