import Neo.LossMargin

namespace Neo.LossMargin

/-- A trace threshold gives a stable bound on small projectors. -/
theorem spectral_projector (k e a z : ℝ) (he : e ≤ 1/64)
    (hk : k*a ≤ 1/64) (hz : z ≤ 2*e + 2*k*a) : z ≤ 1/16 := by
  linarith

/-- A mixture of low rank and low nuclear cost still leaves trace outside. -/
theorem spectral_ignored (r n a e z : ℝ) (ha : 0 ≤ a) (hn : n ≤ r)
    (hr : 2*r*a ≤ 1/64) (he : e ≤ 1/16)
    (hz : z ≤ 1/16 + e) : (r+n)*a ≤ 1/64 ∧ z ≤ 1/8 := by
  constructor
  · nlinarith
  · linarith

/-- Branch-free ledger for two principal restrictions. All losses in units x. -/
theorem spectral_ledger (x : ℝ) (hx : 0 < x) (hu : x ≤ 1/2100) :
    let b := 2.02*x
    let y := 51*x
    let w := 3.5+x
    let t := 0.5-x
    let u := 2*(t+1+t-b)-w-b
    let e := x-y/2+b
    0 > x-b/2 ∧ e+b < 0 ∧ 0.5-u+e/2 < 0 ∧
      0 < u ∧ 2*(t+u)+1.561*(t-b+u-y) > w := by
  dsimp
  refine ⟨?_, ?_, ?_, ?_, ?_⟩ <;> linarith

/-- Convert the fixed-size bound to the dimension exponent. -/
theorem spectral_dimension :
    2*(3.5+(1:ℝ)/2100)/(1+(3.5+1/2100)) = 14702/9451 ∧
    (14:ℝ)/9 < 14702/9451 := by norm_num

end Neo.LossMargin
