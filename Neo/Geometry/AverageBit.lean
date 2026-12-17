module

public import Neo.Geometry.Translations
import Mathlib.Tactic.Ring

/-!
# Mean accuracy of one-bit compression

Over the nonempty parity masks the optimal mean and worst-case guarantees
have the same maximizing summaries in even dimension. Omitting the empty
mask is essential in the calculation. Its answer is freely available.
-/

@[expose] public section

namespace Neo.Geometry.Parity
open Finset

variable {I : Type} [Fintype I] [DecidableEq I]

def mass (e : Word I → Bool) : ℤ := ∑ s ∈ univ.erase (zero I), |coefficient e s|

def orientation (e : Word I → Bool) (s : Word I) : Bool :=
  if s = zero I then false else decide (coefficient e s < 0)

theorem orientation_zero (e : Word I → Bool) : sign (orientation e (zero I)) = 1 := by
  simp [orientation,sign]

theorem oriented (e : Word I → Bool) (s : Word I) (ne : s ≠ zero I) :
    sign (orientation e s) * coefficient e s = |coefficient e s| := by
  by_cases h : coefficient e s < 0
  · simp [orientation,ne,sign,h,abs_of_neg h]
  · simp [orientation,ne,sign,h,abs_of_nonneg (le_of_not_gt h)]

theorem mass_bound (e : Word I → Bool) (read : Word I → Bool → Bool) :
    (∑ s ∈ univ.erase (zero I), oneMargin e s (read s)) ≤ mass e := by
  apply sum_le_sum
  intro s hs
  exact (le_abs_self _).trans (sq_le_sq.mp (one_square _ _ (mem_erase.mp hs).1 _))

theorem mass_attained (e : Word I → Bool) :
    (∑ s ∈ univ.erase (zero I), oneMargin e s (xor (orientation e s))) = mass e := by
  exact sum_congr rfl fun s hs => (signed_read _ _ _).trans (oriented _ _ (mem_erase.mp hs).1)

