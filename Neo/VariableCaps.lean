import Neo.ProbeSlice

namespace Neo.LossMargin

/-- A strip of size k is harmless for a moment m when the exceptional
fraction pays for its m-th power. -/
theorem variable_head (m : ℕ) (x d k H e : ℝ)
    (hx : x ≤ H^m + d*k^m) (hd : d*k^m ≤ e) :
    x ≤ H^m + e := by linarith

/-- An additive square-root error can preserve a target density power. -/
theorem variable_density (r g a b v D : ℝ)
    (h : v+D < 2*(r+2*g-5*(a+b))) :
    (v-D)/2 - r - 2*g + 5*(a+b) < -D := by linarith

/-- Two losses in width units and three more from charging a step. -/
theorem variable_reset (r g n w a b : ℝ) (hw : 2*n = w+r) :
    2*(n+g-(a+b))-w-3*(a+b) = r+2*g-5*(a+b) := by linarith

/-- The same extra power is available in the new size and the labels. -/
theorem variable_surplus (r g n w a b c v : ℝ) (hw : 2*n = w+r)
    (hc : 2*(n+g-(a+b))-w-3*(a+b) ≤ c)
    (hv : 2*(n+g-(a+b))-w-3*(a+b) ≤ v) :
    2*(2*g-5*(a+b)) ≤ (c-r)+(v-r) := by linarith

end Neo.LossMargin
