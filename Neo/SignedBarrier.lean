import Neo.SparseProjection

namespace Neo.LossMargin
open Finset

/-- A Gram matrix with unit diagonal has an off-diagonal energy floor.
The input is the trace/rank Cauchy-Schwarz inequality. -/
theorem gram_energy {N M E : ℝ} (hn : 0 < N) (hm : 0 < M)
    (hr : N^2 ≤ M * (E + N)) : 1/M ≤ 1/N + E/N^2 := by
  field_simp
  nlinarith

/-- Weighted overlap energy forces a reciprocal-width increment bound. -/
theorem signed_width {N M E H T W : ℝ} (hn : 0 < N) (hm : 0 < M)
    (ht : 0 < T) (hr : N^2 ≤ M * (E + N))
    (he : E * T * N^2 ≤ H^3 * W^2) :
    1/M ≤ 1/N + H^3 * W^2 / (T * N^4) := by
  apply le_trans (gram_energy hn hm hr)
  apply add_le_add le_rfl
  field_simp
  nlinarith

/-- An invariant for the normalized inverse width. The slack z halves
at each step and bounds the accumulated loss even at arbitrary depth. -/
theorem signed_barrier_step {y z next : ℝ}
    (hy : 0 ≤ y) (hz : 0 ≤ z) (hb : y ≤ 2-z)
    (hs : next ≤ y + z*y^4/256) : next ≤ 2-z/2 := by
  have h : y^4 ≤ (2:ℝ)^4 := pow_le_pow_left₀ hy (by linarith) 4
  nlinarith [mul_le_mul_of_nonneg_left h hz]

end Neo.LossMargin
