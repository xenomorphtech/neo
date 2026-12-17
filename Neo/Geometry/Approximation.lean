module

public import Neo.Geometry.Accuracy
public import Mathlib.Algebra.BigOperators.Ring.Finset
public import Mathlib.Data.Fintype.Pi

/-!
# Approximate sufficiency of a deterministic observation

Natural weights let us state every inequality without division. Normalize by their
sum to interpret positive totals as probabilities. The observations may be unrelated
until the binary converse, which specifically needs deterministic coarsening.
-/

@[expose] public section

namespace Neo.Geometry.Approximation
open Finset Accuracy

universe u
variable {X Z W : Type*} {Y : Type u} [Fintype X] [Fintype Y] [Fintype Z] [Fintype W]
    [DecidableEq Y] [DecidableEq Z] [DecidableEq W]
    (w : X → ℕ) (f : X → Y) (g : X → W)

/-- Minimum total weight on which the observation f cannot be reconstructed from g. -/
def loss : ℕ := (∑ x, w x) - best w g f

variable [Nonempty Y]

theorem exact_iff : loss w f g = 0 ↔ ∃ r : W → Y, ∀ x, w x ≠ 0 → r (g x) = f x := by
  rw [← full_iff, loss, Nat.sub_eq_zero_iff_le]
  obtain ⟨r,hr⟩ := attainable w g f
  have h : best w g f ≤ ∑ x, w x := by
    rw [← hr]
    exact sum_le_sum fun x _ => by split <;> simp
  omega

theorem self_score : best w f f = ∑ x, w x :=
  (full_iff w f f).mpr ⟨id, fun _ _ => rfl⟩

/-- Reconstruct the old observation, then run its best decoder. Any additional
mistake must occur at a reconstruction error. -/
theorem transfer [Nonempty Z] (label : X → Z) :
    best w f label ≤ best w g label + loss w f g := by
  obtain ⟨d,hd⟩ := attainable w f label
  obtain ⟨r,hr⟩ := attainable w g f
  have joint : score w f label d + score w g f r ≤
      score w g label (d ∘ r) + ∑ x, w x := by
    unfold score
    rw [← sum_add_distrib, ← sum_add_distrib]
    apply sum_le_sum
    intro x _
    by_cases h : r (g x) = f x
    · simp [h]
    · simp only [h, ite_false, Nat.add_zero]
      split <;> omega
  have h := score_le w g label (d ∘ r)
  unfold loss
  omega

/-- The worst possible loss in correct weight is attained by the old observation itself. -/
theorem all_tasks (ε : ℕ) : loss w f g ≤ ε ↔
    ∀ (L : Type u) [Fintype L] [DecidableEq L] [Nonempty L] (label : X → L),
      best w f label ≤ best w g label + ε := by
  constructor
  · intro h L _ _ _ label
    exact (transfer w f g label).trans (Nat.add_le_add_left h _)
  · intro h
    have hh := h Y f
    rw [self_score] at hh
    unfold loss
    omega

theorem triangle [Nonempty W] (k : X → Z) :
    loss w f k ≤ loss w f g + loss w g k := by
  have := transfer w g k f
  unfold loss at *
  omega

/-- The same reconstruction pays for any bounded reward and any action type.
No optimality assumption on the original policy is needed. -/
theorem bounded_reward {A : Type*} (u : X → A → ℕ) (K : ℕ)
    (bounded : ∀ x a, u x a ≤ K) (policy : Y → A) :
    ∃ q : W → A, (∑ x, w x * u x (policy (f x))) ≤
      (∑ x, w x * u x (q (g x))) + K * loss w f g := by
  obtain ⟨r,hr⟩ := attainable w g f
  refine ⟨policy ∘ r, ?_⟩
  have h : (∑ x, w x * u x (policy (f x))) + K * score w g f r ≤
      (∑ x, w x * u x ((policy ∘ r) (g x))) + K * ∑ x, w x := by
    unfold score
    rw [mul_sum,mul_sum,← sum_add_distrib,← sum_add_distrib]
    apply sum_le_sum
    intro x _
    by_cases eq : r (g x) = f x
    · simp [eq]
    · simp only [eq,ite_false,Nat.mul_zero,Nat.add_zero]
      exact (Nat.mul_le_mul_left (w x) (bounded x _)).trans
        (by rw [Nat.mul_comm (w x) K]; exact Nat.le_add_left _ _)
  unfold loss
  rw [← hr, Nat.mul_sub]
  omega

