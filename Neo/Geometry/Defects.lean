module

public import Neo.Geometry.AverageBit
import Mathlib.Tactic.Ring

/-!
# Changing one entry of an optimal one-bit summary

The same perturbation has three different costs. We compute the effect on
every translation, the least favorable question and the average score.
-/

@[expose] public section

namespace Neo.Geometry.Parity
open Finset
open Interactions (flip_away flip_here)

variable {I : Type} [Fintype I] [DecidableEq I]

omit [Fintype I] [DecidableEq I] in
theorem plus_twice (a : Word I) : Function.Involutive (plus a) := Stability.shift_twice a

omit [Fintype I] [DecidableEq I] in
theorem plus_ne (a : Word I) (ne : a ≠ zero I) (x : Word I) : plus a x ≠ x := by
  intro eq
  apply ne
  funext i
  have h := congrFun eq i
  cases ha : a i <;> cases hx : x i <;> simp [plus,zero,ha,hx] at h ⊢

theorem changed_shift (e : Word I → Bool) (z a : Word I) (ne : a ≠ zero I) :
    autocorrelation (Interactions.flip z e) a =
      autocorrelation e a - 4 * sign (e z) * sign (e (plus a z)) := by
  let g := Interactions.flip z e
  let value := 2 * sign (e z) * sign (e (plus a z))
  have no := plus_ne a ne z
  have row (x : Word I) :
      sign (g x) * sign (g (plus a x)) = sign (e x) * sign (e (plus a x)) -
        (if x = z then value else 0) - (if x = plus a z then value else 0) := by
    by_cases first : x = z
    · subst x
      simp only [g,flip_here,flip_away no,ite_true,ite_eq_right (Ne.symm no),value]
      cases e z <;> cases e (plus a z) <;> decide
    by_cases second : x = plus a z
    · subst x
      simp only [g,plus_twice a z,flip_here,flip_away no,ite_true,ite_eq_right no,value]
      cases e z <;> cases e (plus a z) <;> decide
    have away : plus a x ≠ z := fun h => second ((plus_twice a x).symm.trans (congrArg (plus a) h))
    simp [g,flip_away first,flip_away away,first,second]
  change (∑ x, sign (g x) * sign (g (plus a x))) = _
  simp only [row,sum_sub_distrib,sum_ite_eq',mem_univ,ite_true,autocorrelation,inner,
    Function.comp_apply,value]
  ring

theorem changed_coefficient (e : Word I → Bool) (z s : Word I) :
    coefficient (Interactions.flip z e) s =
      coefficient e s - 2 * sign (e z) * chi s z := by
  have row (x : Word I) : sign (Interactions.flip z e x) * chi s x =
      sign (e x) * chi s x - (if x = z then 2 * sign (e z) * chi s z else 0) := by
    by_cases h : x = z
    · subst x
      simp only [flip_here,ite_true,chi,Function.comp_apply]
      cases e z <;> cases label s z <;> decide
    simp [h,flip_away h]
  simp only [coefficient,inner,Function.comp_apply,row,sum_sub_distrib,sum_ite_eq',
    mem_univ,ite_true]

theorem changed_not_flat (e : Word I → Bool) (h : Flat e) (z : Word I)
    (q : ℤ) (large : 2 ≤ q) (square : size I = q ^ 2) :
    ¬Flat (Interactions.flip z e) := by
  intro wrong
  have left := sq_eq_sq_iff_eq_or_eq_neg.mp ((h (zero I)).trans square)
  have right := sq_eq_sq_iff_eq_or_eq_neg.mp ((wrong (zero I)).trans square)
  rw [changed_coefficient,chi_zero] at right
  cases he : e z <;> simp [he,sign] at right <;> omega

/-- Each absolute correlation moves by exactly two, in one direction or the other. -/
theorem changed_levels (e : Word I → Bool) (h : Flat e) (z s : Word I)
    (q : ℤ) (large : 2 ≤ q) (square : size I = q ^ 2) :
    |coefficient (Interactions.flip z e) s| = q - 2 ∨
    |coefficient (Interactions.flip z e) s| = q + 2 := by
  rw [changed_coefficient,abs_eq (by omega),abs_eq (by omega)]
  have eq := sq_eq_sq_iff_eq_or_eq_neg.mp ((h s).trans square)
  cases e z <;> cases hs : label s z <;> simp [chi,hs,sign] <;> omega

