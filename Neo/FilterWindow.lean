import Neo.TraceFilter

namespace Neo.LossMargin

/-- The shifted Chebyshev argument in the stop band. -/
theorem window_shift (x b : ℝ) (hb : b ≤ 1/2) (hl : b ≤ x) (hu : x ≤ 1) :
    |(1+b-2*x)/(1-b)| ≤ 1 := by
  have ht : 0 < 1-b := by linarith
  rw [abs_le]
  constructor
  · rw [le_div_iff₀ ht]
    linarith
  · rw [div_le_iff₀ ht]
    linarith

theorem window_growth (B C : ℝ) (h : C ≤ B) :
    2*5*B+C ≤ 11*B := by linarith

/-- Möbius substitution in the normalizing factor. -/
theorem window_cosh (s : ℝ) (hl : 0 ≤ s) (hu : s < 1) :
    (1+s^2)/(1-s^2) = ((1+s)/(1-s)+(1-s)/(1+s))/2 := by
  have h1 : 0 < 1-s := by linarith
  have h2 : 0 < 1+s := by linarith
  have h3 : 0 < 1-s^2 := by nlinarith
  field_simp
  ring

/-- Spectral exceptions can be removed along with the low rank tail. -/
theorem window_rank (n N l r err mid : ℝ)
    (hn : 0 < n) (hN : N ≤ n/8) (hl : l ≤ n/256)
    (he : err ≤ n/4) (hm : mid ≤ n/8)
    (ht : n-2*N-l-r ≤ err+mid) : n/4 < r := by
  linarith

/-- The truncation estimate and the odd polynomial derivative bound combine. -/
theorem window_barrier (m e tail : ℝ) (hm : 0 < m)
    (h : 1 ≤ 2*m*(e+tail)) (ht : 4*m*tail ≤ 1) :
    1/(4*m) ≤ e := by
  rw [div_le_iff₀ (by positivity : 0 < 4*m)]
  nlinarith

end Neo.LossMargin
