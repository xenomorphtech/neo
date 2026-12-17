import Neo.FirstTouches

namespace Neo.LossMargin

/-- A threshold count pays the threshold out of the available mass. -/
theorem ranked_count {ι : Type*} (s : Finset ι) (f : ι → ℝ) (cap : ℝ)
    (hf : ∀ i ∈ s, 0 ≤ f i) :
    ((s.filter fun i => cap < f i).card : ℝ) * cap ≤ ∑ i ∈ s, f i := by
  classical
  calc
    _ = ∑ _i ∈ s.filter (fun i => cap < f i), cap := by simp
    _ ≤ ∑ i ∈ s.filter (fun i => cap < f i), f i :=
      Finset.sum_le_sum fun i hi => (Finset.mem_filter.mp hi).2.le
    _ ≤ _ := Finset.sum_le_sum_of_subset_of_nonneg (Finset.filter_subset _ _)
      fun i hi _ => hf i hi

/-- Exponents for the second count restriction, allowing excess size. -/
theorem ranked_second (rows parent nominal gain excess : ℝ)
    (hd : 2 * (nominal + gain) + rows ≤ 2 * parent) :
    max (nominal + gain + excess + rows - parent) (rows/2 + excess)
      ≤ rows/2 + excess := by
  exact max_le (by linarith) le_rfl

/-- A density saving reduces the norm cost at a later restriction.
Growing the actual axis also increases the available budget. -/
theorem ranked_density (axis saving paid extra : ℝ) (he : 0 ≤ extra)
    (hp : axis + saving < 2 * paid) :
    (axis + extra - saving)/2 - (paid + 2*extra) < -saving := by
  linarith

end Neo.LossMargin
