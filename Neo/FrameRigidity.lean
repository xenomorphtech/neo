import Mathlib.Tactic

namespace Neo.LossMargin

/-- Squaring the polynomial preserves its suppression on the unit interval. -/
theorem frame_square (x r u : ℝ) (hx : 0 ≤ x) (hr : r^2 ≤ 1)
    (h : x*r^2 ≤ u) : x*(r^2)^2 ≤ u := by
  calc
    _ = x*r^2*r^2 := by ring
    _ ≤ x*r^2*1 := mul_le_mul_of_nonneg_left hr (by positivity)
    _ ≤ u := by simpa using h

/-- A one-sided comparison on the surviving subspace. -/
theorem frame_energy (a b w e : ℝ) (hw : 0 ≤ w)
    (h : (b+w)/2 ≤ e) (hc : a ≤ b+e) : a ≤ 3*e := by
  linarith

theorem frame_trace (n d c w l low mid err : ℝ) (hn : 0 < n)
    (hd : 3*n/4 ≤ d) (hc : c ≤ n/4) (hw : w ≤ n/8)
    (hl : l ≤ n/64) (ha : low ≤ n/8) (hb : mid ≤ n/16)
    (he : d-c-w-l ≤ err+low+mid) : n/8 < err := by
  linarith

/-- A row's contribution to absolute Gram mass costs at most its support size. -/
theorem frame_support (s e d : ℝ) (hd : 0 ≤ d) (he : e ≤ 1)
    (h : s^2 ≤ d*e) : s^2 ≤ d :=
  h.trans ((mul_le_mul_of_nonneg_left he hd).trans_eq (mul_one d))

end Neo.LossMargin
