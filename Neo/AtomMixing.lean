import Mathlib.Tactic

namespace Neo.LossMargin

/-- Positive trace outside the tail space after filtering. -/
theorem mixing_trace (n t loss err corr : ℝ) (hn : 0 < n)
    (ht : 7*n/8 ≤ t) (hl : loss ≤ n/32) (he : err ≤ n/32)
    (hc : corr ≤ n/8) : n/2 < t-loss-err-corr := by linarith

/-- Summing the retained positive parts after removing exceptional atoms. -/
theorem mixing_mass (n total discarded small pair good : ℝ)
    (hn : 0 < n) (ht : n/2 < total) (hd : discarded ≤ n/16)
    (hs : small ≤ n/16) (hp : pair ≤ n/16)
    (h : total ≤ discarded+small+pair+good) : n/4 < good := by linarith

/-- The same atom has opposite signs on the two sides. -/
theorem mixing_sign (a b t : ℝ) (ha : t ≤ a) (he : |a+b| ≤ t/2) :
    b ≤ -t/2 := by linarith [(abs_le.mp he).2]

/-- A trace bound for atoms lying close to a low dimensional subspace. -/
theorem mixing_distance (a b c d : ℝ) (ha : |a| ≤ b)
    (hc : |c| ≤ d) : |a+c| ≤ b+d :=
  (abs_add_le a c).trans (add_le_add ha hc)

end Neo.LossMargin
