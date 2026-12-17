import Neo.SignRigidity

namespace Neo.LossMargin

/-- The row probabilities are absorbed by the extra row mass. -/
theorem free_row (a p b x y : ℝ) (ha : 0 < a) (hb : 0 < b)
    (hp : a*p ≤ b) (h : x^2 ≤ p*y) (hy : 0 ≤ y) :
    x^2/b ≤ y/a := by
  rw [div_le_div_iff₀ hb ha]
  nlinarith [mul_le_mul_of_nonneg_right h ha.le, mul_le_mul_of_nonneg_right hp hy]

theorem free_trim (a d p b : ℝ) (hd : 0 < d)
    (hb : b ≤ 8/d) (hp : 0 ≤ p) (h : p ≤ a*d) :
    p*b ≤ 8*a := by
  have ht := mul_le_mul_of_nonneg_left hb hp
  exact ht.trans (by rw [← mul_div_assoc, div_le_iff₀ hd]; nlinarith)

/-- The polynomial may grow only on a small exceptional subspace. -/
theorem free_error (f r m b : ℝ) (hf : 0 ≤ f)
    (hb : r*b ≤ m) (hm : f*m ≤ 1/16) (hc : f*b ≤ 1/16) :
    f*(b+r*b+m) ≤ 3/16 := by
  nlinarith [mul_le_mul_of_nonneg_left hb hf]

theorem free_trace (n dim width low err mid : ℝ)
    (hn : 0 < n) (hd : 7*n/8 ≤ dim) (hw : width ≤ n/8)
    (hl : low ≤ n/128) (he : err ≤ n/4)
    (ht : dim-2*width-low ≤ err+mid) :
    n/4 < mid := by linarith

end Neo.LossMargin
