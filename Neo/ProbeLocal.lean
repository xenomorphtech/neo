import Neo.ProbeReach

namespace Neo.LossMargin

/-- After removing the largest component, mixed sums control the square
of the remaining cardinality. -/
theorem local_mixed (total largest squares v : ℝ)
    (hl : 0 ≤ largest) (ht : largest ≤ total)
    (hs : squares ≤ largest * total) (hp : total^2 - squares ≤ 2*v) :
    (total-largest)^2 ≤ 2*v := by
  nlinarith [mul_nonneg hl (sub_nonneg.mpr ht)]

/-- Dual certificate for a lower bound on Fourier absolute sum. -/
theorem local_dual (mean error norm fieldSize degree : ℝ)
    (hd : 0 < degree) (hf : 0 < fieldSize)
    (ha : 1 ≤ mean + error) (hm : mean ≤ 1/2)
    (he : error ≤ degree / fieldSize * norm) :
    fieldSize / (2*degree) ≤ norm := by
  have h : 1/2 ≤ degree / fieldSize * norm := by linarith
  field_simp at h ⊢
  nlinarith

/-- A larger actual width absorbs polynomial growth of the local test. -/
theorem local_slack (v g w : ℝ) (hg : 1 ≤ g) (hw : 0 ≤ w)
    (hv : v ≤ g*w) : v ≤ g^2*w := by
  exact hv.trans (mul_le_mul_of_nonneg_right (by nlinarith) hw)

end Neo.LossMargin
