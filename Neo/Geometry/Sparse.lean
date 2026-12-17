module

public import Neo.Geometry.Rigidity
public import Neo.Geometry.Sampling
import Mathlib.Tactic.Ring

/-!
# A sparse change with a large worst-case effect

A distinguished bit is toggled precisely when all other bits are true.
A uniform labeled observation sees the change at just two vertices.
-/

@[expose] public section

namespace Neo.Geometry.Sparse
open Interactions

abbrev Word (I : Type) := Option I → Bool

variable {I : Type} [Fintype I] [DecidableEq I]

def flag (x : Word I) := Formula.conjunction (fun i => x (some i))

def feature (x : Word I) := xor (x none) (flag x)

def recode (x : Word I) : Word I
  | none => feature x
  | some i => x (some i)

omit [DecidableEq I] in
theorem flag_iff (x : Word I) : flag x = true ↔ ∀ i, x (some i) = true :=
  Formula.conjunction_true _

omit [DecidableEq I] in
theorem involution : Function.Involutive (recode (I := I)) := by
  intro x
  funext j
  cases j with
  | some => rfl
  | none =>
    change xor (xor (x none) (flag x)) (flag x) = x none
    cases x none <;> cases flag x <;> rfl

theorem near (x y : Word I) :
    hammingDist (recode x) (recode y) ≤ hammingDist x y + 1 ∧
    hammingDist x y ≤ hammingDist (recode x) (recode y) + 1 := by
  have up := Rigidity.one_coordinate (I := Option I) none recode
    (by intro x j h; cases j <;> simp_all [recode])
  exact ⟨up x y,by simpa only [involution _] using up (recode x) (recode y)⟩

omit [DecidableEq I] in
theorem moved_iff (x : Word I) : x ≠ recode x ↔ ∀ i, x (some i) = true := by
  rw [← flag_iff]
  constructor
  · intro h
    by_contra ne
    apply h
    funext j
    cases j with
    | some => rfl
    | none => simp [recode,feature,Bool.eq_false_iff.mpr ne]
  · intro h e
    have := congrFun e none
    simp [recode,feature,h] at this

/-- With at least two controls the sparsely changed map cannot be affine. -/
theorem nonaffine (many : 1 < Fintype.card I) :
    ¬ Rigidity.Affine (recode (I := I)) := by
  obtain ⟨i,j,ne⟩ := Fintype.one_lt_card_iff.mp many
  let x : Word I := fun p => decide (p = some i)
  let y : Word I := fun p => !x p
  let z : Word I := fun _ => false
  have fixed (v : Word I) (k : I) (h : v (some k) = false) : recode v = v := by
    by_contra e
    have yes := (moved_iff v).mp (Ne.symm e) k
    simp [h] at yes
  intro aff
  have e := aff x y z
  rw [fixed x j (by simp [x,ne.symm]),fixed y i (by simp [x,y]),fixed z i rfl] at e
  have bad : Rigidity.ternary x y z ≠ recode (Rigidity.ternary x y z) :=
    (moved_iff _).mpr (by intro k; simp [Rigidity.ternary,y,z])
  exact bad e.symm

def top (b : Bool) : Word I
  | none => b
  | some _ => true

