module

public import Neo.Geometry.SpanCount

/-!
# Mixed error and erasure counts at the correction boundary

Count each erased set once, by the dimension of its smallest affine
container. The empty erasure pattern is treated separately.
-/

@[expose] public section

namespace Neo.Geometry.Parity

open Finset

variable {I : Type} [Fintype I] [DecidableEq I]

def spanningCount (u r : ℕ) : ℕ :=
  (2^r).choose u - ∑ i : Fin r, pieceCount (2^r) i.val * spanningCount u i.val
termination_by r

theorem spanning_recurrence (u r : ℕ) : spanningCount u r = (2^r).choose u -
    ∑ i ∈ range r, pieceCount (2^r) i * spanningCount u i := by
  rw [spanningCount,← Fin.sum_univ_eq_sum_range (fun i => pieceCount (2^r) i * spanningCount u i)]

theorem spanning_size (u : ℕ) (pos : 0 < u) (r : ℕ) (S : Finset (Word I))
    (closed : AffineSet S) (n : S.card = 2^r) :
    (spanning S u).card = spanningCount u r := by
  induction r using Nat.strong_induction_on generalizing S with
  | ind r ih =>
    have all : throughRank S u r = S.powersetCard u := by
      ext E
      simp only [throughRank,mem_filter,and_iff_left_iff_imp]
      intro inside
      exact (card_le_card (hull_le (mem_powersetCard.mp inside).1 closed)).trans_eq n
    have last : byRank S u r = spanning S u := by
      ext E
      simp only [spanning,byRank,mem_filter]
      apply and_congr_right
      intro inside
      exact ⟨fun k => eq_of_subset_of_card_le (hull_le (mem_powersetCard.mp inside).1 closed)
        (n.trans k.symm).le,fun h => by rw [h,n]⟩
    have small (i : ℕ) (hi : i ∈ range r) :
        (byRank S u i).card = pieceCount (2^r) i * spanningCount u i := by
      rw [partition_by_hull S closed u i pos]
      have step (T) (ht : T ∈ contained S i) : (spanning T u).card = spanningCount u i := by
        obtain ⟨⟨_,k⟩,ct⟩ := (in_contained _ _ _).mp ht
        exact ih i (mem_range.mp hi) T ct k
      rw [sum_const_nat step,contained_count S closed,n]
    have eq := partition_by_rank S u r pos
    rw [all,card_powersetCard,n,sum_range_succ,last,sum_congr rfl small] at eq
    rw [spanning_recurrence]
    omega

def mixedCount (m u d : ℕ) : ℕ :=
  ∑ i ∈ range (d+1), pieceCount m i * spanningCount u i

theorem small_spans (S : Finset (Word I)) (closed : AffineSet S) (u d : ℕ) (pos : 0 < u) :
    (throughRank S u d).card = mixedCount S.card u d := by
  rw [partition_by_rank S u d pos,mixedCount]
  refine sum_congr rfl fun i _ => ?_
  rw [partition_by_hull S closed u i pos]
  have step (T) (ht : T ∈ contained S i) : (spanning T u).card = spanningCount u i := by
    obtain ⟨⟨_,n⟩,ct⟩ := (in_contained _ _ _).mp ht
    exact spanning_size u pos i T ct n
  rw [sum_const_nat step,contained_count S closed]

open scoped Classical in
noncomputable def mixedCases (I : Type) [Fintype I] [DecidableEq I] (u k : ℕ) :=
  ((univ : Finset (Word I)).powersetCard u).filter fun E => Ambiguous E k

theorem mixed_count (d u k : ℕ) (dim : Fintype.card I = 2*d) (boundary : 2*k + u = 2^d)
    (pos : 0 < u) : (mixedCases I u k).card = mixedCount (2^(2*d)) u d := by
  classical
  have eq : mixedCases I u k = throughRank univ u d := by
    ext E
    simp only [mixedCases,throughRank,mem_filter]
    apply and_congr_right
    intro h
    have n := (mem_powersetCard.mp h).2
    exact span_criterion E (card_pos.mp (pos.trans_eq n.symm)) d k dim (by rwa [n])
  rw [eq,small_spans _ (by simp [AffineSet]) _ _ pos]
  simp [Word,dim]

theorem empty_mixed (d k : ℕ) (dim : Fintype.card I = 2*d) (boundary : 2*k = 2^d) :
    (mixedCases I 0 k).card = 1 := by
  classical
  have total : Fintype.card (Word I) = 2^(2*d) := by simp [Word,dim]
  have square : size I = ((2*k + (∅ : Finset (Word I)).card : ℕ) : ℤ)^2 := by
    rw [size,total,card_empty,Nat.add_zero,boundary,Nat.mul_comm,pow_mul,Nat.cast_pow]
  have singleton : AffineSet ({zero I} : Finset (Word I)) := by
    simp [AffineSet,plus_self]
  have big : 2^d ≤ Fintype.card (Word I) := by
    rw [total]
    exact Nat.pow_le_pow_right (by decide) (by omega)
  obtain ⟨S,hS,n,_⟩ := affine_enlarge _ singleton d
    (by rw [card_singleton]; exact Nat.one_le_two_pow) big
  have ok : Ambiguous (∅ : Finset (Word I)) k :=
    (critical_iff _ _ square).mpr ⟨S,hS,by rw [card_empty,Nat.add_zero,boundary,n],empty_subset S⟩
  have eq : mixedCases I 0 k = {∅} := by
    ext E
    simp [mixedCases]
    rintro rfl
    exact ok
  rw [eq,card_singleton]

theorem six_bit_counts :
    (mixedCases (Fin 6) 8 0).card = 11160 ∧ (mixedCases (Fin 6) 6 1).card = 312480 ∧
    (mixedCases (Fin 6) 4 2).card = 635376 ∧ (mixedCases (Fin 6) 2 3).card = 2016 ∧
    (mixedCases (Fin 6) 0 4).card = 1 := by
  have dim : Fintype.card (Fin 6) = 2*3 := by simp
  refine ⟨(mixed_count 3 8 0 dim (by decide) (by decide)).trans ?_,
    (mixed_count 3 6 1 dim (by decide) (by decide)).trans ?_,
    (mixed_count 3 4 2 dim (by decide) (by decide)).trans ?_,
    (mixed_count 3 2 3 dim (by decide) (by decide)).trans ?_,
    empty_mixed 3 4 dim (by decide)⟩ <;> decide +kernel

end Neo.Geometry.Parity
