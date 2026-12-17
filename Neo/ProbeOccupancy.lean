import Neo.MaskedProbe

namespace Neo.LossMargin

/-- A lightly weighted law at the start of a run cannot retain
most of its mass on untouched points after a large quotient. -/
theorem occupancy_loss (untouched touched m : ℝ)
    (ht : 1/8 ≤ m) (hs : m ≤ untouched+touched)
    (hu : untouched ≤ 1/16) : 1/16 ≤ touched := by linarith

/-- Conditional union bound for a run with at most 2K drops. -/
theorem occupancy_run (k : ℝ) (hk : 0 < k) :
    2*k*k*(1/(64*k^2)) < 1/16 := by
  field_simp
  nlinarith

/-- In a severe quotient the collision of two light draws exceeds
their old diagonal contribution. -/
theorem occupancy_merge (b v s m : ℝ) (hb : 0 < b) (hv : 0 < v)
    (h : 4*b*s ≤ v) (hm : 1/2 ≤ m) :
    1/(8*b) ≤ m^2/b - m*s/v := by
  have h1 : m*s/v ≤ m/(4*b) := by
    field_simp
    nlinarith [mul_le_mul_of_nonneg_left h (by linarith : 0 ≤ m)]
  have h2 : 1/(8*b) ≤ m^2/b - m/(4*b) := by
    field_simp
    nlinarith
  linarith

/-- The label surplus after a charged step repays the possible
loss of a factor K on each side. -/
theorem occupancy_surplus (c k g b : ℝ) (hk : 1 ≤ k)
    (hg : 1 ≤ g) (hb : 0 < b) (hc : k^4*g^2*b ≤ c) :
    2 ≤ k → g^3 * (k^2*b) ≤ g*c := by
  intro h
  calc
    _ ≤ g*(k^4*g^2*b) := by
      have : k^2 ≤ k^4 := by nlinarith [sq_nonneg (k^2-1)]
      nlinarith [mul_le_mul_of_nonneg_left this (by positivity : 0 ≤ g^3*b)]
    _ ≤ _ := mul_le_mul_of_nonneg_left hc (by linarith)
end Neo.LossMargin
