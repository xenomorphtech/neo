module

public import Neo.Geometry.OneBit
import Mathlib.Tactic.Ring

/-!
# Optimal one-bit summaries and the geometry of translations

Flatness is checked on the entire parity basis. The prediction guarantee
only concerns nonempty masks. Integrality closes the gap between the two.
-/

@[expose] public section

namespace Neo.Geometry.Parity
open Finset Interactions

variable {I : Type} [Fintype I] [DecidableEq I]

def coefficient (e : Word I → Bool) (s : Word I) := inner (sign ∘ e) (chi s)

def autocorrelation (e : Word I → Bool) (a : Word I) :=
  inner (sign ∘ e) (sign ∘ (e ∘ plus a))

def Flat (e : Word I → Bool) : Prop := ∀ s, coefficient e s ^ 2 = size I

def HalfChanges (e : Word I → Bool) : Prop :=
  ∀ a, a ≠ zero I → 2 * correct e (e ∘ plus a) = Fintype.card (Word I)

def Guarantees (e : Word I → Bool) (q : ℤ) : Prop :=
  ∃ read : Word I → Bool → Bool, ∀ s, s ≠ zero I → q ≤ oneMargin e s (read s)

theorem chi_add (s a x : Word I) : chi s (plus a x) = chi s a * chi s x := by
  simp only [chi,Function.comp_apply,label_swap s _,label_plus,sign_xor]

theorem chi_zero (a : Word I) : chi (zero I) a = 1 := by simp [chi,label_zero,sign]

theorem character_sum (a : Word I) (ne : a ≠ zero I) : ∑ s, chi s a = 0 := by
  have eq := column (zero I) a
  have one (s : Word I) : chi s (zero I) = 1 := by
    simp [chi,label_swap _ (zero I),label_zero,sign]
  simpa only [one,one_mul,ite_eq_right (Ne.symm ne)] using eq

theorem shift_coefficient (e : Word I → Bool) (s a : Word I) :
    coefficient (e ∘ plus a) s = chi s a * coefficient e s := by
  have invol : Function.Involutive (plus a) := Stability.shift_twice a
  unfold coefficient inner
  rw [← Equiv.sum_comp invol.toPerm,mul_sum]
  apply sum_congr rfl
  intro x _
  change sign (e (plus a (plus a x))) * chi s (plus a x) = _
  rw [invol x,chi_add]
  simp only [Function.comp_apply]
  ring

theorem energy_to_shifts (e : Word I → Bool) (a : Word I) :
    (∑ s, coefficient e s ^ 2 * chi s a) = size I * autocorrelation e a := by
  rw [autocorrelation,← parseval]
  apply sum_congr rfl
  intro s _
  change coefficient e s ^ 2 * chi s a = coefficient e s * coefficient (e ∘ plus a) s
  rw [shift_coefficient]
  ring

theorem shifts_to_energy (e : Word I → Bool) (s : Word I) :
    (∑ a, autocorrelation e a * chi s a) = coefficient e s ^ 2 := by
  calc
    _ = ∑ x, sign (e x) * coefficient (e ∘ plus x) s := by
      simp only [autocorrelation,coefficient,inner,Function.comp_apply,sum_mul,mul_sum]
      rw [sum_comm]
      refine sum_congr rfl fun x _ => sum_congr rfl fun a _ => ?_
      have eq : plus a x = plus x a := funext fun _ => Bool.xor_comm _ _
      rw [eq,mul_assoc]
    _ = _ := by
      simp only [shift_coefficient,← mul_assoc,← sum_mul,sq]
      rfl

theorem at_zero (e : Word I → Bool) : autocorrelation e (zero I) = size I := by
  have eq : plus (zero I) = id := by funext x i; simp [plus,zero]
  rw [autocorrelation,eq,Function.comp_id]
  exact inner_self _

theorem half_iff (e : Word I → Bool) :
    HalfChanges e ↔ ∀ a, a ≠ zero I → autocorrelation e a = 0 := by
  unfold HalfChanges autocorrelation
  simp only [inner_correct]
  exact forall_congr' fun _ => imp_congr_right fun _ => by omega

