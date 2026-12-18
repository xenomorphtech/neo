import Mathlib

open scoped BigOperators
namespace T6

theorem cross_half_orthog {A B : Type*} [Fintype A] [Fintype B]
    {R : Type*} [CommRing R] (φ α : A → R) (β : B → R)
    (hβ : ∑ b, β b = 0) :
    ∑ p : A × B, φ p.1 * (α p.1 * β p.2) = 0 := by
  rw [Fintype.sum_prod_type]
  simp only [← Finset.mul_sum, hβ, mul_zero, Finset.sum_const_zero]

theorem krawtchouk_deg1_deg2 (n : ℕ) (t : ℝ) :
    let a := (n : ℝ) - t
    let S := (n : ℝ) - 2 * t
    a - t = S ∧
    a * (a - 1) / 2 - t * a + t * (t - 1) / 2 = (S ^ 2 - n) / 2 ∧
    a * (a - 1) * (a - 2) / 6 - t * a * (a - 1) / 2 +
      t * (t - 1) * a / 2 - t * (t - 1) * (t - 2) / 6 =
      (S ^ 3 - (3 * (n : ℝ) - 2) * S) / 6 := by
  dsimp
  exact ⟨by ring, by ring, by ring⟩

theorem shift_preserves_cross_energy {G : Type*} [AddCommGroup G] [Fintype G]
    (P : G → ℝ) (c : G) (U : ℝ) :
    ∑ h, (P (h - c) - U) ^ 2 = ∑ h, (P h - U) ^ 2 := by
  let e : G ≃ G := ⟨fun x => x - c, fun x => x + c,
    fun x => sub_add_cancel x c, fun x => add_sub_cancel_right x c⟩
  exact e.sum_comp (fun h => (P h - U) ^ 2)

theorem l1_ball_sup_eq_max {ι : Type*} [Fintype ι] [Nonempty ι]
    (v w : ι → ℝ) (hw : ∑ i, |w i| ≤ 1) :
    |∑ i, w i * v i| ≤ Finset.univ.sup' Finset.univ_nonempty (fun i => |v i|) := by
  let M := Finset.univ.sup' Finset.univ_nonempty (fun i => |v i|)
  have h (i : ι) : |v i| ≤ M :=
    Finset.le_sup' (fun j => |v j|) (Finset.mem_univ i)
  obtain ⟨j⟩ := ‹Nonempty ι›
  have hM : 0 ≤ M := (abs_nonneg _).trans (h j)
  calc
    _ ≤ ∑ i, |w i * v i| := Finset.abs_sum_le_sum_abs _ _
    _ ≤ ∑ i, |w i| * M := by
      refine Finset.sum_le_sum fun i _ => ?_
      rw [abs_mul]
      exact mul_le_mul_of_nonneg_left (h i) (abs_nonneg _)
    _ = (∑ i, |w i|) * M := (Finset.sum_mul ..).symm
    _ ≤ 1 * M := mul_le_mul_of_nonneg_right hw hM
    _ = M := one_mul M

theorem schur_stacking_gain (ρ μ₁ μ₂ : ℝ) (h : 0 < 1 - ρ ^ 2) :
    let gain := (μ₁ ^ 2 - 2 * ρ * μ₁ * μ₂ + μ₂ ^ 2) / (1 - ρ ^ 2) - μ₁ ^ 2
    gain = (μ₂ - ρ * μ₁) ^ 2 / (1 - ρ ^ 2) ∧
    0 ≤ gain ∧ (0 < gain ↔ μ₂ ≠ ρ * μ₁) := by
  intro gain
  have he : gain = (μ₂ - ρ * μ₁) ^ 2 / (1 - ρ ^ 2) := by
    unfold gain
    field_simp
    ring
  refine ⟨he, ?_⟩
  rw [he]
  exact ⟨div_nonneg (sq_nonneg _) h.le, by
    rw [lt_div_iff₀ h, zero_mul, sq_pos_iff, sub_ne_zero]⟩

end T6
