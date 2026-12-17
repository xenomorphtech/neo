import Neo.LossMargin

/-! Certificates for simultaneous deletion tests. A different linear
functional may be used to bound each witness. -/
namespace Neo.LossMargin
open Finset
variable {ι : Type*} [Fintype ι] [DecidableEq ι]

theorem row_bound {K : Set (ι → ℝ)} (hK : Convex ℝ K)
    (a : ι → ι → ℝ) (z : ι → ℝ) (w : ι → ι → ℝ)
    (hw : ∀ i, w i ∈ K) (hm : ∀ i j, i ≠ j → w i j = z j)
    (ht : 0 < ∑ i, |a i i|) {D : ℝ}
    (hd : ∀ i, |score (a i) z - score (a i) (w i)| ≤ D) :
    ∃ x ∈ K, ∀ i, |z i - x i| ≤ D / ∑ j, |a j j| := by
  let t := ∑ i, |a i i|
  let β := fun i => |a i i| / t
  have hn (i) (_ : i ∈ univ) : 0 ≤ β i := div_nonneg (abs_nonneg _) ht.le
  have hs : ∑ i, β i = 1 := by
    unfold β
    rw [← sum_div]
    exact div_self ht.ne'
  refine ⟨∑ i, β i • w i, hK.sum_mem hn hs (fun i _ => hw i), ?_⟩
  intro i
  have he : z i - (∑ j, β j • w j) i = β i * (z i - w i i) := by
    erw [Finset.sum_apply]
    calc
      _ = ∑ j, β j * (z i - w j i) := by
        simp only [mul_sub, sum_sub_distrib, ← sum_mul, hs, one_mul, Pi.smul_apply,
          smul_eq_mul]
      _ = _ := by
        apply sum_eq_single i
        · intro j _ h
          rw [hm j i h, sub_self, mul_zero]
        · simp
  have diff : score (a i) z - score (a i) (w i) = a i i * (z i - w i i) := by
    unfold score
    rw [← sum_sub_distrib, sum_eq_single i, mul_sub]
    · intro j _ h
      rw [hm i j (Ne.symm h), sub_self]
    · simp
  have hi := hd i
  rw [diff, abs_mul] at hi
  rw [he, abs_mul, abs_of_nonneg (hn i (mem_univ _))]
  unfold β t
  rw [div_mul_eq_mul_div]
  exact div_le_div_of_nonneg_right hi ht.le

/-- In particular, if a projection kills the target and is bounded on all
feasible vectors, its diagonal gives weights. This form needs no symmetry. -/
theorem trace_bound {K : Set (ι → ℝ)} (hK : Convex ℝ K)
    (a : ι → ι → ℝ) (z : ι → ℝ) (w : ι → ι → ℝ)
    (hw : ∀ i, w i ∈ K) (hm : ∀ i j, i ≠ j → w i j = z j)
    (hn : ∀ i, 0 ≤ a i i) (ht : 0 < ∑ i, a i i) {D : ℝ}
    (hz : ∀ i, score (a i) z = 0)
    (hd : ∀ i, ∀ x ∈ K, |score (a i) x| ≤ D) :
    ∃ x ∈ K, ∀ i, |z i - x i| ≤ D / ∑ j, a j j := by
  have he : ∑ i, |a i i| = ∑ i, a i i :=
    sum_congr rfl fun i _ => abs_of_nonneg (hn i)
  rw [← he] at ht ⊢
  apply row_bound hK a z w hw hm ht
  intro i
  rw [hz, zero_sub, abs_neg]
  exact hd i _ (hw i)

end Neo.LossMargin