theorem flat_iff (e : Word I → Bool) : Flat e ↔ HalfChanges e := by
  rw [half_iff]
  constructor
  · intro h a ne
    have eq := energy_to_shifts e a
    simp_rw [show ∀ s, coefficient e s ^ 2 = size I from h] at eq
    simp only [← mul_sum,character_sum _ ne,mul_zero] at eq
    exact (mul_eq_zero.mp eq.symm).resolve_left size_pos.ne'
  · intro h s
    rw [← shifts_to_energy,← add_sum_erase _ _ (mem_univ (zero I)),at_zero]
    have chi0 : chi s (zero I) = 1 := by simp [chi,label_swap _ (zero I),label_zero,sign]
    have vanish : (∑ a ∈ univ.erase (zero I), autocorrelation e a * chi s a) = 0 :=
      sum_eq_zero fun a ha => by rw [h _ (mem_erase.mp ha).1,zero_mul]
    rw [vanish,chi0,mul_one,add_zero]

/-- Mismatches in the two directions have equal multiplicity. -/
theorem shift_congruence (e : Word I → Bool) (a : Word I) :
    ∃ m : ℤ, autocorrelation e a = size I - 4 * m := by
  let n (b : Bool) := (b.toNat : ℤ)
  have eq (b c : Bool) :
      sign b * sign c = 1 + 2 * n b - 2 * n c - 4 * n (b && !c) := by
    cases b <;> cases c <;> decide
  refine ⟨∑ x, n (e x && !e (plus a x)),?_⟩
  have invol : Function.Involutive (plus a) := Stability.shift_twice a
  have perm : ∑ x, n (e (plus a x)) = ∑ x, n (e x) :=
    Equiv.sum_comp invol.toPerm (fun x => n (e x))
  simp only [autocorrelation,inner,Function.comp_apply,eq,sum_sub_distrib,sum_add_distrib,
    sum_const,card_univ,nsmul_eq_mul,mul_one,← mul_sum,perm,size]
  ring

/-- An energy lower bound on nonconstant masks forces each nontrivial
translation's correlation into a short interval. -/
theorem shift_interval (e : Word I → Bool) (δ : ℤ) (hd : 0 ≤ δ)
    (large : ∀ s, s ≠ zero I → size I - δ ≤ coefficient e s ^ 2)
    (a : Word I) (ne : a ≠ zero I) :
    -δ - 2 ≤ autocorrelation e a ∧ autocorrelation e a ≤ δ := by
  let v (s : Word I) := coefficient e s ^ 2 - (size I - δ)
  let U := (univ : Finset (Word I)).erase (zero I)
  have total : v (zero I) + ∑ s ∈ U, v s = size I * δ := by
    unfold U
    rw [add_sum_erase _ _ (mem_univ _)]
    unfold v coefficient
    rw [sum_sub_distrib,energy,sum_const,card_univ,nsmul_eq_mul,sq]
    unfold size
    ring
  have scaled : v (zero I) + ∑ s ∈ U, v s * chi s a = size I * autocorrelation e a := by
    rw [← energy_to_shifts]
    have eq : (∑ s, v s * chi s a) = ∑ s, coefficient e s ^ 2 * chi s a := by
      simp only [v,sub_mul,sum_sub_distrib,← mul_sum,character_sum _ ne,mul_zero,sub_zero]
    rw [← eq,← add_sum_erase _ _ (mem_univ (zero I)),chi_zero,mul_one]
  have range (s : Word I) (hs : s ∈ U) :
      -v s ≤ v s * chi s a ∧ v s * chi s a ≤ v s := by
    have pos : 0 ≤ v s := sub_nonneg.mpr (large _ (mem_erase.mp hs).1)
    cases h : label s a <;> simp [chi,h,sign] <;> omega
  have above := sum_le_sum (fun s hs => (range s hs).2)
  have below := sum_le_sum (fun s hs => (range s hs).1)
  rw [sum_neg_distrib] at below
  have mass : -size I ≤ v (zero I) := by
    have := sq_nonneg (coefficient e (zero I))
    unfold v
    omega
  constructor <;> apply (mul_le_mul_iff_right₀ (size_pos (I := I))).mp
  · rw [mul_sub,mul_neg]
    omega
  · omega

