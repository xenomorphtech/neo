import Neo.TraceSpacing

namespace Neo.LossMargin

/-- Discrete layer cake for one row, updating the accumulated integral. -/
theorem signs_layer (s v b t d : ℝ) (hs : |s| ≤ b*t) (hv : |v| ≤ b)
    (hd : 0 ≤ d) :
    (s+d*v)^2 ≤ s^2+b*|v| * ((t+d)^2-t^2) := by
  have h1 : s*v ≤ b*t*|v| := by
    calc
      _ ≤ |s*v| := le_abs_self _
      _ = |s| * |v| := abs_mul _ _
      _ ≤ _ := mul_le_mul_of_nonneg_right hs (abs_nonneg _)
  have h2 : v^2 ≤ b*|v| := by
    nlinarith [mul_le_mul_of_nonneg_right hv (abs_nonneg v), sq_abs v]
  nlinarith only [mul_le_mul_of_nonneg_left h1 hd,
    mul_le_mul_of_nonneg_left h2 (sq_nonneg d)]

/-- Orienting two disjoint pieces cannot lose both sign choices. -/
theorem signs_orient (x y : ℝ) : 2*|y| ≤ |x+y|+|x-y| := by
  have h := abs_sub (x+y) (x-y)
  rw [show x+y-(x-y) = 2*y by ring, abs_mul, abs_of_pos (by norm_num : (0:ℝ)<2)] at h
  exact h

theorem signs_contradiction (n m r err mid : ℝ) (hn : 0 < n)
    (hm : m ≤ n/8) (hr : r ≤ n/128)
    (he : err ≤ n/8) (hd : mid ≤ n/8)
    (ht : n-2*m-r ≤ err+mid) : False := by linarith

theorem signs_scale (B : ℝ) (hb : 2 ≤ B) :
    1/B^2+1/B^2 ≤ 4/B^2 := by
  have : 0 < B := by linarith
  field_simp
  norm_num

end Neo.LossMargin
