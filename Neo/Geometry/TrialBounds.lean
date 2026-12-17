module

public import Neo.Geometry.FourProbes
public import Mathlib.Algebra.BigOperators.Fin
import Mathlib.Tactic.Ring

/-!
# How many independent agreement flags suffice?

We compare a fair bit with one having probability (W+D)/(2W) of being
true. Each independent transcript has integer weight. A test gets only the
binary flags. A true decision means the second distribution.
-/

@[expose] public section

namespace Neo.Geometry.Trials
open Finset

abbrev Record (n : ℕ) := Fin n → Bool

def vote (b : Bool) : ℤ := if b then 1 else -1

def weight (W D : ℤ) {n : ℕ} (t : Record n) := ∏ i, (W + D * vote (t i))

def errors (W D : ℤ) (target : Bool) {n : ℕ} (test : Record n → Bool) :=
  ∑ t, weight W D t * (if test t = target then 0 else 1 : ℤ)

/-- Equal prior success at least 3/4. -/
def Reliable (W D : ℤ) {n : ℕ} (test : Record n → Bool) :=
  2 * (errors W 0 false test + errors W D true test) ≤ (2 * W) ^ n

theorem total (W D : ℤ) (n : ℕ) : ∑ t : Record n, weight W D t = (2 * W) ^ n := by
  unfold weight
  rw [← Fintype.prod_sum (κ := fun _ : Fin n => Bool) (fun _ b => W + D * vote b)]
  have step : ∑ b, (W + D * vote b) = 2 * W := by rw [Fintype.sum_bool]; simp [vote]; ring
  simp only [step,prod_const,card_univ,Fintype.card_fin]

theorem squared (W D : ℤ) (n : ℕ) :
    ∑ t : Record n, weight W D t ^ 2 = (2 * (W ^ 2 + D ^ 2)) ^ n := by
  simp only [weight,← prod_pow]
  rw [← Fintype.prod_sum (κ := fun _ : Fin n => Bool) (fun _ b => (W + D * vote b) ^ 2)]
  have step : ∑ b, (W + D * vote b) ^ 2 = 2 * (W ^ 2 + D ^ 2) := by
    rw [Fintype.sum_bool]
    simp [vote]
    ring
  simp only [step,prod_const,card_univ,Fintype.card_fin]

theorem difference_energy (W D : ℤ) (n : ℕ) :
    (∑ t : Record n, (weight W D t - weight W 0 t) ^ 2) =
      2 ^ n * ((W ^ 2 + D ^ 2) ^ n - (W ^ 2) ^ n) := by
  have uniform (t : Record n) : weight W 0 t = W ^ n := by simp [weight]
  have row (t : Record n) : (weight W D t - weight W 0 t) ^ 2 =
      weight W D t ^ 2 - (2 * W ^ n) * weight W D t + weight W 0 t ^ 2 := by
    rw [uniform]
    ring
  simp only [row,sum_add_distrib,sum_sub_distrib,← mul_sum,total,squared,zero_pow
    (by decide : 2 ≠ 0),add_zero,mul_pow,← pow_mul]
  ring

theorem report (W D : ℤ) {n : ℕ} (test : Record n → Bool) :
    (∑ t, vote (test t) * (weight W D t - weight W 0 t)) =
      2 * ((2 * W) ^ n - (errors W 0 false test + errors W D true test)) := by
  have row (t : Record n) :
      vote (test t) * (weight W D t - weight W 0 t) =
        weight W 0 t + weight W D t -
        2 * (weight W 0 t * (if test t = false then 0 else 1 : ℤ) +
          weight W D t * (if test t = true then 0 else 1 : ℤ)) := by
    cases test t <;> simp [vote] <;> ring
  simp only [row,sum_sub_distrib,← mul_sum,sum_add_distrib,total,errors]
  ring

theorem necessary_power (W D : ℤ) (pos : 0 < W) {n : ℕ} (test : Record n → Bool)
    (good : Reliable W D test) :
    2 * (W ^ 2) ^ n ≤ (W ^ 2 + D ^ 2) ^ n := by
  have lower : (2 * W) ^ n ≤ ∑ t, vote (test t) * (weight W D t - weight W 0 t) := by
    rw [report]
    unfold Reliable at good
    omega
  have votes : (∑ t, vote (test t) ^ 2) = 2 ^ n := by
    have eq (b : Bool) : vote b ^ 2 = 1 := by cases b <;> decide
    simp [eq,Record]
  have upper := sum_mul_sq_le_sq_mul_sq univ (fun t => vote (test t))
    (fun t => weight W D t - weight W 0 t)
  rw [votes,difference_energy] at upper
  have sqr := (pow_le_pow_left₀ (pow_pos (by omega) n).le lower 2).trans upper
  rw [mul_pow 2 W n,mul_pow,← pow_mul W,mul_comm n 2,pow_mul W,← mul_assoc,← sq] at sqr
  have le := (mul_le_mul_iff_right₀ (by exact pow_pos (pow_pos (by decide) n) 2)).mp sqr
  omega

