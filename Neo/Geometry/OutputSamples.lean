module

public import Neo.Geometry.Comparison
import Mathlib.Tactic.Ring

/-!
# Independent outputs with hidden input locations

A known table is used as is or changed at a uniformly chosen location.
The location is drawn once and kept fixed for the whole sample. The test
receives one bit per independent uniform start. This can be either a table
value or the indicator of a change across an input pair.
-/

@[expose] public section

namespace Neo.Geometry.OutputSamples
open Finset Parity Trials

variable {X : Type} [Fintype X]

def mistakes (f : X → Bool) (b : Bool) {n : ℕ} (test : Record n → Bool) :=
  ∑ xs : Fin n → X, if test (flags f xs) = b then 0 else 1

def loss (f : X → Bool) (g : X → X → Bool) {n : ℕ} (test : Record n → Bool) :=
  ∑ z, (mistakes f false test + mistakes (g z) true test)

def Possible (f : X → Bool) (g : X → X → Bool) (n : ℕ) : Prop :=
  ∃ test : Record n → Bool, 2 * loss f g test ≤ Fintype.card X * (Fintype.card X) ^ n

def original (f : X → Bool) {n : ℕ} (t : Record n) :=
  Fintype.card X * Joint.count (flags f) t

def changed (g : X → X → Bool) {n : ℕ} (t : Record n) :=
  ∑ z, Joint.count (flags (g z)) t

