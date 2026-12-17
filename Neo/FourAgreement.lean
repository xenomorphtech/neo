import Neo.ProbeSlice

namespace Neo.LossMargin

/-- At most three nonzero kernel elements survive at any distinct pair. -/
theorem four_kernel (a b c : ℝ) :
    (a+b+c)^2 ≤ 3*(a^2+b^2+c^2) := by
  nlinarith [sq_nonneg (a-b), sq_nonneg (a-c), sq_nonneg (b-c)]

/-- Removing atypical probes adds only their mass to the top trace. -/
theorem four_trace (removed captured k energy : ℝ)
    (hr : removed ≤ 1/8) (hc : captured^2 ≤ k*energy)
    (he : k*energy ≤ 1/64) : removed+captured ≤ 1/4 := by
  nlinarith

/-- Degree truncation in the Parseval estimate. -/
theorem four_degree {I : Type*} [Fintype I] (f : I → ℝ) (m : ℝ)
    (h : ∀ i, 0 ≤ f i) (hm : ∀ i, f i ≤ m) :
    ∑ i, (f i)^2 ≤ m * ∑ i, f i := by
  rw [Finset.mul_sum]
  exact Finset.sum_le_sum fun i _ => by nlinarith [mul_le_mul_of_nonneg_right (hm i) (h i)]

/-- Cost exponents after the first restriction, including run and proxy losses. -/
theorem four_schedule (p s t u v : ℝ) (hp : p ≤ 3.50021) (hs : s ≤ 0.0005)
    (ht : 0.49978 ≤ t) (hu : 0.4963 ≤ u) (hv : 0.480 ≤ v) :
    0.4963 < 2*(2*t+1)-p-5*s ∧
    0.480 < 2*(2*t+2*u)-p-7*s ∧
    1 < 2*(t+2*u+2*v)-p-9*s := by
  constructor
  · linarith
  constructor <;> linarith

end Neo.LossMargin
