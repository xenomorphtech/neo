import Neo.JointProbe

namespace Neo.LossMargin

/-- A sampled merge can only affect a point whose maximum collision
frequency is at least one over the number of children. -/
theorem label_touch {C h : ℝ} (hc : 0 < C) (hh : 1/C ≤ h) :
    1 ≤ C*h := by
  rw [mul_comm]
  exact (div_le_iff₀ hc).mp hh

/-- Rank allowance after deleting small corrections in one stage. -/
theorem label_allowance {m u : ℝ} (hm : 8 ≤ m) (hu : u^2 ≤ m) :
    u/2+1 ≤ m/2-m/8 := by
  nlinarith [sq_nonneg (u-2)]

/-- Conversion of a width bound to the mass bound at the next scale. -/
theorem label_mass {a v w m u l L N e : ℝ}
    (ha : 0 ≤ a) (hv : 0 < v) (hw : 0 < w) (hm : 0 < m)
    (hl : 0 < l) (hL : v*l ≤ L) (hn : w*m/8 ≤ N)
    (cost : (L*N)^2*a ≤ e*(l*m)^2*u*w^3) :
    v^2*a ≤ 64*e*u*w := by
  have h : v*l*(w*m/8) ≤ L*N := by
    have : 0 ≤ L := le_trans (by positivity) hL
    exact mul_le_mul hL hn (by positivity) this
  have hc := (mul_le_mul_of_nonneg_right (pow_le_pow_left₀ (by positivity) h 2) ha).trans cost
  apply le_of_mul_le_mul_left _ (show 0 < (l*m*w)^2 by positivity)
  linarith

/-- Polynomial form of the fixed point for the exponent schedule. -/
theorem label_exponent (t : ℝ) (ht : t^2-5*t+2=0) :
    2*t = (2-t)*(1-t) := by
  linarith

/-- Even a partial spectral mass forces a large light-entry contribution.
All terms are divided by the trace. -/
theorem label_light (s err heavy light : ℝ)
    (hs : 1/8 ≤ s) (he : err^2 ≤ s/64)
    (hh : heavy ≤ 1/64) (h : s ≤ err+heavy+light) :
    3/64 ≤ light := by
  have : err ≤ s/2 := by nlinarith
  linarith
end Neo.LossMargin
