module

public import Neo.Geometry.FixedAccuracy

/-!
# Worst and mean lengths of binary decision paths

The leaves of a finite adaptive plan have distinct binary paths. For
any family distinguished by those paths, the sum of their lengths is
at least (k+1) times the family size minus 2^k, for every nonnegative k.
-/

@[expose] public section

namespace Neo.Geometry.Parity.Four
open Finset

inductive Plan (X : Type) where
  | stop
  | ask (x : X) (next : Bool → Plan X)

namespace Plan

variable {X A : Type}

def record : Plan X → (X → Bool) → List Bool
  | stop, _ => []
  | ask x next, e => e x :: record (next (e x)) e

def Separates (t : Plan X) (s : Finset A) (f : A → X → Bool) :=
  Set.InjOn (fun p => t.record (f p)) ↑s

def branch (s : Finset A) (f : A → X → Bool) (x : X) (b : Bool) :=
  s.filter fun p => f p x = b

theorem branch_card (s : Finset A) (f : A → X → Bool) (x : X) :
    (branch s f x true).card + (branch s f x false).card = s.card := by
  simpa only [branch,Bool.not_eq_true] using
    card_filter_add_card_filter_not (s := s) (fun p => f p x = true)

theorem branch_separates (s : Finset A) (f : A → X → Bool) (x : X) (u : Bool → Plan X)
    (good : (ask x u).Separates s f) (b : Bool) : (u b).Separates (branch s f x b) f := by
  intro p hp q hq eq
  obtain ⟨a,h⟩ := mem_filter.mp hp
  obtain ⟨c,l⟩ := mem_filter.mp hq
  exact good a c (by simp only [record,h,l,eq])

theorem stop_bound (s : Finset A) (f : A → X → Bool) (good : stop.Separates s f) : s.card ≤ 1 :=
  card_le_one_iff.mpr (fun ha hb => good ha hb rfl)

theorem leaf_bound (t : Plan X) (s : Finset A) (f : A → X → Bool)
    (good : t.Separates s f) (k : ℕ) (budget : ∀ p ∈ s, (t.record (f p)).length ≤ k) :
    s.card ≤ 2^k := by
  induction t generalizing s k with
  | stop => exact (stop_bound _ _ good).trans (Nat.one_le_pow _ _ (by decide))
  | ask x u ih =>
    cases k with
    | zero =>
      by_contra! bad
      obtain ⟨p,hp⟩ := card_pos.mp (by omega : 0 < s.card)
      simpa [record] using budget p hp
    | succ k =>
      have step (b : Bool) : (branch s f x b).card ≤ 2^k := by
        apply ih _ _ (branch_separates s f x u good b)
        intro p hp
        obtain ⟨a,h⟩ := mem_filter.mp hp
        simpa [record,h] using budget p a
      rw [← branch_card s f x,pow_succ,Nat.mul_two]
      exact Nat.add_le_add (step _) (step _)

def lengths (t : Plan X) (s : Finset A) (f : A → X → Bool) :=
  ∑ p ∈ s, (t.record (f p)).length

theorem lengths_step (s : Finset A) (f : A → X → Bool) (x : X) (u : Bool → Plan X) :
    lengths (ask x u) s f = lengths (u true) (branch s f x true) f +
      lengths (u false) (branch s f x false) f + s.card := by
  simp only [lengths,branch,sum_filter,← sum_add_distrib,record,List.length_cons]
  rw [sum_add_distrib,sum_const,nsmul_eq_mul,Nat.cast_id,mul_one]
  refine congrArg (· + s.card) (sum_congr rfl fun p _ => ?_)
  cases f p x <;> simp

theorem length_bound (t : Plan X) (s : Finset A) (f : A → X → Bool)
    (good : t.Separates s f) (k : ℕ) :
    (k+1) * s.card ≤ t.lengths s f + 2^k := by
  induction t generalizing s k with
  | stop =>
    have le := Nat.mul_le_mul_left (k+1) (stop_bound _ _ good)
    rw [Nat.mul_one] at le
    exact (le.trans Nat.lt_two_pow_self).trans (Nat.le_add_left _ _)
  | ask x u ih =>
    rw [lengths_step]
    cases k with
    | zero => simp; omega
    | succ k =>
      have a := ih true _ (branch_separates s f x u good true) k
      have b := ih false _ (branch_separates s f x u good false) k
      rw [Nat.succ_mul,← branch_card s f x,Nat.mul_add,pow_succ]
      omega

end Plan

abbrev Study := Plan Point

theorem uniform_lower (t : Study) (ok : Identifies t.record) :
    8832 ≤ t.lengths pool encode := by
  have sep : t.Separates pool encode := by
    intro p hp q hq same
    apply encode_injective
    exact ok _ _ ((in_pool p).mp hp) ((in_pool q).mp hq) same
  have lower := t.length_bound pool encode sep 10
  rw [population] at lower
  omega

theorem success_bound (t : Study) (guess : List Bool → Table) (k : ℕ)
    (budget : ∀ e, Flat e → (t.record e).length ≤ k) :
    (pool.filter fun p => guess (t.record (encode p)) = encode p).card ≤ 2^k := by
  apply t.leaf_bound _ encode _ k
  · intro p hp
    exact budget _ ((in_pool _).mp (mem_filter.mp hp).1)
  · intro p hp q hq same
    apply encode_injective
    exact (mem_filter.mp hp).2.symm.trans ((congrArg guess same).trans (mem_filter.mp hq).2)

end Neo.Geometry.Parity.Four
