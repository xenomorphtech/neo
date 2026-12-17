module

public import Neo.Geometry.Separation

/-!
# Detecting affine subsets by all parity questions

A nonempty subset of the binary cube is an affine subspace precisely
when each parity is either balanced or constant on that subset.
-/

@[expose] public section

namespace Neo.Geometry.Parity
open Finset

variable {I X : Type} [Fintype I] [DecidableEq I]

def AffineSet (A : Finset (Word I)) :=
  A.Nonempty ∧ ∀ a ∈ A, ∀ b ∈ A, ∀ c ∈ A, plus (plus a b) c ∈ A

def AffineOn (e : Word I → Bool) (A : Finset (Word I)) :=
  ∃ t b, ∀ x ∈ A, e x = (b ^^ label t x)

def restricted (A : Finset (Word I)) (t : Word I) := ∑ x ∈ A, chi t x

def Extreme (m v : ℤ) : Prop := v = 0 ∨ v = m ∨ v = -m

theorem constant_signs (s : Finset X) (g : X → Bool)
    (maximal : (∑ x ∈ s, sign (g x)) = s.card ∨ (∑ x ∈ s, sign (g x)) = -(s.card : ℤ)) :
    ∃ b, ∀ x ∈ s, g x = b := by
  rcases maximal with pos | neg
  · have le (x : X) (_ : x ∈ s) : sign (g x) ≤ 1 := by cases g x <;> decide
    have eq := (sum_eq_sum_iff_of_le le).mp (by simpa using pos)
    refine ⟨false,fun x hx => ?_⟩
    have row := eq x hx
    cases h : g x <;> simp [sign,h] at row ⊢
  · have le (x : X) (_ : x ∈ s) : -1 ≤ sign (g x) := by cases g x <;> decide
    have eq := (sum_eq_sum_iff_of_le le).mp (by simpa using neg.symm)
    refine ⟨true,fun x hx => ?_⟩
    have row := eq x hx
    cases h : g x <;> simp [sign,h] at row ⊢

omit [DecidableEq I] in
theorem restricted_constant (A : Finset (Word I)) (t : Word I)
    (edge : restricted A t = A.card ∨ restricted A t = -(A.card : ℤ)) :
    ∃ b, ∀ x ∈ A, label t x = b :=
  constant_signs A (label t) edge

theorem plane_inversion (A : Finset (Word I)) (x : Word I) :
    (∑ t, restricted A t * chi t x) = if x ∈ A then size I else 0 := by
  simp only [restricted,sum_mul]
  rw [sum_comm]
  simp [column]

theorem affine_of_extreme (A : Finset (Word I)) (ne : A.Nonempty)
    (edge : ∀ t, Extreme A.card (restricted A t)) : AffineSet A := by
  refine ⟨ne,?_⟩
  intro x hx y hy z hz
  have same : (∑ t, restricted A t * chi t (plus (plus x y) z)) =
      ∑ t, restricted A t * chi t x := by
    refine sum_congr rfl fun t _ => ?_
    rcases edge t with none | high
    · simp [none]
    · obtain ⟨b,fixed⟩ := restricted_constant _ _ high
      rw [chi_add,chi_add]
      simp only [chi,Function.comp_apply,fixed x hx,fixed y hy,fixed z hz]
      cases b <;> simp [sign]
  rw [plane_inversion,plane_inversion,ite_eq_left hx] at same
  by_contra out
  rw [ite_eq_right out] at same
  exact size_pos.ne' same.symm

theorem restriction_shift (A : Finset (Word I)) (closed : AffineSet A) (t : Word I)
    {a b : Word I} (ha : a ∈ A) (hb : b ∈ A) :
    restricted A t = chi t (plus a b) * restricted A t := by
  let u := plus (plus a b)
  have stay (x : Word I) (hx : x ∈ A) : u x ∈ A := closed.2 _ ha _ hb _ hx
  have twice : Function.Involutive u := plus_twice _
  symm
  rw [restricted,mul_sum]
  exact sum_bij (fun x _ => u x) stay (fun _ _ _ _ eq => twice.injective eq)
    (fun y hy => ⟨u y,stay y hy,twice y⟩) (fun x _ => (chi_add _ _ _).symm)

theorem restricted_nonzero (A : Finset (Word I)) (closed : AffineSet A) (t : Word I)
    (nz : restricted A t ≠ 0) {a b : Word I} (ha : a ∈ A) (hb : b ∈ A) :
    label t a = label t b := by
  have eq := restriction_shift A closed t ha hb
  rw [chi_add] at eq
  simp only [chi,Function.comp_apply] at eq
  cases h : label t a <;> cases k : label t b <;> simp [sign,h,k] at eq ⊢ <;> omega

theorem extreme_of_affine (A : Finset (Word I)) (closed : AffineSet A) (t : Word I) :
    Extreme A.card (restricted A t) := by
  by_cases nz : restricted A t = 0
  · exact Or.inl nz
  obtain ⟨a,ha⟩ := closed.1
  have fixed : restricted A t = ∑ _x ∈ A, sign (label t a) :=
    sum_congr rfl fun _ hx => congrArg sign (restricted_nonzero _ closed _ nz hx ha)
  rw [fixed,sum_const,nsmul_eq_mul]
  cases h : label t a <;> simp [Extreme,sign]

theorem affine_iff_extreme (A : Finset (Word I)) (ne : A.Nonempty) :
    AffineSet A ↔ ∀ t, Extreme A.card (restricted A t) :=
  ⟨extreme_of_affine _,affine_of_extreme _ ne⟩

end Neo.Geometry.Parity
