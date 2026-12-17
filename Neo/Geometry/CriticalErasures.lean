module

public import Neo.Geometry.Realization
public import Neo.Geometry.Erasure

/-!
# Exactly which erasures allow ambiguity at the distance boundary?

With k errors and a known erased set E, suppose 2k + |E| equals the
minimum distance. Ambiguity occurs exactly when E fits in an affine
subspace of the minimum size.
-/

@[expose] public section

namespace Neo.Geometry.Parity
open Finset

variable {I : Type} [Fintype I] [DecidableEq I]

def Ambiguous (E : Finset (Word I)) (k : ℕ) :=
  ∃ e g y z : Word I → Bool, Flat e ∧ Flat g ∧ e ≠ g ∧ distance e y ≤ k ∧
    distance g z ≤ k ∧ ∀ x ∉ E, y x = z x

theorem exposed_bound (e g y z : Word I → Bool) (E : Finset (Word I))
    (same : ∀ x ∉ E, y x = z x) :
    (disagreements e g).card ≤ distance e y + distance g z + (disagreements e g ∩ E).card := by
  have sub : disagreements e g ⊆
      (disagreements e y ∪ disagreements g z) ∪ (disagreements e g ∩ E) := by
    intro x hx
    by_cases hidden : x ∈ E
    · exact mem_union_right _ (mem_inter.mpr ⟨hx,hidden⟩)
    apply mem_union_left
    by_cases a : e x = y x
    · exact mem_union_right _ (mem_filter.mpr ⟨mem_univ _,fun b =>
        (mem_filter.mp hx).2 (a.trans ((same _ hidden).trans b.symm))⟩)
    · exact mem_union_left _ (mem_filter.mpr ⟨mem_univ _,a⟩)
  exact (card_le_card sub).trans ((card_union_le _ _).trans (Nat.add_le_add_right
    (card_union_le _ _) _))

theorem critical_pair (e g y z : Word I → Bool) (E : Finset (Word I)) (k : ℕ)
    (square : size I = ((2*k + E.card : ℕ) : ℤ)^2) (he : Flat e) (hg : Flat g) (ne : e ≠ g)
    (left : distance e y ≤ k) (right : distance g z ≤ k) (same : ∀ x ∉ E, y x = z x) :
    (disagreements e g).card = 2*k + E.card ∧ E ⊆ disagreements e g := by
  have le : 2*k + E.card ≤ (disagreements e g).card :=
    Int.ofNat_le.mp (minimum_distance _ _ he hg ne _ square)
  have hi := exposed_bound e g _ _ _ same
  have low : (disagreements e g ∩ E).card ≤ E.card := card_le_card inter_subset_right
  exact ⟨by omega,inter_eq_right.mp (eq_of_subset_of_card_le inter_subset_right (by omega))⟩

theorem split_errors (e g : Word I → Bool) (E : Finset (Word I)) (k : ℕ)
    (eq : (disagreements e g).card = 2*k + E.card) (sub : E ⊆ disagreements e g) :
    ∃ y z, distance e y ≤ k ∧ distance g z ≤ k ∧ ∀ x ∉ E, y x = z x := by
  let v := disagreements e g \ E
  have c : v.card = 2*k := by unfold v; rw [card_sdiff_of_subset sub,eq]; omega
  obtain ⟨a,ha,n⟩ := le_card_iff_exists_subset_card.mp (show k ≤ v.card by omega)
  let b := v \ a
  have ca : (disagreements e (toggle e a)).card = k := by rw [toggled_set,n]
  have cb : (disagreements g (toggle g b)).card = k := by
    rw [toggled_set,show b = v \ a from rfl,card_sdiff_of_subset ha,c,n]
    omega
  refine ⟨toggle e a,toggle g b,ca.le,cb.le,?_⟩
  intro x hx
  have visible : x ∈ v ↔ e x ≠ g x := by simp [v,disagreements,hx]
  by_cases change : e x = g x
  · have out : x ∉ v := fun h => (visible.mp h) change
    have away : x ∉ a := fun h => out (ha h)
    simp [toggle,b,out,away,change]
  have into := visible.mpr change
  by_cases ax : x ∈ a <;> cases h : e x <;> cases j : g x <;>
    simp [b,toggle,into,ax,h,j] at change ⊢

theorem critical_iff (E : Finset (Word I)) (k : ℕ)
    (square : size I = ((2*k + E.card : ℕ) : ℤ)^2) :
    Ambiguous E k ↔ ∃ A, AffineSet A ∧ A.card = 2*k + E.card ∧ E ⊆ A := by
  constructor
  · rintro ⟨e,g,y,z,he,hg,ne,left,right,same⟩
    obtain ⟨n,sub⟩ := critical_pair _ _ _ _ _ _ square he hg ne left right same
    refine ⟨disagreements e g,?_,n,sub⟩
    exact (realized_iff _ (by rw [n,square])).mp ⟨e,g,he,hg,rfl⟩
  · rintro ⟨A,closed,n,sub⟩
    obtain ⟨e,g,he,hg,eq⟩ := (realized_iff A (by rw [n,square])).mpr closed
    have ne : e ≠ g := by
      intro same
      have empty : A = ∅ := by rw [← eq,same]; simp [disagreements]
      exact closed.1.ne_empty empty
    rw [← eq] at n sub
    obtain ⟨y,z,left,right,same⟩ := split_errors _ _ _ _ n sub
    exact ⟨e,g,y,z,he,hg,ne,left,right,same⟩

theorem critical_erasure (E : Finset (Word I)) (square : size I = (E.card : ℤ)^2) :
    Ambiguous E 0 ↔ AffineSet E := by
  rw [critical_iff E 0 (by simpa using square)]
  simp only [mul_zero,zero_add]
  constructor
  · rintro ⟨A,closed,n,sub⟩
    exact (eq_of_subset_of_card_le sub n.le).symm ▸ closed
  · exact fun h => ⟨E,h,rfl,Subset.rfl⟩

end Neo.Geometry.Parity
