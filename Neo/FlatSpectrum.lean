import Neo.LossMargin

namespace Neo.LossMargin

/-- The two transfers using a common root cutoff. -/
theorem flat_transfers (x t : ℝ) :
    let p := 10*x+3*t
    let g := 0.5-5*x-2*t
    let z := 1.5-x-t
    let i := 0.5-x
    1-i+2*p = 0.5+21*x+6*t ∧
    1-2*i+4*p = 42*x+12*t ∧
    z-i-g = 0.5+5*x+t ∧ z-i-2*g = p := by
  dsimp
  exact ⟨by ring, by ring, by ring, by ring⟩

theorem flat_endpoint (r x t : ℝ)
    (h : (13+26*r)*x = r-1.5-(4+8*r)*t) :
    2*(1-6*x-2*t)+r*(1-26*x-8*t) = 3.5+x := by
  linarith

theorem flat_ignored (x t : ℝ) (hx : x ≤ 0.00115) (ht : t ≤ 0.001)
    (hs : 13*x+4*t ≤ 0.01495) (hn : 0 ≤ t) :
    42*x+12*t < (2-1.89)/2 ∧
    3.5+x-2*1.89+0.21 < -(42*x+12*t) ∧
    1.4+0.5+21*x+7*t-2 < -(10*x+3*t) ∧
    3.5+x-2*(0.5-x+1.4)+0.21 < -(10*x+3*t) := by
  exact ⟨by linarith, by linarith, by linarith, by linarith⟩

/-- At the second child, a large constant mode and a flat complementary spectrum. -/
theorem prefix_trace (a b : ℝ) :
    a+b-a*b + (1-a)*(1-b) = 1 := by
  ring

theorem prefix_rank (a b k : ℝ) (ha : a ≤ 1/16) (hb : b ≤ 1/16)
    (hk : k ≤ 1/8) (hab : 0 ≤ a*b) :
    a+b-a*b+k ≤ 1/4 := by
  linarith

theorem prefix_endpoint (r : ℝ) (h : r^2+r=4) :
    (2+r)*(4.5-2.25*r) = 2.25*r := by
  linarith

end Neo.LossMargin
