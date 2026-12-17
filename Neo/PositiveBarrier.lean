import Neo.SignedBarrier

namespace Neo.LossMargin
open Finset

/-- Two large incoming coefficients cannot both have a small charge.
The lower bounds on the charges follow from their common output row. -/
theorem positive_unique {x y c e r : ℝ}
    (hc : r^2 * y ≤ c) (he : r^2 * x ≤ e)
    (hx : c < r^2 * x) (hy : e < r^2 * y) : False := by
  linarith

/-- Charge all discarded source rows against the normalized column mass. -/
theorem positive_charge {I : Type*} [Fintype I] (s : Finset I)
    (x c : I → ℝ) (r : ℝ)
    (hx : ∀ i, 0 ≤ x i) (hc : ∀ i, 0 ≤ c i)
    (hb : ∀ i ∈ s, r^2 * x i ≤ c i) :
    r^2 * ∑ i ∈ s, (x i)^2 ≤ ∑ i, c i * x i := by
  rw [mul_sum]
  apply le_trans _ (sum_le_sum_of_subset_of_nonneg (subset_univ s)
    (fun i _ _ => mul_nonneg (hc i) (hx i)))
  apply sum_le_sum
  intro i hi
  rw [sq (x i), ← mul_assoc]
  exact mul_le_mul_of_nonneg_right (hb i hi) (hx i)

/-- The amplitude cap contracts across a light edge. -/
theorem positive_light {g r x b m : ℝ} (hg : 0 ≤ g) (hl : g ≤ r)
    (hx : 0 ≤ x) (hb : 0 ≤ b) (hm : m ≤ b*x) :
    g^2*m ≤ (r*b)*(g*x) := by
  calc
    _ ≤ g^2*(b*x) := mul_le_mul_of_nonneg_left hm (sq_nonneg g)
    _ = g*(b*(g*x)) := by ring
    _ ≤ r*(b*(g*x)) := mul_le_mul_of_nonneg_right hl (by positivity)
    _ = _ := by ring

end Neo.LossMargin
