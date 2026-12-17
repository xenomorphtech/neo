module

public import Neo.Geometry.TrialBounds
import Mathlib.Tactic.Ring

/-!
# The exact threshold for sixteen states

Sufficient statistics reduce the comparison of all Boolean transcript
tests to a sum of n + 1 integer terms. Only the last two numerical
comparisons use kernel computation.
-/

@[expose] public section

namespace Neo.Geometry.Trials
open Finset Parity

def overlap (W D : ℤ) (n : ℕ) :=
  ∑ t : Record n, min (weight W 0 t) (weight W D t)

def likelihood (W D : ℤ) {n : ℕ} (t : Record n) := decide (weight W 0 t ≤ weight W D t)

theorem likelihood_iff (W D : ℤ) (n : ℕ) :
    (∃ test : Record n → Bool, Reliable W D test) ↔ 2 * overlap W D n ≤ (2 * W) ^ n := by
  constructor
  · rintro ⟨test,h⟩
    apply le_trans _ h
    apply mul_le_mul_of_nonneg_left _ (by decide)
    rw [errors,errors,← sum_add_distrib]
    apply sum_le_sum
    intro t _
    cases test t <;> simp
  · intro h
    refine ⟨likelihood W D,?_⟩
    unfold Reliable errors
    rw [← sum_add_distrib]
    apply le_trans _ h
    apply mul_le_mul_of_nonneg_left _ (by decide)
    apply sum_le_sum
    intro t _
    by_cases he : weight W 0 t ≤ weight W D t
    · simp [likelihood,he]
    · simp [likelihood,he,min_eq_right (le_of_not_ge he)]

def skip {n : ℕ} (test : Record n → Bool) (t : Record (n + 1)) := test (fun i => t i.succ)

theorem skip_errors (W D : ℤ) (target : Bool) {n : ℕ} (test : Record n → Bool) :
    errors W D target (skip test) = 2 * W * errors W D target test := by
  let p := Fin.consEquiv (fun _ : Fin (n + 1) => Bool)
  rw [errors,errors,← Equiv.sum_comp p,Fintype.sum_prod_type,sum_comm,mul_sum]
  refine sum_congr rfl fun t _ => ?_
  rw [Fintype.sum_bool]
  by_cases h : test t = target <;> simp [skip,weight,Fin.prod_univ_succ,p,vote,h]
  ring

theorem reliable_mono (W D : ℤ) (pos : 0 < W) {m n : ℕ} (le : m ≤ n)
    (h : ∃ test : Record m → Bool, Reliable W D test) :
    ∃ test : Record n → Bool, Reliable W D test := by
  induction le with
  | refl => exact h
  | step _ ih =>
    obtain ⟨test,good⟩ := ih
    refine ⟨skip test,?_⟩
    rw [Reliable,skip_errors,skip_errors,← mul_add,mul_left_comm 2,pow_succ']
    exact mul_le_mul_of_nonneg_left good (by omega)

theorem weight_by_count (W D : ℤ) {n : ℕ} (t : Record n) :
    weight W D t = (W + D) ^ (support t).card * (W - D) ^ (n - (support t).card) := by
  have step (i : Fin n) :
      W + D * vote (t i) = if t i then W + D else W - D := by
    cases t i <;> simp [vote,sub_eq_add_neg]
  simp only [weight,step,prod_ite,prod_const]
  have neg : (univ.filter fun i => ¬t i = true).card = n - (support t).card := by
    have pair := card_filter_add_card_filter_not (s := univ) (fun i => t i = true)
    rw [card_univ,Fintype.card_fin] at pair
    unfold support
    omega
  rw [neg]
  rfl

theorem binomial (W D : ℤ) (n : ℕ) :
    overlap W D n = ∑ i ∈ range (n+1), (n.choose i : ℤ) *
      min (W ^ n) ((W + D) ^ i * (W - D) ^ (n-i)) := by
  have maps (t : Record n) (_ : t ∈ univ) : (support t).card ∈ range (n+1) := by
    rw [mem_range,Nat.lt_succ_iff]
    simpa using (card_le_univ (support t))
  rw [overlap,← sum_fiberwise_of_maps_to maps]
  refine sum_congr rfl fun i _ => ?_
  have eq : (univ.filter fun t : Record n => (support t).card = i).card = n.choose i := by
    rw [layer_card,Fintype.card_fin]
  rw [← eq,← nsmul_eq_mul,← sum_const]
  apply sum_congr rfl
  intro t ht
  have h0 : weight W 0 t = W ^ n := by simp [weight]
  rw [h0,weight_by_count,(mem_filter.mp ht).2]

/-- Evaluate binomial coefficients via factorials. This avoids the binary
recursion of Pascal's rule in the kernel. -/
def riskPrefix (n : ℕ) : ℕ → ℕ
  | 0 => 0
  | k+1 => riskPrefix n k + n.factorial / (k.factorial * (n-k).factorial) *
      min (256^n) (272^k * 240^(n-k))

theorem riskPrefix_eq (n k : ℕ) (le : k ≤ n + 1) :
    riskPrefix n k = ∑ j ∈ range k, n.choose j * min (256^n) (272^j * 240^(n-j)) := by
  induction k with
  | zero => simp [riskPrefix]
  | succ k ih =>
    rw [riskPrefix,ih (by omega),sum_range_succ,Nat.choose_eq_factorial_div_factorial (by omega)]

theorem sixteen_iff (n : ℕ) :
    (∃ test : Record n → Bool, Reliable 256 16 test) ↔ 2 * riskPrefix n (n+1) ≤ 512^n := by
  rw [likelihood_iff,binomial,riskPrefix_eq _ _ le_rfl,← Int.ofNat_le]
  simp only [Nat.cast_sum,Nat.cast_mul,Nat.cast_pow,Nat.cast_ofNat,Nat.cast_min]
  rfl

set_option maxRecDepth 30000 in
set_option maxHeartbeats 8000000 in
theorem sixteen_boundary :
    512^464 < 2 * riskPrefix 464 465 ∧ 2 * riskPrefix 465 466 ≤ 512^465 := by
  decide +kernel

set_option maxRecDepth 30000 in
set_option exponentiation.threshold 512 in
theorem sixteen_threshold (n : ℕ) :
    (∃ test : Record n → Bool, Reliable 256 16 test) ↔ 465 ≤ n := by
  constructor
  · intro h
    by_contra! small
    have bad := reliable_mono _ _ (by decide : (0:ℤ) < 256) (show n ≤ 464 by omega) h
    exact sixteen_boundary.1.not_ge ((sixteen_iff 464).mp bad)
  · intro h
    exact reliable_mono _ _ (by decide) h ((sixteen_iff _).mpr sixteen_boundary.2)

end Neo.Geometry.Trials
