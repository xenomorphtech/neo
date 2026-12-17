import Neo.ProbeBalance

namespace Neo.LossMargin

/-- Absolute Fourier weights can charge only the corresponding kernel hits. -/
theorem drift_charge {I : Type*} [Fintype I] (w p : I → ℝ) (a : ℝ)
    (h : ∀ i, p i ≤ a) :
    ∑ i, |w i| * p i ≤ (∑ i, |w i|) * a := by
  rw [Finset.sum_mul]
  exact Finset.sum_le_sum fun i _ => mul_le_mul_of_nonneg_left (h i) (abs_nonneg _)

/-- The width surplus pays for both the initial excess and
the larger of the two actual subspaces. -/
theorem drift_surplus {l E v : ℝ} (hl : 1 ≤ l) (he : l^2 ≤ E)
    (hv : v ≤ E) : l^2*v ≤ (E^2)^2 := by
  have h : 1 ≤ E := by nlinarith
  calc
    _ ≤ l^2*E := by gcongr
    _ ≤ E*E := mul_le_mul_of_nonneg_right he (by linarith)
    _ ≤ _ := by nlinarith [show 1 ≤ E^2 by nlinarith]

/-- Integer recurrence for the width and drift estimates. -/
theorem drift_step {n t old next u prev : ℤ}
    (width : 167099+t ≤ 2*n)
    (balance : next ≤ 5*t-2*old)
    (drift : old+prev ≤ 2*(next+u)) :
    167099+next ≤ 2*(n-old+2*t) ∧ old+prev-2*next ≤ 2*u := by
  omega

end Neo.LossMargin
