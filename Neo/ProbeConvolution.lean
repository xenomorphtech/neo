import Neo.SecondCompression

namespace Neo.LossMargin

open Finset

/-- All pairs in an additively closed set contribute to its convolution mass. -/
theorem convolution_capture {G : Type*} [Fintype G] [Add G] (B : Finset G)
    [DecidableEq G] (hc : ∀ x ∈ B, ∀ y ∈ B, x+y ∈ B)
    (p : G → ℝ) (hp : ∀ x, 0 ≤ p x) :
    (∑ x ∈ B, p x)^2 ≤
      ∑ x : G, ∑ y : G, if x+y ∈ B then p x * p y else 0 := by
  rw [sq, Finset.sum_mul]
  refine le_trans ?_ (sum_le_sum_of_subset_of_nonneg (subset_univ B) ?_)
  · refine sum_le_sum fun x hx => ?_
    rw [Finset.mul_sum]
    refine le_trans ?_ (sum_le_sum_of_subset_of_nonneg (subset_univ B) ?_)
    · exact sum_le_sum fun y hy => by rw [ite_eq_left (hc x hx y hy)]
    · intro y _ _
      split <;> first | exact mul_nonneg (hp x) (hp y) | exact le_rfl
  · intro x _ _
    refine sum_nonneg fun y _ => ?_
    split <;> first | exact mul_nonneg (hp x) (hp y) | exact le_rfl

/-- Character sum of the pair measure, with no normalization. -/
theorem convolution_transform {G : Type*} [Fintype G] [Add G]
    (p χ : G → ℝ) (hc : ∀ x y, χ (x+y) = χ x * χ y) :
    (∑ x : G, ∑ y : G, p x * p y * χ (x+y)) = (∑ x : G, p x * χ x)^2 := by
  rw [sq, Finset.sum_mul]
  refine sum_congr rfl fun x _ => ?_
  rw [Finset.mul_sum]
  exact sum_congr rfl fun y _ => by rw [hc]; ring

theorem convolution_cap {G : Type*} [Fintype G] (p : G → ℝ) (τ : ℝ)
    (hp : ∀ x, 0 ≤ p x) (ht : ∀ x, p x ≤ τ) :
    (∑ x : G, p x ^ 2) ≤ τ * ∑ x : G, p x := by
  rw [Finset.mul_sum]
  exact sum_le_sum fun x _ => by rw [sq]; exact mul_le_mul_of_nonneg_right (ht x) (hp x)

theorem convolution_margin (κ t σ lam : ℝ) (hk : κ ≤ 0.56172)
    (ht : 0.499979 ≤ t) (hs : σ ≤ 0.000044) (hl : 2.239 ≤ 36*lam) :
    (κ-t-lam)/2 + 5*σ < 0 := by linarith

end Neo.LossMargin