theorem error_groups (f : X → Bool) (b : Bool) {n : ℕ} (test : Record n → Bool) :
    mistakes f b test = ∑ t, if test t = b then 0 else Joint.count (flags f) t := by
  rw [mistakes,← Fintype.sum_fiberwise (flags f (n := n))]
  refine sum_congr rfl fun t _ => ?_
  have ht (xs : {xs : Fin n → X // flags f xs = t}) : flags f xs.val = t := xs.property
  by_cases h : test t = b <;> simp [ht,h,Joint.count]

theorem loss_groups (f : X → Bool) (g : X → X → Bool) {n : ℕ} (test : Record n → Bool) :
    loss f g test = ∑ t, if test t then original f t else changed g t := by
  simp only [loss,error_groups,← sum_add_distrib]
  rw [sum_comm]
  refine sum_congr rfl fun t _ => ?_
  cases h : test t <;> simp [original,changed]

theorem optimal (f : X → Bool) (g : X → X → Bool) (n : ℕ) :
    Possible f g n ↔ 2 * ∑ t : Record n, min (original f t) (changed g t) ≤
      Fintype.card X * (Fintype.card X) ^ n := by
  constructor
  · rintro ⟨test,h⟩
    rw [loss_groups] at h
    exact le_trans (Nat.mul_le_mul_left _ (sum_le_sum
      fun t _ => by split; exact min_le_left _ _; exact min_le_right _ _)) h
  · intro h
    let test (t : Record n) := decide (original f t ≤ changed g t)
    refine ⟨test,?_⟩
    rw [loss_groups]
    simpa only [test,decide_eq_true_eq,Nat.min_def] using h

theorem skip_count (f : X → Bool) (b : Bool) {n : ℕ} (test : Record n → Bool) :
    mistakes f b (skip test) = Fintype.card X * mistakes f b test := by
  let p := Fin.consEquiv (fun _ : Fin (n+1) => X)
  rw [mistakes,mistakes,← Equiv.sum_comp p,Fintype.sum_prod_type]
  have same (x : X) (xs : Fin n → X) :
      skip test (flags f (p (x,xs))) = test (flags f xs) := by
    unfold skip
    apply congrArg test
    funext i
    simp [flags,p]
  simp only [same,sum_const,card_univ,nsmul_eq_mul,Nat.cast_id]

theorem mono (f : X → Bool) (g : X → X → Bool) {m n : ℕ} (le : m ≤ n) (h : Possible f g m) : Possible f g n := by
  induction le with
  | refl => exact h
  | step _ ih =>
    obtain ⟨test,good⟩ := ih
    refine ⟨skip test,?_⟩
    simp only [loss,skip_count,← mul_add,← mul_sum] at *
    rw [Nat.mul_left_comm 2,pow_succ']
    exact Nat.mul_le_mul_left _ good

theorem flip_count [DecidableEq X] (f : X → Bool) (z : X) (b : Bool) :
    Joint.count (Interactions.flip z f) b =
      if f z = b then Joint.count f b - 1 else Joint.count f b + 1 := by
  simp only [Joint.count,Fintype.card_subtype,card_filter]
  have rest : (∑ x ∈ univ.erase z, if Interactions.flip z f x = b then 1 else 0 : ℕ) =
      ∑ x ∈ univ.erase z, if f x = b then 1 else 0 := by
    exact sum_congr rfl fun x hx => by rw [Interactions.flip_away (mem_erase.mp hx).1]
  rw [← add_sum_erase _ _ (mem_univ z),rest,Interactions.flip_here,
    ← add_sum_erase _ (fun x => if f x = b then 1 else 0) (mem_univ z)]
  cases f z <;> cases b <;> simp [Nat.add_comm]

theorem count_by_ones (f : X → Bool) {n : ℕ} (t : Record n) :
    Joint.count (flags f) t = Joint.count f true ^ (support t).card *
      Joint.count f false ^ (n - (support t).card) := by
  have step (i : Fin n) : Joint.count f (t i) =
      if t i then Joint.count f true else Joint.count f false := by cases t i <;> rfl
  simp only [transcript_count,step,prod_ite,prod_const]
  have neg : (univ.filter fun i => ¬t i = true).card = n - (support t).card := by
    have pair := card_filter_add_card_filter_not (s := univ) (fun i => t i = true)
    rw [card_univ,Fintype.card_fin] at pair
    unfold support
    omega
  rw [neg]
  rfl

/-- Mixture over the location selected before the sample was drawn. -/
def alternative (d r s n j : ℕ) :=
  r * ((r - d) ^ j * (s + d) ^ (n-j)) + s * ((r + d) ^ j * (s - d) ^ (n-j))

/-- Every location moves exactly d outputs from its own value to the other one. -/
def ChangeLaw (f : X → Bool) (g : X → X → Bool) (d : ℕ) : Prop :=
  ∀ z b, Joint.count (g z) b =
    if f z = b then Joint.count f b - d else Joint.count f b + d

theorem mixture (f : X → Bool) (g : X → X → Bool) (d : ℕ) (law : ChangeLaw f g d)
    {n : ℕ} (t : Record n) :
    changed g t = alternative d (Joint.count f true) (Joint.count f false) n (support t).card := by
  rw [changed,← Fintype.sum_fiberwise f,Fintype.sum_bool]
  have h (b : Bool) (z : {z // f z = b}) : f z.val = b := z.property
  simp only [count_by_ones,law _ _,h,Bool.false_eq_true,Bool.true_eq_false,ite_false,
    ite_true,sum_const,card_univ,nsmul_eq_mul,Nat.cast_id,alternative]
  rfl

def term (d r s n j : ℕ) :=
  min ((r+s) * (r^j * s^(n-j))) (alternative d r s n j)

def risk (d r s n : ℕ) : ℕ → ℕ
  | 0 => 0
  | k+1 => risk d r s n k + n.factorial / (k.factorial * (n-k).factorial) * term d r s n k

theorem risk_eq (d r s n k : ℕ) (le : k ≤ n + 1) :
    risk d r s n k = ∑ j ∈ range k, n.choose j * term d r s n j := by
  induction k with
  | zero => simp [risk]
  | succ k ih =>
    rw [risk,ih (by omega),sum_range_succ,Nat.choose_eq_factorial_div_factorial (by omega)]

theorem output_iff (f : X → Bool) (g : X → X → Bool) (d : ℕ) (law : ChangeLaw f g d)
    (r s : ℕ) (hr : Joint.count f true = r)
    (hs : Joint.count f false = s) (n : ℕ) :
    Possible f g n ↔ 2 * risk d r s n (n+1) ≤ (r+s) * (r+s)^n := by
  have card : Fintype.card X = r + s := by rw [← Joint.count_sum f,Fintype.sum_bool,hr,hs]
  have maps (t : Record n) (_ : t ∈ univ) : (support t).card ∈ range (n+1) := by
    rw [mem_range,Nat.lt_succ_iff]
    simpa using (card_le_univ (support t))
  have eq : (∑ t : Record n, min (original f t) (changed g t)) = risk d r s n (n+1) := by
    rw [risk_eq _ _ _ _ _ le_rfl,← sum_fiberwise_of_maps_to maps]
    refine sum_congr rfl fun j _ => ?_
    have layer : (univ.filter fun t : Record n => (support t).card = j).card = n.choose j := by
      rw [layer_card,Fintype.card_fin]
    rw [← layer]
    apply sum_const_nat
    intro t ht
    rw [original,card,count_by_ones,mixture f g d law,hr,hs,(mem_filter.mp ht).2,term]
  rw [optimal,eq,card]

set_option maxRecDepth 30000 in
set_option maxHeartbeats 8000000 in
theorem boundary :
    (16 * 16^191 < 2 * risk 1 6 10 191 192 ∧ 2 * risk 1 6 10 192 193 ≤ 16 * 16^192) ∧
    (16 * 16^191 < 2 * risk 1 10 6 191 192 ∧ 2 * risk 1 10 6 192 193 ≤ 16 * 16^192) := by
  decide +kernel

theorem counts (e : Word (Fin 4) → Bool) (h : Flat e) :
    (Joint.count e true = 6 ∧ Joint.count e false = 10) ∨
    (Joint.count e true = 10 ∧ Joint.count e false = 6) := by
  have card : Fintype.card (Word (Fin 4)) = 16 := by simp [Word]
  have eq := Joint.count_sum e
  rw [Fintype.sum_bool,card] at eq
  have sq : (2 * (Joint.count e false : ℤ) - 16) ^ 2 = (4 : ℤ) ^ 2 := by
    have bound := imbalance e h
    rw [size,card] at bound
    rw [Joint.count,Fintype.card_subtype]
    exact bound
  rw [sq_eq_sq_iff_eq_or_eq_neg] at sq
  omega

/-- Checking both sides of a numerical boundary is sufficient for a sharp cutoff. -/
theorem cutoff (f : X → Bool) (g : X → X → Bool) (d : ℕ) (law : ChangeLaw f g d)
    (r s : ℕ) (hr : Joint.count f true = r) (hs : Joint.count f false = s)
    (k n : ℕ) (bound : (r+s) * (r+s)^k < 2 * risk d r s k (k+1) ∧
      2 * risk d r s (k+1) (k+2) ≤ (r+s) * (r+s)^(k+1)) :
    Possible f g n ↔ k + 1 ≤ n := by
  constructor
  · intro good
    by_contra! few
    have bad := mono f g (show n ≤ k by omega) good
    exact bound.1.not_ge ((output_iff f g d law r s hr hs k).mp bad)
  · intro enough
    exact mono f g enough ((output_iff f g d law r s hr hs _).mpr bound.2)

def OnlyOutputs [DecidableEq X] (e : X → Bool) (n : ℕ) : Prop :=
  Possible e (fun z => Interactions.flip z e) n

set_option maxRecDepth 30000 in
theorem output_cutoff (e : Word (Fin 4) → Bool) (h : Flat e) (n : ℕ) :
    OnlyOutputs e n ↔ 192 ≤ n := by
  have law : ChangeLaw e (fun z => Interactions.flip z e) 1 := flip_count e
  rcases counts e h with ⟨hr,hs⟩ | ⟨hr,hs⟩
  · exact cutoff e _ _ law _ _ hr hs 191 n boundary.1
  · exact cutoff e _ _ law _ _ hr hs 191 n boundary.2

end Neo.Geometry.OutputSamples
