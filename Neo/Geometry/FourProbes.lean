module

public import Neo.Geometry.SameLaw
import Mathlib.Tactic.Ring

/-!
# A four-probe statistic for a completely unknown summary

Choose a nonzero translation a. At independent vertices x and y compare
whether translating by a changes the stored bit. We compute the population
agreement rate and relate it to prediction without knowing a reference.
-/

@[expose] public section

namespace Neo.Geometry.Parity
open Finset Interactions

variable {I : Type} [Fintype I] [DecidableEq I]

def direction (e : Word I → Bool) (a x : Word I) := xor (e x) (e (plus a x))

def agreementsAt (e : Word I → Bool) (a : Word I) : ℕ :=
  ∑ x, ∑ y, hit (direction e a x) (direction e a y)

def agreementsTotal (e : Word I → Bool) : ℕ :=
  ∑ a ∈ univ.erase (zero I), agreementsAt e a

def scatter (e : Word I → Bool) : ℤ :=
  ∑ a ∈ univ.erase (zero I), autocorrelation e a ^ 2

theorem agreement_identity (e : Word I → Bool) (a : Word I) :
    2 * (agreementsAt e a : ℤ) - size I ^ 2 = autocorrelation e a ^ 2 := by
  have pair (b c : Bool) : sign b * sign c = 2 * (hit b c : ℤ) - 1 := by
    cases b <;> cases c <;> decide
  have shift : autocorrelation e a = ∑ x, sign (direction e a x) := by
    simp only [autocorrelation,inner,Function.comp_apply,direction,sign_xor]
  rw [shift,sq (∑ x, sign (direction e a x)),sum_mul_sum]
  simp only [pair,sum_sub_distrib,← mul_sum,sum_const,nsmul_eq_mul,card_univ,mul_one,
    agreementsAt,Nat.cast_sum,sq,size]

theorem total_identity (e : Word I → Bool) :
    2 * (agreementsTotal e : ℤ) - (size I - 1) * size I ^ 2 = scatter e := by
  have n : ((univ.erase (zero I)).card : ℤ) = size I - 1 := by
    have eq := card_erase_add_one (mem_univ (zero I))
    rw [card_univ] at eq
    unfold size
    omega
  simp only [scatter,← agreement_identity,sum_sub_distrib,← mul_sum,sum_const,nsmul_eq_mul,n,
    agreementsTotal,Nat.cast_sum]

theorem scatter_nonneg (e : Word I → Bool) : 0 ≤ scatter e :=
  sum_nonneg fun _ _ => sq_nonneg _

theorem scatter_zero (e : Word I → Bool) : scatter e = 0 ↔ Flat e := by
  rw [flat_iff,half_iff,scatter,sum_eq_zero_iff_of_nonneg (fun _ _ => sq_nonneg _)]
  simp

/-- Exact population agreement is never below half, and equality
characterizes optimality when the dimension is positive and even. -/
theorem four_probe_test [Nonempty I] (e : Word (I ⊕ I) → Bool) :
    (size (I ⊕ I) - 1) * size (I ⊕ I) ^ 2 ≤ 2 * (agreementsTotal e : ℤ) ∧
    (2 * (agreementsTotal e : ℤ) = (size (I ⊕ I) - 1) * size (I ⊕ I) ^ 2 ↔
      Guarantees e (size I)) := by
  have n := scatter_nonneg e
  rw [← total_identity] at n
  exact ⟨sub_nonneg.mp n,by
    rw [← sub_eq_zero,total_identity,scatter_zero,flat_iff,optimal_iff_half]⟩

theorem energy_scatter (e : Word I → Bool) :
    (∑ s, (coefficient e s ^ 2 - size I) ^ 2) = size I * scatter e := by
  let v (a : Word I) := if a = zero I then (0:ℤ) else autocorrelation e a
  have transform (s : Word I) : inner v (chi s) = coefficient e s ^ 2 - size I := by
    rw [← shifts_to_energy,inner,← add_sum_erase _ _ (mem_univ (zero I)),
      ← add_sum_erase _ (fun a => autocorrelation e a * chi s a) (mem_univ (zero I))]
    have hi : chi s (zero I) = 1 := by simp [chi,label_swap s (zero I),label_zero,sign]
    rw [show v (zero I) = 0 by simp [v],at_zero,hi,zero_mul,mul_one,zero_add,add_sub_cancel_left]
    exact sum_congr rfl fun a ha => by simp only [v,ite_eq_right (mem_erase.mp ha).1]
  have norm : inner v v = scatter e := by
    rw [inner,← add_sum_erase _ _ (mem_univ (zero I)),show v (zero I) = 0 by simp [v],
      zero_mul,zero_add,scatter]
    exact sum_congr rfl fun a ha => by simp only [v,ite_eq_right (mem_erase.mp ha).1,sq]
  simp only [← transform,sq (inner v _),parseval,norm]

/-- Small *population* deviation from half suffices to certify a margin.
The hypothesis is a statement about the whole table, not an empirical estimate. -/
theorem guarantee_of_scatter (e : Word I → Bool) (m : ℤ) (pos : 0 ≤ m)
    (possible : m ^ 2 ≤ size I)
    (small : size I * scatter e ≤ (size I - m ^ 2) ^ 2) :
    Guarantees e m := by
  refine ⟨fun s => xor (orientation e s),fun s ne => ?_⟩
  rw [signed_read]
  change _ ≤ sign (orientation e s) * coefficient e s
  rw [oriented _ _ ne]
  have le : (coefficient e s ^ 2 - size I) ^ 2 ≤ (size I - m ^ 2) ^ 2 := by
    rw [← energy_scatter] at small
    exact (single_le_sum (f := fun r => (coefficient e r ^ 2 - size I) ^ 2)
      (fun _ _ => sq_nonneg _) (mem_univ s)).trans small
  have bound := sq_le_sq.mp le
  rw [abs_of_nonneg (sub_nonneg.mpr possible),abs_le] at bound
  exact (abs_of_nonneg pos).symm.trans_le (sq_le_sq.mp (by omega : m ^ 2 ≤ coefficient e s ^ 2))

theorem changed_probe (e : Word I → Bool) (h : Flat e) (z a : Word I) (ne : a ≠ zero I) :
    2 * (agreementsAt (Interactions.flip z e) a : ℤ) = size I ^ 2 + 16 := by
  have eq := agreement_identity (Interactions.flip z e) a
  rw [changed_shift _ _ _ ne, (half_iff _).mp ((flat_iff _).mp h) _ ne] at eq
  have sq16 : (0 - 4 * sign (e z) * sign (e (plus a z))) ^ 2 = 16 := by
    cases e z <;> cases e (plus a z) <;> decide
  rw [sq16] at eq
  omega

end Neo.Geometry.Parity
