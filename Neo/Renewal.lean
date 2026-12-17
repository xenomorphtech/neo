import Neo.FourAgreement

namespace Neo.LossMargin

/-- A second moment with different diagonal and off-diagonal scales. -/
theorem renewal_moment (d a b : ℝ) (hb : 0 ≤ b)
    (h : d^2 ≤ a^2*d + b^2) : d ≤ a^2+b := by
  by_contra! hg
  have hd : b < d := by nlinarith
  nlinarith [mul_lt_mul_of_pos_left hg (show 0 < d by linarith)]

/-- The off-diagonal cost at one output, bounded by its maximum
partner probability. -/
theorem renewal_partner {I : Type*} [Fintype I] (p c : I → ℝ)
    (m : ℝ) (hp : ∀ i, 0 ≤ p i) (hs : ∑ i, p i ≤ 1)
    (hm : 0 ≤ m) (hc : ∀ i, c i ≤ m) : ∑ i, p i*c i ≤ m := by
  calc
    _ ≤ ∑ i, p i*m := Finset.sum_le_sum fun i _ =>
      mul_le_mul_of_nonneg_left (hc i) (hp i)
    _ ≤ _ := by rw [← Finset.sum_mul]; nlinarith

/-- Discarding high-mass bins to reset an absolute cap. -/
theorem renewal_trim {I : Type*} [Fintype I] (p : I → ℝ)
    (h : ℝ) (hp : ∀ i, 0 ≤ p i) :
    h * ∑ i, (if h < p i then p i else 0) ≤ ∑ i, (p i)^2 := by
  rw [Finset.mul_sum]
  apply Finset.sum_le_sum
  intro i _
  split
  · nlinarith [hp i]
  · nlinarith

/-- Surviving trace controls captured rank after deleting individual entries. -/
theorem renewal_projection (a b c : ℝ) (h : a ≤ b+c) (hb : b^2 ≤ 1/64)
    (hc : c^2 ≤ 1/64) : a ≤ 1/4 := by
  nlinarith [sq_nonneg (b-1/8), sq_nonneg (c-1/8)]

/-- Strict numerical slack at the charged steps and spectral finish. -/
theorem renewal_schedule (w s t u v : ℝ) (hw : w ≤ 3.50563) (hs : s ≤ 0.01132)
    (ht : 0.49435 ≤ t) (hu : 0.449 ≤ u) (hv : 0.2676 ≤ v) :
    0.449 < 2*(2*t+1-s)-w ∧
    0.2676 < 2*(2*t+2*u)-w ∧
    0.349 < 2*(t+2*u+2*v)-w ∧
    w < 2*(t+u+v+0.349)+1.56155*v := by
  constructor
  · linarith
  constructor
  · linarith
  constructor <;> linarith

end Neo.LossMargin
