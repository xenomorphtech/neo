import Neo.Sufficiency

/-! An upper certificate for every linear direction in the joint loss problem.
The multiplier on X−Y may depend on the output group. -/
noncomputable section
namespace Neo.JointLoss
open Finset Neo.Sufficiency
variable {A B : Type*} [DecidableEq B]

/-- For any class, the conditional-mean constraint annihilates linear terms. -/
theorem centered {s : Finset A} {p q : A → ℝ} (hq : ∀ i ∈ s, 0 < q i)
    (f : A → B) (b : B) (hb : b ∈ s.image f) :
    ∑ i ∈ s with f i = b, q i * (p i / q i - group s f p b / group s f q b) = 0 := by
  have hz := (grouped_pos f hq b hb).ne'
  have e : ∀ i ∈ s.filter (fun i => f i = b),
      q i * (p i / q i - group s f p b / group s f q b) =
      p i - q i * (group s f p b / group s f q b) := by
    intro i hi
    rw [mul_sub, mul_div_cancel₀ _ (hq i (mem_filter.mp hi).1).ne']
  rw [sum_congr rfl e, sum_sub_distrib, ← sum_mul]
  change group s f p b - group s f q b * (group s f p b / group s f q b) = 0
  rw [mul_div_cancel₀ _ hz, sub_self]

/-- Two affine bounds certify an upper bound on the joint support function.
Take ψ = −φ for a weighted sum of losses. -/
theorem support_le {s : Finset A} {p q : A → ℝ} (f : A → B)
    (hp : ∑ i ∈ s, p i = 1) (hq : ∑ i ∈ s, q i = 1)
    (pos : ∀ i ∈ s, 0 < q i) (φ ψ : ℝ → ℝ) (a : B → ℝ) (d c : ℝ)
    (bound : ∀ b ∈ s.image f, ∀ i ∈ s, f i = b →
      let x := p i / q i
      let y := group s f p b / group s f q b
      φ x + ψ y ≤ c + d * (y-1) + a b * (x-y)) :
    score s p q φ + score (s.image f) (group s f p) (group s f q) ψ ≤ c := by
  have mass (r : A → ℝ) (h : ∑ i ∈ s, r i = 1) :
      ∑ b ∈ s.image f, group s f r b = 1 :=
    (sum_fiberwise_of_maps_to (fun i hi => mem_image_of_mem f hi) r).trans h
  let Y := fun b => group s f p b / group s f q b
  have localBound (b : B) (hb : b ∈ s.image f) :
      (∑ i ∈ s with f i = b, q i * φ (p i / q i)) + group s f q b * ψ (Y b) ≤
      c * group s f q b + d * (group s f p b - group s f q b) := by
    have aux : ∀ i ∈ s.filter (fun i => f i = b),
        q i * φ (p i / q i) + q i * ψ (Y b) ≤
        q i * (c+d*(Y b-1)) + a b * (q i * (p i / q i - Y b)) := by
      intro i hi
      obtain ⟨hs,he⟩ := mem_filter.mp hi
      have h := mul_le_mul_of_nonneg_left (bound b hb i hs he) (pos i hs).le
      dsimp only [Y]
      linarith
    have h := sum_le_sum aux
    rw [sum_add_distrib, sum_add_distrib, ← sum_mul, ← sum_mul, ← mul_sum] at h
    unfold Y at h
    rw [centered pos f b hb, mul_zero, add_zero] at h
    apply h.trans_eq
    change group s f q b * (c+d*(Y b-1)) = _
    have e : group s f q b * Y b = group s f p b :=
      mul_div_cancel₀ _ (grouped_pos f pos b hb).ne'
    linear_combination d * e
  have h := sum_le_sum localBound
  rw [sum_add_distrib, sum_fiberwise_of_maps_to (fun i hi => mem_image_of_mem f hi),
      sum_add_distrib, ← mul_sum, ← mul_sum, sum_sub_distrib, mass p hp, mass q hq] at h
  simp only [sub_self, mul_zero, add_zero, mul_one] at h
  exact h

end Neo.JointLoss
