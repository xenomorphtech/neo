import Neo.ProbeSlice

namespace Neo.LossMargin

/-- The gap between the two admissible thresholds is exactly the
slack in the lower tail condition, up to a constant. -/
theorem tail_window (r v s : ℝ) (h : 5*s < 8*r+4*v) :
    ∃ f : ℝ, s/4-2*f < v ∧ s/2+f < r := by
  refine ⟨((s/4-v)/2+(r-s/2))/2, ?_, ?_⟩ <;> linarith

/-- The first correction gains epsilon, and the second one can
absorb the change of label count and size with room to spare. -/
theorem tail_budget (r b w e d : ℝ) (h : 2*(1+2*r)-b = w)
    (he : 0 < e) (hd : 4*e < d) :
    2*(1+2*(r+e)-d)-(b-2*e) < w-e := by linarith

theorem tail_widths (r b e : ℝ) :
    2*((r+e)+(b-2*e)) = 2*(r+b)-2*e ∧
    (r+e)+2*(b-2*e) = r+2*b-3*e ∧
    (r+e)+(b-2*e) = r+b-e := by
  constructor
  · ring
  constructor <;> ring

/-- Eliminate the leading term using a known root. Two additional
distinct roots force all three coefficients to vanish. -/
theorem tail_quadratic {K : Type*} [Field K] (u v w a b c : K)
    (hab : a ≠ b) (hac : a ≠ c) (hbc : b ≠ c)
    (ha : u+v*a+w*a^2 = 0) (hb : u+v*b+w*b^2 = 0)
    (hc : u+v*c+w*c^2 = 0) : u = 0 ∧ v = 0 ∧ w = 0 := by
  have ab : v+w*(a+b) = 0 := by
    apply (mul_eq_zero.mp (show (a-b)*(v+w*(a+b)) = 0 by
      linear_combination ha - hb)).resolve_left (sub_ne_zero.mpr hab)
  have ac : v+w*(a+c) = 0 := by
    apply (mul_eq_zero.mp (show (a-c)*(v+w*(a+c)) = 0 by
      linear_combination ha - hc)).resolve_left (sub_ne_zero.mpr hac)
  have hw : w = 0 := (mul_eq_zero.mp (show w*(b-c) = 0 by
    linear_combination ab - ac)).resolve_right (sub_ne_zero.mpr hbc)
  simp [hw] at ab
  simp [ab, hw] at ha
  exact ⟨ha,ab,hw⟩

end Neo.LossMargin