theorem inversion (e : Word I → Bool) (s : Word I) :
    (∑ x, coefficient e x * chi s x) = size I * sign (e s) := by
  have sym (x : Word I) : chi s x = chi x s := congrArg sign (label_swap _ _)
  simp only [coefficient,inner,Function.comp_apply,sum_mul]
  rw [sum_comm]
  simp only [sym,mul_assoc,← mul_sum,column,mul_ite,mul_zero,sum_ite_eq',mem_univ,ite_true]
  rw [mul_comm]

def dual (e : Word I → Bool) (x : Word I) := coefficient (orientation e) x - 1

/-- Duality interchanges the input and question axes. The missing constant
mask contributes the subtraction of one inside the dual function. -/
theorem mass_dual (e : Word I → Bool) :
    (∑ x, dual e x * sign (e x)) = mass e := by
  have core : (∑ x, coefficient (orientation e) x * sign (e x)) =
      ∑ s, sign (orientation e s) * coefficient e s := by
    simp only [coefficient,inner,Function.comp_apply,sum_mul,mul_sum]
    rw [sum_comm]
    apply sum_congr rfl
    intro s _
    apply sum_congr rfl
    intro x _
    rw [show chi x s = chi s x from congrArg sign (label_swap _ _)]
    ring
  have dc : coefficient e (zero I) = ∑ x, sign (e x) := by
    simp only [coefficient,inner,chi_zero,Function.comp_apply,mul_one]
  simp only [dual,sub_mul,one_mul,sum_sub_distrib,core]
  rw [← add_sum_erase _ _ (mem_univ (zero I)),orientation_zero,one_mul,dc,add_sub_cancel_left]
  exact sum_congr rfl fun _ hs => oriented _ _ (mem_erase.mp hs).1

theorem dual_energy (e : Word I → Bool) :
    (∑ x, dual e x ^ 2) = size I ^ 2 - size I := by
  have total := inversion (orientation e) (zero I)
  simp only [chi_zero,mul_one,orientation_zero] at total
  have eq (x : Word I) : dual e x ^ 2 =
      coefficient (orientation e) x ^ 2 - 2 * coefficient (orientation e) x + 1 := by
    unfold dual
    ring
  have squares : (∑ x, coefficient (orientation e) x ^ 2) = size I ^ 2 := energy _
  simp only [eq,sum_add_distrib,sum_sub_distrib,← mul_sum,total,squares,
    sum_const,card_univ,nsmul_eq_mul,mul_one]
  unfold size
  ring

def residual (e : Word I → Bool) (q : ℤ) (x : Word I) := dual e x - q * sign (e x)

/-- The residual is odd since the transform coefficients and q are even. -/
theorem residual_lower (e : Word I → Bool) (q : ℤ) (even : 2 ∣ q) (square : size I = q ^ 2)
    (x : Word I) : 1 ≤ residual e q x ^ 2 := by
  have div : 2 ∣ size I := by rw [square,sq]; exact dvd_mul_of_dvd_left even _
  have div' : 2 ∣ q * sign (e x) := dvd_mul_of_dvd_left even _
  have ne : residual e q x ≠ 0 := by
    rw [residual,dual,coefficient,chi,inner_correct]
    unfold size at div
    omega
  exact Int.add_one_le_iff.mpr (sq_pos_of_ne_zero ne)

theorem residual_energy (e : Word I → Bool) (q : ℤ) (square : size I = q ^ 2) :
    ∑ x, residual e q x ^ 2 =
      size I + 2 * q * ((size I - 1) * q - mass e) := by
  have row (x : Word I) : residual e q x ^ 2 =
      dual e x ^ 2 + size I - 2 * q * (dual e x * sign (e x)) := by
    rw [residual,square]
    cases e x <;> simp [sign] <;> ring
  simp only [row,sum_add_distrib,sum_sub_distrib,← mul_sum,mass_dual,dual_energy,
    sum_const,card_univ,nsmul_eq_mul]
  change size I ^ 2 - size I + size I * size I - _ = _
  rw [square]
  ring

theorem mean_max (e : Word I → Bool) (q : ℤ) (pos : 0 < q) (even : 2 ∣ q)
    (square : size I = q ^ 2) : mass e ≤ (size I - 1) * q := by
  have lower := sum_le_sum (s := univ) fun x _ => residual_lower e q even square x
  rw [sum_const,card_univ,nsmul_eq_mul,mul_one,residual_energy _ _ square] at lower
  have h : 0 ≤ 2 * q * ((size I - 1) * q - mass e) := by
    change size I ≤ _ at lower
    omega
  exact sub_nonneg.mp (nonneg_of_mul_nonneg_right h (by omega : 0 < 2 * q))

theorem residual_constant (e : Word I → Bool) (q : ℤ) (even : 2 ∣ q)
    (square : size I = q ^ 2) (best : mass e = (size I - 1) * q) :
    ∀ x, residual e q x = residual e q (zero I) := by
  have all (x : Word I) : residual e q x ^ 2 = 1 := by
    have eq : ∑ _ : Word I, (1 : ℤ) = ∑ x, residual e q x ^ 2 := by
      rw [sum_const,card_univ,nsmul_eq_mul,mul_one,residual_energy _ _ square,best]
      simp [size]
    exact ((sum_eq_sum_iff_of_le (fun y _ => residual_lower e q even square y)).mp eq
      x (mem_univ _)).symm
  have small (x : Word I) : residual e q x = 1 ∨ residual e q x = -1 :=
    sq_eq_sq_iff_eq_or_eq_neg.mp (by rw [all]; decide)
  have div : 4 ∣ size I := by rw [square]; exact pow_dvd_pow_of_dvd even 2
  intro x
  have modFour : 4 ∣ residual e q x - residual e q (zero I) := by
    have cg := coefficient_congruence (orientation e) div x
    unfold residual dual
    cases e x <;> cases e (zero I) <;> simp [sign] <;> omega
  have hx := small x
  have hz := small (zero I)
  omega

theorem mean_iff_flat (e : Word I → Bool) (q : ℤ) (pos : 0 < q) (even : 2 ∣ q)
    (square : size I = q ^ 2) : mass e = (size I - 1) * q ↔ Flat e := by
  constructor
  · intro best
    let b := residual e q (zero I) + 1
    have eq (x : Word I) : coefficient (orientation e) x = q * sign (e x) + b := by
      have h := residual_constant e q even square best x
      unfold b
      unfold residual dual at *
      omega
    have div : 4 ∣ size I := by rw [square]; exact pow_dvd_pow_of_dvd even 2
    apply flat_of_nonzero _ div
    intro s ne
    have cancel : (∑ x, chi s x) = 0 := by
      simp_rw [show ∀ x, chi s x = chi x s from fun _ => congrArg sign (label_swap _ _)]
      exact character_sum s ne
    have inv := inversion (orientation e) s
    simp only [eq,add_mul,mul_assoc,sum_add_distrib,← mul_sum,cancel,mul_zero,add_zero] at inv
    have factor : coefficient e s = q * sign (orientation e s) := by
      apply mul_left_cancel₀ pos.ne'
      rw [← mul_assoc,← sq,← square]
      exact inv
    rw [factor,mul_pow,sign_square,mul_one,square]
  · intro h
    have eq (s : Word I) : |coefficient e s| = q :=
      (abs_eq pos.le).mpr (sq_eq_sq_iff_eq_or_eq_neg.mp ((h s).trans square))
    have card := card_erase_add_one (mem_univ (zero I))
    rw [card_univ] at card
    simp only [mass,eq,sum_const,nsmul_eq_mul]
    exact congrArg (· * q) (by unfold size; omega)

/-- Mean and worst-question accuracy have identical optimal encoders. -/
theorem average_iff_worst [Nonempty I] (e : Word (I ⊕ I) → Bool) :
    mass e = (size (I ⊕ I) - 1) * size I ↔ Guarantees e (size I) :=
  (mean_iff_flat _ _ size_pos even_size size_blocks).trans
    ((flat_iff _).trans (optimal_iff_half _).symm)

/-- Every decoder's total margin obeys the sharp bound, and the explicit
paired summary and its signed reads reach it. -/
theorem average_optimal [Nonempty I] :
    (∀ (e : Word (I ⊕ I) → Bool) (read : Word (I ⊕ I) → Bool → Bool),
      (∑ s ∈ univ.erase (zero (I ⊕ I)), oneMargin e s (read s)) ≤
        (size (I ⊕ I) - 1) * size I) ∧
    (∑ s ∈ univ.erase (zero (I ⊕ I)), oneMargin summary s (xor (summary s))) =
        (size (I ⊕ I) - 1) * size I := by
  refine ⟨fun e read => (mass_bound e read).trans (mean_max _ _ size_pos even_size size_blocks),?_⟩
  simp only [summary_attains,sum_const,nsmul_eq_mul]
  have h := card_erase_add_one (mem_univ (zero (I ⊕ I)))
  rw [card_univ] at h
  exact congrArg (· * size I) (by unfold size; omega)

end Neo.Geometry.Parity
