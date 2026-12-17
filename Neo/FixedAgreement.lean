import Neo.LossMargin

namespace Neo.LossMargin

/-- The incidence threshold is below the information from k evaluations. -/
theorem fixed_incidence (x k : ℝ) (hk : k*x ≤ 1/32) :
    k*(70*x) < 11/5 := by linarith

/-- Both density errors decay after all remaining cap multipliers. -/
theorem fixed_densities (x : ℝ) (hx : 0 < x) :
    let M := 1-35*x
    let t := 1/2-101/100*x
    let s := 203/100*x
    let u := 1/2-915/100*x
    let K := 1/2+8/5*x
    M+K-t+5*s < 1 ∧ M/2+4*s < u := by
  dsimp
  constructor <;> linarith

/-- The large branch buys a power saving in the second restriction test. -/
theorem fixed_large (x : ℝ) (hx : 0 < x) (hu : x ≤ 1/200) :
    let w := 7/2+x
    let t := 1/2-101/100*x
    let K := 1/2+8/5*x
    let z := 1/2-4*x
    2*(t+1+K)-w > 1/2 ∧ 2*(t+1/2+1)-w > z ∧
      2*(t+1/2+z)+3/2*z > w := by
  dsimp
  exact ⟨by linarith, by linarith, by linarith⟩

/-- Explicit gap above the dimension exponent. -/
theorem fixed_gap (x : ℝ) (hx : 0 < x) :
    2*(7/2+x)/(1+(7/2+x)) - 14/9 = 8*x/(81+18*x) := by
  field_simp
  ring

end Neo.LossMargin
