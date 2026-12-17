module

public import Neo.Geometry.ExactReads
import Mathlib.Tactic.Ring

/-!
# Protecting every parity after compressing to one bit

The sender knows the input and stores one bit before learning the mask.
The receiver knows the mask and may apply any Boolean function to the bit.
Only the input is random. Encoders and decoders are deterministic.
-/

@[expose] public section

namespace Neo.Geometry.Parity
open Finset Interactions

variable {I : Type} [Fintype I] [DecidableEq I]

theorem sign_xor (a b : Bool) : sign (xor a b) = sign a * sign b := by
  cases a <;> cases b <;> decide

theorem sign_square (a : Bool) : sign a ^ 2 = 1 := by cases a <;> decide

/-- Unnormalized bias. -/
def oneMargin (e : Word I → Bool) (s : Word I) (read : Bool → Bool) : ℤ :=
  2 * (correct (label s) (read ∘ e) : ℤ) - size I

theorem one_inner (e : Word I → Bool) (s : Word I) (read : Bool → Bool) :
    oneMargin e s read = inner (sign ∘ (read ∘ e)) (chi s) := by
  rw [inner_comm]
  exact (inner_correct _ _).symm

theorem signed_read (e : Word I → Bool) (s : Word I) (b : Bool) :
    oneMargin e s (xor b) = sign b * inner (sign ∘ e) (chi s) := by
  rw [one_inner,← inner_scale]
  simp only [inner,scale,Function.comp_apply,sign_xor]

theorem constant_read (e : Word I → Bool) (s : Word I) (ne : s ≠ zero I) (b : Bool) :
    oneMargin e s (fun _ => b) = 0 := by
  have eq : sign ∘ ((fun _ => b) ∘ e) = scale (sign b) (chi (zero I)) := by
    funext x
    simp [scale,chi,label_zero,sign]
  rw [one_inner,eq,inner_scale,orthogonal,ite_eq_right (Ne.symm ne),mul_zero]

/-- The four deterministic decoder choices are two constants, copying
and complementing. Constants cannot help on a nonempty mask. -/
theorem one_square (e : Word I → Bool) (s : Word I) (ne : s ≠ zero I) (read : Bool → Bool) :
    oneMargin e s read ^ 2 ≤ inner (sign ∘ e) (chi s) ^ 2 := by
  by_cases h : read false = read true
  · have eq : read = fun _ => read true := by funext b; cases b <;> simp [h]
    rw [eq,constant_read _ _ ne,zero_pow (by decide : 2 ≠ 0)]
    exact sq_nonneg _
  · have eq : read = xor (read false) := by
      funext b
      cases b <;> cases a : read false <;> cases c : read true <;> simp_all
    rw [eq,signed_read,mul_pow,sign_square,one_mul]

/-- A bit devoted to one parity provides zero bias on all other
nonconstant parities, even with a separately chosen decoder for each. -/
theorem single_focus (r s : Word I) (b : Bool) (ne : s ≠ zero I) (diff : r ≠ s)
    (read : Bool → Bool) :
    oneMargin (fun x => xor b (label r x)) s read = 0 := by
  have h := one_square (fun x => xor b (label r x)) s ne read
  have eq : sign ∘ (fun x => xor b (label r x)) = scale (sign b) (chi r) := by
    funext x
    exact sign_xor _ _
  rw [eq,inner_scale,orthogonal,ite_eq_right diff,mul_zero,zero_pow (by decide : 2 ≠ 0)] at h
  exact eq_zero_of_pow_eq_zero (le_antisymm h (sq_nonneg _))

/-- The total squared bias available for nonconstant questions is at most
one after normalization. An unbalanced stored bit uses part of that budget. -/
theorem one_budget (e : Word I → Bool) (read : Word I → Bool → Bool) :
    (∑ s ∈ univ.erase (zero I), oneMargin e s (read s) ^ 2) +
      inner (sign ∘ e) (chi (zero I)) ^ 2 ≤ size I ^ 2 := by
  rw [← energy e,← sum_erase_add _ _ (mem_univ (zero I))]
  exact add_le_add_left (sum_le_sum fun s hs =>
    one_square _ _ (mem_erase.mp hs).1 _) _

/-- For N = q², giving every nonempty question margin at least q + 1
would exceed the energy budget. -/
theorem rounding (q : ℤ) (hq : 2 ≤ q) :
    (q ^ 2) ^ 2 < (q ^ 2 - 1) * (q + 1) ^ 2 := by
  have h : 0 < (q - 1) * (q + 1) := mul_pos (by omega) (by omega)
  have factor : (q ^ 2 - 1) * (q + 1) ^ 2 =
      (q ^ 2) ^ 2 + 2 * q * ((q - 1) * (q + 1)) - 1 := by ring
  have h'' : 0 < q * ((q - 1) * (q + 1)) := mul_pos (by omega) h
  rw [factor,mul_assoc 2 q]
  omega

