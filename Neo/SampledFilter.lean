import Mathlib.Tactic

namespace Neo.LossMargin

/-- A sampled atom has squared norm bounded in the two-output space. -/
theorem sampled_atom (m b y : ℝ) (hy : y ≤ b^2) :
    m^2 + m^2*y ≤ m^2*(1+b^2) := by
  nlinarith [mul_le_mul_of_nonneg_left hy (sq_nonneg m)]

/-- Simultaneous second moment control for a column and its image. -/
theorem sampled_image (p w f : ℝ) (hf : 0 < f)
    (h : p^2+w^2/f^2 ≤ (1/128:ℝ)^2) :
    p^2 ≤ (1/128:ℝ)^2 ∧ w^2 ≤ (f/128)^2 := by
  constructor
  · linarith [show 0 ≤ w^2/f^2 by positivity]
  · have ht : w^2/f^2 ≤ (1/128:ℝ)^2 := by linarith [sq_nonneg p]
    rw [div_le_iff₀ (by positivity : 0 < f^2)] at ht
    linarith

/-- The perturbation of the left side consumes less than the trace slack. -/
theorem sampled_close (n tr loss mid err tail : ℝ) (hn : 0 < n)
    (ht : n/2 ≤ tr) (hl : loss ≤ n/32) (hm : mid ≤ n/32)
    (he : err ≤ n/32) (hq : tail ≤ 3*n/8)
    (h : tr ≤ n/128 + loss + mid + err + tail) : False := by
  linarith

theorem sampled_counts (a b d x : ℝ) (ha : 0 ≤ a) (hb : 0 ≤ b)
    (hd : d ≤ x) : a*b*d ≤ a*b*x :=
  mul_le_mul_of_nonneg_left hd (mul_nonneg ha hb)

end Neo.LossMargin
