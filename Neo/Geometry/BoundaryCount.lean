module

public import Neo.Geometry.SubspaceCount
public import Neo.Geometry.CriticalErasures

/-!
# How often does a critical erasure pattern cause ambiguity?

An affine subspace can be counted by marking one of its points.
Translating that point to the origin leaves a linear subspace.
-/

@[expose] public section

namespace Neo.Geometry.Parity
open Finset

variable {I : Type} [Fintype I] [DecidableEq I]

omit [DecidableEq I] in
theorem affine_translate (H : Finset (Word I)) (sub : Subspace H) (a : Word I) :
    AffineSet (translate H a) := by
  refine ⟨⟨a,(translated_mem _ _ _).mpr (by rw [plus_self]; exact sub.1)⟩,?_⟩
  intro x hx y hy z hz
  rw [translated_mem] at hx hy hz ⊢
  have pair : plus x y ∈ H := by
    have inside := sub.2 _ hx _ hy
    rwa [plus_comm a x,plus_assoc,plus_twice a y] at inside
  rw [plus_comm (plus x y),← plus_assoc]
  exact sub.2 _ hz _ pair

open scoped Classical in
noncomputable def affinePieces (I : Type) [Fintype I] [DecidableEq I] (k : ℕ) :=
  ((univ : Finset (Word I)).powersetCard (2^k)).filter AffineSet

theorem in_pieces (A : Finset (Word I)) (k : ℕ) :
    A ∈ affinePieces I k ↔ A.card = 2^k ∧ AffineSet A := by
  classical
  simp [affinePieces]

theorem marked_count (I : Type) [Fintype I] [DecidableEq I] (k : ℕ) :
    (affinePieces I k).card * 2^k =
      Fintype.card (Word I) * (spaces (univ : Finset (Word I)) k).card := by
  let marked : Finset (Σ _ : Finset (Word I), Word I) := (affinePieces I k).sigma id
  have count : marked.card = (affinePieces I k).card * 2^k := by
    rw [show marked = (affinePieces I k).sigma (fun A => A) from rfl,card_sigma]
    exact sum_const_nat fun A h => ((in_pieces _ _).mp h).1
  rw [← count,← card_univ,← card_product]
  refine card_bij' (fun p _ => (p.2,translate p.1 p.2))
    (fun p _ => ⟨translate p.2 p.1,p.1⟩) ?_ ?_ ?_ ?_
  · intro p hp
    obtain ⟨h,inside⟩ := mem_sigma.mp hp
    obtain ⟨size,affine⟩ := (in_pieces _ _).mp h
    exact mem_product.mpr ⟨mem_univ _,(in_spaces _ _ _).mpr
      ⟨⟨subset_univ _,(translate_card _ _).trans size⟩,shifted_origin _ affine inside⟩⟩
  · intro p hp
    obtain ⟨⟨_,size⟩,sub⟩ := (in_spaces _ _ _).mp (mem_product.mp hp).2
    exact mem_sigma.mpr ⟨(in_pieces _ _).mpr
      ⟨(translate_card _ _).trans size,affine_translate _ sub _⟩,
      (translated_mem _ _ _).mpr (by rw [plus_self]; exact sub.1)⟩
  · rintro ⟨A,x⟩ _
    simp [translate_twice]
  · rintro ⟨x,H⟩ _
    simp [translate_twice]

theorem affine_count (I : Type) [Fintype I] [DecidableEq I] (k : ℕ) :
    (affinePieces I k).card * (2^k * bases (2^k) k) =
      Fintype.card (Word I) * bases (Fintype.card (Word I)) k := by
  have sub : Subspace (univ : Finset (Word I)) := by simp [Subspace]
  rw [← Nat.mul_assoc,marked_count,Nat.mul_assoc,space_count _ sub,card_univ]

open scoped Classical in
noncomputable def criticalSets (I : Type) [Fintype I] [DecidableEq I] (d : ℕ) :=
  ((univ : Finset (Word I)).powersetCard (2^d)).filter fun E => Ambiguous E 0

theorem bad_sets (d : ℕ) (n : Fintype.card I = 2*d) :
    criticalSets I d = affinePieces I d := by
  classical
  ext E
  rw [criticalSets,mem_filter,in_pieces,mem_powersetCard_univ]
  apply and_congr_right
  intro card
  apply critical_erasure
  rw [size,card]
  simp only [Word,Fintype.card_fun,Fintype.card_bool,n,Nat.cast_pow,Nat.cast_ofNat]
  rw [Nat.mul_comm, pow_mul]

theorem bad_count (d : ℕ) (n : Fintype.card I = 2*d) :
    (criticalSets I d).card * (2^d * bases (2^d) d) =
      2^(2*d) * bases (2^(2*d)) d := by
  rw [bad_sets d n,affine_count]
  simp [Word,n]

theorem bases_pos (m k : ℕ) (big : 2^k ≤ m) : 0 < bases m k := by
  induction k with
  | zero => rw [bases]; decide
  | succ k ih =>
    have lt := (Nat.pow_lt_pow_right (by decide : 1 < 2) (Nat.lt_succ_self k)).trans_le big
    rw [bases]
    exact Nat.mul_pos (ih lt.le) (Nat.sub_pos_of_lt lt)

theorem verify_count (d value : ℕ)
    (eq : value * (2^d * bases (2^d) d) = 2^(2*d) * bases (2^(2*d)) d) :
    (criticalSets (Fin (2*d)) d).card = value := by
  apply Nat.mul_right_cancel (Nat.mul_pos (pow_pos (by decide : 0 < (2 : ℕ)) d)
    (bases_pos (2^d) d le_rfl))
  exact (bad_count d (Fintype.card_fin _)).trans eq.symm

theorem critical_examples :
    (criticalSets (Fin 4) 2).card = 140 ∧ (criticalSets (Fin 6) 3).card = 11160 ∧
    (criticalSets (Fin 8) 4).card = 3212592 := by
  exact ⟨verify_count 2 _ (by decide),verify_count 3 _ (by decide),verify_count 4 _ (by decide)⟩

end Neo.Geometry.Parity
