module

public import Neo.Geometry.Distortion
public import Neo.Geometry.Interactions

/-!
# Sampling labeled pairs with replacement

Each record contains the sampled index and the deterministic response at that
index. Candidates are equally likely. Counts avoid rounding at small samples.
-/

@[expose] public section

namespace Neo.Geometry.Sampling
open Finset Interactions

variable {E Y : Type*} [Fintype E] [DecidableEq Y]

/-- Number of indices on which the two deterministic observations agree. -/
def common (f g : E → Y) := Fintype.card {i // f i = g i}

theorem coincident (f g : E → Y) (k : ℕ) :
    Fintype.card {x : Fin k → E // ∀ j, f (x j) = g (x j)} = common f g ^ k := by
  let e : {x : Fin k → E // ∀ j, f (x j) = g (x j)} ≃
      (Fin k → {i // f i = g i}) :=
    Equiv.subtypePiEquivPi (β := fun _ : Fin k => E) (p := fun _ i => f i = g i)
  rw [Fintype.card_congr e,Fintype.card_fun,Fintype.card_fin]
  rfl

/-- False positives plus false negatives. Divide by twice the number of
sample tuples for the risk with equal prior probabilities. -/
def errors (f g : E → Y) {k : ℕ} (test : (Fin k → E) → (Fin k → Y) → Bool) : ℕ :=
  ∑ x, (hit (test x (f ∘ x)) true + hit (test x (g ∘ x)) false)

/-- Decide for the second candidate exactly when the first disagrees with the record. -/
def detect (f : E → Y) {k : ℕ} (x : Fin k → E) (y : Fin k → Y) : Bool :=
  decide (¬ ∀ i, f (x i) = y i)

omit [Fintype E] in
theorem no_false_alarm (f : E → Y) {k : ℕ} (x : Fin k → E) :
    detect f x (f ∘ x) = false := by simp [detect]

theorem optimal (f g : E → Y) (k : ℕ) :
    errors f g (detect f (k := k)) = common f g ^ k ∧
    ∀ test : (Fin k → E) → (Fin k → Y) → Bool, common f g ^ k ≤ errors f g test := by
  have count : (∑ x : Fin k → E, if ∀ j, f (x j) = g (x j) then 1 else 0) =
      common f g ^ k := by
    rw [← coincident f g k, Fintype.card_subtype, sum_boole, Nat.cast_id]
  rw [← count]
  constructor
  · apply sum_congr rfl
    intro x _
    rw [no_false_alarm]
    by_cases h : ∀ j, f (x j) = g (x j) <;> simp [hit,detect,h]
  · intro test
    apply sum_le_sum
    intro x _
    split
    next h =>
      have e : f ∘ x = g ∘ x := funext h
      rw [e]
      cases test x (g ∘ x) <;> decide
    next => exact Nat.zero_le _

/-- When sampling from g, at least 95% of samples of length k detect a change. -/
def enough (f g : E → Y) (k : ℕ) : Prop :=
  20 * common f g ^ k ≤ Fintype.card E ^ k

theorem monotone (f g : E → Y) {k l : ℕ} (h : k ≤ l) (hk : enough f g k) :
    enough f g l := by
  have le : common f g ≤ Fintype.card E :=
    Fintype.card_le_of_injective Subtype.val Subtype.val_injective
  induction h with
  | refl => exact hk
  | step _ ih =>
    unfold enough at *
    rw [Nat.pow_succ,Nat.pow_succ,← Nat.mul_assoc]
    exact Nat.mul_le_mul ih le

abbrev Edge := {p : Cube × Cube // dist p.1 p.2 = 1}

def length (f : Cube → Cube) (p : Edge) : ℕ := dist (f p.val.1) (f p.val.2)

theorem edges : Fintype.card Edge = 24 := by decide +kernel

set_option maxRecDepth 4096 in
theorem agreements : common (length id) (length twist) = 16 ∧
    common (length id) (length Coordinates.bent) = 14 := by decide +kernel

theorem twist_threshold (k : ℕ) : enough (length id) (length twist) k ↔ 8 ≤ k := by
  constructor
  · intro h
    by_contra! small
    have bad := monotone _ _ (show k ≤ 7 by omega) h
    rw [enough,edges,agreements.1] at bad
    contradiction
  · intro h
    apply monotone _ _ h
    rw [enough,edges,agreements.1]
    decide

theorem bent_threshold (k : ℕ) :
    enough (length id) (length Coordinates.bent) k ↔ 6 ≤ k := by
  constructor
  · intro h
    by_contra! small
    have bad := monotone _ _ (show k ≤ 5 by omega) h
    rw [enough,edges,agreements.2] at bad
    contradiction
  · intro h
    apply monotone _ _ h
    rw [enough,edges,agreements.2]
    decide

end Neo.Geometry.Sampling
