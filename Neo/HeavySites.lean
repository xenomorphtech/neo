import Neo.Renewal

namespace Neo.LossMargin

/-- Counting ordered tuples bounds the mean number of heavy incidences. -/
theorem site_incidence (m b r : ℝ) (k : ℕ) (hk : 0 < k)
    (hb : 0 ≤ b) (hr : r < 1/2)
    (h : (m-b)^k ≤ (r*m)^k) (hm : 0 ≤ r*m) :
    m ≤ 2*b := by
  by_contra! hg
  have h1 : r*m < m-b := by nlinarith
  exact (not_lt_of_ge h) (pow_lt_pow_left₀ h1 hm (by omega))

/-- The pointwise cross term in a truncated Fourier row. -/
theorem site_split (x y a : ℝ) (hy : |y| ≤ a) (ha : a ≤ 1) :
    (x+y)^2 ≤ 2*x^2 + 2*a := by
  have h := abs_nonneg y
  nlinarith [sq_abs y, sq_nonneg (x-y)]

/-- A constraint on the mass in untouched classes forces a large merger. -/
theorem site_merge (before untouched touched : ℝ)
    (hm : 1/2 ≤ before) (hc : untouched ≤ 1/8)
    (hs : before ≤ untouched+touched) : 3/8 ≤ touched := by linarith

/-- A mild charged drop pays a definite amount in label growth. -/
theorem site_growth (budget s : ℝ)
    (hb : 0.267 ≤ budget) (hs : s ≤ 0.01132) :
    0.23 < budget-3*s := by linarith

end Neo.LossMargin
