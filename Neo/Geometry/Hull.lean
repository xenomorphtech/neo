module

public import Neo.Geometry.BoundaryCount

/-!
# Affine span at the correction boundary

The smallest affine subspace containing a nonempty erased set determines
whether it fits in a critical pattern. The empty case is handled directly.
-/

@[expose] public section

namespace Neo.Geometry.Parity
open Finset

variable {I : Type} [Fintype I] [DecidableEq I]

open scoped Classical in
noncomputable def hull (E : Finset (Word I)) : Finset (Word I) :=
  univ.filter fun x => ∀ S : Finset (Word I), AffineSet S → E ⊆ S → x ∈ S

theorem in_hull (E : Finset (Word I)) (x : Word I) :
    x ∈ hull E ↔ ∀ S : Finset (Word I), AffineSet S → E ⊆ S → x ∈ S := by
  classical
  simp only [hull,mem_filter,mem_univ,true_and]

theorem hull_self (E : Finset (Word I)) : E ⊆ hull E :=
  fun _ hx => (in_hull _ _).mpr (fun _ _ sub => sub hx)

theorem hull_le {E S : Finset (Word I)} (sub : E ⊆ S) (closed : AffineSet S) : hull E ⊆ S :=
  fun _ hx => (in_hull _ _).mp hx S closed sub

theorem hull_closed (E : Finset (Word I)) (nz : E.Nonempty) : AffineSet (hull E) := by
  refine ⟨nz.mono (hull_self E),?_⟩
  intro x hx y hy z hz
  exact (in_hull _ _).mpr fun S closed sub => closed.2 _ (hull_le sub closed hx) _
    (hull_le sub closed hy) _ (hull_le sub closed hz)

omit [DecidableEq I] in
theorem subspace_power (H : Finset (Word I)) (sub : Subspace H) : ∃ k : ℕ, H.card = 2^k := by
  classical
  let choices := H.powerset.filter fun K => Subspace K ∧ ∃ n : ℕ, K.card = 2^n
  have seed : {zero I} ∈ choices := by
    have first : Subspace ({zero I} : Finset (Word I)) := by simp [Subspace,plus_self]
    exact mem_filter.mpr ⟨mem_powerset.mpr (singleton_subset_iff.mpr sub.1),first,
      0,by simp⟩
  obtain ⟨K,member,best⟩ := exists_max_image choices card ⟨_,seed⟩
  obtain ⟨inside,small,k,n⟩ := mem_filter.mp member
  have le := mem_powerset.mp inside
  by_cases eq : K.card = H.card
  · exact ⟨k,eq.symm.trans n⟩
  obtain ⟨x,hx,out⟩ := exists_mem_notMem_of_card_lt_card (lt_of_le_of_ne (card_le_card le) eq)
  have larger : extend K x ∈ choices :=
    mem_filter.mpr ⟨mem_powerset.mpr (extend_inside _ _ sub le hx),extend_closed _ small _,
      k+1,by rw [extend_size _ small out,n,pow_succ]⟩
  have bound := best _ larger
  rw [extend_size _ small out] at bound
  have pos := small.affine.1.card_pos
  omega

omit [DecidableEq I] in
theorem affine_power (S : Finset (Word I)) (closed : AffineSet S) : ∃ k : ℕ, S.card = 2^k := by
  obtain ⟨a,ha⟩ := closed.1
  obtain ⟨k,hk⟩ := subspace_power _ (shifted_origin _ closed ha)
  exact ⟨k,(translate_card _ _).symm.trans hk⟩

omit [DecidableEq I] in
theorem enlarge (H S : Finset (Word I)) (sub : Subspace H) (whole : Subspace S) (le : H ⊆ S)
    (d : ℕ) (small : H.card ≤ 2^d) (big : 2^d ≤ S.card) :
    ∃ K, Subspace K ∧ K.card = 2^d ∧ H ⊆ K ∧ K ⊆ S := by
  obtain ⟨r,n⟩ := subspace_power _ sub
  have rd := (Nat.pow_le_pow_iff_right (by decide : 1 < 2)).mp (n.symm.trans_le small)
  clear small
  induction rd with
  | refl => exact ⟨H,sub,n,Subset.rfl,le⟩
  | @step m rm ih =>
    have lt := (Nat.pow_lt_pow_right (by decide : 1 < 2) (Nat.lt_succ_self m)).trans_le big
    obtain ⟨K,hK,nK,inc,inside⟩ := ih lt.le
    obtain ⟨x,hx,out⟩ := exists_mem_notMem_of_card_lt_card (nK.trans_lt lt)
    exact ⟨extend K x,extend_closed _ hK _,by rw [extend_size _ hK out,nK,pow_succ],
      inc.trans (inside_extend _ hK _).1,extend_inside _ _ whole inside hx⟩

theorem affine_enlarge (A : Finset (Word I)) (closed : AffineSet A) (d : ℕ)
    (small : A.card ≤ 2^d) (big : 2^d ≤ Fintype.card (Word I)) :
    ∃ S, AffineSet S ∧ S.card = 2^d ∧ A ⊆ S := by
  obtain ⟨a,ha⟩ := closed.1
  have all : Subspace (univ : Finset (Word I)) := by simp [Subspace]
  obtain ⟨K,sub,n,le,_⟩ := enlarge _ _ (shifted_origin _ closed ha) all (subset_univ _) d
    (by rwa [translate_card]) (by rwa [card_univ])
  refine ⟨translate K a,affine_translate K sub a,(translate_card _ _).trans n,?_⟩
  have h : translate (translate A a) a ⊆ translate K a := image_mono _ le
  rwa [translate_twice] at h

theorem span_criterion (E : Finset (Word I)) (ne : E.Nonempty) (d k : ℕ)
    (dim : Fintype.card I = 2*d) (boundary : 2*k + E.card = 2^d) :
    Ambiguous E k ↔ (hull E).card ≤ 2^d := by
  have total : Fintype.card (Word I) = 2^(2*d) := by simp [Word,dim]
  have square : size I = ((2*k + E.card : ℕ) : ℤ)^2 := by
    rw [size,total,boundary,Nat.mul_comm,pow_mul,Nat.cast_pow]
  rw [critical_iff _ _ square,boundary]
  constructor
  · rintro ⟨S,hS,n,sub⟩
    exact (card_le_card (hull_le sub hS)).trans_eq n
  · intro le
    have big : 2^d ≤ Fintype.card (Word I) := by
      rw [total]
      exact Nat.pow_le_pow_right (by decide) (by omega)
    obtain ⟨S,hS,n,sub⟩ := affine_enlarge _ (hull_closed E ne) d le big
    exact ⟨S,hS,n,(hull_self _).trans sub⟩

end Neo.Geometry.Parity
