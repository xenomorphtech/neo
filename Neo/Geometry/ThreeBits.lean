module

public import Neo.Geometry.ExactReads

/-!
# One-read prediction on three bits

A projection bound and integrality give a sharp mean score, without
checking every encoding. The attaining permutation cycles three words.
-/

@[expose] public section

namespace Neo.Geometry.Parity.Three
open Finset Interactions

abbrev W := Word (Fin 3)

def score (e : Equiv.Perm W) (t : W → Tree (Fin 3)) : ℕ := ∑ s, hits e s (t s)

def Cheap (t : W → Tree (Fin 3)) : Prop := ∀ s y, (t s).cost y ≤ 1

theorem card : Fintype.card W = 8 := by decide +kernel

theorem low_one : (low (Fin 3) 1).card = 4 := by
  rw [low_card]
  decide +kernel

theorem hits_le (e : W → W) (s : W) (t : Tree (Fin 3)) : hits e s t ≤ 8 := by
  unfold hits correct
  rw [← card,← card_univ]
  exact (sum_le_sum (g := fun _ => 1) (by intro x _; unfold hit; split <;> decide)).trans
    (by simp)

theorem cheap_even (t : Tree (Fin 3)) (h : ∀ y, t.cost y ≤ 1) :
    2 ∣ ∑ y, (t.run y).toNat := by
  have cheap : Joint.Readable id (fun y => t.run y) 1 := ⟨t,h,fun _ => rfl⟩
  rcases (Joint.one_iff _ _).mp cheap with ⟨a,ha⟩ | ⟨i,b,hb⟩
  · simp [ha]; omega
  · have bits : ∀ (i : Fin 3) (b : Bool), 2 ∣ ∑ y : W, (xor b (y i)).toNat := by
      decide +kernel
    simp only [hb,id_eq]
    exact bits i b

set_option maxRecDepth 16000 in
theorem label_even : ∀ s : W, 2 ∣ ∑ x, (label s x).toNat := by decide +kernel

theorem hits_even (e : Equiv.Perm W) (s : W) (t : Tree (Fin 3)) (h : ∀ y, t.cost y ≤ 1) :
    2 ∣ hits e s t := by
  have count (a b : Bool) : hit a b + a.toNat + b.toNat = 1 + 2 * (a && b).toNat := by
    cases a <;> cases b <;> decide
  have eq := sum_congr (s₁ := univ) rfl (fun x _ => count (label s x) (t.run (e x)))
  rw [sum_add_distrib,sum_add_distrib,sum_add_distrib,
    Equiv.sum_comp e (fun y => (t.run y).toNat),sum_const,card_univ,card,← mul_sum] at eq
  simp only [nsmul_eq_mul,mul_one] at eq
  have a := label_even s
  have b := cheap_even t h
  have parity (n x y z : ℕ) (u : 2 ∣ x) (v : 2 ∣ y) (w : n + x + y = 8 + 2 * z) :
      2 ∣ n := by omega
  exact parity _ _ _ _ a b eq

theorem budget (e : W → W) (t : W → Tree (Fin 3)) (h : Cheap t) :
    (∑ s, margin e s (t s) ^ 2) ≤ 256 := by
  have le := squared_bound e 1 t h
  rw [low_one,size,card] at le
  exact le

/-- The line through the scores six and eight lies below the squared
margin at every even score between zero and eight. -/
theorem score_line (n : ℕ) (le : n ≤ 8) (even : 2 ∣ n) :
    24 * (n : ℤ) ≤ (2 * (n : ℤ) - 8) ^ 2 + 128 := by
  have h : n = 0 ∨ n = 2 ∨ n = 4 ∨ n = 6 ∨ n = 8 := by omega
  rcases h with rfl | rfl | rfl | rfl | rfl <;> decide

theorem mean_upper (e : Equiv.Perm W) (t : W → Tree (Fin 3)) (h : Cheap t) :
    score e t ≤ 52 := by
  have row (s : W) : 24 * (hits e s (t s) : ℤ) ≤ margin e s (t s) ^ 2 + 128 := by
    rw [margin,size,card]
    exact score_line _ (hits_le _ _ _) (hits_even _ _ _ (h s))
  have le := sum_le_sum (s := univ) (fun s _ => row s)
  rw [sum_add_distrib,← mul_sum,← Nat.cast_sum,sum_const,card_univ,card,nsmul_eq_mul] at le
  have total := budget e t h
  have even : 2 ∣ score e t := dvd_sum (fun s _ => hits_even _ _ _ (h s))
  have round (n : ℕ) (m : ℤ) (even : 2 ∣ n) (limit : m ≤ 256)
      (le : 24 * (n : ℤ) ≤ m + 8 * 128) : n ≤ 52 := by omega
  exact round _ _ even total le

theorem worst_upper (e : Equiv.Perm W) (t : W → Tree (Fin 3)) (h : Cheap t) :
    ∃ s, hits e s (t s) ≤ 6 := by
  by_contra! high
  have le := sum_le_sum (s := univ) (fun s _ => Nat.succ_le_of_lt (high s))
  rw [sum_const,card_univ,card] at le
  have mx := mean_upper e t h
  unfold score at mx
  simp only [nsmul_eq_mul] at le
  omega

/-- Coordinates are numbered from the least significant bit. When the
high bit is set, cycle the other three nonzero two-bit words. -/
def cycle (x : W) (i : Fin 3) : Bool :=
  if x 2 then (if i = 0 then x 1 else if i = 1 then xor (x 0) (x 1) else true) else x i

def code : Equiv.Perm W where
  toFun := cycle
  invFun := cycle ∘ cycle
  left_inv := by change ∀ x : W, cycle (cycle (cycle x)) = x; decide +kernel
  right_inv := by change ∀ x : W, cycle (cycle (cycle x)) = x; decide +kernel

def ask (i : Fin 3) (b : Bool) : Tree (Fin 3) := .ask i (.done b) (.done (!b))

def predict (s : W) : Tree (Fin 3) :=
  if s 1 then ask 1 (s 0 && s 2)
  else if s 0 then ask 0 false
  else if s 2 then ask 2 false
  else .done false

theorem cycle_cheap : Cheap predict := by unfold Cheap; decide +kernel

set_option maxRecDepth 16000 in
theorem cycle_scores :
    score code predict = 52 ∧ (∀ s, 6 ≤ hits code s (predict s)) ∧
      (univ.filter fun s => hits code s (predict s) = 8).card = 2 := by
  decide +kernel

theorem cycle_nonlinear : ¬ Affine code := by
  intro h
  obtain ⟨s,b,hs⟩ := h 0
  have no : ∀ (s : W) (b : Bool), ¬∀ x, cycle x 0 = xor b (label s x) := by decide +kernel
  exact no s b hs

end Neo.Geometry.Parity.Three
