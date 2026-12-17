import Neo.FreeApprox

namespace Neo.LossMargin

/-- Divide the row charge by the total mass inflation. -/
theorem mass_row (s c b : ℝ) (hb : 0 < b) (hc : 0 < c)
    (hs : s/c ≤ b) : s/b ≤ c := by
  rw [div_le_iff₀ hb]
  rw [div_le_iff₀ hc] at hs
  linarith

/-- The two branches of the full-stack trace budget. -/
theorem mass_branches (g d w : ℝ) (hg : 0 < g) (hd : 0 < d)
    (h : w ≤ g^4 * min (1/d) g) :
    d^4*w ≤ d^3*g^4 ∧ d^4*w ≤ d^4*g^5 := by
  have h1 := h.trans (mul_le_mul_of_nonneg_left (min_le_left _ _) (by positivity))
  have h2 := h.trans (mul_le_mul_of_nonneg_left (min_le_right _ _) (by positivity))
  constructor
  · have t := mul_le_mul_of_nonneg_left h1 (show 0 ≤ d^4 by positivity)
    exact t.trans_eq (by field_simp)
  · exact mul_le_mul_of_nonneg_left (h2.trans_eq (by ring)) (by positivity)

/-- Growth of the trace pairing is forced if the other charges are small. -/
theorem mass_pairing (n dim width loss low middle err : ℝ)
    (hn : 0 < n) (hd : 3*n/4 ≤ dim) (hw : width ≤ n/8)
    (hl : loss ≤ n/128) (ht : low ≤ n/8) (hm : middle ≤ n/8)
    (he : dim-2*width-loss ≤ err+low+middle) : n/8 < err := by
  linarith

theorem mass_moment (n k charge : ℝ) (hk : 0 < k)
    (h : n/8 < k*charge) : n/(8*k) < charge := by
  rw [div_lt_iff₀ (by positivity : 0 < 8*k)]
  linarith

end Neo.LossMargin
