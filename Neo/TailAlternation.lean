import Neo.CommonTest

namespace Neo.LossMargin

/-- A root between two adjacent spectral values flips the running sign. -/
theorem alternate_root (x a y : ℝ) (ha : 0 < a) (hl : x < a) (hr : a < y) :
    0 < 1-x/a ∧ 1-y/a < 0 := by
  constructor
  · exact sub_pos.mpr ((div_lt_one ha).mpr hl)
  · exact sub_neg.mpr ((one_lt_div ha).mpr hr)

/-- Pairing a root with two filter factors costs a uniform multiplier. -/
theorem alternate_pair (x a h K G : ℝ) (ha : 0 < a) (hx : 0 ≤ x)
    (hg : 1 ≤ a*G) (hk : 0 < K) (hh : h^2 ≤ 1) (he : x*h^2*K ≤ 1) :
    |(1-x/a)*h^2| ≤ 1+G/K := by
  have hG : 0 ≤ G := nonneg_of_mul_nonneg_right (by linarith : 0 ≤ a*G) ha
  have hu : x/a*h^2 ≤ G/K := by
    rw [div_mul_eq_mul_div, div_le_div_iff₀ ha hk]
    nlinarith
  rw [abs_le]
  constructor
  · linarith [sq_nonneg h]
  · nlinarith [show 0 ≤ x/a*h^2 by positivity, show 0 ≤ G/K by positivity]

/-- The low interval cannot exhaust the positive trace of a polynomial. -/
theorem alternate_trace (n low high base err : ℝ)
    (hn : 0 < n) (hl : low ≤ n/4) (hb : 3*n/4 ≤ base)
    (he : err ≤ n/8) (ht : base ≤ low+high+err) :
    n/4 < high := by linarith

/-- A response of the wrong sign costs absolute error. -/
theorem alternate_error (p u v A : ℝ) (hp : |p| ≤ A) (hv : p*v ≤ 0) :
    p*u ≤ A*|u-v| := by
  calc
    p*u ≤ p*(u-v) := by linarith
    _ ≤ |p*(u-v)| := le_abs_self _
    _ ≤ A*|u-v| := by rw [abs_mul]; exact mul_le_mul_of_nonneg_right hp (abs_nonneg _)

end Neo.LossMargin
