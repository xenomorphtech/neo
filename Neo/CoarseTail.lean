import Neo.LossMargin

namespace Neo.LossMargin

/-- The row witness may repeat each original entry on up to a fine outputs. -/
theorem coarse_witness {ι : Type*} (s : Finset ι) (w z : ι → ℝ)
    (a t : ℝ) (hw : ∑ i ∈ s, w i ^ 2 ≤ a)
    (hz : ∑ i ∈ s, z i ^ 2 ≤ t) :
    (∑ i ∈ s, w i*z i)^2 ≤ a*t := by
  apply (Finset.sum_mul_sq_le_sq_mul_sq s w z).trans
  exact mul_le_mul hw hz (by positivity) (le_trans (by positivity) hw)

theorem coarse_retention (a mass captured excess cost : ℝ)
    (ha : 0 ≤ a) (hh : mass^2 ≤ a*captured)
    (ht : captured ≤ excess+cost) :
    mass^2 ≤ a*excess + a*cost := by
  rw [← mul_add]
  exact hh.trans (mul_le_mul_of_nonneg_left ht ha)

theorem coarse_half (a mass excess cost : ℝ)
    (hm : 1/2 ≤ mass) (hh : mass^2 ≤ a*excess+a*cost)
    (hc : a*cost ≤ 1/8) : 1/8 ≤ a*excess := by
  nlinarith

theorem coarse_scales (t x : ℝ) (hn : 0 ≤ t) (ht : t ≤ 0.001) (hx : x ≥ 0.00084)
    (hu : x ≤ 0.00115) :
    (2-t)*(4.5 : ℝ) > 1.98*(4.5+x) ∧
    (42*x+12*t)*4.5 > 0.02*(4.5+x) := by
  exact ⟨by linarith, by linarith⟩

theorem coarse_envelope (v cutoff : ℝ) (hc : 0 < cutoff) :
    v-cutoff ≤ v^2/(4*cutoff) := by
  rw [le_div_iff₀ (by positivity)]
  nlinarith [sq_nonneg (v-2*cutoff)]

end Neo.LossMargin