theorem moved : Fintype.card {x : Word I // x ≠ recode x} = 2 := by
  let e : {x : Word I // x ≠ recode x} ≃ Bool := {
    toFun := fun x => x.val none
    invFun := fun b => ⟨top b, (moved_iff _).mpr (fun _ => rfl)⟩
    left_inv := by
      intro x
      apply Subtype.ext
      funext j
      cases j with
      | none => rfl
      | some i => exact ((moved_iff _).mp x.property i).symm
    right_inv := fun _ => rfl }
  exact (Fintype.card_congr e).trans Fintype.card_bool

theorem visible (I : Type) [Fintype I] [DecidableEq I] :
    Sampling.common id (recode (I := I)) + 2 = 2 ^ (Fintype.card I + 1) := by
  have h := moved (I := I)
  change Fintype.card {x : Word I // ¬ (x = recode x)} = 2 at h
  rw [Fintype.card_subtype_compl] at h
  have c : Fintype.card (Word I) = 2 ^ (Fintype.card I + 1) := by
    unfold Word
    rw [Fintype.card_fun,Fintype.card_option,Fintype.card_bool]
  change Fintype.card {x : Word I // x = recode x} + 2 = _
  omega

theorem sensitive (i : Option I) :
    feature (Interactions.flip i (top true)) ≠ feature (top true : Word I) := by
  have yes : flag (top true : Word I) = true := (flag_iff _).mpr fun _ => rfl
  cases i with
  | none =>
    have eq : flag (Interactions.flip none (top true : Word I)) = true := by
      exact (flag_iff _).mpr fun _ => rfl
    simp [feature,eq,yes,top]
  | some i =>
    have eq : flag (Interactions.flip (some i) (top true)) = false := by
      apply Bool.eq_false_iff.mpr
      intro h
      have hi := (flag_iff _).mp h i
      simp [top] at hi
    simp [feature,eq,yes,Interactions.flip,top]

theorem worst_case (t : Tree (Option I)) (h : ∀ x, t.run x = feature x) :
    Fintype.card I + 1 ≤ t.cost (top true) := by
  simpa only [Fintype.card_option] using Tree.necessary _ t h (top true) sensitive

def readFirst : Tree (Option I) := .ask none (.done false) (.done true)

omit [DecidableEq I] in
theorem encoded (x : Word I) : readFirst.run (recode x) = feature x ∧
    readFirst.cost (recode x) = 1 := by
  have h (y : Word I) : readFirst.run y = y none ∧ readFirst.cost y = 1 := by
    simp [readFirst,Tree.run,Tree.cost]
  exact h (recode x)

/-- One raw read is already right on every unchanged input. -/
theorem one_read :
    correct (feature (I := I)) (fun x => readFirst.run x) + 2 =
      2 ^ (Fintype.card I + 1) := by
  have same (x : Word I) : feature x = readFirst.run x ↔ id x = recode x := by
    have h : readFirst.run x = x none := by simp [readFirst,Tree.run]
    rw [h]
    constructor
    · intro e
      funext j
      cases j with
      | none => exact e.symm
      | some => rfl
    · exact fun e => (congrFun e none).symm
  have card := visible I
  rw [Sampling.common, Fintype.card_subtype] at card
  unfold correct hit
  rw [Finset.sum_boole,Nat.cast_id]
  have eq := Finset.filter_congr (s := Finset.univ) (fun x _ => same x)
  rw [eq]
  exact card

/-- Sandwich a product count between elementary linear bounds.
Here a is the number of common responses and d the number of differences. -/
theorem product_bounds (a d k : ℕ) :
    let m := a + d
    (m + d*k) * a^k ≤ m * m^k ∧ m * m^k ≤ m * a^k + (d*k) * m^k := by
  let m := a + d
  change (m + d*k) * a^k ≤ m * m^k ∧ m * m^k ≤ m * a^k + (d*k) * m^k
  have le : a ≤ m := Nat.le_add_right _ _
  induction k with
  | zero => simp
  | succ k ih =>
    constructor
    · calc
        _ = ((m + d*k) * a^k) * a + d * a^(k+1) := by ring
        _ ≤ (m * m^k) * a + d * m^(k+1) := Nat.add_le_add
          (Nat.mul_le_mul_right _ ih.1) (Nat.mul_le_mul_left _ (Nat.pow_le_pow_left le _))
        _ = m * m^(k+1) := by unfold m; ring
    · calc
        _ = (m * m^k) * a + d * m^(k+1) := by unfold m; ring
        _ ≤ (m * a^k + (d*k) * m^k) * a + d * m^(k+1) :=
          Nat.add_le_add_right (Nat.mul_le_mul_right _ ih.2) _
        _ = m * a^(k+1) + (d*k) * m^k * a + d * m^(k+1) := by ring
        _ ≤ m * a^(k+1) + (d*k) * m^k * m + d * m^(k+1) :=
          Nat.add_le_add_right (Nat.add_le_add_left (Nat.mul_le_mul_left _ le) _) _
        _ = _ := by ring

/-- At least half of all k-tuples contain a changed input. -/
def notices (I : Type) [Fintype I] [DecidableEq I] (k : ℕ) : Prop :=
  2 * Sampling.common id (recode (I := I)) ^ k ≤ (2 ^ (Fintype.card I + 1)) ^ k

/-- A one-half chance of seeing any change requires k ≥ 2^n / 2. -/
theorem samples_needed (k : ℕ) (h : notices I k) : 2 ^ Fintype.card I ≤ 2*k := by
  let a := Sampling.common id (recode (I := I))
  let m := a + 2
  have eq : m = 2 ^ Fintype.card I * 2 := (visible I).trans (Nat.pow_succ _ _)
  unfold notices at h
  rw [← visible I] at h
  have half : 2 * a^k ≤ m^k := h
  have up : m * m^k ≤ m * a^k + 2*k*m^k := (product_bounds a 2 k).2
  have le := Nat.mul_le_mul_left m half
  rw [← Nat.mul_assoc, Nat.mul_comm m 2, Nat.mul_assoc] at le
  have bound : m * m^k ≤ (4*k)*m^k := by
    rw [show 4*k = 2*(2*k) by omega, Nat.mul_assoc]
    omega
  have hb := Nat.le_of_mul_le_mul_right bound (Nat.pow_pos (by unfold m; omega))
  omega

/-- 2^n independent labeled samples suffice for at least half detection. -/
theorem samples_suffice (I : Type) [Fintype I] [DecidableEq I] :
    notices I (2 ^ Fintype.card I) := by
  let a := Sampling.common id (recode (I := I))
  let k := 2 ^ Fintype.card I
  have eq : 2 * k = a + 2 := by
    rw [Nat.mul_comm,← Nat.pow_succ]
    exact (visible I).symm
  have low := (product_bounds a 2 k).1
  rw [eq, ← Nat.two_mul, Nat.mul_comm 2, Nat.mul_assoc] at low
  unfold notices
  rw [← visible I]
  exact Nat.le_of_mul_le_mul_left low (by omega)

theorem notices_mono {k l : ℕ} (le : k ≤ l) (h : notices I k) : notices I l := by
  have smaller : Sampling.common id (recode (I := I)) ≤ 2 ^ (Fintype.card I + 1) :=
    (Nat.le_add_right _ _).trans_eq (visible I)
  induction le with
  | refl => exact h
  | step _ ih =>
    unfold notices at *
    rw [Nat.pow_succ,Nat.pow_succ,← Nat.mul_assoc]
    exact Nat.mul_le_mul ih smaller

/-- For ten controls, exact integer powers certify the first crossing. -/
theorem ten_controls (k : ℕ) : notices (Fin 10) k ↔ 710 ≤ k := by
  have c : Sampling.common id (recode (I := Fin 10)) = 2046 := by
    have h := visible (Fin 10)
    rw [Fintype.card_fin] at h
    omega
  have cut : ¬ notices (Fin 10) 709 ∧ notices (Fin 10) 710 := by
    unfold notices
    rw [c, Fintype.card_fin]
    decide +kernel
  constructor
  · intro yes
    by_contra! h
    exact cut.1 (notices_mono (by omega) yes)
  · intro le
    exact notices_mono le cut.2

end Neo.Geometry.Sparse
