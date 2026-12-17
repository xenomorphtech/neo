import Neo.LossMargin

namespace Neo.LossMargin

/-- Optimal relaxed exponents using the two tests at the first child. -/
theorem transfer_frontier (x l z i p low high a b c gain : ℝ)
    (hl : l ≤ 1/2 - x) (hlow : 2*x ≤ low) (ha : 1/2+x ≤ a)
    (hz : z ≤ 2-low-a) (hi : i ≤ 1-a)
    (hp : 2*(7/2+x)-4*l-3*z-i ≤ p)
    (hh : 2*x+4*p ≤ high) (hb : 1/2+x+2*p ≤ b)
    (hc : 7/2+x-2*l-z-i ≤ c) (hg : gain ≤ 2*(l+z)-(7/2+x)) :
    p ≥ 16*x ∧ l+gain ≤ 1-10*x ∧ 2-high-b-c ≤ 1-106*x := by
  refine ⟨?_, ?_, ?_⟩ <;> linarith

/-- Algebra at the suffix endpoint. -/
theorem transfer_endpoint (r x : ℝ) (hx : (21+106*r)*x = r-3/2) :
    2*(1-10*x)+r*(1-106*x) = 7/2+x := by
  linarith

/-- One further transfer without an input exponent cannot improve the suffix. -/
theorem transfer_repeat (r l z w g m : ℝ) (hr : 0 ≤ r) (he : r^2+r=4)
    (hg : g ≤ 2*(l+z)-w) (hm : m ≤ 2*(l+z)-w)
    (h : 2*l+r*z ≤ w) :
    2*(l+g)+r*m ≤ w := by
  have hz : r*r*z = (4-r)*z := by rw [← sq, show r^2 = 4-r by linarith]
  linarith [mul_le_mul_of_nonneg_left h hr, mul_le_mul_of_nonneg_left hm hr]

/-- The two amplified error terms exactly balance at both positive cutoffs. -/
theorem transfer_balance (x : ℝ) :
    let w := 7/2+x
    let a := w-4
    let b := w-2*((1/2-x)+(3/2-3*x))
    a + (1-66*x)/2 + 2*(16*x) = 0 ∧
    b + ((3/2-3*x)-(1/2-x)-16*x)/2 = 0 ∧
    a+1+2*(16*x) = 1/2+33*x ∧
    b+(3/2-3*x)-(1/2-x) = 1/2+7*x := by
  dsimp
  refine ⟨?_, ?_, ?_, ?_⟩ <;> ring

end Neo.LossMargin
