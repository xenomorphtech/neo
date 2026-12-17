module

public import Neo.Geometry.Erasure
public import Neo.Geometry.NoisyLower

/-!
# Fifteen fixed labels attain the adaptive correction lower bound

The recovery rule is required to handle at most one bad label. A common
omitted location is a known erasure. The lower bound applies even under
the stronger promise of exactly one error.
-/

@[expose] public section

namespace Neo.Geometry.Parity.Four
open Finset Plan

def inspect : List Point → Study
  | [] => .stop
  | x :: xs => .ask x (fun _ => inspect xs)

theorem inspect_record (xs : List Point) (e : Table) :
    (inspect xs).record e = xs.map e := by
  induction xs with
  | nil => rfl
  | cons x xs ih => simp [inspect,record,ih]

def points : List Point :=
  [false,true].flatMap fun a => [false,true].flatMap fun b =>
    [false,true].flatMap fun c => [false,true].map fun d => pt a b c d

theorem all_points (x : Point) : x ∈ points := by
  have both (b : Bool) : b ∈ [false,true] := by cases b <;> simp
  unfold points
  refine List.mem_flatMap.mpr ⟨x 0,both _,?_⟩
  refine List.mem_flatMap.mpr ⟨x 1,both _,?_⟩
  refine List.mem_flatMap.mpr ⟨x 2,both _,?_⟩
  exact List.mem_map.mpr ⟨x 3,both _,expand x⟩

def fifteen (skip : Point) := inspect (points.erase skip)

theorem fifteen_length (skip : Point) (e : Table) : ((fifteen skip).record e).length = 15 := by
  rw [fifteen,inspect_record,List.length_map,List.length_erase_of_mem (all_points skip)]
  rfl

theorem fifteen_unique (skip : Point) (f g y z : Table) (hf : Flat f) (hg : Flat g)
    (fy : distance f y ≤ 1) (gz : distance g z ≤ 1)
    (same : (fifteen skip).record y = (fifteen skip).record z) : f = g := by
  rw [fifteen,inspect_record,inspect_record,List.map_inj_left] at same
  have clash : Confusable f g 1 1 :=
    ⟨univ.erase skip,y,z,by simp [compl_erase],fy,gz,fun x hx =>
      same x ((List.mem_erase_of_ne (mem_erase.mp hx).1).mpr (all_points x))⟩
  have le := (confusable_iff _ _ _ _).mp clash
  by_contra ne
  have square : size (Fin 4) = (4 : ℤ)^2 := by simp [size,Word]
  have lower := minimum_distance _ _ hf hg ne 4 square
  omega

theorem fifteen_recover (skip : Point) :
    ∃ decodeTable : List Bool → Table, ∀ e y, Flat e → distance e y ≤ 1 →
      decodeTable ((fifteen skip).record y) = e := by
  classical
  have each (r : List Bool) :
      ∃ guess : Table, ∀ e y, Flat e → distance e y ≤ 1 →
        (fifteen skip).record y = r → guess = e := by
    by_cases h : ∃ e y : Table, Flat e ∧ distance e y ≤ 1 ∧ (fifteen skip).record y = r
    · obtain ⟨e,y,he,hy,rfl⟩ := h
      exact ⟨e,fun f z hf hz same => fifteen_unique _ _ _ _ _ he hf hy hz same.symm⟩
    · exact ⟨fun _ => false,fun e y he hy same => (h ⟨e,y,he,hy,same⟩).elim⟩
  choose guess ok using each
  exact ⟨guess,fun e y he hy => ok _ _ _ he hy rfl⟩

theorem one_distance (e y : Table) (h : OneError e y) : distance e y = 1 := by
  obtain ⟨x,rfl⟩ := h
  have eq : (univ.filter fun i => e i ≠ Interactions.flip x e i) = {x} := by
    ext i
    by_cases he : i = x <;> simp [Interactions.flip,he]
  rw [distance,eq,card_singleton]

def CanCorrect (k : ℕ) :=
  ∃ (t : Study) (guess : List Bool → Table), ∀ e y, Flat e → distance e y ≤ 1 →
    (t.record y).length ≤ k ∧ guess (t.record y) = e

theorem correction_cutoff (k : ℕ) : CanCorrect k ↔ 15 ≤ k := by
  constructor
  · rintro ⟨t,guess,ok⟩
    have exactOne (e y : Table) (he : Flat e) (hy : OneError e y) := ok e y he (one_distance _ _ hy).le
    apply noisy_lower t _ k (fun e y he hy => (exactOne e y he hy).1)
    intro e f y z he hf hy hz eq
    exact (exactOne e y he hy).2.symm.trans ((congrArg guess eq).trans (exactOne f z hf hz).2)
  · intro bound
    obtain ⟨guess,ok⟩ := fifteen_recover (zero _)
    exact ⟨fifteen (zero _),guess,fun e y he hy =>
      ⟨(fifteen_length _ _).trans_le bound,ok e y he hy⟩⟩

end Neo.Geometry.Parity.Four
