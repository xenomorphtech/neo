module

public import Neo.Geometry.Defects
public import Neo.Geometry.Sampling

/-!
# Discovering optimality from labeled probes

An inspection returns one bit of an unknown truth table. We distinguish
certification of a global property from finding a single unknown change
to a known reference.
-/

@[expose] public section

namespace Neo.Geometry.Testing
open Finset Parity

variable {X I : Type} [Fintype X] [DecidableEq X]

/-- Which single changes does a fixed test distinguish from the reference? -/
def detected (f : X → Bool) (t : Tree X) : Finset X :=
  univ.filter fun x => t.run (Interactions.flip x f) ≠ t.run f

theorem detected_le (f : X → Bool) (t : Tree X) :
    (detected f t).card ≤ min (t.cost f) (Fintype.card X) := by
  have sub : detected f t ⊆ (t.reads f).toFinset := by
    intro x hx
    rw [List.mem_toFinset]
    by_contra no
    exact (mem_filter.mp hx).2 ((t.unchanged _ _
      (fun i hi => Interactions.flip_away (by rintro rfl; contradiction) _)).2)
  refine le_min ?_ (card_le_univ _)
  rw [← Tree.reads_length]
  exact (card_le_card sub).trans (List.toFinset_card_le _)

/-- Testing k distinct locations is optimal for a uniformly located change.
The reference is known and the constructed test has no false alarms. -/
theorem detected_attained (f : X → Bool) (k : ℕ) :
    ∃ t : Tree X, t.run f = false ∧ (∀ g, t.cost g ≤ k) ∧
      (detected f t).card = min k (Fintype.card X) := by
  obtain ⟨a,_,ha⟩ := exists_subset_card_eq (s := (univ : Finset X))
    (show min k (Fintype.card X) ≤ univ.card (α := X) by rw [card_univ]; exact min_le_right _ _)
  let flag (g : X → Bool) := decide (∃ x ∈ a, g x ≠ f x)
  have support : Interactions.Supported a flag := by
    intro g h eq
    unfold flag
    apply decide_eq_decide.mpr
    exact exists_congr fun x => and_congr_right fun hx => by rw [eq x hx]
  obtain ⟨t,ht⟩ := Tree.supported_tree a _ support
  have clean : t.run f = false := by simp [(ht f).1,flag]
  have budget (g : X → Bool) : t.cost g ≤ k := by rw [(ht g).2,ha]; exact min_le_left _ _
  refine ⟨t,clean,budget,le_antisymm ((detected_le f t).trans (min_le_min (budget f) le_rfl)) ?_⟩
  rw [← ha]
  apply card_le_card
  intro x hx
  have yes : ∃ y ∈ a, Interactions.flip x f y ≠ f y := ⟨x,hx,by simp⟩
  exact mem_filter.mpr ⟨mem_univ _,by simp [(ht _).1,flag,yes]⟩

theorem single_common (f : X → Bool) (x : X) :
    Sampling.common f (Interactions.flip x f) = Fintype.card X - 1 := by
  have eq : (univ.filter fun y => f y = Interactions.flip x f y) = univ.erase x := by
    ext y
    by_cases h : y = x <;> simp [Interactions.flip,h]
  rw [Sampling.common,Fintype.card_subtype,eq,card_erase_of_mem (mem_univ _),card_univ]

theorem with_replacement (f : X → Bool) (x : X) (k : ℕ) :
    Fintype.card {s : Fin k → X // ∀ i, f (s i) = Interactions.flip x f (s i)} =
      (Fintype.card X - 1) ^ k :=
  (Sampling.coincident _ _ _).trans (by rw [single_common])

variable [Fintype I] [DecidableEq I]

/-- Exact recognition of the shift condition requires the entire truth
table on every positive instance. The lower bound allows repeated probes. -/
theorem certification (q : ℤ) (large : 2 ≤ q) (square : size I = q ^ 2)
    (t : Tree (Word I)) (spec : ∀ e, t.run e = true ↔ HalfChanges e)
    (e : Word I → Bool) (yes : HalfChanges e) :
    Fintype.card (Word I) ≤ t.cost e := by
  have all : detected e t = univ := by
    apply eq_univ_of_forall
    intro z
    refine mem_filter.mpr ⟨mem_univ _,?_⟩
    intro eq
    exact changed_not_flat _ ((flat_iff _).mpr yes) z q large square
      ((flat_iff _).mpr ((spec _).mp (eq.trans ((spec _).mpr yes))))
  have le := (detected_le e t).trans (min_le_left _ _)
  rwa [all,card_univ] at le

theorem full_scan (I : Type) [Fintype I] [DecidableEq I] :
    ∃ t : Tree (Word I), (∀ e, t.run e = true ↔ HalfChanges e) ∧
      ∀ e, t.cost e = Fintype.card (Word I) := by
  classical
  obtain ⟨t,ht⟩ := Tree.read_all (fun e : Word I → Bool => decide (HalfChanges e))
  exact ⟨t,fun e => by simp [(ht e).1],fun e => (ht e).2⟩

theorem optimality_test [Nonempty I]
    (t : Tree (Word (I ⊕ I))) (spec : ∀ e, t.run e = true ↔ Guarantees e (size I))
    (e : Word (I ⊕ I) → Bool) (yes : Guarantees e (size I)) :
    Fintype.card (Word (I ⊕ I)) ≤ t.cost e := by
  have pos := size_pos (I := I)
  have even := even_size (I := I)
  exact certification (size I) (by omega) size_blocks t
    (fun g => (spec g).trans (optimal_iff_half _)) e ((optimal_iff_half _).mp yes)

end Neo.Geometry.Testing
