import Neo.TailSupremum

namespace Neo.LossMargin

/-- Edge tests get a summable share even when the number of ranks grows. -/
theorem endpoint_rank_shares (N : ℕ) :
    ∑ k ∈ Finset.range N, (1 : ℝ) / ((k + 1 : ℝ) * (k + 2 : ℝ))
      = 1 - 1 / (N + 1 : ℝ) := by
  induction N with
  | zero => simp
  | succ n ih =>
    rw [Finset.sum_range_succ, ih, Nat.cast_succ]
    have h : (n : ℝ) + 1 + 1 = n + 2 := by ring
    rw [h]
    have h1 : (n : ℝ) + 1 ≠ 0 := by positivity
    have h2 : (n : ℝ) + 2 ≠ 0 := by positivity
    field_simp
    ring

/-- Scaling the caps pays the run length in both proxy charges. -/
theorem endpoint_caps (a b J : ℝ) (hj : 1 ≤ J) (ha : 0 ≤ a) (hb : 0 ≤ b) :
    (a/J) * (b/J) * J ≤ a*b := by
  have hp : 0 < J := by linarith
  rw [show (a/J)*(b/J)*J = a*b/J by field_simp, div_le_iff₀ hp]
  exact le_mul_of_one_le_right (mul_nonneg ha hb) hj

/-- The second size surplus controls the first size factor. -/
theorem endpoint_first_factor (F Y : ℝ) (h : F^2 ≤ Y) : F ≤ Real.sqrt Y :=
  le_trans (le_abs_self F) (by rw [← Real.sqrt_sq_eq_abs]; exact Real.sqrt_le_sqrt h)

/-- In the large-order regime the extra moment pays for a loss per factor. -/
theorem endpoint_moment_gap (m a D fee : ℝ) (hm : 0 ≤ m)
    (hd : D ≤ m*a/2) (hf : fee ≤ a/4) :
    D + m * fee ≤ m*a - m*a/4 := by
  nlinarith [mul_le_mul_of_nonneg_left hf hm]

/-- A family with B² exceptional probes realizes the square-root loss. -/
theorem endpoint_ratio (B nominal : ℝ) (hb : 0 < B) (hn : 0 < nominal) :
    Real.sqrt (B^2 / nominal^2) * (nominal / B) = 1 := by
  rw [← div_pow, Real.sqrt_sq (div_pos hb hn).le]
  field_simp

/-- The saved second width pays for the enlarged first child family. -/
theorem endpoint_second (excess gap : ℝ) (he : 0 < excess)
    (hg : 4 * excess < gap) : 6 * excess - 2 * gap < -excess := by
  linarith

end Neo.LossMargin
