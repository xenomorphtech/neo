module

public import Neo.Geometry.AffineSets

/-!
# The geometry of minimum edits

At the smallest possible distance between optimal tables the edited
locations form an affine subspace, and the original bit is affine on it.
Conversely these two properties suffice to preserve flatness.
-/

@[expose] public section

namespace Neo.Geometry.Parity
open Finset

variable {I : Type} [Fintype I] [DecidableEq I]

def toggle (e : Word I → Bool) (A : Finset (Word I)) (x : Word I) :=
  if x ∈ A then !e x else e x

def localSum (e : Word I → Bool) (A : Finset (Word I)) (s : Word I) :=
  ∑ x ∈ A, sign (e x) * chi s x

def disagreements (e g : Word I → Bool) := univ.filter fun x => e x ≠ g x

theorem toggled_set (e : Word I → Bool) (A : Finset (Word I)) :
    disagreements e (toggle e A) = A := by
  ext x
  by_cases h : x ∈ A <;> simp [disagreements,toggle,h]

theorem toggle_diff (e g : Word I → Bool) : toggle e (disagreements e g) = g := by
  funext x
  cases h : e x <;> cases k : g x <;> simp [disagreements,toggle,h,k]

theorem local_difference (e : Word I → Bool) (A : Finset (Word I)) (s : Word I) :
    coefficient e s - coefficient (toggle e A) s = 2 * localSum e A s := by
  rw [coefficient,coefficient,inner,inner,← sum_sub_distrib]
  have row (x : Word I) : sign (e x) * chi s x - sign (toggle e A x) * chi s x =
      if x ∈ A then 2 * (sign (e x) * chi s x) else 0 := by
    by_cases hx : x ∈ A
    · cases h : e x <;> simp [toggle,hx,h,sign] <;> omega
    · simp [toggle,hx]
  simp only [Function.comp_apply,row,sum_ite_mem,univ_inter,localSum,mul_sum]

theorem local_extreme (e : Word I → Bool) (A : Finset (Word I)) (he : Flat e)
    (hg : Flat (toggle e A)) (square : size I = (A.card : ℤ) ^ 2) (s : Word I) :
    Extreme A.card (localSum e A s) := by
  have before := sq_eq_sq_iff_eq_or_eq_neg.mp ((he s).trans square)
  have after := sq_eq_sq_iff_eq_or_eq_neg.mp ((hg s).trans square)
  have step := local_difference e A s
  unfold Extreme
  omega

theorem affine_restriction (e : Word I → Bool) (A : Finset (Word I)) (ne : A.Nonempty)
    (he : Flat e) (hg : Flat (toggle e A)) (square : size I = (A.card : ℤ) ^ 2) :
    AffineOn e A := by
  obtain ⟨x,hx⟩ := ne
  have different : e ≠ toggle e A := by
    intro eq
    have bad := congrFun eq x
    simp [toggle,hx] at bad
  obtain ⟨s,hs⟩ := Function.ne_iff.mp (coefficient_injective.ne different)
  have nz : localSum e A s ≠ 0 := by
    have step := local_difference e A s
    omega
  have edge := (local_extreme e A he hg square s).resolve_left nz
  have eq : localSum e A s = ∑ y ∈ A, sign (e y ^^ label s y) := by
    simp only [localSum,sign_xor,chi,Function.comp_apply]
  rw [eq] at edge
  obtain ⟨b,same⟩ := constant_signs A (fun y => e y ^^ label s y) edge
  refine ⟨s,b,fun y hy => ?_⟩
  rw [← same y hy]
  simp

theorem local_restricted (e : Word I → Bool) (A : Finset (Word I)) (t : Word I) (b : Bool)
    (h : ∀ x ∈ A, e x = (b ^^ label t x)) (s : Word I) :
    localSum e A s = sign b * restricted A (plus t s) := by
  rw [localSum,restricted,mul_sum]
  apply sum_congr rfl
  intro x hx
  simp only [h x hx,chi,label_plus,Function.comp_apply,sign_xor,mul_assoc]

theorem extreme_sign (b : Bool) (q v : ℤ) : Extreme q (sign b * v) ↔ Extreme q v := by
  cases b <;> simp [Extreme,sign]
  omega

theorem set_of_toggle (e : Word I → Bool) (A : Finset (Word I)) (ne : A.Nonempty)
    (he : Flat e) (hg : Flat (toggle e A)) (square : size I = (A.card : ℤ) ^ 2) :
    AffineSet A := by
  obtain ⟨t,b,h⟩ := affine_restriction _ _ ne he hg square
  apply affine_of_extreme _ ne
  intro s
  have edge := local_extreme _ _ he hg square (plus t s)
  rwa [local_restricted e A t b h,plus_twice t s,extreme_sign] at edge

theorem flat_of_all (g : Word I → Bool) (large : ∀ s, size I ≤ coefficient g s ^ 2) :
    Flat g := by
  have eq : (∑ s, coefficient g s ^ 2) = ∑ _s : Word I, size I := by
    rw [sum_const,card_univ,nsmul_eq_mul]
    exact (energy g).trans (sq _)
  exact fun s => ((sum_eq_sum_iff_of_le (fun t _ => large t)).mp eq.symm s (mem_univ s)).symm

theorem affine_toggle (e : Word I → Bool) (A : Finset (Word I)) (he : Flat e)
    (square : size I = (A.card : ℤ) ^ 2) (closed : AffineSet A) (affine : AffineOn e A) :
    Flat (toggle e A) := by
  obtain ⟨t,b,h⟩ := affine
  apply flat_of_all
  intro s
  have edge : Extreme A.card (localSum e A s) := by
    rw [local_restricted e A t b h,extreme_sign]
    exact extreme_of_affine _ closed _
  have before := sq_eq_sq_iff_eq_or_eq_neg.mp ((he s).trans square)
  have eq := local_difference e A s
  rw [square,sq_le_sq,abs_of_nonneg (Int.natCast_nonneg _),le_abs]
  unfold Extreme at edge
  omega

theorem nearest_iff (e : Word I → Bool) (A : Finset (Word I)) (he : Flat e)
    (square : size I = (A.card : ℤ) ^ 2) :
    Flat (toggle e A) ↔ AffineSet A ∧ AffineOn e A := by
  have ne : A.Nonempty := by
    by_contra h
    rw [not_nonempty_iff_eq_empty.mp h,card_empty,Nat.cast_zero,zero_pow (by decide : 2 ≠ 0)] at square
    exact size_pos.ne' square
  exact ⟨fun hg => ⟨set_of_toggle _ _ ne he hg square,affine_restriction _ _ ne he hg square⟩,
    fun pair => affine_toggle _ _ he square pair.1 pair.2⟩

theorem nearest_geometry (e g : Word I → Bool) (he : Flat e) (hg : Flat g)
    (square : size I = (distance e g : ℤ) ^ 2) :
    AffineSet (disagreements e g) ∧ AffineOn e (disagreements e g) := by
  apply (nearest_iff e (disagreements e g) he square).mp
  rwa [toggle_diff]

end Neo.Geometry.Parity
