import Neo.ProbeDrift

namespace Neo.LossMargin

/-- A nonnegative Fourier expansion with coefficients totalling one
bounds the excess contribution of any random restriction. -/
theorem joint_positive {I : Type*} [Fintype I] (w h : I → ℝ) (a : ℝ)
    (hw : ∀ i, 0 ≤ w i) (hs : ∑ i, w i = 1) (hh : ∀ i, h i ≤ a) :
    ∑ i, w i * h i ≤ a := by
  calc
    _ ≤ ∑ i, w i * a := Finset.sum_le_sum fun i _ =>
      mul_le_mul_of_nonneg_left (hh i) (hw i)
    _ = _ := by rw [← Finset.sum_mul, hs, one_mul]

/-- The two estimates for a degree class give a product bound
unless the background term already controls the last mass. -/
theorem joint_product {x y z k h b c : ℝ}
    (hy : 0 ≤ y) (hh : 0 ≤ h) (hc : 0 ≤ c) (hk : k^2 ≤ c^2*x)
    (h1 : y ≤ 2*h*k) (h2 : z ≤ b+c*k) :
    z ≤ 2*b ∨ y*z ≤ 4*h*c^3*x := by
  by_cases hz : z ≤ 0
  · right
    have : 0 ≤ c^2*x := le_trans (sq_nonneg _) hk
    calc
      _ ≤ 0 := mul_nonpos_of_nonneg_of_nonpos hy hz
      _ ≤ 4*h*c^3*x := by
        rw [show 4*h*c^3*x = 4*h*c*(c^2*x) by ring]
        positivity
  by_cases hb : z ≤ 2*b
  · exact Or.inl hb
  right
  have h3 : z ≤ 2*c*k := by linarith
  calc
    _ ≤ y*(2*c*k) := mul_le_mul_of_nonneg_left h3 hy
    _ ≤ (2*h*k)*(2*c*k) := mul_le_mul_of_nonneg_right h1 (by linarith)
    _ = 4*h*c*k^2 := by ring
    _ ≤ 4*h*c*(c^2*x) := mul_le_mul_of_nonneg_left hk (by positivity)
    _ = _ := by ring

/-- One backwards update of the Fibonacci weights on log masses. -/
theorem joint_backstep (a b x y z : ℝ) (ha : 0 ≤ a) (h : y+z ≤ x) :
    (a+b)*y + a*z ≤ a*x + b*y := by
  nlinarith [mul_le_mul_of_nonneg_left h ha]

end Neo.LossMargin
