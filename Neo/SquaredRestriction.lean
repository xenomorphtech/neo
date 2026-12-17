import Neo.LossMargin

namespace Neo.LossMargin
open Finset

/-- Cauchy on the nonzero kernel frequencies, with the size weight inside. -/
theorem squared_kernel {ι : Type*} (D : Finset ι) (u : ι → ℝ)
    (b v e : ℝ) (hb : 0 ≤ b) (he : 0 ≤ e) (hu : e ≤ ∑ i ∈ D, u i)
    (hd : b * D.card ≤ v) :
    b * e^2 ≤ v * ∑ i ∈ D, (u i)^2 := by
  have cs : (∑ i ∈ D, u i)^2 ≤ (D.card : ℝ) * ∑ i ∈ D, (u i)^2 := by
    simpa using sum_mul_sq_le_sq_mul_sq D (fun _ => (1:ℝ)) u
  calc
    _ ≤ b * (∑ i ∈ D, u i)^2 := by gcongr
    _ ≤ b * ((D.card : ℝ) * ∑ i ∈ D, (u i)^2) := by gcongr
    _ ≤ _ := by rw [← mul_assoc]; gcongr

/-- The second smoothing weight is capped even if a displacement is missing. -/
theorem squared_frequency (c w s a : ℝ) (hc : 0 ≤ c) (hw : 0 ≤ w)
    (hcap : w ≤ 2*s) (hp : c*w ≤ 16*s*a) :
    c*w^2 ≤ 32*s^2*a := by
  calc
    _ = c*w*w := by ring
    _ ≤ c*w*(2*s) := by gcongr
    _ ≤ (16*s*a)*(2*s) := mul_le_mul_of_nonneg_right hp (hw.trans hcap)
    _ = _ := by ring

/-- Combine the size-weighted second moment and the minimum size. -/
theorem squared_product (F M Q z : ℝ) (hf : 0 ≤ F) (hm : 0 ≤ M)
    (hq : Q ≤ 1+F*M) (hz : 1 ≤ F*z) (hs : F*M^2 ≤ z) :
    M*Q ≤ 2*z := by
  have h : M ≤ z := by
    by_contra! h
    nlinarith [mul_le_mul_of_nonneg_right hz hm,
      mul_le_mul_of_nonneg_left h.le (mul_nonneg hf hm)]
  nlinarith [mul_le_mul_of_nonneg_left hq hm]

/-- Dimension tradeoff after raising the two costs to integer powers. -/
theorem squared_dimension (d q w t : ℝ) (hq : 0 < q)
    (hw : 0 ≤ w) (hi : d^2 ≤ w*q) (hc : q^7*t^4 ≤ w^2) :
    d^14*t^4 ≤ w^9 := by
  apply le_of_mul_le_mul_right _ (pow_pos hq 7)
  calc
    _ = (d^2)^7 * (q^7*t^4) := by ring
    _ ≤ (w*q)^7 * w^2 := by gcongr
    _ = _ := by ring

end Neo.LossMargin
