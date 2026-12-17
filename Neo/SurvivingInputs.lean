import Neo.LossMargin

namespace Neo.LossMargin

/-- A large unmatched set is orthogonal in a normalized Gram. -/
theorem matching_trace (s k captured : ℝ) (hc : 1/4 ≤ captured)
    (hk : k ≤ 1/32) (h : captured ≤ 2*s+2*k) : 3/32 ≤ s := by
  linarith

/-- Quantization on disjoint pairs gives a lower bound on the input count. -/
theorem matching_inputs (s m t a : ℝ) (hm : 0 < m)
    (hs : 3/32 ≤ s) (h : s/m ≤ t) (ht : t ≤ a) : 3/32 ≤ m*a := by
  have := (div_le_iff₀ hm).mp (h.trans ht)
  linarith

/-- The third transfer works up to the square-root error threshold. -/
theorem third_balance :
    let w : ℝ := 3.5008
    let a := w-2*(0.992+0.9152)
    a+(0.9152-0.288)/2 = 0 ∧ a+0.9152-0.288 = 0.3136 ∧
      2*(0.992-a)+1.56155*(0.9088-0.3136) > w := by
  norm_num

/-- A large third output axis cannot be either previous input axis. -/
theorem surviving_axis (b v u k j : ℝ) (hb : 0 ≤ b)
    (hv : v+u ≥ 0.9152-b) (hu : u ≤ 0.288-b)
    (hk : k ≤ 0.5264) (hj : k+j ≥ 0.975) :
    v > 0.558-b ∧ v+j > 1.058-b ∧ v+j+k > 1.602 := by
  exact ⟨by linarith, by linarith, by linarith⟩

end Neo.LossMargin
