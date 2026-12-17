module

public import Neo.Geometry.TrialThreshold
import Mathlib.Tactic.Ring

/-!
# From queried labels to the exact statistical experiment

Each independent observation starts with two uniformly sampled vertices.
Only the agreement flag reaches the test. We count every finite tuple and
prove the reduction to the integer likelihoods in TrialBounds.
-/

@[expose] public section

namespace Neo.Geometry.Trials
open Finset Parity

variable {X I : Type} [Fintype X] [Fintype I] [DecidableEq I]

def flags (f : X → Bool) {n : ℕ} (xs : Fin n → X) : Record n := f ∘ xs

theorem transcript_count (f : X → Bool) {n : ℕ} (t : Record n) :
    Joint.count (flags f) t = ∏ i, Joint.count f (t i) := by
  let equiv : {xs : Fin n → X // flags f xs = t} ≃ (∀ i, {x : X // f x = t i}) :=
    (Equiv.subtypeEquivRight (q := fun xs : Fin n → X => ∀ i, f (xs i) = t i)
      (fun _ => funext_iff)).trans (Equiv.subtypePiEquivPi (β := fun _ : Fin n => X)
        (p := fun i x => f x = t i))
  rw [Joint.count,Fintype.card_congr equiv,Fintype.card_pi]
  rfl

theorem transcript_weight (f : X → Bool) (D : ℤ)
    (law : 2 * (Joint.count f true : ℤ) = Fintype.card X + D) {n : ℕ} (t : Record n) :
    weight (Fintype.card X) D t = 2 ^ n * (Joint.count (flags f) t : ℤ) := by
  have total := Joint.count_sum f
  rw [Fintype.sum_bool] at total
  have point (b : Bool) : (Fintype.card X : ℤ) + D * vote b = 2 * (Joint.count f b : ℤ) := by
    cases b <;> simp only [vote,ite_true,Bool.false_eq_true,ite_false,mul_neg,mul_one] <;> omega
  simp only [weight,point,prod_mul_distrib,prod_const,card_univ,Fintype.card_fin,
    transcript_count,Nat.cast_prod]

def observedErrors (f : X → Bool) (target : Bool) {n : ℕ} (test : Record n → Bool) : ℤ :=
  ∑ xs : Fin n → X, if test (flags f xs) = target then 0 else 1

theorem error_reduction (f : X → Bool) (D : ℤ)
    (law : 2 * (Joint.count f true : ℤ) = Fintype.card X + D)
    (target : Bool) {n : ℕ} (test : Record n → Bool) :
    errors (Fintype.card X) D target test = 2 ^ n * observedErrors f target test := by
  rw [errors,observedErrors,← Fintype.sum_fiberwise (flags f (n := n)),mul_sum]
  refine sum_congr rfl fun t _ => ?_
  rw [transcript_weight f D law]
  have ht (xs : {xs : Fin n → X // flags f xs = t}) : flags f xs.val = t := xs.property
  simp only [ht,sum_const,card_univ,nsmul_eq_mul,Joint.count,mul_assoc]

def flag (e : Word I → Bool) (a : Word I) (xy : Word I × Word I) :=
  decide (direction e a xy.1 = direction e a xy.2)

theorem flag_count (e : Word I → Bool) (a : Word I) :
    Joint.count (flag e a) true = agreementsAt e a := by
  rw [Joint.count,Fintype.card_subtype,card_filter,Fintype.sum_prod_type]
  simp [agreementsAt,flag,Interactions.hit]

theorem pair_size : (Fintype.card (Word I × Word I) : ℤ) = size I ^ 2 := by
  rw [Fintype.card_prod,Nat.cast_mul,sq]
  rfl

def observedReliable (f g : X → Bool) {n : ℕ} (test : Record n → Bool) : Prop :=
  2 * (observedErrors f false test + observedErrors g true test) ≤
    (Fintype.card (Fin n → X) : ℤ)

theorem observed_iff (f g : X → Bool) (D : ℤ)
    (fair : 2 * (Joint.count f true : ℤ) = Fintype.card X)
    (law : 2 * (Joint.count g true : ℤ) = Fintype.card X + D)
    {n : ℕ} (test : Record n → Bool) :
    observedReliable f g test ↔ Reliable (Fintype.card X) D test := by
  rw [Reliable,error_reduction f 0 (by simpa using fair),error_reduction g D law,
    ← mul_add,mul_left_comm 2,mul_pow,mul_le_mul_iff_right₀ (by exact pow_pos (by decide) n)]
  rw [observedReliable,Fintype.card_pi_const,Nat.cast_pow]

/-- Uniform independent pairs with a fixed nonzero shift, for any choice
of optimal reference and any location of the single changed entry. -/
theorem probe_law (e : Word I → Bool) (h : Flat e) (z a : Word I) (ne : a ≠ zero I)
    {n : ℕ} (test : Record n → Bool) :
    observedReliable (flag e a) (flag (Interactions.flip z e) a) test ↔
      Reliable (size I ^ 2) 16 test := by
  rw [← pair_size]
  apply observed_iff
  · rw [flag_count,pair_size]
    have eq := agreement_identity e a
    rw [(half_iff _).mp ((flat_iff _).mp h) _ ne,zero_pow (by decide : 2 ≠ 0)] at eq
    omega
  · rw [flag_count,pair_size]
    exact changed_probe e h z a ne

/-- One test works simultaneously for every possible defect location.
The test does not receive the location, sampled vertices or individual labels. -/
theorem four_bit_cutoff (e : Word (Fin 4) → Bool) (h : Flat e)
    (a : Word (Fin 4)) (ne : a ≠ zero (Fin 4)) (n : ℕ) :
    (∃ test : Record n → Bool, ∀ z,
      observedReliable (flag e a) (flag (Interactions.flip z e) a) test) ↔ 465 ≤ n := by
  have eq : size (Fin 4) ^ 2 = 256 := by simp [size,Word]
  rw [← sixteen_threshold]
  constructor
  · rintro ⟨test,works⟩
    refine ⟨test,?_⟩
    have bound := (probe_law e h (zero _) a ne test).mp (works _)
    rwa [eq] at bound
  · rintro ⟨test,works⟩
    exact ⟨test,fun z => (probe_law e h z a ne test).mpr (by rw [eq]; exact works)⟩

end Neo.Geometry.Trials