theorem one_upper (q : ℤ) (hq : 2 ≤ q) (square : size I = q ^ 2)
    (e : Word I → Bool) (read : Word I → Bool → Bool) :
    ∃ s, s ≠ zero I ∧ oneMargin e s (read s) ≤ q := by
  by_contra! high
  have row (s : Word I) (hs : s ∈ univ.erase (zero I)) :
      (q + 1) ^ 2 ≤ oneMargin e s (read s) ^ 2 :=
    pow_le_pow_left₀ (by omega) (Int.add_one_le_iff.mpr (high s (mem_erase.mp hs).1)) 2
  have card : (((univ.erase (zero I)).card : ℕ) : ℤ) = q ^ 2 - 1 := by
    have pos := card_erase_add_one (mem_univ (zero I))
    rw [card_univ] at pos
    unfold size at square
    omega
  have le := sum_le_sum row
  rw [sum_const,nsmul_eq_mul,card] at le
  have lim := one_budget e read
  rw [square] at lim
  exact (rounding q hq).not_ge (le.trans ((le_add_of_nonneg_right (sq_nonneg _)).trans lim))

/-- Split a word into two equally long blocks. -/
def splitWord (I : Type) : Word (I ⊕ I) ≃ Word I × Word I :=
  Equiv.sumArrowEquivProdArrow I I Bool

/-- Store the parity of the coordinatewise products. -/
def summary (x : Word (I ⊕ I)) : Bool := label ((splitWord I x).1) ((splitWord I x).2)

local instance : Std.Commutative Bool.xor := ⟨Bool.xor_comm⟩

omit [DecidableEq I] in
theorem label_split (s : Word (I ⊕ I)) (x y : Word I) :
    label s ((splitWord I).symm (x,y)) =
      xor (label (splitWord I s).1 x) (label (splitWord I s).2 y) := by
  have eq : (univ : Finset (I ⊕ I)) = (univ : Finset I).disjSum univ := by
    ext i
    cases i <;> simp
  unfold label parity
  rw [eq]
  exact fold_disjSum _ _ _ false false Bool.xor

/-- For each mask exactly one row of the inner sum survives orthogonality. -/
theorem summary_correlations (s : Word (I ⊕ I)) :
    inner (sign ∘ summary) (chi s) = sign (summary s) * size I := by
  let a := (splitWord I s).1
  let b := (splitWord I s).2
  unfold inner
  rw [← Equiv.sum_comp (splitWord I).symm,Fintype.sum_prod_type]
  have row (x : Word I) :
      (∑ y : Word I, (sign ∘ summary) ((splitWord I).symm (x,y)) *
        chi s ((splitWord I).symm (x,y))) = chi a x * inner (chi x) (chi b) := by
    rw [inner,mul_sum]
    apply sum_congr rfl
    intro y _
    simp only [Function.comp_apply,summary,Equiv.apply_symm_apply,chi,label_split,sign_xor,a,b]
    ring
  simp_rw [row,orthogonal,mul_ite,mul_zero]
  rw [sum_ite_eq' _ b _]
  simp [chi,a,b,summary]

theorem size_blocks : size (I ⊕ I) = size I ^ 2 := by
  rw [size,Fintype.card_congr (splitWord I),Fintype.card_prod,Nat.cast_mul,sq]
  rfl

theorem summary_attains (s : Word (I ⊕ I)) :
    oneMargin summary s (xor (summary s)) = size I := by
  rw [signed_read,summary_correlations,← mul_assoc,← sq,sign_square,one_mul]

/-- With d ≥ 1 bit pairs, the largest worst-question bias equals 2^(-d).
The conclusions include a matching decoder and the universal upper bound. -/
theorem one_bit_optimal [Nonempty I] :
    (∀ s : Word (I ⊕ I), oneMargin summary s (xor (summary s)) = size I) ∧
    (∀ (e : Word (I ⊕ I) → Bool) (read : Word (I ⊕ I) → Bool → Bool),
      ∃ s, s ≠ zero (I ⊕ I) ∧ oneMargin e s (read s) ≤ size I) := by
  have le : 2 ≤ size I := by
    have h := Fintype.card_le_of_injective (fun b : Bool => (fun _ : I => b))
      (fun _ _ he => congrFun he (Classical.arbitrary I))
    rw [Fintype.card_bool] at h
    unfold size Word
    omega
  exact ⟨summary_attains,one_upper _ le size_blocks⟩

end Neo.Geometry.Parity
