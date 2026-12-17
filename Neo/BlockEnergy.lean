import Neo.ProbeConvolution

namespace Neo.LossMargin

/-- The signs of the small block need no mutual orthogonality. -/
theorem block_bessel {I X Y : Type*} [Fintype I] [Fintype X] [Fintype Y]
    [DecidableEq Y] (w : I → ℝ) (f : X → I → ℝ) (e : Y → I → ℝ)
    (hw : ∀ i, 0 ≤ w i) (hn : ∑ i, w i = 1)
    (hs : ∀ x i, (f x i)^2 = 1)
    (ho : ∀ j k, ∑ i, w i * e j i * e k i = if j = k then 1 else 0) :
    (∑ x, ∑ y, (∑ i, w i * f x i * e y i)^2) ≤ (Fintype.card X : ℝ) := by
  calc
    _ ≤ ∑ _x : X, (1 : ℝ) := by
      refine Finset.sum_le_sum fun x _ => ?_
      apply le_trans (slice_bessel w (f x) e hw ho)
      simp [hs, hn]
    _ = _ := by simp

/-- A sum of signed characters that cancels under a translation. -/
theorem block_cancel {I : Type*} [Fintype I] (e : I ≃ I) (f : I → ℝ)
    (h : ∀ i, f (e i) = - f i) : ∑ i, f i = 0 := by
  have a := Equiv.sum_comp e f
  simp only [h, Finset.sum_neg_distrib] at a
  linarith

theorem block_exponent (x : ℝ) (hx : x ≤ 0.444) :
    0.75*x < 0.334 := by linarith

theorem block_cost (p x : ℝ) (hx : 0 < x)
    (hp : 0 < p) (hscale : 2.25*x < 1) : p < (p/x)/2.25 := by
  rw [lt_div_iff₀ (by norm_num : (0:ℝ) < 2.25), lt_div_iff₀ hx]
  nlinarith [mul_lt_mul_of_pos_left hscale hp]

end Neo.LossMargin
