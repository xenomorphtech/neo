module

public import Neo.Geometry.OutputSamples

/-!
# Recording whether a fixed translation changed the output

One bit per pair is retained. A single edited entry changes both
orientations of one pair. All samples use the same edited table.
-/

@[expose] public section

namespace Neo.Geometry.OutputSamples
open Finset Parity Interactions

variable {I : Type} [Fintype I] [DecidableEq I]

def OnlyChanges (e : Word I → Bool) (a : Word I) (n : ℕ) : Prop :=
  Possible (direction e a) (fun z => direction (Interactions.flip z e) a) n

omit [DecidableEq I] in
theorem two_starts (e : Word I → Bool) (z a : Word I) (ne : a ≠ zero I) :
    direction (Interactions.flip z e) a =
      Interactions.flip (Parity.plus a z) (Interactions.flip z (direction e a)) := by
  funext x
  have no := plus_ne a ne z
  by_cases first : x = z
  · subst x
    simp only [direction,flip_here,flip_away no,flip_away (Ne.symm no)]
    cases e z <;> cases e (Parity.plus a z) <;> decide
  by_cases second : x = Parity.plus a z
  · subst x
    simp only [direction,flip_here,flip_away no,plus_twice a z]
    cases e z <;> cases e (Parity.plus a z) <;> decide
  have other : Parity.plus a x ≠ z := fun eq => second ((plus_twice a x).symm.trans (congrArg (Parity.plus a) eq))
  simp only [direction,flip_away first,flip_away second,flip_away other]

theorem two_counts (e : Word I → Bool) (a : Word I) (ne : a ≠ zero I) :
    ChangeLaw (direction e a) (fun z => direction (Interactions.flip z e) a) 2 := by
  intro z b
  change Joint.count (direction (Interactions.flip z e) a) b = _
  have same : direction e a (Parity.plus a z) = direction e a z := by
    rw [direction,plus_twice a z,Bool.xor_comm,direction]
  rw [two_starts e z a ne,flip_count,flip_count,flip_away (plus_ne a ne z),same]
  by_cases eq : direction e a z = b <;> simp only [eq,ite_true,ite_false]
  omega

theorem half_direction (e : Word I → Bool) (h : Flat e) (a : Word I) (ne : a ≠ zero I) :
    2 * Joint.count (direction e a) false = Fintype.card (Word I) ∧
    2 * Joint.count (direction e a) true = Fintype.card (Word I) := by
  have eq : Joint.count (direction e a) false = correct e (e ∘ Parity.plus a) := by
    rw [Joint.count,Fintype.card_subtype,card_filter,correct]
    refine sum_congr rfl fun x _ => ?_
    have row (b c : Bool) : (if xor b c = false then 1 else 0) = hit b c := by
      cases b <;> cases c <;> decide
    exact row _ _
  have total := Joint.count_sum (direction e a)
  rw [Fintype.sum_bool] at total
  have left := (flat_iff e).mp h a ne
  omega

set_option maxRecDepth 30000 in
theorem pair_boundary :
    16 * 16^51 < 2 * risk 2 8 8 51 52 ∧ 2 * risk 2 8 8 52 53 ≤ 16 * 16^52 := by
  decide +kernel

theorem pair_cutoff (e : Word (Fin 4) → Bool) (h : Flat e)
    (a : Word (Fin 4)) (ne : a ≠ zero (Fin 4)) (n : ℕ) :
    OnlyChanges e a n ↔ 52 ≤ n := by
  have eq := half_direction e h a ne
  rw [show Fintype.card (Word (Fin 4)) = 16 by simp [Word]] at eq
  exact cutoff _ _ _ (two_counts e a ne) 8 8 (by omega) (by omega) 51 n pair_boundary

open Testing in
/-- A single uniform prior over the location of a fixed edit. The units
are chosen labels, labeled samples, pair changes, plain outputs and
four-probe agreement flags, respectively. -/
theorem five_cutoffs (e : Word (Fin 4) → Bool) (h : Flat e)
    (a : Word (Fin 4)) (ne : a ≠ zero (Fin 4)) (k : ℕ) :
    ((∃ t : Tree (Word (Fin 4)), (∀ g, t.cost g ≤ k) ∧ 2 * chosenErrors e t ≤ 16) ↔ 8 ≤ k) ∧
    (Passive e k ↔ 11 ≤ k) ∧ (OnlyChanges e a k ↔ 52 ≤ k) ∧
    (OnlyOutputs e k ↔ 192 ≤ k) ∧ (OnlyFlags e a k ↔ 465 ≤ k) := by
  obtain ⟨chosen,passive,flags⟩ := matched_cutoffs e h a ne k
  exact ⟨chosen,passive,pair_cutoff e h a ne k,output_cutoff e h k,flags⟩

end Neo.Geometry.OutputSamples
