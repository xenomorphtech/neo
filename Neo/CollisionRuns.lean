import Neo.ProbeSlice

namespace Neo.LossMargin

open Finset

/-- On the orbit of a probe, each doubling reached adds its own threshold
increment. The increments telescope pointwise. -/
theorem run_layer_cake {I : Type*} [Fintype I] (n : ℕ)
    (p : I → ℝ) (hit : ℕ → I → ℝ)
    (h : ∀ i, ∑ j ∈ range n, (2:ℝ)^j * hit j i ≤ 4*p i) :
    (∑ j ∈ range n, (2:ℝ)^j * ∑ i, hit j i) ≤ 4 * ∑ i, p i := by
  simp only [Finset.mul_sum]
  rw [Finset.sum_comm]
  exact Finset.sum_le_sum fun i _ => h i

/-- A surviving mass at least one half forces a collision contribution. -/
theorem run_mass (h m c : ℝ) (hh : 0 ≤ h) (hm : 1/2 ≤ m)
    (hc : h*m^2 ≤ c) : h ≤ 4*c := by
  have hsq : 1/4 ≤ m^2 := by nlinarith
  nlinarith [mul_le_mul_of_nonneg_left hsq hh]

/-- Two orientations with bounded mean collision cannot pay for every
new record of the maximum index. -/
theorem run_records (n a b C : ℝ) (ha : a ≤ C) (hb : b ≤ C)
    (hn : n ≤ 8*(a+b)) : n ≤ 16*C := by linarith

/-- Converting the light row cap and total mass to a Fourier norm bound. -/
theorem run_light {I : Type*} [Fintype I] (p : I → ℝ) (cap C : ℝ)
    (hp : ∀ i, 0 ≤ p i) (hc : ∀ i, p i ≤ cap) (hcap : 0 ≤ cap)
    (ht : ∑ i, p i ≤ C) : (∑ i, (p i)^2) ≤ cap*C := by
  refine le_trans ?_ (mul_le_mul_of_nonneg_left ht hcap)
  rw [Finset.mul_sum]
  exact sum_le_sum fun i _ => by rw [sq]; exact mul_le_mul_of_nonneg_right (hc i) (hp i)

/-- A retained score is bounded by the total divided by the number
of higher scores, even when there are ties. -/
theorem run_promote {I : Type*} (S : Finset I) (w : I → ℝ) (x E : ℝ)
    (hx : ∀ i ∈ S, x ≤ w i) (ht : ∑ i ∈ S, w i ≤ E) :
    (S.card : ℝ) * x ≤ E := by
  simpa using le_trans (Finset.sum_le_sum hx) ht

end Neo.LossMargin
