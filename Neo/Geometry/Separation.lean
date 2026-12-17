module

public import Neo.Geometry.Defects
import Mathlib.Tactic.Ring

/-!
# Separation of optimal one-bit summaries

Flat spectra impose a minimum Hamming distance on truth tables. A family
built by choosing a different parity on each row attains it.
-/

@[expose] public section

namespace Neo.Geometry.Parity
open Finset

variable {X I : Type} [Fintype X] [Fintype I] [DecidableEq I]

def distance (e g : X → Bool) := (univ.filter fun x => e x ≠ g x).card

theorem coefficient_distance (e g : Word I → Bool) (s : Word I) :
    |coefficient e s - coefficient g s| ≤ 2 * (distance e g : ℤ) := by
  rw [coefficient,coefficient,inner,inner,← sum_sub_distrib]
  apply (abs_sum_le_sum_abs _ _).trans
  unfold distance
  rw [← sum_boole,mul_sum]
  apply sum_le_sum
  intro x _
  simp only [Function.comp_apply,chi]
  cases e x <;> cases g x <;> cases label s x <;> decide

/-- Each changed label can cost at most two units of margin, uniformly
over all nonconstant questions. -/
theorem nearby (e g : Word I → Bool) (q : ℤ) (pos : 0 < q) (square : size I = q ^ 2)
    (opt : Flat e) : Guarantees g (q - 2 * distance e g) := by
  refine ⟨fun s => xor (orientation g s),fun s ne => ?_⟩
  rw [signed_read]
  change _ ≤ sign (orientation g s) * coefficient g s
  rw [oriented _ _ ne]
  have eq := (abs_eq pos.le).mpr (sq_eq_sq_iff_eq_or_eq_neg.mp ((opt s).trans square))
  have le := (abs_sub_abs_le_abs_sub _ _).trans (coefficient_distance e g s)
  omega

theorem coefficient_injective :
    Function.Injective (coefficient (I := I)) := by
  intro f g same
  funext x
  have inv := inversion f x
  rw [same,inversion] at inv
  have eq := mul_left_cancel₀ size_pos.ne' inv
  cases hf : f x <;> cases hg : g x <;> simp [hf,hg,sign] at eq ⊢

/-- Any two distinct optimal summaries in 2d dimensions differ on at
least the square root of the number of states. -/
theorem minimum_distance (e g : Word I → Bool) (he : Flat e) (hg : Flat g)
    (ne : e ≠ g) (q : ℤ) (square : size I = q ^ 2) :
    q ≤ (distance e g : ℤ) := by
  obtain ⟨s,diff⟩ := Function.ne_iff.mp (coefficient_injective.ne ne)
  have left := sq_eq_sq_iff_eq_or_eq_neg.mp ((he s).trans square)
  have right := sq_eq_sq_iff_eq_or_eq_neg.mp ((hg s).trans square)
  have le := abs_sub_le_iff.mp (coefficient_distance e g s)
  omega

/-- Row a stores the parity indexed by p(a), possibly complemented by h(a). -/
def rowCode (p : Equiv.Perm (Word I)) (h : Word I → Bool) (x : Word (I ⊕ I)) :=
  xor (h (splitWord I x).1) (label (p (splitWord I x).1) (splitWord I x).2)

theorem row_coefficient (p : Equiv.Perm (Word I)) (h : Word I → Bool) (s : Word (I ⊕ I)) :
    coefficient (rowCode p h) s =
      let a := p.symm (splitWord I s).2
      sign (h a) * chi (splitWord I s).1 a * size I := by
  let u := (splitWord I s).1
  let v := (splitWord I s).2
  unfold coefficient inner
  rw [← Equiv.sum_comp (splitWord I).symm,Fintype.sum_prod_type]
  have row (x : Word I) :
      (∑ y : Word I, (sign ∘ rowCode p h) ((splitWord I).symm (x,y)) *
        chi s ((splitWord I).symm (x,y))) = sign (h x) * chi u x * inner (chi (p x)) (chi v) := by
    rw [inner,mul_sum]
    apply sum_congr rfl
    intro y _
    simp only [Function.comp_apply,rowCode,Equiv.apply_symm_apply,chi,label_split,sign_xor,u,v]
    ring
  simp_rw [row,orthogonal,← p.eq_symm_apply,mul_ite,mul_zero]
  rw [sum_ite_eq' _ (p.symm v) _]
  simp [u,v]

theorem row_flat (p : Equiv.Perm (Word I)) (h : Word I → Bool) : Flat (rowCode p h) := by
  intro s
  simp only [row_coefficient,mul_pow,chi,Function.comp_apply,sign_square,one_mul,size_blocks]

theorem row_unique (p r : Equiv.Perm (Word I)) (h k : Word I → Bool)
    (same : rowCode p h = rowCode r k) : p = r ∧ h = k := by
  have eq (x y : Word I) : xor (h x) (label (p x) y) = xor (k x) (label (r x) y) := by
    simpa [rowCode] using congrFun same ((splitWord I).symm (x,y))
  have first : p = r := by
    ext x : 1
    apply signed_unique _ _ (xor (h x) (k x))
    intro y
    have row := congrArg (xor (h x)) (eq x y)
    simpa [Bool.xor_assoc] using row
  subst r
  exact ⟨rfl,funext fun x => Bool.xor_left_inj.mp (eq x (zero I))⟩

theorem row_distance (p : Equiv.Perm (Word I)) (h k : Word I → Bool) :
    distance (rowCode p h) (rowCode p k) = distance h k * Fintype.card (Word I) := by
  unfold distance
  rw [card_filter,card_filter,← Equiv.sum_comp (splitWord I).symm,Fintype.sum_prod_type,sum_mul]
  refine sum_congr rfl fun a _ => ?_
  by_cases he : h a = k a <;> simp [rowCode,he]

theorem distance_attained (p : Equiv.Perm (Word I)) (h : Word I → Bool) (a : Word I) :
    distance (rowCode p h) (rowCode p (Interactions.flip a h)) = Fintype.card (Word I) := by
  have one : distance h (Interactions.flip a h) = 1 := by
    have eq : (univ.filter fun i => h i ≠ Interactions.flip a h i) = {a} := by
      ext i
      by_cases he : i = a <;> simp [Interactions.flip,he]
    rw [distance,eq,card_singleton]
  rw [row_distance,one,one_mul]

end Neo.Geometry.Parity
