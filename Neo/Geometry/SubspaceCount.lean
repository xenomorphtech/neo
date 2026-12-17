module

public import Neo.Geometry.BinarySpaces

/-!
# Counting binary subspaces by adjoining one vector

The same incidence argument counts ordered bases in any ambient binary
subspace. All identities are over natural numbers, without division.
-/

@[expose] public section

namespace Neo.Geometry.Parity
open Finset

variable {I : Type} [Fintype I] [DecidableEq I]

def extend (H : Finset (Word I)) (x : Word I) := H ∪ translate H x

omit [DecidableEq I] in
theorem extend_closed (H : Finset (Word I)) (sub : Subspace H) (x : Word I) :
    Subspace (extend H x) := by
  refine ⟨mem_union_left _ sub.1,fun a ha b hb => ?_⟩
  simp only [extend,mem_union,translated_mem] at ha hb ⊢
  rcases ha with l|l <;> rcases hb with r|r
  · exact Or.inl (sub.2 _ l _ r)
  · right
    rw [plus_comm a b,← plus_assoc]
    exact sub.2 _ r _ l
  · right
    rw [← plus_assoc]
    exact sub.2 _ l _ r
  · left
    have inside := sub.2 _ l _ r
    have eq : plus (plus x a) (plus x b) = plus a b := by
      rw [plus_comm x a,plus_assoc,plus_twice x b]
    rwa [eq] at inside

omit [DecidableEq I] in
theorem extend_size (H : Finset (Word I)) (sub : Subspace H) {x : Word I} (out : x ∉ H) :
    (extend H x).card = H.card * 2 := by
  have apart : Disjoint H (translate H x) := by
    apply disjoint_left.mpr
    intro y hy hx
    have bad := sub.2 _ ((translated_mem _ _ _).mp hx) _ hy
    rw [plus_assoc,plus_self,plus_zero] at bad
    exact out bad
  rw [extend,card_union_of_disjoint apart,translate_card,Nat.mul_two]

omit [DecidableEq I] in
theorem extend_inside (S H : Finset (Word I)) (sub : Subspace S) (le : H ⊆ S)
    {x : Word I} (hx : x ∈ S) : extend H x ⊆ S := by
  refine union_subset le ?_
  intro y hy
  obtain ⟨z,hz,rfl⟩ := mem_image.mp hy
  exact sub.2 _ hx _ (le hz)

omit [DecidableEq I] in
theorem inside_extend (H : Finset (Word I)) (sub : Subspace H) (x : Word I) :
    H ⊆ extend H x ∧ x ∈ extend H x :=
  ⟨subset_union_left,mem_union_right _ ((translated_mem _ _ _).mpr (by rw [plus_self]; exact sub.1))⟩

open scoped Classical in
noncomputable def spaces (S : Finset (Word I)) (k : ℕ) :=
  (S.powersetCard (2^k)).filter Subspace

noncomputable def steps (S : Finset (Word I)) (k : ℕ) : Finset (Σ _ : Finset (Word I), Word I) :=
  (spaces S k).sigma fun H => S \ H

omit [Fintype I] [DecidableEq I] in
theorem in_spaces (S H : Finset (Word I)) (k : ℕ) :
    H ∈ spaces S k ↔ (H ⊆ S ∧ H.card = 2^k) ∧ Subspace H := by
  classical
  rw [spaces,mem_filter,mem_powersetCard]

omit [DecidableEq I] in
theorem steps_count (S : Finset (Word I)) (k : ℕ) :
    (steps S k).card = (spaces S k).card * (S.card - 2^k) := by
  rw [steps,card_sigma]
  apply sum_const_nat
  intro H h
  obtain ⟨⟨le,n⟩,_⟩ := (in_spaces _ _ _).mp h
  rw [card_sdiff_of_subset le,n]

omit [DecidableEq I] in
theorem completed_step (S : Finset (Word I)) (sub : Subspace S) (k : ℕ)
    (p : Σ _ : Finset (Word I), Word I) (hp : p ∈ steps S k) :
    extend p.1 p.2 ∈ spaces S (k+1) := by
  rw [steps,mem_sigma,in_spaces,mem_sdiff] at hp
  obtain ⟨⟨⟨le,n⟩,closed⟩,inside,out⟩ := hp
  rw [in_spaces,extend_size _ closed out,n,pow_succ]
  exact ⟨⟨extend_inside _ _ sub le inside,rfl⟩,extend_closed _ closed _⟩

omit [DecidableEq I] in
theorem completed_fiber (S T : Finset (Word I)) (k : ℕ) (ht : T ∈ spaces S (k+1)) :
    ((steps S k).filter fun p => extend p.1 p.2 = T) = steps T k := by
  obtain ⟨⟨le,size⟩,sub⟩ := (in_spaces _ _ _).mp ht
  ext p
  simp only [mem_filter,steps,mem_sigma,in_spaces,mem_sdiff]
  constructor
  · rintro ⟨⟨⟨⟨_,n⟩,closed⟩,_,out⟩,eq⟩
    obtain ⟨a,b⟩ := inside_extend _ closed p.2
    rw [eq] at a b
    exact ⟨⟨⟨a,n⟩,closed⟩,b,out⟩
  · rintro ⟨⟨⟨incl,n⟩,closed⟩,inside,out⟩
    refine ⟨⟨⟨⟨incl.trans le,n⟩,closed⟩,le inside,out⟩,?_⟩
    apply eq_of_subset_of_card_le (extend_inside _ _ sub incl inside)
    rw [size,extend_size _ closed out,n,pow_succ]

def bases (m : ℕ) : ℕ → ℕ
  | 0 => 1
  | k+1 => bases m k * (m - 2^k)

omit [Fintype I] [DecidableEq I] in
theorem one_space (S : Finset (Word I)) (sub : Subspace S) : spaces S 0 = { {zero I} } := by
  ext H
  rw [in_spaces,pow_zero,mem_singleton]
  constructor
  · rintro ⟨⟨_,one⟩,zeroIn,_⟩
    obtain ⟨a,rfl⟩ := card_eq_one.mp one
    rw [mem_singleton] at zeroIn
    rw [zeroIn]
  · rintro rfl
    simp [Subspace,sub.1,plus_self]

omit [DecidableEq I] in
theorem space_count (S : Finset (Word I)) (sub : Subspace S) (k : ℕ) :
    (spaces S k).card * bases (2^k) k = bases S.card k := by
  induction k generalizing S with
  | zero => rw [one_space _ sub,card_singleton,bases,bases,one_mul]
  | succ k ih =>
    have eq := card_eq_sum_card_fiberwise
      (f := fun p : Σ _ : Finset (Word I), Word I => extend p.1 p.2)
      (s := steps S k) (t := spaces S (k+1)) (fun p hp => completed_step S sub k p hp)
    have each (T : Finset (Word I)) (ht : T ∈ spaces S (k+1)) :
        ((steps S k).filter fun p => extend p.1 p.2 = T).card * bases (2^k) k =
          bases (2^(k+1)) (k+1) := by
      obtain ⟨⟨_,size⟩,closed⟩ := (in_spaces _ _ _).mp ht
      rw [completed_fiber _ _ _ ht,steps_count,Nat.mul_right_comm,ih _ closed,size,bases]
    rw [← sum_const_nat each,← sum_mul,← eq,steps_count,Nat.mul_right_comm,ih _ sub,bases]

end Neo.Geometry.Parity
