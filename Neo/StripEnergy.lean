import Neo.BlockEnergy

namespace Neo.LossMargin

/-- A bound for the total squared correlation after splitting a family into
classes. Each row may have its own signs on the classes. -/
theorem strip_classes {C Y : Type*} [Fintype C] [Fintype Y]
    (f : C → Y → ℝ) (K : ℝ) (h : ∑ c, ∑ y, (f c y)^2 ≤ K) :
    (∑ y, (∑ c, f c y)^2) ≤ (Fintype.card C : ℝ) * K := by
  refine le_trans ?_ (mul_le_mul_of_nonneg_left h (by positivity))
  rw [Finset.sum_comm, Finset.mul_sum]
  refine Finset.sum_le_sum fun y _ => ?_
  simpa using Finset.sum_mul_sq_le_sq_mul_sq Finset.univ
    (fun _ : C => (1:ℝ)) (fun c => f c y)

/-- Count in a child, given a restriction test on the density. -/
theorem strip_survivors (n F b t old T : ℝ) (hn : n ≤ b*(old+T/t))
    (hb : b = F*t) (hf : 0 ≤ F) (ht : 0 < t) (h : t*old ≤ 1) :
    n ≤ F*(1+T) := by
  calc
    _ ≤ b*(old+T/t) := hn
    _ = F*(t*old+T) := by rw [hb]; field_simp
    _ ≤ _ := by gcongr

/-- A mean bound controls the fraction failing the strip test. -/
theorem strip_tail (m f : ℝ) (hm : m ≤ 1/128)
    (h : f/32 ≤ m) : f ≤ 1/4 := by linarith

theorem strip_margin (u v : ℝ) (hu : 0.489 ≤ u) (hv : 0.44 ≤ v) :
    0.43 < min u v ∧ (0.43 : ℝ) + 0.49 < 1 := by
  constructor
  · exact lt_min (by linarith) (by linarith)
  · norm_num

end Neo.LossMargin
