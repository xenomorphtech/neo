import Neo.LossMargin

namespace Neo.LossMargin

/-- A lower bound on total agreement forces many neighbors above a threshold. -/
theorem active_neighbors (mass count cap t a : ℝ)
    (hl : a ≤ mass) (hu : mass ≤ count + cap*t) (ht : cap*t ≤ a/2) :
    a/2 ≤ count := by
  linarith

theorem active_cutoff (b : ℝ) (hb : 0 ≤ b) :
    2*(0.992+b)+1.56155*(2-0.0528-0.5264-0.4494-1.28*b) > 3.5008 := by
  linarith

/-- Logarithms of widths with the label factor removed. -/
theorem active_joint_width (b c e u v : ℝ) (hb : 0 ≤ b)
    (hc : 0.4992 ≤ c)
    (he : 2*(b+c+e)+1.56155*(0.9152-b) ≤ 3.5008)
    (hu : 2*u ≤ 3.5008+c) (hv : 2*(v+c) ≤ 3.5008+e) :
    v ≤ 1.51952 ∧ 2*u+v ≤ 5.51952 := by
  constructor <;> linarith

theorem active_prediction (b c u v m : ℝ)
    (hc : 0.4992 ≤ c) (hu : 2*u ≤ 3.5008+c)
    (hm : v+m ≤ 3.5008-2*c-0.4494-0.28*b) :
    2*(u-1)+v-1.9984+m-1.4976 ≤ 0.557-0.28*b := by
  linarith

theorem active_lift (b : ℝ) (hb : 0 ≤ b) (ht : b ≤ 0.2) :
    0.299 ≤ 0.443-0.72*b ∧
    3.5008-2*1.996+0.044+0.443-0.72*b < 0 ∧
    0.443-0.72*b+b-1 = -(0.557-0.28*b) := by
  exact ⟨by linarith, by linarith, by ring⟩

end Neo.LossMargin
