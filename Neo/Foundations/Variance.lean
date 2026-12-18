import Mathlib
import Neo.Probability
import Neo.Sufficiency

open Finset
namespace Neo3.T4

open Neo.Sufficiency in
/-- T4.4: Exact fiberwise conditional-variance decomposition of quadratic chi-square loss. -/
theorem quadratic_loss {A B : Type*} [DecidableEq B]
    (s : Finset A) (f : A → B) (p q : A → ℝ)
    (hq : ∀ x ∈ s, 0 < q x) :
    score s p q (fun z => (z - 1) ^ 2) -
      score (s.image f) (group s f p) (group s f q) (fun z => (z - 1) ^ 2) =
    ∑ b ∈ s.image f, ∑ x ∈ s with f x = b,
      q x * (p x / q x - group s f p b / group s f q b) ^ 2 := by
  let u := fun b => s.filter (fun x => f x = b)
  let r := fun x => p x / q x
  let m := fun b => group s f p b / group s f q b
  have regroup : score s p q (fun z => (z - 1) ^ 2) =
      ∑ b ∈ s.image f, ∑ x ∈ u b, q x * (r x - 1) ^ 2 :=
    (sum_fiberwise_of_maps_to (fun x hx => mem_image_of_mem f hx)
      (fun x => q x * (r x - 1) ^ 2)).symm
  rw [regroup]
  unfold score
  rw [← sum_sub_distrib]
  apply sum_congr rfl
  intro b hb
  have hpos : 0 < group s f q b := grouped_pos f hq b hb
  have center : (∑ x ∈ u b, q x * (r x - m b)) = 0 := by
    simp only [mul_sub, sum_sub_distrib, ← sum_mul]
    have hp : (∑ x ∈ u b, q x * r x) = group s f p b := by
      unfold group
      apply sum_congr rfl
      intro x hx
      exact mul_div_cancel₀ _ (hq x (mem_filter.mp hx).1).ne'
    rw [hp]
    change group s f p b - group s f q b * (group s f p b / group s f q b) = 0
    rw [mul_div_cancel₀ _ hpos.ne', sub_self]
  change (∑ x ∈ u b, q x * (r x - 1) ^ 2) - group s f q b * (m b - 1) ^ 2 =
    ∑ x ∈ u b, q x * (r x - m b) ^ 2
  apply sub_eq_iff_eq_add.mpr
  calc
    _ = (∑ x ∈ u b, q x * (r x - m b) ^ 2) +
        (∑ x ∈ u b, q x * (m b - 1) ^ 2) +
        (∑ x ∈ u b, q x * (r x - m b)) * (2 * (m b - 1)) := by
      rw [sum_mul, ← sum_add_distrib, ← sum_add_distrib]
      apply sum_congr rfl
      intro x _
      ring
    _ = _ := by
      rw [center, zero_mul, add_zero]
      exact congrArg (fun z => (∑ x ∈ u b, q x * (r x - m b) ^ 2) + z)
        (sum_mul (u b) q ((m b - 1) ^ 2)).symm

end Neo3.T4
