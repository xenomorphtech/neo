import Mathlib
import Neo.Sufficiency

open Finset
noncomputable section
namespace Neo3.T3

variable {A I B : Type*}

/-- T3.1: Exact excess-over-1/2 identity for any Boolean classifier on finite laws. -/
theorem advantage_identity (s : Finset A) (p₀ p₁ : A → ℝ) (g : A → Bool)
    (h₀ : ∑ x ∈ s, p₀ x = 1) (h₁ : ∑ x ∈ s, p₁ x = 1) :
    (∑ x ∈ s, (if g x then p₁ x else p₀ x) / 2) - 1 / 2 =
      (∑ x ∈ s, (if g x then (1 : ℝ) else -1) *
        ((p₁ x - p₀ x) / 2)) / 2 := by
  have h :
      (∑ x ∈ s, (if g x then p₁ x else p₀ x) / 2) =
      (∑ x ∈ s, p₀ x) / 4 + (∑ x ∈ s, p₁ x) / 4 +
      (∑ x ∈ s, (if g x then (1 : ℝ) else -1) *
        ((p₁ x - p₀ x) / 2)) / 2 := by
    rw [sum_div, sum_div, sum_div, ← sum_add_distrib, ← sum_add_distrib]
    apply sum_congr rfl
    intro x _
    split_ifs <;> ring
  rw [h, h₀, h₁]
  ring

/-- T3.2: Exact pairing of a span-expanded decision function with the likelihood-difference mass. -/
theorem span_pairing (s : Finset A) (J : Finset I)
    (d f : A → ℝ) (w : I → ℝ) (φ : I → A → ℝ)
    (hf : ∀ x ∈ s, f x = ∑ j ∈ J, w j * φ j x) :
    (∑ x ∈ s, f x * d x) =
      ∑ j ∈ J, w j * (∑ x ∈ s, φ j x * d x) := by
  calc
    _ = ∑ x ∈ s, ∑ j ∈ J, w j * (φ j x * d x) := by
      apply sum_congr rfl
      intro x hx
      rw [hf x hx, sum_mul]
      exact sum_congr rfl (fun j _ => mul_assoc _ _ _)
    _ = _ := by
      rw [sum_comm]
      apply sum_congr rfl
      intro j _
      rw [mul_sum]

/-- T3.3: Spectral-energy upper bound a^2 <= (1/4) sum_{j in J} b_j^2 for unit-norm decisions. -/
theorem energy_bound (J : Finset I) (w b : I → ℝ) (a : ℝ)
    (hw : (∑ j ∈ J, (w j) ^ 2) ≤ 1)
    (ha : 2 * a = ∑ j ∈ J, w j * b j) :
    a ^ 2 ≤ (∑ j ∈ J, (b j) ^ 2) / 4 := by
  have h : 0 ≤ (∑ j ∈ J, (b j) ^ 2) -
      (4 * a) * (∑ j ∈ J, w j * b j) +
      (4 * a ^ 2) * (∑ j ∈ J, (w j) ^ 2) := by
    rw [mul_sum, mul_sum, ← sum_sub_distrib, ← sum_add_distrib]
    apply sum_nonneg
    intro j _
    nlinarith [sq_nonneg (b j - 2 * a * w j)]
  rw [← ha] at h
  nlinarith [mul_le_mul_of_nonneg_left hw (sq_nonneg a)]

/-- T3.4: Spectral-flatness support-size barrier a^2 <= |J| * eta^2 / 4. -/
theorem flat_bound (J : Finset I) (w b : I → ℝ) (a η : ℝ)
    (hw : (∑ j ∈ J, (w j) ^ 2) ≤ 1)
    (ha : 2 * a = ∑ j ∈ J, w j * b j)
    (hb : ∀ j ∈ J, |b j| ≤ η) :
    a ^ 2 ≤ (J.card : ℝ) * η ^ 2 / 4 := by
  have h : (∑ j ∈ J, (b j) ^ 2) ≤ ∑ _j ∈ J, η ^ 2 := by
    apply sum_le_sum
    intro j hj
    obtain ⟨hl, hu⟩ := abs_le.mp (hb j hj)
    nlinarith [mul_nonneg (sub_nonneg.mpr hu) (sub_nonneg.mpr hl)]
  rw [sum_const, nsmul_eq_mul] at h
  exact (energy_bound J w b a hw ha).trans
    (div_le_div_of_nonneg_right h (by norm_num))

open Neo.Sufficiency in
/-- T3.5: Strict-convex mixture sufficiency iff posterior-mean constancy on every fiber. -/
theorem mixture_equality [DecidableEq B] (s : Finset A) (f : A → B)
    (p₁ q r : A → ℝ) (ψ : ℝ → ℝ)
    (hp : ∀ x ∈ s, 0 ≤ p₁ x) (hq : ∀ x ∈ s, 0 < q x)
    (hr : ∀ x ∈ s, p₁ x / q x = 1 + r x)
    (hc : StrictConvexOn ℝ (Set.Ici 0) ψ) :
    score (s.image f) (group s f p₁) (group s f q) ψ = score s p₁ q ψ ↔
      ∀ x ∈ s, ∀ y ∈ s, f x = f y → r x = r y := by
  rw [(criterion f hp hq hc).2, ratio_iff (p := p₁) f hq]
  constructor
  · intro h x hx y hy e
    have he := h x hx y hy e
    rw [hr x hx, hr y hy] at he
    exact add_left_cancel he
  · intro h x hx y hy e
    rw [hr x hx, hr y hy, h x hx y hy e]

end Neo3.T3
end
