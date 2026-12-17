import Neo.Dictionary

namespace Neo.LossMargin
open Matrix

/-- Adding a tiny copy of the coefficient rows to a Gram factor
changes the correction by exactly their Gram matrix. -/
theorem suffix_lift {I J : Type*} [Fintype J]
    (U : Matrix I J ℝ) (V : Matrix J I ℝ) (t : ℝ) (ht : t ≠ 0) :
    ((t⁻¹ • U) + t • V.transpose) * (t • V) =
      U * V + (t*t) • (V.transpose * V) := by
  rw [Matrix.add_mul, Matrix.smul_mul, Matrix.smul_mul, Matrix.mul_smul,
    Matrix.mul_smul, smul_smul, smul_smul, inv_mul_cancel₀ ht, one_smul]

/-- Split the trace witness into an entry-error term and a charge
capped by the norm of the high spectral component. -/
theorem spectral_cap {r h e l : ℝ}
    (he : 0 ≤ e) (hl : 0 ≤ l)
    (bound : r^2 * h^2 ≤ e^2 + l^2) :
    r * h ≤ e + min l (r*h) := by
  have hb : r*h ≤ e+l := by
    nlinarith [mul_nonneg he hl]
  rw [add_min]
  exact le_min hb (by linarith)

end Neo.LossMargin
