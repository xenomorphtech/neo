import Mathlib.Tactic

namespace Neo.LossMargin

/-- Eliminate the first vector in a pair of scalar observations. -/
theorem pair_slope (a b i j t : ℝ) (hi : |a+i*b| ≤ t)
    (hj : |a+j*b| ≤ t) : |(j-i)*b| ≤ 2*t := by
  rw [show (j-i)*b = (a+j*b)-(a+i*b) by ring]
  linarith [abs_sub (a+j*b) (a+i*b)]

/-- Eliminate the second vector while keeping the first. -/
theorem pair_intercept (a b i j t : ℝ) (hi : |a+i*b| ≤ t)
    (hj : |a+j*b| ≤ t) (hi0 : 0 ≤ i) (hj0 : 0 ≤ j) :
    |(j-i)*a| ≤ (i+j)*t := by
  rw [show (j-i)*a = j*(a+i*b)-i*(a+j*b) by ring]
  apply (abs_sub _ _).trans
  rw [abs_mul, abs_mul, abs_of_nonneg hj0, abs_of_nonneg hi0]
  nlinarith

theorem pair_shear (u w v z t : ℝ) (ht : 0 ≤ t) :
    (u+t*w)/(1+t)*((1+t)*v)+w*(z-t*v) = u*v+w*z := by
  field_simp
  ring

theorem pair_charge (v z t : ℝ) (ht : 0 ≤ t) (hb : t ≤ 1) :
    |(1+t)*v|+|z-t*v| ≤ 3*|v|+|z| := by
  apply (add_le_add le_rfl (abs_sub z (t*v))).trans
  rw [abs_mul, abs_mul, abs_of_nonneg ht, abs_of_nonneg (by linarith : 0 ≤ 1+t)]
  nlinarith [abs_nonneg v]

end Neo.LossMargin