theorem power_loss (a b : ℤ) (ha : 0 < a) (hb : 0 ≤ b) (n : ℕ) :
    (a + b) * ((a + b) ^ n - a ^ n) ≤ n * b * (a + b) ^ n := by
  induction n with
  | zero => simp
  | succ n ih =>
    have h : 0 ≤ a + b := by omega
    have p := mul_le_mul_of_nonneg_left ih h
    have q := mul_le_mul_of_nonneg_left (pow_le_pow_left₀ ha.le (le_add_of_nonneg_right hb) n)
      (mul_nonneg h hb)
    calc
      _ = (a + b) * ((a + b) * ((a + b) ^ n - a ^ n)) + (a + b) * b * a ^ n := by ring
      _ ≤ (a + b) * (n * b * (a + b) ^ n) + (a + b) * b * (a + b) ^ n := add_le_add p q
      _ = _ := by rw [Nat.cast_succ]; ring

/-- The necessary sample size grows at least as (W/D)² / 2. -/
theorem lower (W D : ℤ) (pos : 0 < W) {n : ℕ} (test : Record n → Bool)
    (good : Reliable W D test) :
    W ^ 2 + D ^ 2 ≤ 2 * n * D ^ 2 := by
  have a : 0 < W ^ 2 := pow_pos pos _
  have b : 0 ≤ D ^ 2 := sq_nonneg _
  have le := necessary_power W D pos test good
  have step : (W ^ 2 + D ^ 2) ^ n ≤ 2 * ((W ^ 2 + D ^ 2) ^ n - (W ^ 2) ^ n) := by omega
  apply (mul_le_mul_iff_left₀ (pow_pos (show 0 < W ^ 2 + D ^ 2 by omega) n)).mp
  calc
    _ ≤ (W ^ 2 + D ^ 2) * (2 * ((W ^ 2 + D ^ 2) ^ n - (W ^ 2) ^ n)) :=
      mul_le_mul_of_nonneg_left step (by omega)
    _ = 2 * ((W ^ 2 + D ^ 2) * ((W ^ 2 + D ^ 2) ^ n - (W ^ 2) ^ n)) := by ring
    _ ≤ 2 * (n * D ^ 2 * (W ^ 2 + D ^ 2) ^ n) :=
      mul_le_mul_of_nonneg_left (power_loss _ _ a b _) (by decide)
    _ = _ := by ring

def centered (W D : ℤ) {n : ℕ} (t : Record n) :=
  ∑ i, (W * vote (t i) - D)

/-- Exact weighted second moment of a sum of independent centered signs. -/
theorem variance (W D : ℤ) (n : ℕ) :
    (∑ t : Record n, weight W D t * centered W D t ^ 2) =
      (2 * W) ^ n * n * (W ^ 2 - D ^ 2) := by
  induction n with
  | zero => simp [centered]
  | succ n ih =>
    let p := Fin.consEquiv (fun _ : Fin (n + 1) => Bool)
    have step (b : Bool) (t : Record n) :
        weight W D (p (b,t)) = (W + D * vote b) * weight W D t ∧
        centered W D (p (b,t)) = W * vote b - D + centered W D t := by
      simp [weight,centered,Fin.prod_univ_succ,Fin.sum_univ_succ,p]
      ring
    have row (t : Record n) :
        (∑ b, weight W D (p (b,t)) * centered W D (p (b,t)) ^ 2) =
          2 * W * (weight W D t * centered W D t ^ 2) +
          2 * W * (W ^ 2 - D ^ 2) * weight W D t := by
      rw [Fintype.sum_bool,(step true t).1,(step true t).2,(step false t).1,(step false t).2]
      simp [vote]
      ring
    rw [← Equiv.sum_comp p,Fintype.sum_prod_type,sum_comm]
    simp only [row,sum_add_distrib,← mul_sum,ih,total,Nat.cast_succ]
    ring

def threshold (W D : ℤ) {n : ℕ} (t : Record n) : Bool :=
  decide (n * D ≤ 2 * centered W 0 t)

theorem deviation_bound (W d u : ℤ) (pos : 0 < W) (lo : -W ≤ d) (hi : d ≤ W)
    (h : 0 < u) {n : ℕ} (target : Bool) (test : Record n → Bool)
    (miss : ∀ t, test t ≠ target → u ≤ 2 * |centered W d t|) :
    u ^ 2 * errors W d target test ≤ 4 * (2 * W) ^ n * n * W ^ 2 := by
  have row (t : Record n) : u ^ 2 * (weight W d t * (if test t = target then 0 else 1)) ≤
      4 * (weight W d t * centered W d t ^ 2) := by
    have valid : 0 ≤ weight W d t := by
      apply prod_nonneg
      intro i _
      cases t i <;> simp [vote] <;> omega
    by_cases eq : test t = target
    · rw [ite_eq_left eq,mul_zero,mul_zero]
      exact mul_nonneg (by decide) (mul_nonneg valid (sq_nonneg _))
    rw [ite_eq_right eq,mul_one,mul_comm]
    have le := pow_le_pow_left₀ h.le (miss t eq) 2
    rw [mul_pow,sq_abs] at le
    exact (mul_le_mul_of_nonneg_left le valid).trans_eq (by ring)
  unfold errors
  rw [mul_sum]
  apply (sum_le_sum (fun t _ => row t)).trans
  rw [← mul_sum,variance,← mul_assoc,← mul_assoc]
  exact mul_le_mul_of_nonneg_left (sub_le_self _ (sq_nonneg _))
    (mul_nonneg (mul_nonneg (by decide) (pow_pos (by omega) n).le) (Int.natCast_nonneg _))

