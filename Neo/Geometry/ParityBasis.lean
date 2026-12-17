module

public import Neo.Geometry.Queries
public import Mathlib.Algebra.Order.BigOperators.Ring.Finset
import Mathlib.Tactic.Ring

/-!
# The parity basis on a finite cube

Masks and words share the same type. All inner products are unnormalized
integer sums, so every bound below is exact, including in dimension zero.
-/

@[expose] public section

namespace Neo.Geometry.Parity
open Finset Interactions

variable {I X : Type}

abbrev Word (I : Type) := I → Bool

def sign (b : Bool) : ℤ := if b then -1 else 1

def inner [Fintype X] (f g : X → ℤ) : ℤ := ∑ x, f x * g x

theorem inner_comm [Fintype X] (f g : X → ℤ) : inner f g = inner g f :=
  sum_congr rfl fun _ _ => mul_comm _ _

theorem inner_self [Fintype X] (u : X → Bool) :
    inner (sign ∘ u) (sign ∘ u) = Fintype.card X := by
  have sq (b : Bool) : sign b * sign b = 1 := by cases b <;> decide
  simp [inner,sq]

theorem inner_correct [Fintype X] (u v : X → Bool) :
    inner (sign ∘ u) (sign ∘ v) = 2 * (correct u v : ℤ) - Fintype.card X := by
  have row (a b : Bool) : sign a * sign b = 2 * (hit a b : ℤ) - 1 := by
    cases a <;> cases b <;> decide
  simp [inner,row,correct,Nat.cast_sum,mul_sum,sum_sub_distrib]

variable [Fintype I] [DecidableEq I]

def support (s : Word I) : Finset I := univ.filter fun i => s i

def low (I : Type) [Fintype I] [DecidableEq I] (k : ℕ) : Finset (Word I) :=
  univ.filter fun s => (support s).card ≤ k

def size (I : Type) [Fintype I] [DecidableEq I] : ℤ := Fintype.card (Word I)

theorem size_pos : 0 < size I := Nat.cast_pos.mpr Fintype.card_pos

def label (s x : Word I) : Bool := parity (fun i => s i && x i)

def chi (s : Word I) : Word I → ℤ := sign ∘ label s

omit [DecidableEq I] in
theorem label_swap (s x : Word I) : label s x = label x s := by
  unfold label
  exact congrArg parity (funext fun i => Bool.and_comm _ _)

omit [DecidableEq I] in
theorem label_supported (s : Word I) : Supported (support s) (label s) := by
  intro x y h
  unfold label
  apply congrArg parity
  funext i
  cases hi : s i
  · simp
  · exact congrArg (fun b => true && b) (h _ (by simp [support,hi]))

theorem label_flip (s : Word I) (i : I) (x : Word I) :
    label s (Interactions.flip i x) = xor (s i) (label s x) := by
  cases h : s i with
  | false => simpa [h] using ignore (label_supported s) (i := i) (by simp [support,h]) x
  | true =>
    have eq : (fun j => s j && Interactions.flip i x j) =
        Interactions.flip i (fun j => s j && x j) := by
      funext j
      by_cases hj : j = i <;> simp [Interactions.flip,hj,h]
    simp only [label, eq, parity_flip,Bool.true_xor]

theorem orthogonal (s t : Word I) : inner (chi s) (chi t) = if s = t then size I else 0 := by
  by_cases h : s = t
  · subst t
    rw [ite_eq_left rfl]
    exact inner_self _
  rw [ite_eq_right h]
  obtain ⟨i,hi⟩ := Function.ne_iff.mp h
  let v (x : Word I) := chi s x * chi t x
  have changeSign (x : Word I) : v (Interactions.flip i x) = -v x := by
    simp only [v,chi,Function.comp_apply,label_flip]
    cases a : s i <;> cases b : t i <;> cases label s x <;> cases label t x <;>
      first | decide | simp [a,b] at hi
  have eq := Equiv.sum_comp (flip_twice i).toPerm v
  change (∑ x, v (Interactions.flip i x)) = ∑ x, v x at eq
  simp only [changeSign,sum_neg_distrib] at eq
  exact neg_eq_self.mp eq

