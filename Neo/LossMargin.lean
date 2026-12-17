import Mathlib.Tactic

/-! Quantitative deletion witnesses for a convex set of real vectors.
The weights give an explicit feasible approximation in a scaled sup norm. -/
noncomputable section
namespace Neo.LossMargin
open Finset
variable {ι : Type*} [Fintype ι] [DecidableEq ι]

def score (a z : ι → ℝ) := ∑ i, a i * z i
def size (a r : ι → ℝ) := ∑ i, |a i| * r i

omit [DecidableEq ι] in
/-- A separating functional lower-bounds any scaled uniform approximation. -/
theorem separator {a z x r : ι → ℝ} {b ε : ℝ}
    (h : score a x ≤ b) (he : ∀ i, |z i - x i| ≤ ε * r i) :
    score a z - b ≤ ε * size a r := by
  apply le_trans (sub_le_sub_left h (score a z))
  unfold score size
  rw [← sum_sub_distrib, mul_sum]
  apply sum_le_sum
  intro i _
  rw [← mul_sub]
  calc
    _ ≤ |a i * (z i - x i)| := le_abs_self _
    _ = |a i| * |z i - x i| := abs_mul _ _
    _ ≤ |a i| * (ε * r i) := mul_le_mul_of_nonneg_left (he i) (abs_nonneg _)
    _ = _ := by ring

/-- Averaging deletion witnesses. A zero coefficient lets one deletion
witness determine the exact score of the otherwise unobserved target. -/
theorem projection_bound {K : Set (ι → ℝ)} (hK : Convex ℝ K)
    (a r z : ι → ℝ) (w : ι → ι → ℝ) (j : ι) (hj : a j = 0)
    (hr : ∀ i, 0 ≤ r i) (hs : 0 < size a r)
    (hw : ∀ i, w i ∈ K) (match' : ∀ i k, i ≠ k → w i k = z k)
    {D : ℝ} (diam : ∀ x ∈ K, ∀ y ∈ K, |score a x - score a y| ≤ D) :
    ∃ x ∈ K, ∀ i, |z i - x i| ≤ D / size a r * r i := by
  let weight := fun i => |a i| * r i / size a r
  have nn (i) : 0 ≤ weight i :=
    div_nonneg (mul_nonneg (abs_nonneg _) (hr i)) hs.le
  have one : ∑ i, weight i = 1 := by
    unfold weight
    rw [← sum_div]
    exact div_self hs.ne'
  have root : score a z = score a (w j) := by
    apply sum_congr rfl
    intro i _
    by_cases h : j = i
    · subst i
      simp [hj]
    rw [match' j i h]
  refine ⟨∑ i, weight i • w i,
    hK.sum_mem (fun i _ => nn i) one (fun i _ => hw i), ?_⟩
  intro i
  have delta : score a z - score a (w i) = a i * (z i - w i i) := by
    unfold score
    rw [← sum_sub_distrib, sum_eq_single i, mul_sub]
    · intro k _ h
      rw [match' i k (Ne.symm h), sub_self]
    · simp
  have bound := diam (w j) (hw j) (w i) (hw i)
  rw [← root, delta, abs_mul] at bound
  have e : z i - (∑ k, weight k • w k) i = weight i * (z i - w i i) := by
    erw [Finset.sum_apply]
    calc
      _ = ∑ k, weight k * (z i - w k i) := by
        simp only [mul_sub, sum_sub_distrib, ← sum_mul, one, one_mul, Pi.smul_apply,
          smul_eq_mul]
      _ = _ := by
        apply sum_eq_single i
        · intro k _ h
          rw [match' k i h, sub_self, mul_zero]
        · simp
  rw [e, abs_mul, abs_of_nonneg (nn i)]
  calc
    _ = (|a i| * |z i - w i i|) / size a r * r i := by unfold weight; ring
    _ ≤ _ := mul_le_mul_of_nonneg_right (div_le_div_of_nonneg_right bound hs.le) (hr i)

end Neo.LossMargin
