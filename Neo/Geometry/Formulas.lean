module

public import Neo.Geometry.Interactions
public import Mathlib.Algebra.BigOperators.Ring.Finset

/-!
# Composition with binary gates

A formula has constants, projections and arbitrary gates of fan-in two. Cost is
the longest path of gates. Inputs are available in parallel. This cost differs
from the number of adaptive reads considered in the next chapter.
-/

@[expose] public section

namespace Neo.Geometry
open Finset Interactions

inductive Formula (I : Type*) where
  | const (b : Bool)
  | input (i : I)
  | gate (op : Bool → Bool → Bool) (left right : Formula I)

namespace Formula
variable {I J : Type*}

def eval : Formula I → (I → Bool) → Bool
  | .const b, _ => b
  | .input i, x => x i
  | .gate op a b, x => op (a.eval x) (b.eval x)

def depth : Formula I → ℕ
  | .const _ | .input _ => 0
  | .gate _ a b => max a.depth b.depth + 1

def plug (f : I → Formula J) : Formula I → Formula J
  | .const b => .const b
  | .input i => f i
  | .gate op a b => .gate op (a.plug f) (b.plug f)

theorem plug_eval (f : I → Formula J) (a : Formula I) (x : J → Bool) :
    (a.plug f).eval x = a.eval (fun i => (f i).eval x) := by
  induction a <;> simp_all [plug,eval]

theorem plug_depth (f : I → Formula J) (k : ℕ) (h : ∀ i, (f i).depth ≤ k)
    (a : Formula I) : (a.plug f).depth ≤ a.depth + k := by
  induction a with
  | const => simp [plug,depth]
  | input i => simpa [plug,depth] using h i
  | gate op a b ia ib => simp only [plug,depth]; omega

variable [DecidableEq I]

def vars : Formula I → Finset I
  | .const _ => ∅
  | .input i => {i}
  | .gate _ a b => a.vars ∪ b.vars

theorem supported (a : Formula I) : Supported a.vars a.eval := by
  induction a with
  | const => exact fun _ _ _ => rfl
  | input i => exact fun _ _ h => h i (mem_singleton_self _)
  | gate op a b ha hb =>
    intro x y h
    rw [eval,eval,ha x y (fun i hi => h i (mem_union_left _ hi)),
      hb x y (fun i hi => h i (mem_union_right _ hi))]

theorem size_bound (a : Formula I) : a.vars.card ≤ 2 ^ a.depth := by
  induction a with
  | const => simp [vars]
  | input => simp [vars,depth]
  | gate op a b ha hb =>
    rw [depth,Nat.pow_succ,Nat.mul_two]
    exact (card_union_le a.vars b.vars).trans (Nat.add_le_add
      (ha.trans (Nat.pow_le_pow_right (by decide) (le_max_left _ _)))
      (hb.trans (Nat.pow_le_pow_right (by decide) (le_max_right _ _))))

/-- A balanced formula works at every size, including non-power-of-two and empty sets. -/
theorem balanced_fold (op : Bool → Bool → Bool) [Std.Commutative op] [Std.Associative op]
    (unit : Bool) (right : ∀ b, op b unit = b) (d : ℕ) (s : Finset I)
    (h : s.card ≤ 2 ^ d) :
    ∃ a : Formula I, a.depth ≤ d ∧ ∀ x, a.eval x = s.fold op unit x := by
  induction d generalizing s with
  | zero =>
    rw [Nat.pow_zero] at h
    by_cases h0 : s.card = 0
    · rw [card_eq_zero.mp h0]
      exact ⟨.const unit, le_rfl, fun _ => fold_empty.symm⟩
    · obtain ⟨i,rfl⟩ := card_eq_one.mp (show s.card = 1 by omega)
      exact ⟨.input i,le_rfl, fun x => by rw [fold_singleton,right]; rfl⟩
  | succ d ih =>
    rw [Nat.pow_succ] at h
    obtain ⟨t,ht,ct⟩ := exists_subset_card_eq (min_le_left s.card (2 ^ d))
    obtain ⟨a,ha,ea⟩ := ih t (by omega)
    obtain ⟨b,hb,eb⟩ := ih (s \ t) (by rw [card_sdiff_of_subset ht]; omega)
    refine ⟨.gate op a b, by rw [depth]; omega, fun x => ?_⟩
    rw [eval,ea,eb,← fold_disjUnion (op := op) (s₁ := t) (s₂ := s \ t) disjoint_sdiff,disjUnion_eq_union,
      union_sdiff_of_subset ht,right]