theorem changed_worst (e : Word I → Bool) (h : Flat e) (z : Word I)
    (q : ℤ) (large : 2 ≤ q) (square : size I = q ^ 2) (div : 4 ∣ size I) :
    Guarantees (Interactions.flip z e) (q - 2) ∧
    ∃ s, s ≠ zero I ∧ ∀ read, oneMargin (Interactions.flip z e) s read ≤ q - 2 := by
  let g := Interactions.flip z e
  constructor
  · refine ⟨fun s => xor (orientation g s),fun s ne => ?_⟩
    rw [signed_read]
    change q - 2 ≤ sign (orientation g s) * coefficient g s
    rw [oriented _ _ ne]
    have := changed_levels e h z s q large square
    unfold g
    omega
  · have low : ∃ s, s ≠ zero I ∧ coefficient g s ^ 2 < size I := by
      by_contra! high
      exact changed_not_flat e h z q large square (flat_of_nonzero _ div high)
    obtain ⟨s,ne,small⟩ := low
    have eq : |coefficient g s| = q - 2 := by
      rcases changed_levels e h z s q large square with left | right
      · exact left
      · have bad : q ^ 2 ≤ coefficient g s ^ 2 := by
          rw [sq_le_sq,abs_of_nonneg (by omega : 0 ≤ q)]
          unfold g
          omega
        exact (small.not_ge (square.trans_le bad)).elim
    refine ⟨s,ne,fun read => ?_⟩
    rw [← eq]
    exact (le_abs_self _).trans (sq_le_sq.mp (one_square g s ne read))

/-- The weighted change is linear in the signed coefficient, including at q = 2. -/
theorem level_change (e : Word I → Bool) (h : Flat e) (z s : Word I)
    (q : ℤ) (large : 2 ≤ q) (square : size I = q ^ 2) :
    q * (q - |coefficient (Interactions.flip z e) s|) =
      2 * sign (e z) * (coefficient e s * chi z s) := by
  have sym : chi z s = chi s z := congrArg sign (label_swap _ _)
  rw [changed_coefficient,sym]
  rcases sq_eq_sq_iff_eq_or_eq_neg.mp ((h s).trans square) with eq | eq
  · rw [eq,abs_of_nonneg (by
      cases e z <;> cases hx : label s z <;> simp [chi,hx,sign] <;> omega)]
    ring
  · rw [eq,abs_of_nonpos (by
      cases e z <;> cases hx : label s z <;> simp [chi,hx,sign] <;> omega)]
    ring

theorem changed_mean (e : Word I → Bool) (h : Flat e) (z : Word I)
    (q : ℤ) (large : 2 ≤ q) (square : size I = q ^ 2) :
    (size I - 1) * q - mass (Interactions.flip z e) =
      q + |coefficient (Interactions.flip z e) (zero I)| := by
  let g := Interactions.flip z e
  have total : q * (size I * q - (|coefficient g (zero I)| + mass g)) = 2 * size I := by
    have eq := sum_congr (s₁ := univ) rfl (fun s _ => level_change e h z s q large square)
    rw [← mul_sum,sum_sub_distrib,sum_const,card_univ,nsmul_eq_mul,← mul_sum,inversion,
      ← add_sum_erase _ _ (mem_univ (zero I))] at eq
    rw [show 2 * sign (e z) * (size I * sign (e z)) = 2 * size I by
      cases e z <;> simp [sign]] at eq
    exact eq
  have eq : size I * q - (|coefficient g (zero I)| + mass g) = 2 * q := by
    apply mul_left_cancel₀ (by omega : q ≠ 0)
    rw [total,square]
    ring
  change _ - mass g = q + |coefficient g (zero I)|
  rw [sub_mul,one_mul]
  omega

end Neo.Geometry.Parity
