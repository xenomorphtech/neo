module

public import Neo.Geometry.Allocation
public import Neo.Geometry.Existence

/-!
# Why balanced pairs do not suffice

For pairwise independent fair questions we also bound arbitrary one-read
decoders, including those that repeat coordinates or give constant answers.
-/

@[expose] public section

namespace Neo.Geometry.Joint
open Finset

variable {X I J R : Type} [Fintype X]

/-- Fair marginals and a fair XOR on each distinct pair. -/
structure PairwiseFair (u : X → J → Bool) : Prop where
  single : ∀ j a, 2 * (univ.filter fun x => u x j = a).card = Fintype.card X
  pair : ∀ j k, j ≠ k → ∀ b,
    2 * (univ.filter fun x => u x j = xor b (u x k)).card = Fintype.card X

theorem PairwiseFair.irredundant [Nonempty X] {u : X → J → Bool} (fair : PairwiseFair u) :
    Irredundant u := by
  have pos : 0 < Fintype.card X := Fintype.card_pos
  constructor
  · intro j a h
    have eq := fair.single j a
    simp [h] at eq
  · intro j k b h
    by_contra ne
    have eq := fair.pair j k ne b
    have all : (univ.filter fun x => u x j = xor b (u x k)) = univ :=
      filter_true_of_mem (fun x _ => h x)
    rw [all,card_univ] at eq
    omega

variable [Fintype J] [DecidableEq J] [Fintype R] [DecidableEq R] (R)

def capacity (u : X → J → Bool) : ℕ := ∑ y, min (count u y) (Fintype.card (R → Bool))

omit [DecidableEq J] in
/-- A degenerate decoder forces a single answer or an XOR of two answers.
On fair pairs this can be correct on at most half the inputs. -/
theorem degenerate_bound {u : X → J → Bool} (fair : PairwiseFair u)
    (e : X ↪ (I → Bool)) (g : (I → Bool) → J → Bool) (h : ¬ Irredundant g) :
    2 * (agreements u g e).card ≤ Fintype.card X := by
  by_cases fixed : ∃ j a, ∀ w, g w j = a
  · obtain ⟨j,a,ha⟩ := fixed
    rw [← fair.single j a]
    apply Nat.mul_le_mul_left
    apply card_le_card
    intro x hx
    exact mem_filter.mpr ⟨mem_univ _, (congrFun (mem_agreements _ _ _ _ |>.mp hx) j).trans
      (ha _)⟩
  have dup : ∃ j k b, j ≠ k ∧ ∀ w, g w j = xor b (g w k) := by
    by_contra no
    exact h ⟨fun j a ha => fixed ⟨j,a,ha⟩, fun j k b hb =>
      Classical.byContradiction fun ne => no ⟨j,k,b,ne,hb⟩⟩
  obtain ⟨j,k,b,ne,hb⟩ := dup
  rw [← fair.pair j k ne b]
  apply Nat.mul_le_mul_left
  apply card_le_card
  intro x hx
  exact mem_filter.mpr ⟨mem_univ _, by rw [(mem_agreements _ _ _ _).mp hx,hb]⟩

theorem arbitrary_bound {u : X → J → Bool} (fair : PairwiseFair u)
    (e : X ↪ (J ⊕ R → Bool)) (g : (J ⊕ R → Bool) → J → Bool)
    (cheap : Simultaneous id g) :
    (agreements u g e).card ≤ max (capacity R u) (Fintype.card X / 2) := by
  by_cases h : Irredundant g
  · obtain ⟨p,b,hg⟩ := (simultaneous_iff _ _ h).mp cheap
    have eq : g = lookup p b := funext hg
    rw [eq]
    apply le_max_of_le_left
    exact (overlap_bound u _ e).trans_eq (lookup_overlap _ p b)
  · exact le_max_of_le_right (by have := degenerate_bound fair e g h; omega)

theorem direct_attained (u : X → J → Bool) (size : Fintype.card X ≤ Fintype.card (J ⊕ R → Bool)) :
    ∃ (e : X ↪ (J ⊕ R → Bool)) (g : (J ⊕ R → Bool) → J → Bool),
      Simultaneous id g ∧ (agreements u g e).card = capacity R u := by
  let p : J ↪ J ⊕ R := ⟨Sum.inl,Sum.inl_injective⟩
  let b : J → Bool := fun _ => false
  obtain ⟨e,he⟩ := overlap_attained u (lookup p b) size
  exact ⟨e,lookup p b,fun j =>
    (one_iff _ _).mpr (Or.inr ⟨p j,b j,fun _ => rfl⟩),he.trans (lookup_overlap _ p b)⟩

/-- Three tasks on three bits. The last input bit carries no label information. -/
def triple (x : Cube) (i : Fin 3) : Bool :=
  if i = 0 then x.1 else if i = 1 then x.2.1 else xor x.1 x.2.1

set_option maxRecDepth 4096 in
theorem triple_fair : PairwiseFair triple := by constructor <;> decide +kernel

set_option maxRecDepth 4096 in
theorem triple_capacity : capacity Empty triple = 4 := by decide +kernel

theorem triple_upper (e : Cube ↪ (Fin 3 ⊕ Empty → Bool))
    (g : (Fin 3 ⊕ Empty → Bool) → Fin 3 → Bool) (cheap : Simultaneous id g) :
    (agreements triple g e).card ≤ 4 := by
  have h := arbitrary_bound Empty triple_fair e g cheap
  rw [triple_capacity] at h
  exact h.trans (by decide +kernel)

theorem triple_attained :
    ∃ (e : Cube ≃ (Fin 3 ⊕ Empty → Bool)) (g : (Fin 3 ⊕ Empty → Bool) → Fin 3 → Bool),
      Simultaneous id g ∧ (agreements triple g e.toEmbedding).card = 4 := by
  have eq : Fintype.card Cube = Fintype.card (Fin 3 ⊕ Empty → Bool) := by decide +kernel
  obtain ⟨e,g,h,hg⟩ := direct_attained Empty triple eq.le
  exact ⟨Equiv.ofBijective e ((Fintype.bijective_iff_injective_and_card _).mpr
    ⟨e.injective,eq⟩),g,h,hg.trans triple_capacity⟩

set_option maxRecDepth 4096 in
theorem triple_storage :
    (¬∃ e : Cube ↪ (Fin 3 ⊕ Empty → Bool), Simultaneous e triple) ∧
    (∃ e : Cube ↪ (Fin 3 ⊕ Unit → Bool), Simultaneous e triple) := by
  rw [embedding_iff _ _ triple_fair.irredundant, embedding_iff _ _ triple_fair.irredundant]
  decide +kernel

end Neo.Geometry.Joint
