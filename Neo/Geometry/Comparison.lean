module

public import Neo.Geometry.Experiment

/-!
# Matched comparisons under one prior

Choose a reference or its single-entry perturbation with equal probability.
The perturbation location is uniform. Compare three kinds of record at
the very same success criterion.
-/

@[expose] public section

namespace Neo.Geometry.Testing
open Finset Interactions Parity Trials

variable {X : Type} [Fintype X] [DecidableEq X]

/-- Sum of errors over the two hypotheses and all possible locations.
A true prediction reports that a change occurred. -/
def chosenErrors (f : X → Bool) (t : Tree X) : ℕ :=
  ∑ x, (hit (t.run f) true + hit (t.run (Interactions.flip x f)) false)

theorem clean_count (f : X → Bool) (t : Tree X) (h : t.run f = false) :
    chosenErrors f t + (detected f t).card = Fintype.card X := by
  rw [chosenErrors,detected,card_filter,← sum_add_distrib]
  have row (b : Bool) : hit (t.run f) true + hit b false +
      (if b ≠ t.run f then 1 else 0) = 1 := by rw [h]; cases b <;> decide
  simp only [row,sum_const,card_univ,nsmul_eq_mul,mul_one,Nat.cast_id]

theorem chosen_iff (f : X → Bool) (k : ℕ) :
    (∃ t : Tree X, (∀ g, t.cost g ≤ k) ∧ 2 * chosenErrors f t ≤ Fintype.card X) ↔
      Fintype.card X ≤ 2 * k := by
  constructor
  · rintro ⟨t,budget,good⟩
    cases h : t.run f with
    | true =>
      have lower : Fintype.card X ≤ chosenErrors f t := by
        rw [chosenErrors,sum_add_distrib,h]
        simp [hit]
      omega
    | false =>
      have eq := clean_count f t h
      have le := (detected_le f t).trans ((min_le_left _ _).trans (budget f))
      omega
  · intro enough
    obtain ⟨t,clean,budget,eq⟩ := detected_attained f k
    exact ⟨t,budget,by have := clean_count f t clean; omega⟩

def Passive (f : X → Bool) (k : ℕ) : Prop :=
  ∃ test : (Fin k → X) → (Fin k → Bool) → Bool,
    2 * (∑ x, Sampling.errors f (Interactions.flip x f) test) ≤
      Fintype.card X * Fintype.card X ^ k

theorem passive_iff [Nonempty X] (f : X → Bool) (k : ℕ) :
    Passive f k ↔ 2 * (Fintype.card X - 1) ^ k ≤ Fintype.card X ^ k := by
  have pos : 0 < Fintype.card X := Fintype.card_pos
  constructor
  · rintro ⟨test,good⟩
    have bound (x : X) : (Fintype.card X - 1) ^ k ≤
        Sampling.errors f (Interactions.flip x f) test := by
      rw [← single_common f x]
      exact (Sampling.optimal _ _ _).2 _
    have lower := sum_le_sum (s := univ) fun x _ => bound x
    rw [sum_const,card_univ,nsmul_eq_mul] at lower
    have le := (Nat.mul_le_mul_left 2 lower).trans good
    rw [Nat.mul_left_comm] at le
    exact (mul_le_mul_iff_right₀ pos).mp le
  · intro h
    refine ⟨Sampling.detect f,?_⟩
    have eq (x : X) : Sampling.errors f (Interactions.flip x f) (Sampling.detect f (k := k)) =
        (Fintype.card X - 1) ^ k := by
      rw [(Sampling.optimal _ _ _).1,single_common]
    rw [sum_const_nat (fun x _ => eq x),card_univ,Nat.mul_left_comm]
    exact Nat.mul_le_mul_left _ h

theorem miss_mono (N : ℕ) {k l : ℕ} (le : k ≤ l)
    (small : 2 * (N - 1) ^ k ≤ N ^ k) : 2 * (N - 1) ^ l ≤ N ^ l := by
  induction le with
  | refl => exact small
  | step _ ih =>
    rw [pow_succ,pow_succ,← mul_assoc]
    exact Nat.mul_le_mul ih (Nat.sub_le _ _)

variable {I : Type} [Fintype I] [DecidableEq I]

def OnlyFlags (e : Word I → Bool) (a : Word I) (n : ℕ) : Prop :=
  ∃ test : Record n → Bool,
    2 * (∑ z, (observedErrors (flag e a) false test +
      observedErrors (flag (Interactions.flip z e) a) true test)) ≤
      size I * (Fintype.card (Fin n → Word I × Word I) : ℤ)

theorem flags_iff (e : Word I → Bool) (h : Flat e) (a : Word I) (ne : a ≠ zero I) (n : ℕ) :
    OnlyFlags e a n ↔ ∃ test : Record n → Bool, Reliable (size I ^ 2) 16 test := by
  unfold OnlyFlags
  apply exists_congr
  intro test
  let loss (z : Word I) := observedErrors (flag (Interactions.flip z e) a) true test
  have eq (z : Word I) : errors (Fintype.card (Word I × Word I)) 16 true test =
      2 ^ n * loss z := by
    apply error_reduction
    rw [flag_count,pair_size]
    exact changed_probe e h z a ne
  have same (z : Word I) : loss z = loss (zero I) :=
    mul_left_cancel₀ (pow_pos (by decide : (0 : ℤ) < 2) n).ne' ((eq z).symm.trans (eq _))
  change 2 * (∑ z, (observedErrors (flag e a) false test + loss z)) ≤ _ ↔ _
  simp only [same,sum_const,card_univ,nsmul_eq_mul]
  rw [mul_left_comm 2]
  apply (mul_le_mul_iff_right₀ (size_pos (I := I))).trans
  exact probe_law _ h (zero I) _ ne _

/-- Three exact 75% success thresholds on four-bit inputs. -/
theorem matched_cutoffs (e : Word (Fin 4) → Bool) (h : Flat e)
    (a : Word (Fin 4)) (ne : a ≠ zero (Fin 4)) (k : ℕ) :
    ((∃ t : Tree (Word (Fin 4)), (∀ g, t.cost g ≤ k) ∧ 2 * chosenErrors e t ≤ 16) ↔ 8 ≤ k) ∧
    (Passive e k ↔ 11 ≤ k) ∧ (OnlyFlags e a k ↔ 465 ≤ k) := by
  have card : Fintype.card (Word (Fin 4)) = 16 := by simp [Word]
  have eq : size (Fin 4) ^ 2 = 256 := by rw [size,card]; decide
  refine ⟨?_,?_,?_⟩
  · have bound := chosen_iff e k
    rw [card] at bound
    rw [bound]
    omega
  · rw [passive_iff,card]
    constructor
    · intro good
      by_contra! few
      have bad := miss_mono _ (show k ≤ 10 by omega) good
      contradiction
    · intro enough
      exact miss_mono 16 enough (by decide)
  · rw [flags_iff _ h _ ne,eq]
    exact sixteen_threshold _

end Neo.Geometry.Testing
