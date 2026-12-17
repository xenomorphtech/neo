module

public import Neo.Geometry.Nearest

/-!
# Translates and the annihilator of a binary subspace

Work with the same Boolean words, XOR and finite sums as the prediction
problem. A row is a translate of the subspace through zero. Every input
belongs to exactly one row.
-/

@[expose] public section

namespace Neo.Geometry.Parity
open Finset

variable {I : Type} [Fintype I] [DecidableEq I]

def Subspace (H : Finset (Word I)) :=
  zero I ∈ H ∧ ∀ x ∈ H, ∀ y ∈ H, plus x y ∈ H

def translate (H : Finset (Word I)) (x : Word I) := H.image (plus x)

def rows (H : Finset (Word I)) := univ.image (translate H)

def rowOf (H : Finset (Word I)) (x : Word I) : ↥(rows H) :=
  ⟨translate H x,mem_image_of_mem _ (mem_univ _)⟩

omit [Fintype I] [DecidableEq I] in
theorem plus_comm (x y : Word I) : plus x y = plus y x := funext fun _ => Bool.xor_comm _ _

omit [Fintype I] [DecidableEq I] in
theorem plus_assoc (x y z : Word I) : plus (plus x y) z = plus x (plus y z) :=
  funext fun _ => Bool.xor_assoc _ _ _

omit [Fintype I] [DecidableEq I] in
theorem plus_zero (x : Word I) : plus x (zero I) = x := by funext i; simp [plus,zero]

omit [Fintype I] [DecidableEq I] in
theorem plus_self (x : Word I) : plus x x = zero I := by funext i; simp [plus,zero]

omit [DecidableEq I] in
theorem translated_mem (H : Finset (Word I)) (x y : Word I) :
    y ∈ translate H x ↔ plus x y ∈ H := by
  constructor
  · intro h
    obtain ⟨z,hz,rfl⟩ := mem_image.mp h
    rwa [plus_twice x z]
  · exact fun h => mem_image.mpr ⟨_,h,plus_twice x y⟩

omit [DecidableEq I] in
theorem translate_card (H : Finset (Word I)) (x : Word I) :
    (translate H x).card = H.card := card_image_of_injective _ (plus_twice _).injective

omit [Fintype I] [DecidableEq I] in
theorem Subspace.affine {H : Finset (Word I)} (h : Subspace H) : AffineSet H :=
  ⟨⟨_,h.1⟩,fun _ hx _ hy _ hz => h.2 _ (h.2 _ hx _ hy) _ hz⟩

omit [DecidableEq I] in
theorem shifted_origin (A : Finset (Word I)) (closed : AffineSet A)
    {a : Word I} (ha : a ∈ A) : Subspace (translate A a) := by
  refine ⟨(translated_mem _ _ _).mpr (by rwa [plus_zero]),?_⟩
  intro x hx y hy
  rw [translated_mem] at hx hy ⊢
  have h := closed.2 a ha (plus a x) hx (plus a y) hy
  rw [plus_twice a x,← plus_assoc,plus_comm x a,plus_assoc] at h
  exact h

omit [DecidableEq I] in
theorem translate_twice (A : Finset (Word I)) (a : Word I) :
    translate (translate A a) a = A := by
  ext x
  rw [translated_mem,translated_mem,plus_twice a x]

theorem same_row (H : Finset (Word I)) (sub : Subspace H) (x y : Word I) :
    rowOf H x = rowOf H y ↔ plus x y ∈ H := by
  constructor
  · intro eq
    have h : y ∈ (rowOf H y).val := (translated_mem _ _ _).mpr (by rw [plus_self]; exact sub.1)
    rw [← eq] at h
    exact (translated_mem _ _ _).mp h
  · intro both
    apply Subtype.ext
    change translate H x = translate H y
    ext z
    rw [translated_mem,translated_mem]
    have step (a b : Word I) (h : plus a b ∈ H) (hz : plus b z ∈ H) : plus a z ∈ H := by
      have ok := sub.2 _ h _ hz
      rwa [plus_assoc,plus_twice b z] at ok
    exact ⟨step y x (by rwa [plus_comm]),step x y both⟩

theorem row_has_rep (H : Finset (Word I)) (r : ↥(rows H)) : ∃ x, rowOf H x = r := by
  obtain ⟨x,_,eq⟩ := mem_image.mp r.property
  exact ⟨x,Subtype.ext eq⟩

theorem in_row (H : Finset (Word I)) (sub : Subspace H) (r : ↥(rows H)) (x : Word I) :
    x ∈ r.val ↔ rowOf H x = r := by
  obtain ⟨y,rfl⟩ := row_has_rep H r
  rw [same_row H sub,plus_comm]
  exact translated_mem _ _ _

theorem row_partition (H : Finset (Word I)) (sub : Subspace H) {R : Type} [AddCommMonoid R]
    (f : Word I → R) : ∑ x, f x = ∑ r : ↥(rows H), ∑ x ∈ r.val, f x := by
  have row (r : ↥(rows H)) :
      (∑ x ∈ r.val, f x) = ∑ x, if rowOf H x = r then f x else 0 := by
    have eq : r.val = univ.filter fun x => rowOf H x = r := by
      ext x
      rw [in_row H sub,mem_filter,and_iff_right (mem_univ _)]
    rw [eq,sum_filter]
  simp only [row]
  rw [sum_comm]
  simp

theorem row_count (H : Finset (Word I)) (sub : Subspace H) :
    (rows H).card * H.card = Fintype.card (Word I) := by
  have same (r : ↥(rows H)) : r.val.card = H.card := by
    obtain ⟨x,rfl⟩ := row_has_rep H r
    exact translate_card _ _
  have h := row_partition H sub (fun _ => 1 : Word I → ℕ)
  simpa [same] using h.symm

def annihilator (H : Finset (Word I)) := univ.filter fun t => ∀ x ∈ H, label t x = false

theorem annihilator_subspace (H : Finset (Word I)) : Subspace (annihilator H) := by
  constructor
  · simp [annihilator,label_zero]
  · intro x hx y hy
    simp only [annihilator,mem_filter,mem_univ,true_and] at hx hy ⊢
    intro z hz
    rw [label_plus,hx z hz,hy z hz]
    rfl

theorem on_subspace (H : Finset (Word I)) (sub : Subspace H) (t : Word I) :
    restricted H t = if t ∈ annihilator H then (H.card : ℤ) else 0 := by
  by_cases ht : t ∈ annihilator H
  · rw [ite_eq_left ht]
    have each (x : Word I) (hx : x ∈ H) : chi t x = 1 := by
      rw [chi,Function.comp_apply,(mem_filter.mp ht).2 x hx]
      rfl
    rw [restricted,sum_congr rfl each,sum_const,nsmul_eq_mul,mul_one]
  rw [ite_eq_right ht]
  by_contra nz
  apply ht
  refine mem_filter.mpr ⟨mem_univ _,fun x hx => ?_⟩
  rw [restricted_nonzero _ sub.affine _ nz hx sub.1,label_swap,label_zero]

theorem annihilator_count (H : Finset (Word I)) (sub : Subspace H) :
    (annihilator H).card * H.card = Fintype.card (Word I) := by
  have eq := plane_inversion H (zero I)
  have one (t : Word I) : chi t (zero I) = 1 := by
    rw [chi,Function.comp_apply,label_swap,label_zero]
    rfl
  simp only [one,mul_one,ite_eq_left sub.1,on_subspace H sub,sum_ite_mem,univ_inter,sum_const,
    nsmul_eq_mul,size] at eq
  exact_mod_cast eq

end Neo.Geometry.Parity
