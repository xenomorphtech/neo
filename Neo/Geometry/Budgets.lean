module

public import Neo.Geometry.Reencoding

/-!
# Matching two depth and read budgets on the mixed feature

The simulation of a formula by a query tree applies to any target. The
matching upper construction is specific to the feature in Section 8.
-/

@[expose] public section

namespace Neo.Geometry.Budgets
open Interactions Reencoding Finset
variable {I : Type} [DecidableEq I]

theorem to_tree (a : Formula I) : ∃ t : Tree I,
    ∀ x, t.run x = a.eval x ∧ t.cost x ≤ 2 ^ a.depth := by
  obtain ⟨t,ht⟩ := Tree.supported_tree _ _ a.supported
  exact ⟨t,fun x => ⟨(ht x).1, (ht x).2.le.trans a.size_bound⟩⟩

local instance : Std.Commutative Bool.xor := ⟨Bool.xor_comm⟩

/-- Reserve the two controls as siblings, so their conjunction uses no extra
layer beyond the capacity limit. -/
theorem construct (d : ℕ) (s : Finset I) (h : s.card + 2 ≤ 2 ^ d) :
    ∃ a : Formula (I ⊕ Bool), a.depth ≤ d ∧ ∀ x, a.eval x =
      xor (s.fold Bool.xor false (fun i => x (.inl i))) (x (.inr false) && x (.inr true)) := by
  induction d generalizing s with
  | zero => simp at h
  | succ d ih =>
    by_cases h0 : d = 0
    · subst d
      have hz : s.card = 0 := by change s.card + 2 ≤ 2 at h; omega
      rw [card_eq_zero.mp hz]
      refine ⟨.gate Bool.and (.input (.inr false)) (.input (.inr true)),le_rfl,?_⟩
      intro x
      simp [Formula.eval]
    have room : 2 ≤ 2 ^ d := Nat.pow_le_pow_right (n := 2) (by decide) (show 1 ≤ d by omega)
    rw [Nat.pow_succ] at h
    obtain ⟨t,ht,ct⟩ := exists_subset_card_eq (min_le_left s.card (2 ^ d))
    obtain ⟨a,ha,ea⟩ := Formula.balanced_fold Bool.xor false Bool.xor_false d t (by omega)
    obtain ⟨b,hb,eb⟩ := ih (s \ t) (by rw [card_sdiff_of_subset ht]; omega)
    let lift : I → Formula (I ⊕ Bool) := fun i => .input (.inl i)
    have hd := Formula.plug_depth lift 0 (fun _ => le_rfl) a
    refine ⟨.gate Bool.xor (a.plug lift) b, by rw [Formula.depth]; omega, fun x => ?_⟩
    rw [Formula.eval, Formula.plug_eval,ea,eb,← Bool.xor_assoc]
    change xor (xor (t.fold Bool.xor false (fun i => x (.inl i)))
      ((s \ t).fold Bool.xor false (fun i => x (.inl i)))) _ = _
    rw [← fold_disjUnion (op := Bool.xor) (s₁ := t) (s₂ := s \ t) disjoint_sdiff,
      disjUnion_eq_union,union_sdiff_of_subset ht,Bool.xor_false]

variable [Fintype I]

theorem mixed_depth (d : ℕ) :
    Formula.Realizable (mixed (I := I)) d ↔ Fintype.card I + 2 ≤ 2 ^ d := by
  constructor
  · intro h
    simpa [Fintype.card_sum] using Formula.depth_needed essential h
  · intro h
    obtain ⟨a,ha,ea⟩ := construct d univ (by simpa using h : (univ : Finset I).card + 2 ≤ 2 ^ d)
    exact ⟨a,ha,funext ea⟩

/-- Optimal formula accuracy at depth d matches optimal tree accuracy with 2^d
reads. This includes the jump at nonsaturated powers of two. -/
theorem depth_frontier (d : ℕ) :
    (∀ a : Formula (I ⊕ Bool), a.depth ≤ d →
      correct mixed a.eval ≤ optimum I (2 ^ d)) ∧
    (∃ a : Formula (I ⊕ Bool), a.depth ≤ d ∧ correct mixed a.eval = optimum I (2 ^ d)) := by
  constructor
  · intro a ha
    obtain ⟨t,ht⟩ := to_tree a
    have le := (frontier (I := I) (2 ^ d)).1 t
      (fun x => (ht x).2.trans (Nat.pow_le_pow_right (by decide) ha))
    unfold Tree.hits at le
    rwa [show (fun x => t.run x) = a.eval from funext fun x => (ht x).1] at le
  · unfold optimum
    split
    next h =>
      refine ⟨.const false,Nat.zero_le _,?_⟩
      have l : 2 ^ (Formula.const false : Formula (I ⊕ Bool)).depth < Fintype.card I :=
        lt_of_le_of_lt (Nat.pow_le_pow_right (by decide) (Nat.zero_le d)) h
      have e := Formula.shallow_mixed _ l
      rw [input_count] at e
      omega
    next h =>
      split
      next _ =>
        obtain ⟨a,ha,ea⟩ := (Formula.parity_depth (I := I) d).mpr (Nat.le_of_not_lt h)
        let lift : I → Formula (I ⊕ Bool) := fun i => .input (.inl i)
        have hd := Formula.plug_depth lift 0 (fun _ => le_rfl) a
        refine ⟨a.plug lift,by omega,?_⟩
        have eq : (a.plug lift).eval = leftParity := by
          funext x
          rw [Formula.plug_eval,ea]
          rfl
        rw [eq,mixed_three_fourths]
      next h' =>
        obtain ⟨a,ha,ea⟩ := (mixed_depth (I := I) d).mpr (Nat.le_of_not_lt h')
        refine ⟨a,ha,?_⟩
        rw [ea,← input_count]
        simp [correct,hit]

end Neo.Geometry.Budgets
