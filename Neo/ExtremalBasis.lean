import Neo.LossMargin

namespace Neo.LossMargin

/-- A multiple of an interpolation relation cancels the first moment. -/
theorem extrema_center (u v : ℝ) (hv : v ≠ 0) : u - u/v*v = 0 := by
  rw [div_mul_cancel₀ _ hv, sub_self]

/-- The central output can absorb specified interior input masses. -/
theorem extrema_split (a b y mass extra moment : ℝ)
    (ha : a ≤ -0.9) (hb : b = 1) (hy : |y| ≤ 0.1)
    (hm : 0.1 ≤ mass) (he : extra ≤ 0.01) (hs : |moment| ≤ extra) :
    a*(mass-extra) < mass*y-moment ∧ mass*y-moment < b*(mass-extra) := by
  rw [abs_le] at hy hs
  constructor
  · nlinarith [mul_nonneg (show 0 ≤ mass-extra by linarith) (show 0 ≤ -0.9-a by linarith)]
  · subst b
    nlinarith

/-- Loss of the extremal score from the idle class and two exceptional inputs. -/
theorem extrema_gap (e h idle left near : ℝ) (he : 0 < e)
    (hh : h = 1/32) (hi : idle ≤ e/20) (hl : left ≤ 3*e/512)
    (hn : near ≤ 4*e/h) :
    e/2 < e - 2*idle - 2*left - near*(h^2/2) := by
  subst h
  linarith

end Neo.LossMargin