theorem flat_of_nonzero (e : Word I → Bool) (div : 4 ∣ size I)
    (large : ∀ s, s ≠ zero I → size I ≤ coefficient e s ^ 2) : Flat e := by
  rw [flat_iff,half_iff]
  intro a ne
  have h := shift_interval e 0 le_rfl (by simpa using large) a ne
  obtain ⟨m,eq⟩ := shift_congruence e a
  omega

theorem guarantee_iff_flat (e : Word I → Bool) (q : ℤ)
    (pos : 0 < q) (square : size I = q ^ 2) (div : 4 ∣ size I) :
    Guarantees e q ↔ Flat e := by
  constructor
  · rintro ⟨read,h⟩
    apply flat_of_nonzero _ div
    intro s hs
    rw [square]
    exact (pow_le_pow_left₀ pos.le (h s hs) 2).trans (one_square e s hs (read s))
  · intro h
    have row (s : Word I) : ∃ b, oneMargin e s (xor b) = q := by
      rcases sq_eq_sq_iff_eq_or_eq_neg.mp ((h s).trans square) with hp | hn
      · refine ⟨false,?_⟩
        rw [signed_read]
        exact (one_mul (coefficient e s)).trans hp
      · refine ⟨true,?_⟩
        rw [signed_read]
        change -1 * coefficient e s = q
        rw [hn]
        ring
    choose b hb using row
    exact ⟨fun s => xor (b s),fun s _ => (hb s).ge⟩

theorem imbalance (e : Word I → Bool) (flat : Flat e) :
    (2 * ((univ.filter fun x => e x = false).card : ℤ) - size I) ^ 2 = size I := by
  have h := flat (zero I)
  rw [coefficient,chi,inner_correct] at h
  rw [card_filter]
  simpa only [correct,label_zero,hit,size] using! h

theorem paired_geometry : HalfChanges (summary (I := I)) := by
  rw [← flat_iff]
  intro s
  rw [coefficient,summary_correlations,mul_pow,sign_square,one_mul,size_blocks]

theorem even_size [Nonempty I] : 2 ∣ size I := by
  rw [size]
  unfold Word
  rw [Fintype.card_fun,Fintype.card_bool]
  exact Int.ofNat_dvd.mpr (Nat.pow_dvd_pow 2 (Fintype.card_pos (α := I)))

/-- The criterion in paired dimensions has no arithmetic side conditions. -/
theorem optimal_iff_half [Nonempty I] (e : Word (I ⊕ I) → Bool) :
    Guarantees e (size I) ↔ HalfChanges e := by
  have div : 4 ∣ size (I ⊕ I) := by
    rw [size_blocks]
    exact pow_dvd_pow_of_dvd (even_size (I := I)) 2
  exact (guarantee_iff_flat _ _ size_pos size_blocks div).trans (flat_iff _)

def Balanced (e : Word I → Bool) : Prop :=
  2 * (univ.filter fun x => e x = false).card = Fintype.card (Word I)

theorem constant_coefficient (e : Word I → Bool) :
    coefficient e (zero I) = 2 * ((univ.filter fun x => e x = false).card : ℤ) - size I := by
  rw [coefficient,chi,inner_correct,card_filter]
  simp only [correct,label_zero,hit,size]

theorem balanced_zero (e : Word I → Bool) (h : Balanced e) :
    coefficient e (zero I) = 0 := by
  rw [constant_coefficient,size]
  unfold Balanced at h
  omega

