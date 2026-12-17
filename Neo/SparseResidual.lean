import Neo.ShiftedGrid

namespace Neo.LossMargin

/-- Ordered residuals telescope without commutation. -/
theorem residual_three {ι : Type*} [Fintype ι] [DecidableEq ι]
    (A B C : Matrix ι ι ℝ) :
    A + (1-A)*B + (1-A)*(1-B)*C + (1-A)*(1-B)*(1-C) = 1 := by
  noncomm_ring

/-- Inserting the same signs on both sides preserves reconstruction. -/
theorem residual_sign {ι : Type*} (s : Finset ι) (x y f : ι → ℝ)
    (hf : ∀ i ∈ s, f i ^ 2 = 1) :
    ∑ i ∈ s, (x i * f i)*(f i * y i) = ∑ i ∈ s, x i*y i := by
  refine Finset.sum_congr rfl fun i hi => ?_
  calc
    _ = x i*y i * f i^2 := by ring
    _ = _ := by rw [hf i hi, mul_one]

/-- Balancing the losses for three independent sketches. -/
theorem residual_balance (z : ℝ) :
    let a := 1/6 + 2*z/3
    let b := 1/6 - z/3
    let c := 1/6 - 4*z/3
    a+b+c = 1/2-z ∧ a = b+z ∧ a = c+2*z ∧ z+a/2 = 1/12+4*z/3 := by
  dsimp
  exact ⟨by ring, by ring, by ring, by ring⟩

theorem residual_switch (z w p : ℝ)
    (h : (w+1/3)*z = w/2-p-1/12) :
    p+1/12+4*z/3 = w*(1/2-z)+z := by
  linarith

end Neo.LossMargin
