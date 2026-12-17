module

public import Neo.Geometry.Coordinates
public import Mathlib.InformationTheory.Hamming
public import Mathlib.Data.Fintype.Pi
public import Mathlib.Algebra.Order.BigOperators.Group.Finset

/-!
# Local tests and global distance in Hamming spaces

The alphabet is arbitrary. Only the sharp example uses two letters.
-/

@[expose] public section

namespace Neo.Geometry.Distortion
open Finset

variable {I A B : Type*} [Fintype I] [DecidableEq A]

/-- Move one step from x towards y by correcting one differing coordinate. -/
theorem step {x y : I → A} (h : x ≠ y) :
    ∃ z, hammingDist x z = 1 ∧ hammingDist z y + 1 = hammingDist x y := by
  classical
  let s := univ.filter fun i => x i ≠ y i
  obtain ⟨i, hi⟩ := card_pos.mp (show 0 < s.card from hammingDist_pos.mpr h)
  have hxy := (mem_filter.mp hi).2
  let z : I → A := fun j => if j = i then y j else x j
  have single : (univ.filter fun j => x j ≠ z j) = {i} := by
    ext j
    by_cases hj : j = i <;> simp [z,hj,hxy]
  have rest : (univ.filter fun j => z j ≠ y j) = s.erase i := by
    ext j
    by_cases hj : j = i <;> simp [z,s,hj]
  exact ⟨z, by rw [hammingDist, single, card_singleton],
    by rw [hammingDist, rest]; exact card_erase_add_one hi⟩

/-- A bound checked on edges extends to every pair, with the same factor. -/
theorem local_to_global (f : (I → A) → B) (d : B → B → ℕ) (k : ℕ)
    (self : ∀ b, d b b = 0) (tri : ∀ a b c, d a c ≤ d a b + d b c)
    (edges : ∀ x y, hammingDist x y = 1 → d (f x) (f y) ≤ k) (x y : I → A) :
    d (f x) (f y) ≤ k * hammingDist x y := by
  induction n : hammingDist x y generalizing x with
  | zero =>
    rw [eq_of_hammingDist_eq_zero n, self]
    exact Nat.zero_le _
  | succ m ih =>
    obtain ⟨z,hxz,hzy⟩ := step (hammingDist_ne_zero.mp (by omega : hammingDist x y ≠ 0))
    rw [Nat.mul_succ, Nat.add_comm]
    exact (tri _ (f z) _).trans (Nat.add_le_add (edges x z hxz) (ih z (by omega)))

/-- Reindexing ordered pairs preserves the total of *any* pair statistic.
Thus a finite permutation cannot decrease one value without increasing another. -/
theorem finite_rigid {X : Type*} [Fintype X] (e : Equiv.Perm X) (d : X → X → ℕ)
    (h : ∀ a b, d (e a) (e b) ≤ d a b) (x y : X) :
    d (e x) (e y) = d x y := by
  let D : X × X → ℕ := fun p => d p.1 p.2
  let E := Equiv.prodCongr e e
  have le (p : X × X) (_ : p ∈ univ) : D (E p) ≤ D p := h p.1 p.2
  exact (sum_eq_sum_iff_of_le le).mp (E.sum_comp D) (x,y) (mem_univ _)

/-- For bijections of finite words, testing only neighboring pairs suffices. -/
theorem edges_iff_isometry [Fintype A] (e : Equiv.Perm (I → A)) :
    (∀ x y, hammingDist x y = 1 → hammingDist (e x) (e y) = 1) ↔
      ∀ x y, hammingDist (e x) (e y) = hammingDist x y := by
  constructor
  · intro h
    classical
    apply finite_rigid e hammingDist
    intro x y
    simpa only [one_mul] using local_to_global e hammingDist 1 hammingDist_self
      hammingDist_triangle (fun a b hab => (h a b hab).le) x y
  · exact fun h x y hxy => (h x y).trans hxy

/-- In every positive dimension a single transposition suffices to reach the diameter. -/
theorem sharp (i : I) :
    ∃ (e : Equiv.Perm (I → Bool)) (x y : I → Bool),
      Function.Involutive e ∧ hammingDist x y = 1 ∧
      hammingDist (e x) (e y) = Fintype.card I := by
  classical
  let x : I → Bool := fun _ => false
  let y : I → Bool := fun j => decide (j = i)
  let z : I → Bool := fun _ => true
  have xy : x ≠ y := fun h => by simpa [x,y] using congrFun h i
  have xz : x ≠ z := fun h => by simpa [x,z] using congrFun h i
  have hs : (univ.filter fun j => x j ≠ y j) = {i} := by
    ext j
    simp [x,y]
  refine ⟨Equiv.swap y z, x, y, Equiv.swap_apply_self _ _,
    by rw [hammingDist,hs,card_singleton], ?_⟩
  rw [Equiv.swap_apply_of_ne_of_ne xy xz, Equiv.swap_apply_left]
  simp [hammingDist,x,z]

open Coordinates

/-- Transporting the metric restores the isometry of the conjugated exchange. -/
theorem intrinsic (x y : Cube) :
    dist (chart (bent x)) (chart (bent y)) = dist (chart x) (chart y) := by
  have h := (change_iff chart).mp straighten
  rw [h x, h y]
  simp [exchange,dist,plus,Nat.add_comm,Nat.add_left_comm]

set_option maxRecDepth 4096 in
theorem bent_edges :
    edgeCount bent 1 = 14 ∧ edgeCount bent 2 = 8 ∧ edgeCount bent 3 = 2 := by
  decide +kernel

end Neo.Geometry.Distortion
