import Mathlib.Tactic

namespace Neo.LossMargin

/-- The stationary balance cancels the diagonal discrepancy at each vertex. -/
theorem local_balance (outgoing incoming cross : ℝ) (h : outgoing = incoming) :
    outgoing - cross = (outgoing + incoming - 2*cross)/2 := by linarith

/-- Squared norm of the two endpoint correction coefficients, before division. -/
theorem local_edge (x y : ℝ) (hx : 0 ≤ x) (hy : 0 ≤ y) :
    (x^2-x*y)^2 + (y^2-x*y)^2 ≤ (x^2-y^2)^2 := by
  have h : 0 ≤ 2*x*y*(x-y)^2 := by positivity
  linarith

theorem local_trace (n r m e loss : ℝ) (hn : 0 < n) (hr : r ≤ n/8)
    (hm : m ≤ n/256) (hl : loss ≤ n/16)
    (h : n-r-m ≤ e+loss) : 3*n/4 < e := by linarith

/-- Equal drops on the scalar path after the orthogonal basis changes. -/
theorem local_path (k b c : ℝ) (hb : 0 < b) (hc : 0 < c)
    (hk : 0 < k) (h : c = k*b) : b/(2*b+k*b^2/c) = 1/3 := by
  rw [h]
  field_simp
  <;> ring

end Neo.LossMargin
