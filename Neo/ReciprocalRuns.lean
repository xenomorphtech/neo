import Neo.LossMargin

namespace Neo.LossMargin
open Finset

/-- The cost of one row summed over every dyadic crossing level. -/
theorem reciprocal_dyadic (x : ℝ) (hx : 0 ≤ x) (n : ℕ) :
    (∑ j ∈ range n, min ((2:ℝ)^j * x) (1 / (2:ℝ)^j)) ≤
      4 * Real.sqrt x := by
  by_cases h : x = 0
  · subst x
    simp
  have hp : 0 < Real.sqrt x := Real.sqrt_pos.2 (lt_of_le_of_ne hx (Ne.symm h))
  let F : ℝ → ℝ := fun t => if t ≤ 1 then 2*t else 4 - 2/t
  have step (t : ℝ) (ht : 0 < t) : min t (1/t) ≤ F (2*t) - F t := by
    dsimp [F]
    split_ifs with h1 h2 h3
    · exact (min_le_left _ _).trans (by linarith)
    · linarith
    · apply (min_le_left _ _).trans
      field_simp
      nlinarith
    · apply (min_le_right _ _).trans
      field_simp
      linarith
  let f : ℕ → ℝ := fun i => F (2^i * Real.sqrt x) * Real.sqrt x
  have bound (i : ℕ) : min ((2:ℝ)^i*x) (1/(2:ℝ)^i) ≤ f (i+1)-f i := by
    have hh := mul_le_mul_of_nonneg_right (step (2^i * Real.sqrt x) (by positivity)) hp.le
    have hc : 1 / ((2:ℝ)^i * Real.sqrt x) * Real.sqrt x = 1 / (2:ℝ)^i := by
      field_simp
    rw [min_mul_of_nonneg _ _ hp.le, mul_assoc, Real.mul_self_sqrt hx, hc, sub_mul] at hh
    simpa [f, pow_succ, mul_comm, mul_assoc, mul_left_comm] using hh
  refine (sum_le_sum (fun i _ => bound i)).trans ?_
  rw [sum_range_sub]
  have up (t : ℝ) (ht : 0 < t) : F t ≤ 4 := by
    dsimp [F]
    split
    · linarith
    · exact sub_le_self _ (by positivity)
  have down : 0 ≤ f 0 := by
    simp only [f, pow_zero, one_mul, F]
    split
    · positivity
    · apply mul_nonneg _ hp.le
      rw [sub_nonneg, div_le_iff₀ hp]
      linarith
  exact (sub_le_self _ down).trans (mul_le_mul_of_nonneg_right (up _ (by positivity)) hp.le)

/-- The original weights suffice even after the opposite axis shrinks. -/
theorem reciprocal_frozen (p u : ℝ) (hp : 0 < p) (hu : 0 ≤ u) :
    2 * Real.sqrt u ≤ Real.sqrt p + u / Real.sqrt p := by
  have h := Real.sqrt_pos.2 hp
  rw [← sub_le_iff_le_add', le_div_iff₀ h]
  nlinarith [sq_nonneg (Real.sqrt u - Real.sqrt p), Real.sq_sqrt hu, Real.sq_sqrt hp.le]

/-- Total levels reached from the two sides with asymmetric indices. -/
theorem reciprocal_levels (a b M S r : ℝ) (hr : 0 < r)
    (ha : a ≤ 8*r*M) (hb : b*r ≤ 128*S) :
    a+b ≤ 8*r*M + 128*S/r := by
  exact add_le_add ha ((le_div_iff₀ hr).2 hb)

/-- Slack from the spectral suffix after the third principal drop. -/
theorem reciprocal_suffix (labels rankExp : ℝ)
    (hl : 3/2 ≤ labels) (hm : 1/2 ≤ rankExp) :
    7/2 + 1/4 ≤ 2*labels + (3/2)*rankExp := by linarith

end Neo.LossMargin
