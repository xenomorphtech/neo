module

public import Neo.Geometry.PairGame
public import Neo.Geometry.Defects

/-!
# Four-label edits preserving optimality

A triple determines an affine plane. If the table has even parity on
that plane then toggling its four labels takes a flat four-bit table to
another flat table. With a single error only three changed entries
need be visible.
-/

@[expose] public section

namespace Neo.Geometry.Parity.Four
open Plan
open Interactions (flip_away flip_here)

def corner (x y z : Point) := plus x (plus y z)

def phase (e : Table) (x y z : Point) :=
  e (corner x y z) ^^ e x ^^ e y ^^ e z

def Triangle (e : Table) (x y z : Point) : Prop :=
  x ≠ y ∧ x ≠ z ∧ y ≠ z ∧ phase e x y z = false

theorem corner_first (x y z : Point) : corner x y z = x ↔ y = z := by
  have cancel : ∀ a b c : Bool, (a ^^ (b ^^ c)) = a ↔ b = c := by decide
  simp only [funext_iff,corner,plus,cancel]

theorem corner_swap (x y z : Point) : corner x y z = corner x z y := by
  funext i
  simp [corner,plus,Bool.xor_comm]

theorem corner_cycle (x y z : Point) : corner x y z = corner y z x := by
  funext i
  simp [corner,plus,Bool.xor_comm,Bool.xor_left_comm]

theorem triangle_swap (e : Table) {x y z : Point} (h : Triangle e x y z) :
    Triangle e x z y := by
  obtain ⟨xy,xz,yz,even⟩ := h
  refine ⟨xz,xy,yz.symm,?_⟩
  rw [phase] at even ⊢
  rw [corner_swap x z y,Bool.xor_assoc,Bool.xor_comm (e z),← Bool.xor_assoc]
  exact even

theorem triangle_cycle (e : Table) {x y z : Point} (h : Triangle e x y z) :
    Triangle e y z x := by
  obtain ⟨xy,xz,yz,even⟩ := h
  refine ⟨yz,xy.symm,xz.symm,?_⟩
  rw [phase] at even ⊢
  rw [← corner_cycle x y z]
  simpa only [Bool.xor_comm,Bool.xor_assoc,Bool.xor_left_comm] using even

theorem fourth_distinct {e : Table} {x y z : Point} (h : Triangle e x y z) :
    corner x y z ≠ x ∧ corner x y z ≠ y ∧ corner x y z ≠ z := by
  exact ⟨fun h' => h.2.2.1 ((corner_first _ _ _).mp h'),
    fun h' => h.2.1.symm ((corner_first _ _ _).mp ((corner_cycle _ _ _).symm.trans h')),
    fun h' => h.1 ((corner_first _ _ _).mp ((corner_cycle z x y).trans h'))⟩

theorem triangle_last (e : Table) (x y z : Point) (h : Triangle e x y z) :
    Triangle e y z (corner x y z) := by
  obtain ⟨_,wy,wz⟩ := fourth_distinct h
  refine ⟨h.2.2.1,wy.symm,wz.symm,?_⟩
  have shift : corner y z (corner x y z) = x := by
    funext i
    simp [corner,plus,Bool.xor_comm,Bool.xor_left_comm]
  rw [phase,shift]
  have even := h.2.2.2
  rw [phase] at even
  simpa only [Bool.xor_comm,Bool.xor_assoc,Bool.xor_left_comm] using even

def tripleInput (e : Table) (x y z : Point) :=
  pairedInput (Interactions.flip x e) y z

def neighbor (e : Table) (x y z : Point) :=
  Interactions.flip (corner x y z) (tripleInput e x y z)

theorem neighbor_seen (e : Table) (x y z : Point) :
    Interactions.flip (corner x y z) (neighbor e x y z) = tripleInput e x y z :=
  Interactions.flip_twice _ _

theorem neighbor_ne (e : Table) (x y z : Point) (h : Triangle e x y z) :
    e ≠ neighbor e x y z := by
  intro eq
  have same := congrFun eq x
  rw [neighbor,flip_away (fourth_distinct h).1.symm,tripleInput,pairedInput,
    flip_away h.2.1,flip_away h.1,flip_here] at same
  simp at same

theorem different_neighbors (e : Table) {x a b c : Point}
    (hab : Triangle e x a b) (hac : Triangle e x a c) (ne : b ≠ c)
    (out : ¬ Triangle e a b c) :
    neighbor e x a b ≠ neighbor e x a c := by
  have no : c ≠ corner x a b := fun eq =>
    out (eq.symm ▸ triangle_last e x a b hab)
  intro eq
  have diff := congrFun eq c
  rw [neighbor,flip_away no,tripleInput,pairedInput,flip_away ne.symm,flip_away hac.2.2.1.symm,
    flip_away hac.2.1.symm,neighbor,flip_away (fourth_distinct hac).2.2.symm,
    tripleInput,pairedInput,flip_here,flip_away hac.2.2.1.symm,flip_away hac.2.1.symm] at diff
  simp at diff

theorem plane_sums (e : Table) {x y z : Point} (h : Triangle e x y z) (s : Point) :
    let term (a : Point) := sign (e a) * chi s a
    let v := term x + term y + term z + term (corner x y z)
    v = 0 ∨ v = 4 ∨ v = -4 := by
  let bit (a : Point) := e a ^^ label s a
  have eq : bit (corner x y z) = (bit x ^^ bit y ^^ bit z) := by
    have even : e (corner x y z) = (e x ^^ e y ^^ e z) := by
      have step : ∀ a b c d : Bool, (a ^^ b ^^ c ^^ d) = false → a = (b ^^ c ^^ d) := by decide
      exact step _ _ _ _ h.2.2.2
    unfold bit
    rw [even,label_swap s (corner x y z),corner,label_plus,label_plus,
      label_swap x s,label_swap y s,label_swap z s]
    simp [Bool.xor_comm,Bool.xor_left_comm]
  have row (a : Point) : sign (e a) * chi s a = sign (bit a) := (sign_xor _ _).symm
  have balance : ∀ a b c : Bool,
      let v := sign a + sign b + sign c + sign (a ^^ b ^^ c)
      v = 0 ∨ v = 4 ∨ v = -4 := by decide
  simp only [row,eq]
  exact balance _ _ _

theorem flat_neighbor (e : Table) (he : Flat e) {x y z : Point} (h : Triangle e x y z) :
    Flat (neighbor e x y z) := by
  have size4 : size (Fin 4) = 4 ^ 2 := by simp [size,Word]
  apply flat_of_nonzero _ (by rw [size4]; decide)
  intro s _
  obtain ⟨wx,wy,wz⟩ := fourth_distinct h
  have step := plane_sums e h s
  dsimp only at step
  have initial := sq_eq_sq_iff_eq_or_eq_neg.mp ((he s).trans size4)
  rw [size4,neighbor,tripleInput,pairedInput,changed_coefficient,changed_coefficient,
    changed_coefficient,changed_coefficient,flip_away h.1.symm,flip_away h.2.2.1.symm,
    flip_away h.2.1.symm,flip_away wz,flip_away wy,flip_away wx]
  simp only [mul_assoc,sq_le_sq,show |(4 : ℤ)| = 4 from rfl] at *
  rw [le_abs]
  omega

end Neo.Geometry.Parity.Four
