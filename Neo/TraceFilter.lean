import Neo.RowConcentration

namespace Neo.LossMargin

/-- Tripling the filter index preserves the spectral energy ceiling. -/
theorem filter_energy (x h : ℝ) (he : x*h^2 ≤ 1) :
    x*(3*h-4*x*h^3)^2 ≤ 1 := by
  have hi : 0 ≤ (1-x*h^2)*(1-4*x*h^2)^2 :=
    mul_nonneg (sub_nonneg.mpr he) (sq_nonneg _)
  linarith only [show 1-x*(3*h-4*x*h^3)^2 =
    (1-x*h^2)*(1-4*x*h^2)^2 by ring, hi]

theorem filter_amplitude (x h k : ℝ) (he : x*h^2 ≤ 1)
    (hx : 0 ≤ x) (hh : |h| ≤ k) :
    |3*h-4*x*h^3| ≤ 3*k := by
  rw [show 3*h-4*x*h^3 = (3-4*x*h^2)*h by ring, abs_mul]
  have hg : |3-4*x*h^2| ≤ 3 := by
    rw [abs_le]
    constructor <;> nlinarith [mul_nonneg hx (sq_nonneg h)]
  exact mul_le_mul hg hh (abs_nonneg _) (by norm_num)

theorem filter_growth (B : ℝ) (hb : 1 ≤ B) :
    3*B+4*B^3 ≤ 7*B^3 := by
  nlinarith [mul_nonneg (sub_nonneg.mpr hb) (show 0 ≤ B*(B+1) by
    have : 0 ≤ B := by linarith
    positivity)]

/-- Scalar trace comparison after removal of the low-rank term. -/
theorem filter_trace (d m err small middle : ℝ)
    (hr : m ≤ d/8) (he : err ≤ d/4)
    (ht : d-2*m-small ≤ err+middle) (hs : small ≤ d/8) :
    3*d/8 ≤ middle := by
  linarith

end Neo.LossMargin
