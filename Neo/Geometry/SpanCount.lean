module

public import Neo.Geometry.Hull

/-!
# Counting erased sets by their affine span

All r-dimensional subspaces have the same number of spanning u-subsets.
This module partitions observations by their unique smallest affine
subspace, without assuming that two possible larger containers are disjoint.
-/

@[expose] public section

namespace Neo.Geometry.Parity
open Finset

variable {I : Type} [Fintype I] [DecidableEq I]

def pieceCount (m r : ℕ) := m * bases m r / (2^r * bases (2^r) r)

open scoped Classical in
noncomputable def contained (S : Finset (Word I)) (r : ℕ) :=
  (S.powersetCard (2^r)).filter AffineSet

omit [Fintype I] [DecidableEq I] in
theorem in_contained (S T : Finset (Word I)) (r : ℕ) :
    T ∈ contained S r ↔ (T ⊆ S ∧ T.card = 2^r) ∧ AffineSet T := by
  classical
  rw [contained,mem_filter,mem_powersetCard]

omit [DecidableEq I] in
theorem translate_origin (S : Finset (Word I)) (closed : AffineSet S)
    {x y : Word I} (hx : x ∈ S) (hy : y ∈ S) : translate S x = translate S y := by
  have forward (a b : Word I) (ha : a ∈ S) (hb : b ∈ S) : translate S b ⊆ translate S a := by
    intro z hz
    have ok := closed.2 _ ha _ hb _ ((translated_mem _ _ _).mp hz)
    rw [plus_assoc,plus_twice b z] at ok
    exact (translated_mem _ _ _).mpr ok
  exact Subset.antisymm (forward y x hy hx) (forward x y hx hy)

omit [DecidableEq I] in
theorem contained_count (S : Finset (Word I)) (closed : AffineSet S) (r : ℕ) :
    (contained S r).card = pieceCount S.card r := by
  obtain ⟨a,ha⟩ := closed.1
  let H := translate S a
  have sub := shifted_origin _ closed ha
  have eq (x : Word I) (hx : x ∈ S) : translate S x = H := translate_origin _ closed hx ha
  let marked : Finset (Σ _ : Finset (Word I), Word I) := (contained S r).sigma id
  have n : marked.card = (contained S r).card * 2^r := by
    rw [show marked = (contained S r).sigma (fun T => T) from rfl,card_sigma]
    exact sum_const_nat fun T ht => ((in_contained _ _ _).mp ht).1.2
  have pairs : marked.card = (S ×ˢ spaces H r).card := by
    refine card_bij' (fun p _ => (p.2,translate p.1 p.2))
      (fun p _ => ⟨translate p.2 p.1,p.1⟩) ?_ ?_ ?_ ?_
    · intro p hp
      obtain ⟨ok,inside⟩ := mem_sigma.mp hp
      obtain ⟨⟨le,sz⟩,good⟩ := (in_contained _ _ _).mp ok
      have inc : translate p.1 p.2 ⊆ translate S p.2 := image_mono _ le
      rw [eq _ (le inside)] at inc
      exact mem_product.mpr ⟨le inside,(in_spaces _ _ _).mpr
        ⟨⟨inc,(translate_card _ _).trans sz⟩,shifted_origin _ good inside⟩⟩
    · intro p hp
      obtain ⟨inside,ok⟩ := mem_product.mp hp
      obtain ⟨⟨le,sz⟩,good⟩ := (in_spaces _ _ _).mp ok
      have inc : translate p.2 p.1 ⊆ translate H p.1 := image_mono _ le
      rw [← eq _ inside,translate_twice] at inc
      exact mem_sigma.mpr ⟨(in_contained _ _ _).mpr
        ⟨⟨inc,(translate_card _ _).trans sz⟩,affine_translate _ good _⟩,
        (translated_mem _ _ _).mpr (by rw [plus_self]; exact good.1)⟩
    · rintro ⟨T,x⟩ _
      simp [translate_twice]
    · rintro ⟨x,K⟩ _
      simp [translate_twice]
  rw [card_product] at pairs
  symm
  apply Nat.div_eq_of_eq_mul_left (Nat.mul_pos (pow_pos (by decide) r) (bases_pos _ _ le_rfl))
  have count : (spaces H r).card * bases (2^r) r = bases S.card r :=
    (space_count _ sub r).trans (congrArg (fun m => bases m r) (translate_card S a))
  rw [← Nat.mul_assoc,← n,pairs,Nat.mul_assoc,count]

