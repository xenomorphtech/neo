import Neo.LossMargin

namespace Neo.LossMargin

/-- A rowwise absolute covariance budget bounds the expected cross terms. -/
theorem coarse_cross {ι : Type*} (s : Finset ι) (a w p : ι → ℝ) (H : ℝ)
    (ha : ∀ i ∈ s, 0 ≤ a i) (hw : ∀ i ∈ s, w i ≤ H*p i) :
    ∑ i ∈ s, a i*w i ≤ H * ∑ i ∈ s, a i*p i := by
  rw [Finset.mul_sum]
  refine Finset.sum_le_sum fun i hi => ?_
  calc
    _ ≤ a i * (H*p i) := mul_le_mul_of_nonneg_left (hw i hi) (ha i hi)
    _ = _ := by ring

/-- Oversized bins pay for at least K other merged sites. -/
theorem coarse_oversize (K q a b : ℝ) (hk : 0 < K) (hb : K*b ≤ q*a) :
    b ≤ q*a/K := by
  rw [le_div_iff₀ hk, mul_comm]
  exact hb

theorem coarse_schedule (x : ℝ) :
    let z := 1.5-x
    let i := 0.5-x
    let g := 2*(i+z)-(3.5+x)
    z-i-g = 0.5+5*x ∧ z-i-2*g = 10*x ∧
    i+g = 1-6*x ∧ 2-(0.5+11*x)-(0.5+5*x) = 1-16*x := by
  dsimp
  exact ⟨by ring, by ring, by ring, by ring⟩

theorem coarse_endpoint (r x : ℝ) (h : (13+16*r)*x = r-1.5) :
    2*(1-6*x)+r*(1-16*x) = 3.5+x := by
  linarith

theorem coarse_frequency (a b : ℝ) (hq : a+b = 1) :
    2.25+10*(2*a+2*b-2.25) = -0.25 := by
  linarith

end Neo.LossMargin
