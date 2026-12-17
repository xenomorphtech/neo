import Neo.ProbeSlice

namespace Neo.LossMargin

open Finset

/-- A high moment is cheap when the exceptional part is sparse and
the strip has few rows. -/
theorem strip_moment_entry {I : Type*} (S : Finset I) (f bad : I → ℝ)
    (h k : ℝ) (m : ℕ) (hf : ∀ i ∈ S, f i ^ m ≤ h ^ m + bad i * k ^ m) :
    ∑ i ∈ S, f i ^ m ≤ S.card * h ^ m + (∑ i ∈ S, bad i) * k ^ m := by
  simpa [sum_add_distrib, sum_mul] using sum_le_sum hf

/-- The additive errors of the restriction tests can be paid from
one unit of initial slack. -/
theorem strip_moment_transfer (u : ℕ → ℝ) (C : ℝ) (hc : 2 ≤ C)
    (h : ∀ i, u (i+1) ≤ C * u i + 1) (n : ℕ) :
    u n + 1 ≤ C ^ n * (u 0 + 1) := by
  induction n with
  | zero => simp
  | succ n ih =>
    rw [pow_succ, mul_comm (C^n), mul_assoc]
    linarith [h n, mul_le_mul_of_nonneg_left ih (show 0 ≤ C by linarith)]

/-- A linear order in the horizon defeats exponential amplification. -/
theorem strip_moment_decay (B C : ℝ) (hB : 0 ≤ B) (hC : 0 ≤ C)
    (M j : ℕ) (h : B*C ≤ 2^M) :
    B^j * C^j ≤ (2:ℝ)^(M*j) := by
  rw [← mul_pow, pow_mul]
  exact pow_le_pow_left₀ (mul_nonneg hB hC) h j

/-- The product of the width growth and the lower schedule ratio
eventually dominates the linear moment order. -/
theorem strip_horizon_growth (j : ℝ) (hj : 2 ≤ j) :
    (13/10)*(j+1) ≤ 4*(489/1000)*j := by linarith

end Neo.LossMargin