noncomputable def spanning (S : Finset (Word I)) (u : ℕ) :=
  (S.powersetCard u).filter fun E => hull E = S

noncomputable def byRank (S : Finset (Word I)) (u r : ℕ) :=
  (S.powersetCard u).filter fun E => (hull E).card = 2^r

noncomputable def throughRank (S : Finset (Word I)) (u d : ℕ) :=
  (S.powersetCard u).filter fun E => (hull E).card ≤ 2^d

theorem hull_rank (E : Finset (Word I)) (ne : E.Nonempty) :
    (hull E).card = 2 ^ (hull E).card.log2 := by
  obtain ⟨r,h⟩ := affine_power _ (hull_closed E ne)
  rw [h,Nat.log2_two_pow]

theorem partition_by_rank (S : Finset (Word I)) (u d : ℕ) (pos : 0 < u) :
    (throughRank S u d).card = ∑ r ∈ range (d+1), (byRank S u r).card := by
  let rank (E : Finset (Word I)) := (hull E).card.log2
  have map : Set.MapsTo rank ↑(throughRank S u d) ↑(range (d+1)) := by
    intro E h
    obtain ⟨inside,small⟩ := mem_filter.mp h
    have ne := card_pos.mp (pos.trans_eq ((mem_powersetCard.mp inside).2.symm))
    have le := (hull_rank E ne).symm.trans_le small
    exact mem_range.mpr (Nat.lt_succ_of_le ((Nat.pow_le_pow_iff_right (by decide : 1 < 2)).mp le))
  rw [card_eq_sum_card_fiberwise map]
  refine sum_congr rfl fun r hr => congrArg Finset.card ?_
  ext E
  simp only [throughRank,byRank,mem_filter]
  constructor
  · rintro ⟨⟨inside,_⟩,eq⟩
    have ne := card_pos.mp (pos.trans_eq ((mem_powersetCard.mp inside).2.symm))
    exact ⟨inside,(hull_rank E ne).trans (congrArg (fun i => 2^i) eq)⟩
  · rintro ⟨inside,sz⟩
    exact ⟨⟨inside,sz.trans_le (Nat.pow_le_pow_right (by decide)
      (Nat.le_of_lt_succ (mem_range.mp hr)))⟩,by unfold rank; rw [sz,Nat.log2_two_pow]⟩

theorem partition_by_hull (S : Finset (Word I)) (closed : AffineSet S) (u r : ℕ) (pos : 0 < u) :
    (byRank S u r).card = ∑ T ∈ contained S r, (spanning T u).card := by
  have map : Set.MapsTo (hull (I := I)) ↑(byRank S u r) ↑(contained S r) := by
    intro E h
    obtain ⟨inside,sz⟩ := mem_filter.mp h
    obtain ⟨le,n⟩ := mem_powersetCard.mp inside
    exact (in_contained _ _ _).mpr ⟨⟨hull_le le closed,sz⟩,
      hull_closed E (card_pos.mp (pos.trans_eq n.symm))⟩
  rw [card_eq_sum_card_fiberwise map]
  refine sum_congr rfl fun T ht => congrArg Finset.card ?_
  obtain ⟨⟨inc,n⟩,_⟩ := (in_contained _ _ _).mp ht
  ext E
  simp only [spanning,byRank,mem_filter,mem_powersetCard]
  constructor
  · rintro ⟨⟨⟨_,sz⟩,_⟩,rfl⟩
    exact ⟨⟨hull_self E,sz⟩,rfl⟩
  · rintro ⟨⟨le,sz⟩,rfl⟩
    exact ⟨⟨⟨le.trans inc,sz⟩,n⟩,rfl⟩

end Neo.Geometry.Parity
