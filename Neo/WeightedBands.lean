import Neo.DegreeSurplus

namespace Neo.LossMargin
open Finset

/-- The signed rank-one correction is bounded independently of the
ratio of the largest and smallest coordinate weights. -/
theorem band_projection {ι : Type*} [Fintype ι] (a v : ι → ℝ) (s x : ℝ)
    (hs : |s| ≤ 1) (hx : |x| ≤ 1) (hv : ∀ i, |v i| ≤ 1)
    (ha : 0 < ∑ i, |a i|) :
    |x - s * (score a v / ∑ i, |a i|)| ≤ 2 := by
  have hb : |score a v| ≤ ∑ i, |a i| := by
    unfold score
    refine (abs_sum_le_sum_abs _ _).trans (sum_le_sum fun i _ => ?_)
    rw [abs_mul]
    exact mul_le_of_le_one_right (abs_nonneg _) (hv i)
  have h : |score a v / (∑ i, |a i|)| ≤ 1 := by
    rw [abs_div, abs_of_pos ha, div_le_iff₀ ha, one_mul]
    exact hb
  refine (abs_sub _ _).trans ?_
  rw [abs_mul]
  linarith [mul_le_of_le_one_right (abs_nonneg s) h]

theorem band_repair (a b delta s norm : ℝ) (ha : a ≠ 0) (hn : norm ≠ 0) :
    (-delta/a)*(b - s*a/norm) = delta*s/norm + (-delta/a)*b := by
  field_simp
  ring

/-- Radius and field-order factors combine to give the band weight. -/
theorem band_fine (d m Q u : ℝ) (hd : 0 < d) (hm : 0 < m)
    (hQ : 0 < Q) (hu : 0 < u) :
    1 / ((Q/u)*(m*u^2/d^2)^2) = d^4/(m^2*Q*u^3) := by
  field_simp

theorem band_schedule (x w : ℝ) (hw : x*w = 2-x) (hx : 0 < x)
    (hu : x < 0.5) :
    3 < w ∧ x*(w+1) = 2 ∧ 4 - 1.5*(2*x) = 4 - x - 2*x := by
  refine ⟨?_, by linarith, by ring⟩
  nlinarith

end Neo.LossMargin
