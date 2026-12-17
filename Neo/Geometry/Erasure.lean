module

public import Neo.Geometry.Separation

/-!
# Persistent errors and erasures

Two Boolean tables admit identical observations after k errors per table
and u common erasures precisely when their distance is at most 2k + u.
The minimum distance theorem therefore gives an exact correction radius
for the optimal one-bit family in every even dimension.
-/

@[expose] public section

namespace Neo.Geometry.Parity
open Finset

variable {X : Type} [Fintype X] [DecidableEq X]

def Confusable (f g : X → Bool) (k u : ℕ) :=
  ∃ (s : Finset X) (y z : X → Bool), sᶜ.card ≤ u ∧ distance f y ≤ k ∧
    distance g z ≤ k ∧ ∀ x ∈ s, y x = z x

theorem confusable_iff (f g : X → Bool) (k u : ℕ) :
    Confusable f g k u ↔ distance f g ≤ 2*k + u := by
  let d := univ.filter fun x => f x ≠ g x
  change Confusable f g k u ↔ d.card ≤ _
  constructor
  · rintro ⟨s,y,z,erase,left,right,same⟩
    let a := univ.filter fun x => f x ≠ y x
    let b := univ.filter fun x => g x ≠ z x
    have cover : d ⊆ (a ∪ b) ∪ sᶜ := by
      intro x hx
      by_cases seen : x ∈ s
      · apply mem_union_left
        by_cases ay : f x = y x
        · exact mem_union_right _ (mem_filter.mpr ⟨mem_univ _,fun bz =>
            (mem_filter.mp hx).2 (ay.trans ((same x seen).trans bz.symm))⟩)
        · exact mem_union_left _ (mem_filter.mpr ⟨mem_univ _,ay⟩)
      · exact mem_union_right _ (mem_compl.mpr seen)
    have le := (card_le_card cover).trans (card_union_le _ _)
    have both := card_union_le a b
    change a.card ≤ k at left
    change b.card ≤ k at right
    omega
  · intro small
    obtain ⟨a,ha,ca⟩ := le_card_iff_exists_subset_card.mp (min_le_left d.card k)
    obtain ⟨b,hb,cb⟩ := le_card_iff_exists_subset_card.mp (min_le_left (d \ a).card k)
    let r := (d \ a) \ b
    have left : (d \ a).card + a.card = d.card := card_sdiff_add_card_eq_card ha
    have rest : r.card + b.card = (d \ a).card := card_sdiff_add_card_eq_card hb
    let y := fun x => if x ∈ a then g x else f x
    let z := fun x => if x ∈ b then f x else g x
    refine ⟨rᶜ,y,z,by rw [compl_compl]; omega,?_,?_,?_⟩
    · apply le_trans _ (show a.card ≤ k by omega)
      exact card_le_card fun x hx => by
        by_contra h
        exact (mem_filter.mp hx).2 (by simp [y,h])
    · apply le_trans _ (show b.card ≤ k by omega)
      exact card_le_card fun x hx => by
        by_contra h
        exact (mem_filter.mp hx).2 (by simp [z,h])
    · intro x hx
      by_cases inA : x ∈ a
      · have outB : x ∉ b := fun yes => (mem_sdiff.mp (hb yes)).2 inA
        simp [y,z,inA,outB]
      by_cases inB : x ∈ b
      · simp [y,z,inA,inB]
      have agree : f x = g x := by
        by_contra ne
        exact mem_compl.mp hx (mem_sdiff.mpr ⟨mem_sdiff.mpr
          ⟨mem_filter.mpr ⟨mem_univ _,ne⟩,inA⟩,inB⟩)
      simp [y,z,inA,inB,agree]

def Handles (family : (X → Bool) → Prop) (k u : ℕ) :=
  ∀ f g, family f → family g → Confusable f g k u → f = g

theorem handles_iff (family : (X → Bool) → Prop) (d : ℕ)
    (lower : ∀ f g, family f → family g → f ≠ g → d ≤ distance f g)
    (sharp : ∃ f g, family f ∧ family g ∧ f ≠ g ∧ distance f g = d) (k u : ℕ) :
    Handles family k u ↔ 2*k + u < d := by
  constructor
  · intro good
    obtain ⟨f,g,hf,hg,ne,eq⟩ := sharp
    by_contra! ge
    exact ne (good _ _ hf hg ((confusable_iff _ _ _ _).mpr (eq.trans_le ge)))
  · intro h f g hf hg same
    by_contra ne
    exact h.not_ge ((lower _ _ hf hg ne).trans ((confusable_iff _ _ _ _).mp same))

variable {I : Type} [Fintype I] [DecidableEq I]

theorem flat_distance (f g : Word (I ⊕ I) → Bool) (hf : Flat f) (hg : Flat g) (ne : f ≠ g) :
    Fintype.card (Word I) ≤ distance f g := by
  have le := minimum_distance _ _ hf hg ne (size I) size_blocks
  exact Int.ofNat_le.mp le

theorem correction_radius (I : Type) [Fintype I] [DecidableEq I] (k u : ℕ) :
    Handles (Flat (I := I ⊕ I)) k u ↔ 2*k + u < Fintype.card (Word I) := by
  apply handles_iff _ _ flat_distance
  let p := Equiv.refl (Word I)
  let h : Word I → Bool := fun _ => false
  let z := zero I
  refine ⟨rowCode p h,rowCode p (Interactions.flip z h),row_flat _ _,row_flat _ _,?_,
    distance_attained p h z⟩
  intro eq
  have bad := congrFun (row_unique _ _ _ _ eq).2 z
  simp at bad

end Neo.Geometry.Parity
