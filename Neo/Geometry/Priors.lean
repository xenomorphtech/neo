module

public import Neo.Geometry.Capacity
import Mathlib.Tactic.Ring

/-!
# Unequal source weights and unused observations

A distribution on the input cube may already predict some parities
without any observation. We count this contribution exactly and keep both
read and occupancy bounds in the same units.
-/

@[expose] public section

namespace Neo.Geometry.Parity
open Finset Interactions

variable {I J Z : Type} [Fintype I] [DecidableEq I]

def weighted (w : Word I → ℕ) (f : Word I → Bool) (x : Word I) : ℤ :=
  (w x : ℤ) * sign (f x)

def biasCount (w : Word I → ℕ) (s : Word I) (f : Word I → Bool) :=
  inner (chi s) (weighted w f)

theorem weighted_correct (w : Word I → ℕ) (s : Word I) (f : Word I → Bool) :
    biasCount w s f = 2 * (∑ x, (w x : ℤ) * hit (label s x) (f x)) - ∑ x, (w x : ℤ) := by
  rw [biasCount,inner,mul_sum,← sum_sub_distrib]
  refine sum_congr rfl fun x _ => ?_
  simp only [chi,weighted,Function.comp_apply]
  cases label s x <;> cases f x <;> simp [hit,sign] <;> ring

theorem weighted_norm (w : Word I → ℕ) (f : Word I → Bool) :
    inner (weighted w f) (weighted w f) = ∑ x, (w x : ℤ) ^ 2 := by
  apply sum_congr rfl
  intro x _
  cases h : f x <;> simp [weighted,h,sign,sq]

/-- With no reads, even a constant guess for each mask attains this exact
sum of squared biases. Normalize by the square of the total weight. -/
theorem no_reads (w : Word I → ℕ) (guess : Word I → Bool) :
    (∑ s, biasCount w s (fun _ => guess s) ^ 2) =
      size I * (∑ x, (w x : ℤ) ^ 2) := by
  let u (x : Word I) := (w x : ℤ)
  have row (s : Word I) : biasCount w s (fun _ => guess s) = inner (chi s) u * sign (guess s) := by
    simp only [biasCount,weighted,inner,u,sum_mul,mul_assoc]
  have eq (b : Bool) : sign b ^ 2 = 1 := by cases b <;> decide
  simp only [row,mul_pow,eq,mul_one,frame]
  simp [inner,u,sq]

theorem occupied_bound [DecidableEq Z] (w : Word I → ℕ) (e : Word I → Z)
    (decode : Word I → Z → Bool) :
    (∑ s, biasCount w s (decode s ∘ e) ^ 2) ≤
      (univ.image e).card * size I * (∑ x, (w x : ℤ) ^ 2) := by
  let g (z : Z) (x : Word I) : ℤ := if e x = z then w x else 0
  apply span_bound chi (size I) frame size_pos.le g (univ.image e)
    (fun s => weighted w (decode s ∘ e)) _ (sum_nonneg fun _ _ => sq_nonneg _)
  · exact fun s => (weighted_norm w _).le
  · intro s v orth
    calc
      _ = ∑ z ∈ univ.image e, inner v (g z) * sign (decode s z) := by
        simp only [inner,g,weighted,Function.comp_apply,sum_mul]
        rw [sum_comm]
        refine sum_congr rfl fun x _ => ?_
        simp only [mul_ite,mul_zero,ite_mul,zero_mul,sum_ite_eq,mem_image_of_mem e (mem_univ x),
          ite_true,mul_assoc]
      _ = 0 := sum_eq_zero fun z hz => by rw [orth _ hz,zero_mul]

variable [Fintype J] [DecidableEq J]

theorem weighted_budget (w : Word I → ℕ) (e : Word I → Word J) (k : ℕ)
    (t : Word I → Tree J) (budget : ∀ s y, (t s).cost y ≤ k) :
    (∑ s, biasCount w s (fun x => (t s).run (e x)) ^ 2) ≤
      (low J k).card * size I * (∑ x, (w x : ℤ) ^ 2) := by
  let g (r : Word J) (x : Word I) := (w x : ℤ) * chi r (e x)
  apply span_bound chi (size I) frame size_pos.le g (low J k)
    (fun s => weighted w (fun x => (t s).run (e x))) _ (sum_nonneg fun _ _ => sq_nonneg _)
  · exact fun s => (weighted_norm w _).le
  · intro s v orth
    have h (r : Word J) (hr : r ∈ low J k) :
        inner (fun x => v x * w x) (chi r ∘ e) = 0 := by
      simpa only [inner,Function.comp_apply,mul_assoc,g] using orth r hr
    simpa only [inner,Function.comp_apply,mul_assoc,weighted] using tree_in_span e k _ (budget s) _ h

theorem combined_bound (w : Word I → ℕ) (e : Word I → Word J) (k : ℕ)
    (t : Word I → Tree J) (budget : ∀ s y, (t s).cost y ≤ k) :
    (∑ s, biasCount w s (fun x => (t s).run (e x)) ^ 2) ≤
      (min (low J k).card (univ.image e).card : ℕ) * size I * (∑ x, (w x : ℤ) ^ 2) := by
  rcases le_total (low J k).card (univ.image e).card with h | h
  · rw [min_eq_left h]
    exact weighted_budget _ _ _ _ budget
  · rw [min_eq_right h]
    exact occupied_bound w e (fun s y => (t s).run y)

end Neo.Geometry.Parity
