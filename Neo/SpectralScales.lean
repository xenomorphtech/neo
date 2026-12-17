import Neo.FilterWindow

namespace Neo.LossMargin

/-- A polynomial may grow inside the tested interval. The lost trace and
the error from that interval are charged separately. -/
theorem scales_trace (n N l r small outside gap mid : ℝ)
    (hn : 0 < n) (hN : N ≤ n/8) (hl : l ≤ n/256) (hr : r ≤ N)
    (hs : small ≤ n/8) (ho : outside ≤ n/16) (hm : mid ≤ n/8)
    (ht : n-2*N-l-r ≤ small+outside+gap+mid) :
    n/4 < gap := by
  linarith

theorem scales_count (m r B f : ℝ) (hs : 16*f*m ≤ 1)
    (hf : 0 < f) (hr : 1 < 4*f*B*r) :
    4*m < B*r := by
  nlinarith

/-- Comparison of the rescaled response to the target on the lower interval. -/
theorem scales_low (x y a L k G p : ℝ)
    (hx : 0 ≤ x) (ha : 0 < a) (hl : 0 < L)
    (hy : L^2*x ≤ 4*y) (hp : y*p^2*k^2 ≤ 4*L^2*a)
    (hk : 16*G^2*a ≤ k^2) : x*p^2*G^2 ≤ 1 := by
  have h1 := mul_le_mul_of_nonneg_right hy (sq_nonneg p)
  have h2 := mul_le_mul_of_nonneg_right h1 (sq_nonneg k)
  have h3 := mul_le_mul_of_nonneg_left hk
    (show 0 ≤ L^2*x*p^2 by positivity)
  apply le_of_mul_le_mul_left _ (show 0 < 16*L^2*a by positivity)
  linarith

theorem scales_high (b G B t : ℝ) (hG : 0 < G)
    (ht : 6*G*b*B ≤ t) (hp : 0 < t) :
    3*b*B*(2/t) ≤ 1/G := by
  field_simp
  linarith

end Neo.LossMargin
