import Neo.TailAlternation

namespace Neo.LossMargin

/-- Moving the low interval endpoint from 1/G² to a. -/
theorem spacing_low (x a h k G : ℝ) (ha : 0 < a)
    (he : x/a*h^2 ≤ 1) (hk : 0 < k) (hg : a*G^2 ≤ k^2)
    (hh : h^2 ≤ k^2) :
    x*G^2*(h^2/k^2)^2 ≤ 1 := by
  rw [div_mul_eq_mul_div, div_le_iff₀ ha, one_mul] at he
  have h1 := mul_le_mul_of_nonneg_right he (sq_nonneg G)
  have h2 : x*h^2*G^2 ≤ k^2 := h1.trans hg
  have h3 := mul_le_mul h2 hh (sq_nonneg h) (sq_nonneg k)
  field_simp
  nlinarith

/-- A root placed at the beginning of an ignored interval. -/
theorem spacing_zone (x b a d : ℝ) (ha : 0 < a) (hab : a ≤ b)
    (hb : b ≤ x) (hd : x ≤ b+d) :
    |1-x/b| ≤ d/a := by
  have hp : 0 < b := by linarith
  have hm : 1 ≤ x/b := (le_div_iff₀ hp).mpr (by linarith)
  rw [abs_of_nonpos (by linarith : 1-x/b ≤ 0)]
  field_simp
  nlinarith

theorem spacing_cover (m k d : ℝ) (hm : 0 < m) (hk : 4*m ≤ d)
    (hr : d/(2*m) ≤ k+1) : d/(4*m) ≤ k := by
  rw [div_le_iff₀ (by positivity : 0 < 2*m)] at hr
  rw [div_le_iff₀ (by positivity : 0 < 4*m)]
  nlinarith

theorem spacing_mass (n actual outside zones loss : ℝ)
    (hn : 0 < n) (h1 : n/2 ≤ actual)
    (h2 : actual ≤ outside+zones+loss)
    (ho : outside ≤ 0) (hz : zones ≤ n/8) :
    n/4 < loss := by linarith

end Neo.LossMargin