theorem column (x y : Word I) : (∑ s, chi s x * chi s y) = if x = y then size I else 0 := by
  have sym (s z : Word I) : chi s z = chi z s := congrArg sign (label_swap _ _)
  simp_rw [fun s => sym s x, fun s => sym s y]
  exact orthogonal _ _

/-- The matrix of parities divided by the square root of the cube size is orthogonal. -/
theorem parseval (u v : Word I → ℤ) :
    (∑ s, inner u (chi s) * inner v (chi s)) = size I * inner u v := by
  calc
    _ = ∑ x, ∑ y, ∑ s, u x * v y * (chi s x * chi s y) := by
      simp only [inner,sum_mul_sum]
      rw [sum_comm]
      apply sum_congr rfl
      intro x _
      rw [sum_comm]
      exact sum_congr rfl fun y _ => sum_congr rfl fun s _ => by ring
    _ = _ := by
      simp only [← mul_sum,column,mul_ite,mul_zero,sum_ite_eq,mem_univ,ite_true,inner]
      rw [mul_comm, sum_mul]

theorem energy (u : Word I → Bool) : (∑ s, inner (sign ∘ u) (chi s) ^ 2) = size I ^ 2 := by
  simp only [sq,parseval,inner_self]
  rfl

/-- A depth cap rules out all correlations with larger masks, even for
adaptive queries that choose different coordinates on different paths. -/
theorem high_zero (k : ℕ) (t : Tree I) (budget : ∀ w, t.cost w ≤ k)
    (s : Word I) (large : s ∉ low I k) :
    inner (sign ∘ (fun w => t.run w)) (chi s) = 0 := by
  have big : k < (support s).card := by simpa [low] using large
  let idx : (support s) ↪ I := Function.Embedding.subtype _
  have opp (j : support s) (w : Word I) :
      label s (Interactions.flip (idx j) w) = !label s w := by
    have hj : s (idx j) = true := (mem_filter.mp j.property).2
    simp [label_flip,hj]
  have half := Tree.hard_budget idx (label s) opp t
    (fun w => by rw [Fintype.card_coe]; exact (budget w).trans_lt big)
  rw [inner_comm,chi,inner_correct]
  omega

/-- The squared correlation with a decision tree is at most the energy
on low-weight masks. Neither the mask set nor its size depends on the tree. -/
theorem projection (u : Word I → ℤ) (k : ℕ) (t : Tree I) (budget : ∀ w, t.cost w ≤ k) :
    inner u (sign ∘ (fun w => t.run w)) ^ 2 ≤ ∑ s ∈ low I k, inner u (chi s) ^ 2 := by
  let v := sign ∘ (fun w => t.run w)
  have vanish := high_zero k t budget
  have both : (∑ s ∈ low I k, inner u (chi s) * inner v (chi s)) = size I * inner u v := by
    refine Eq.trans (sum_subset (subset_univ _) ?_) (parseval u v)
    intro s _ hs
    simp only [v,vanish s hs,mul_zero]
  have norm : (∑ s ∈ low I k, inner v (chi s) ^ 2) = size I ^ 2 := by
    refine Eq.trans (sum_subset (subset_univ _) ?_) (energy _)
    intro s _ hs
    simp [v,vanish s hs]
  have cs := sum_mul_sq_le_sq_mul_sq (low I k) (fun s => inner u (chi s))
    (fun s => inner v (chi s))
  rw [both,norm,mul_pow,mul_comm (size I ^ 2)] at cs
  exact (mul_le_mul_iff_left₀ (pow_pos size_pos _)).mp cs

end Neo.Geometry.Parity
