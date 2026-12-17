import Neo.ProbeLocal

namespace Neo.LossMargin

/-- A dual line on which the transform is tested amplifies the
quadratic Gauss bound by at most Q-1 terms. -/
theorem cone_bias (q z t b : ℝ) (hq : 0 < q) (ht : 0 < t)
    (hz : t^2 / 2 ≤ q*z) (hb : q*b ≤ q*t) :
    b*t ≤ 2*q*z := by
  have : b ≤ t := le_of_mul_le_mul_left hb hq
  nlinarith

/-- The nonzero part of an annihilator of index at most q. -/
theorem cone_fraction (a q n : ℝ) (hq : 0 < q) (ha : 2*q ≤ a)
    (hn : a/q ≤ n) : a/(2*q) ≤ n-1 := by
  have h : 2 ≤ a/q := by rw [le_div_iff₀ hq]; linarith
  rw [show a/(2*q) = a/q/2 by field_simp]
  linarith

/-- The label count absorbs the loss from short support, displacement
detection and stopping at size 2q. -/
theorem cone_budget (q l w d : ℝ) (hq : 0 < q)
    (hd : 0 ≤ d) (hc : q^4 ≤ l) (hw : l^2*d ≤ 96*q^6*w) :
    q^2*d ≤ 96*w := by
  apply le_of_mul_le_mul_left _ (by positivity : 0 < q^6)
  calc
    _ = (q^4)^2*d := by ring
    _ ≤ l^2*d := by gcongr
    _ ≤ _ := by linarith

/-- Conditioning on one input forces an excess over the
two-dimensional kernel threshold even after paying the diagonal. -/
theorem cone_condition (q t m : ℝ) (ht : 2 ≤ t)
    (hq : t^2 < q) (hm : q < m) :
    t^2 + (q-t^2)/m < t + (q-t)*t^2/q := by
  have hq0 : 0 < q := by linarith [sq_nonneg t]
  have h1 : (q-t^2)/m < (q-t^2)/q :=
    div_lt_div_of_pos_left (by linarith) hq0 hm
  have h2 : (q-t^2)/q ≤ t*((q-t^2)/q) := by
    apply le_mul_of_one_le_left (by exact div_nonneg (by linarith) hq0.le)
    linarith
  calc
    _ < t^2 + t*((q-t^2)/q) := by linarith
    _ = _ := by field_simp; ring

end Neo.LossMargin
