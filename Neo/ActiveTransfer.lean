import Neo.LossMargin

namespace Neo.LossMargin
open Finset

/-- Absolute off-diagonal sum on active classes of a single input. -/
theorem active_cauchy {ι : Type*} [Fintype ι] (p : ι → ℝ) (a : ι → ι → ℝ)
    (e : ℝ) (hp : ∑ i, (p i)^2 ≤ 1)
    (he : ∑ i, ∑ j, (p i * a i j)^2 ≤ e) :
    (∑ i, ∑ j, (p i * a i j) * p j)^2 ≤ e * Fintype.card ι := by
  have h := sum_mul_sq_le_sq_mul_sq (univ : Finset (ι × ι))
    (fun u => p u.1 * a u.1 u.2) (fun u => p u.2)
  simp only [Fintype.sum_prod_type] at h
  refine h.trans (mul_le_mul he ?_ (by positivity) (by exact le_trans (by positivity) he))
  simp only [sum_const, card_univ, nsmul_eq_mul]
  exact mul_le_of_le_one_right (by positivity) hp

/-- Low rank plus small nuclear perturbation between trace-one matrices. -/
theorem active_ignored (negative positive small captured : ℝ)
    (htrace : positive = negative) (hneg : negative ≤ captured + small) :
    positive + negative + small ≤ 2*captured + 3*small := by linarith

/-- Transfer cost at the two cutoffs and the second charge. -/
theorem active_exponents (w : ℝ) (hw : w ≤ 3.500001) :
    let a := w - 2*1.999995
    let b := w - 2*(0.49998 + 1.49970)
    a + 1.999995 - 0.999998 + 2*0.00003 < 0.50008 ∧
    a + (1.999995 - 0.999998 - 0.00019)/2 + 2*0.00003 < 0 ∧
    a + 1.999995 - 0.999998 + 2*0.004 < 0.509 ∧
    a + (1.999995 - 0.999998 - 0.0199)/2 + 2*0.004 < 0 ∧
    b + 1.49970 - 0.49990 + 2*0.0002 < 0.502 ∧
    b + (1.49970 - 0.49990 - 0.0039)/2 + 2*0.0002 < 0 := by
  dsimp
  repeat' first | constructor | linarith

/-- Final suffix comparison and conversion to d. -/
theorem active_suffix :
    (2:ℝ)*(0.49998+0.49930)+1.561*(2-0.020-0.509-0.502) > 3.500001 ∧
    (3.500001:ℝ)*4/9 = 388889/250000 ∧ (388889:ℝ)/250000 > 14/9 := by
  norm_num

end Neo.LossMargin