/-- For a finite row of nonnegative weights, assign each new item to a lighter
side. The resulting imbalance is at most the largest item. -/
theorem balanced {A : Type*} [DecidableEq A] (s : Finset A) (v : A → ℕ)
    (M : ℕ) (bound : ∀ a ∈ s, v a ≤ M) :
    ∃ c : A → Bool, ∀ b : Bool,
      2 * (∑ a ∈ s, if c a = b then v a else 0) ≤ (∑ a ∈ s, v a) + M := by
  induction s using Finset.induction_on with
  | empty => exact ⟨fun _ => false, by simp⟩
  | @insert a s ha ih =>
    obtain ⟨c,hc⟩ := ih (fun i hi => bound i (mem_insert_of_mem hi))
    let side := fun b => ∑ i ∈ s, if c i = b then v i else 0
    have total : side true + side false = ∑ i ∈ s, v i := by
      unfold side
      rw [← sum_add_distrib]
      apply sum_congr rfl
      intro i _
      cases c i <;> simp
    let pick := decide (side true ≤ side false)
    have light : 2 * side pick ≤ ∑ i ∈ s, v i := by
      by_cases h : side true ≤ side false
      · simp only [pick, decide_eq_true h]
        omega
      · simp only [pick, decide_eq_false h]
        omega
    let c' := fun i => if i = a then pick else c i
    refine ⟨c', fun b => ?_⟩
    have rest : (∑ i ∈ s, if c' i = b then v i else 0) = side b := by
      apply sum_congr rfl
      intro i hi
      simp [c', show i ≠ a by rintro rfl; contradiction]
    rw [sum_insert ha, rest, sum_insert ha]
    have ha' : c' a = pick := by simp [c']
    have va := bound a (mem_insert_self _ _)
    by_cases e : pick = b
    · rw [ha', ite_eq_left e, ← e]
      omega
    · rw [ha', ite_eq_right e]
      have upper : 2 * side b ≤ (∑ i ∈ s, v i) + M := hc b
      omega

omit [Nonempty Y] [Fintype W] in
theorem row_total (z : W) :
    ∑ y, mass w g f z y = ∑ x, if g x = z then w x else 0 := by
  unfold mass
  rw [sum_comm]
  apply sum_congr rfl
  intro x _
  by_cases hx : g x = z <;> simp [hx]

omit [Nonempty Y] [Fintype W] in
theorem row_group (c : W → Y → Bool) (z : W) (b : Bool) :
    mass w g (fun x => c (g x) (f x)) z b =
      ∑ y, if c z y = b then mass w g f z y else 0 := by
  unfold mass
  simp_rw [Finset.ite_sum_zero]
  rw [sum_comm (s := (univ : Finset Y))]
  apply sum_congr rfl
  intro x _
  by_cases hx : g x = z
  · rw [sum_eq_single_of_mem (f x) (mem_univ _)]
    · simp [hx,eq_comm]
    · intro y _ hy
      simp [hy]
  · simp [hx]

omit [Nonempty Y]

/-- Balance the old observation values separately in every merged group. -/
theorem binary_witness (t : Y → W) :
    ∃ c : Y → Bool,
      best w f (c ∘ f) = ∑ x, w x ∧
      2 * best w (t ∘ f) (c ∘ f) ≤ (∑ x, w x) + best w (t ∘ f) f := by
  let a := t ∘ f
  let M := fun z => univ.sup (mass w a f z)
  have chooseRow (z : W) := balanced univ (mass w a f z) (M z)
    (fun y hy => le_sup (f := mass w a f z) hy)
  choose C hC using chooseRow
  let c := fun y => C (t y) y
  refine ⟨c, (full_iff _ _ _).mpr ⟨c,fun _ _ => rfl⟩, ?_⟩
  obtain ⟨d,hd⟩ := attainable w a (c ∘ f)
  have rows (z : W) :
      2 * mass w a (c ∘ f) z (d z) ≤ (∑ y, mass w a f z y) + M z := by
    change 2 * mass w a (fun x => C (a x) (f x)) z (d z) ≤ _
    rw [row_group]
    exact hC z (d z)
  have total : (∑ z, ∑ y, mass w a f z y) = ∑ x, w x := by
    simp_rw [row_total]
    rw [sum_comm]
    simp
  have allrows := sum_le_sum (s := univ) (fun z _ => rows z)
  rw [← mul_sum, ← split_score, hd, sum_add_distrib, total] at allrows
  exact allrows

/-- Uniform control on all binary questions about f controls reconstruction
up to a sharp factor of two. -/
theorem binary_bound (t : Y → W) (ε : ℕ)
    (h : ∀ c : Y → Bool, best w f (c ∘ f) ≤ best w (t ∘ f) (c ∘ f) + ε) :
    loss w f (t ∘ f) ≤ 2 * ε := by
  obtain ⟨c,hc,hc'⟩ := binary_witness w f t
  have := h c
  unfold loss
  omega

/-- Forgetting which of three equally likely values occurred costs two correct
guesses, whereas every binary question loses at most one. -/
theorem factor_two_sharp :
    loss (fun _ : Fin 3 => 1) id (fun _ => false) = 2 ∧
    (∀ c : Fin 3 → Bool, best (fun _ => 1) id c ≤
      best (fun _ => 1) (fun _ => false) c + 1) ∧
    best (fun _ : Fin 3 => 1) (fun _ => false) (fun i => decide (i = 0)) = 2 := by
  decide +kernel

end Neo.Geometry.Approximation
