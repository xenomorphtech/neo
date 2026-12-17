import Neo.Dictionary

namespace Neo.LossMargin
open Finset

/-- On a joint eigenvector, the number of occupied factors dominates
the indicator that the vector is outside the product kernel. -/
theorem occupied_bound (n : ℕ) :
    (if n = 0 then (0 : ℝ) else 1) ≤ n := by
  split
  · positivity
  · next h => exact_mod_cast Nat.one_le_iff_ne_zero.mpr h

/-- Trace witness for a tensor of equal-rank flat projections.
The trace and the marginal bounds are normalized by the full dimension. -/
theorem tensor_trace {ι : Type*} [Fintype ι] (marg : ι → ℝ)
    (r q f g b : ℝ) (hk : (Fintype.card ι : ℝ) ≤ r)
    (hg : 1-f ≤ g) (hs : g ≤ b + ∑ i, marg i)
    (hm : ∀ i, r * marg i ≤ g + q*(r-1)*f) (hr : 0 ≤ r) :
    (r - Fintype.card ι) ≤ r*b +
      (r - Fintype.card ι + Fintype.card ι*q*(r-1))*f := by
  have he := sum_le_sum (s := univ) (fun i _ => hm i)
  rw [← mul_sum, sum_const, card_univ, nsmul_eq_mul] at he
  have ha := mul_le_mul_of_nonneg_left hg (sub_nonneg.mpr hk)
  have hb := mul_le_mul_of_nonneg_left hs hr
  linarith

/-- A positive remainder cannot start by removing a tensor of two
unscaled error blocks with a large negative eigenvalue in each. -/
theorem tensor_first (r : ℝ) (hr : 2 < r) : 1 - (1-r)^2 < 0 := by
  nlinarith

end Neo.LossMargin