theorem coefficient_congruence (e : Word I → Bool) (div : 4 ∣ size I) (s : Word I) :
    4 ∣ coefficient e s - coefficient e (zero I) := by
  by_cases ne : s = zero I
  · simp [ne]
  let n (x : Word I) : ℤ := (e x && label s x).toNat
  have point (x : Word I) : sign (e x) * chi s x =
      sign (e x) * chi (zero I) x + chi s x * chi (zero I) x - 1 + 4 * n x := by
    simp only [chi,label_zero,Function.comp_apply,n]
    cases e x <;> cases label s x <;> decide
  have eq : coefficient e s = coefficient e (zero I) + inner (chi s) (chi (zero I)) -
      size I + 4 * ∑ x, n x := by
    simp only [coefficient,inner,Function.comp_apply,point,sum_add_distrib,sum_sub_distrib,
      sum_const,card_univ,nsmul_eq_mul,mul_one,mul_sum,size]
  rw [eq,orthogonal,ite_eq_right ne]
  omega

theorem balanced_multiple (e : Word I → Bool) (h : Balanced e) (div : 4 ∣ size I)
    (s : Word I) : 4 ∣ coefficient e s := by
  simpa [balanced_zero _ h] using coefficient_congruence e div s

theorem gap_of_congruence (e : Word I → Bool) (bad : ¬Flat e)
    (dc : 4 ∣ coefficient e (zero I)) (q : ℤ)
    (pos : 0 < q) (square : size I = q ^ 2) (multiple : 4 ∣ q) :
    ∃ s, s ≠ zero I ∧ ∀ read, oneMargin e s read ≤ q - 4 := by
  have div : 4 ∣ size I := by rw [square,sq]; exact dvd_mul_of_dvd_left multiple _
  have low : ∃ s, s ≠ zero I ∧ coefficient e s ^ 2 < size I := by
    by_contra! high
    exact bad (flat_of_nonzero e div high)
  obtain ⟨s,ne,small⟩ := low
  have step := coefficient_congruence e div s
  rw [square] at small
  have left : -q < coefficient e s := by
    by_contra! bad
    have le := pow_le_pow_left₀ pos.le (show q ≤ -coefficient e s by omega) 2
    rw [neg_sq] at le
    exact small.not_ge le
  have right : coefficient e s < q := by
    by_contra! bad
    exact small.not_ge (pow_le_pow_left₀ pos.le bad 2)
  refine ⟨s,ne,fun read => ?_⟩
  have le : oneMargin e s read ^ 2 ≤ coefficient e s ^ 2 := one_square _ _ ne _
  by_contra! bad
  have abslt : |coefficient e s| < oneMargin e s read := abs_lt.mpr ⟨by omega,by omega⟩
  have strict := pow_lt_pow_left₀ abslt (abs_nonneg _) (by decide : 2 ≠ 0)
  rw [sq_abs] at strict
  exact strict.not_ge le

/-- In dimension 2d with d ≥ 2, a balanced summary loses at least four
units of margin on some fixed question, for every decoder. -/
theorem balanced_gap (e : Word I → Bool) (h : Balanced e) (q : ℤ)
    (pos : 0 < q) (square : size I = q ^ 2) (multiple : 4 ∣ q) :
    ∃ s, s ≠ zero I ∧ ∀ read, oneMargin e s read ≤ q - 4 := by
  have ne : ¬ Flat e := by
    intro flat
    have eq := flat (zero I)
    rw [balanced_zero _ h,zero_pow (by decide : 2 ≠ 0)] at eq
    exact size_pos.ne eq
  exact gap_of_congruence e ne (by rw [balanced_zero _ h]; exact dvd_zero _) q pos square multiple

theorem four_bit_obstruction (e : Word (Fin 4) → Bool) (h : Balanced e) :
    ∃ s, s ≠ zero (Fin 4) ∧ ∀ read, 2 * correct (label s) (read ∘ e) ≤ 16 := by
  have eq : size (Fin 4) = 16 := by simp [size,Word]
  obtain ⟨s,ne,bad⟩ := balanced_gap e h 4 (by decide) eq (by decide)
  refine ⟨s,ne,fun read => ?_⟩
  have le := bad read
  rw [oneMargin,eq] at le
  omega

end Neo.Geometry.Parity
