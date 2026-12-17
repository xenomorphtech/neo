import Neo.WeightedBands

namespace Neo.LossMargin

/-- The coarse component is controlled after absorbing the fine leakage. -/
theorem shifted_absorb (x y L : ℝ) (hl : 1 ≤ L)
    (hf : x ≤ 1 + y/(8*L)) (hc : y ≤ 1 + L*x + y/4) :
    y ≤ 4*L ∧ x ≤ 2 := by
  have hp : 0 < L := by linarith
  have h := mul_le_mul_of_nonneg_left hf hp.le
  rw [mul_add, mul_one, show L*(y/(8*L)) = y/8 by field_simp] at h
  have bound : y ≤ 4*L := by linarith
  constructor
  · exact bound
  · have : y/(8*L) ≤ 1 := by rw [div_le_iff₀ (by linarith : 0 < 8*L)]; linarith
    linarith

/-- The shift leaves a constant term when the oscillatory component averages out. -/
theorem shifted_average (z osc err : ℝ) (ho : |osc| ≤ 1/16)
    (he : |err| ≤ 1/8) : |(z - 2*osc + err) - z| ≤ 1/4 := by
  rw [abs_le] at *
  constructor <;> linarith [ho.1, ho.2, he.1, he.2]

theorem shifted_transition (x g : ℝ) (hx : 0 < x) (hh : x < 0.5)
    (hg : (1+2*x)*g = 4*x) :
    2*x < g ∧ g < 1 ∧ (2-g)*x = g/2 := by
  have h : 0 < 1+2*x := by linarith
  refine ⟨?_, ?_, by linarith⟩
  · apply lt_of_mul_lt_mul_left _ h.le
    nlinarith
  · apply lt_of_mul_lt_mul_left _ h.le
    nlinarith

theorem shifted_gain (x g : ℝ) (hx : 0 < x) (hg : g < 1) :
    4 - g - (2-g)*x < 4 - x - g := by
  nlinarith

end Neo.LossMargin