theorem threshold_bound (W D : ℤ) (pos : 0 < W) (lo : 0 < D) (hi : D ≤ W)
    (n : ℕ) (num : 0 < n) (b : Bool) :
    (n * D) ^ 2 * errors W (if b then D else 0) b (threshold W D (n := n)) ≤
      4 * (2 * W) ^ n * n * W ^ 2 := by
  have h := mul_pos (by omega : 0 < (n : ℤ)) lo
  apply deviation_bound W _ _ pos (by split <;> omega) (by split <;> omega) h
  intro t miss
  have eq : centered W D t = centered W 0 t - n * D := by
    simp [centered,sum_sub_distrib]
  cases b with
  | false =>
    have yes : ↑n * D ≤ 2 * centered W 0 t := by simpa [threshold] using miss
    simp only [Bool.false_eq_true,ite_false]
    have := le_abs_self (centered W 0 t)
    omega
  | true =>
    have no : ¬ (↑n * D ≤ 2 * centered W 0 t) := by simpa [threshold] using miss
    simp only [ite_true]
    have := neg_le_abs (centered W D t)
    omega

theorem combine_errors (W D : ℤ) (pos : 0 < W) (lo : 0 < |D|) {n : ℕ}
    (enough : 16 * W ^ 2 ≤ n * D ^ 2) (test : Record n → Bool)
    (a : (n * |D|) ^ 2 * errors W 0 false test ≤ 4 * (2 * W) ^ n * n * W ^ 2)
    (b : (n * |D|) ^ 2 * errors W D true test ≤ 4 * (2 * W) ^ n * n * W ^ 2) :
    Reliable W D test := by
  have sqr : 0 < W ^ 2 := pow_pos pos _
  have num : 0 < n := by
    by_contra! h
    have eq : n = 0 := by omega
    rw [eq,Nat.cast_zero,zero_mul] at enough
    omega
  have pos' := mul_pos (by omega : 0 < (n : ℤ)) lo
  unfold Reliable
  apply (mul_le_mul_iff_right₀ (pow_pos pos' 2)).mp
  rw [mul_left_comm _ 2,mul_add]
  apply (mul_le_mul_of_nonneg_left (add_le_add a b) (by decide : (0:ℤ) ≤ 2)).trans
  calc
    _ = ((2 * W) ^ n * n) * (16 * W ^ 2) := by ring
    _ ≤ ((2 * W) ^ n * n) * (n * D ^ 2) :=
      mul_le_mul_of_nonneg_left enough (mul_nonneg (pow_pos (by omega) n).le (Int.natCast_nonneg _))
    _ = _ := by rw [mul_pow (n : ℤ) |D|,sq_abs]; ring

/-- The midpoint threshold attains the required success once n D² ≥ 16 W². -/
theorem upper (W D : ℤ) (pos : 0 < W) (lo : 0 < D) (hi : D ≤ W) (n : ℕ)
    (enough : 16 * W ^ 2 ≤ n * D ^ 2) : Reliable W D (threshold W D (n := n)) := by
  have sqr : 0 < W ^ 2 := pow_pos pos _
  have num : 0 < n := by
    by_contra! h
    have eq : n = 0 := by omega
    rw [eq,Nat.cast_zero,zero_mul] at enough
    omega
  have a := threshold_bound W D pos lo hi n num false
  have b := threshold_bound W D pos lo hi n num true
  simp only [Bool.false_eq_true,ite_false,ite_true] at a b
  exact combine_errors W D pos (abs_pos.mpr lo.ne') enough _
    (by rwa [abs_of_pos lo]) (by rwa [abs_of_pos lo])

/-- For N inputs the two agreement probabilities are 1/2 and 1/2 + 8/N².
This comparison discards the sampled vertices and the four individual labels. -/
theorem four_point_rate (N : ℤ) (size : 16 ≤ N ^ 2) (n : ℕ) :
    (∀ test : Record n → Bool, Reliable (N ^ 2) 16 test → N ^ 4 + 256 ≤ 512 * n) ∧
    (N ^ 4 ≤ 16 * n → Reliable (N ^ 2) 16 (threshold (N ^ 2) 16 (n := n))) := by
  have eq : N ^ 4 = (N ^ 2) ^ 2 := by ring
  constructor
  · intro test good
    have h := lower _ _ (by omega : 0 < N ^ 2) test good
    rw [eq]
    omega
  · intro enough
    apply upper _ _ (by omega) (by decide) size
    rw [eq] at enough
    omega

end Neo.Geometry.Trials