variable [Fintype I]

/-- Every input is capable of changing the output on at least one edge. -/
def Essential (f : (I → Bool) → Bool) : Prop :=
  ∀ i, ∃ x, f (Interactions.flip i x) ≠ f x

theorem lower {a : Formula I} (h : Essential a.eval) : Fintype.card I ≤ 2 ^ a.depth := by
  have all : a.vars = univ := by
    apply eq_univ_of_forall
    intro i
    obtain ⟨x,hx⟩ := h i
    by_contra hi
    exact hx (ignore a.supported hi x)
  simpa [all] using a.size_bound

def Realizable (f : (I → Bool) → Bool) (d : ℕ) : Prop :=
  ∃ a : Formula I, a.depth ≤ d ∧ a.eval = f

theorem depth_needed {f : (I → Bool) → Bool} {d : ℕ} (e : Essential f)
    (h : Realizable f d) : Fintype.card I ≤ 2 ^ d := by
  obtain ⟨a,ha,rfl⟩ := h
  exact (lower e).trans (Nat.pow_le_pow_right (by decide) ha)

local instance : Std.Commutative Bool.xor := ⟨Bool.xor_comm⟩

theorem parity_depth (d : ℕ) :
    Realizable (parity (I := I)) d ↔ Fintype.card I ≤ 2 ^ d := by
  constructor
  · apply depth_needed
    intro i
    exact ⟨fun _ => false, by simp [parity_flip]⟩
  · intro h
    obtain ⟨a,ha,ea⟩ := balanced_fold Bool.xor false Bool.xor_false d (univ : Finset I)
      (by simpa using h)
    exact ⟨a,ha,funext ea⟩

def conjunction (x : I → Bool) := univ.fold Bool.and true x

omit [DecidableEq I] in
theorem conjunction_true (x : I → Bool) :
    conjunction x = true ↔ ∀ i, x i = true := by
  have h := fold_op_rel_iff_and (op := Bool.and) (f := x) (b := true) (s := univ)
    (r := fun _ b => b = true) (c := true) (fun {_ _ _} => by simp)
  simpa [conjunction] using h

theorem and_depth (d : ℕ) :
    Realizable (conjunction (I := I)) d ↔ Fintype.card I ≤ 2 ^ d := by
  constructor
  · apply depth_needed
    intro i
    refine ⟨fun _ => true, ?_⟩
    rw [(conjunction_true (fun _ : I => true)).mpr (fun _ => rfl)]
    exact fun h => by simpa using (conjunction_true _).mp h i
  · intro h
    obtain ⟨a,ha,ea⟩ := balanced_fold Bool.and true Bool.and_true d (univ : Finset I)
      (by simpa using h)
    exact ⟨a,ha,funext ea⟩

theorem shallow_parity (a : Formula I) (h : 2 ^ a.depth < Fintype.card I) :
    2 * correct parity a.eval = Fintype.card (I → Bool) := by
  have ne : a.vars ≠ univ := by
    intro he
    have bound := a.size_bound
    rw [he,card_univ] at bound
    omega
  exact proper_half ne _ a.supported

theorem shallow_mixed (a : Formula (I ⊕ Bool)) (h : 2 ^ a.depth < Fintype.card I) :
    2 * correct mixed a.eval = Fintype.card (I ⊕ Bool → Bool) :=
  mixed_half (a.size_bound.trans_lt h) _ a.supported

theorem constant_misses_one :
    correct (conjunction (I := I)) (const false).eval + 1 = Fintype.card (I → Bool) := by
  let all := fun _ : I => true
  have row (x : I → Bool) :
      hit (conjunction x) ((const false).eval x) + (if x = all then 1 else 0) = 1 := by
    have h : conjunction x = true ↔ x = all := (conjunction_true x).trans funext_iff.symm
    by_cases he : x = all
    · simp [hit,eval,he,conjunction_true,all]
    · have hf : conjunction x = false := Bool.eq_false_iff.mpr (mt h.mp he)
      simp [hit,eval,hf,he]
  have total := sum_congr (s₁ := univ) rfl (fun x _ => row x)
  rw [sum_add_distrib] at total
  simpa [correct] using total

end Formula
end Neo.Geometry
