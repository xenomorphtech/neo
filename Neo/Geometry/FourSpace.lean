module

public import Neo.Geometry.Translations
import Mathlib.Tactic.Ring

/-!
# Coordinates for four-input one-bit summaries

A constant, four linear terms and six pair coefficients describe a
quadratic polynomial on the four-dimensional Boolean cube. Group the six
interactions into three pairs of disjoint edges.
-/

@[expose] public section

namespace Neo.Geometry.Parity.Four
open Finset

abbrev Point := Word (Fin 4)
abbrev Table := Point → Bool
abbrev Triple := Bool × Bool × Bool
abbrev Shape := Triple × Triple

def pt (a b c d : Bool) : Point :=
  fun i => if i = 0 then a else if i = 1 then b else if i = 2 then c else d

theorem point_cases (i : Fin 4) : i = 0 ∨ i = 1 ∨ i = 2 ∨ i = 3 := by omega

theorem expand (x : Point) : pt (x 0) (x 1) (x 2) (x 3) = x := by
  funext i
  rcases point_cases i with rfl|rfl|rfl|rfl <;> rfl

def coords : (Bool × Bool × Bool × Bool) ≃ Point where
  toFun b := pt b.1 b.2.1 b.2.2.1 b.2.2.2
  invFun x := (x 0,x 1,x 2,x 3)
  left_inv _ := rfl
  right_inv := expand

def axis (i : Fin 4) : Point := Interactions.flip i (zero (Fin 4))

theorem axis_label (i : Fin 4) (x : Point) : label (axis i) x = x i := by
  rw [axis,label_swap,label_flip,label_swap x (zero _),label_zero,Bool.xor_false]

theorem label_pt (s : Point) (a b c d : Bool) :
    label s (pt a b c d) = ((s 0 && a) ^^ (s 1 && b) ^^ (s 2 && c) ^^ (s 3 && d)) := by
  let F (i : Fin 4) (x : Point) (t : Bool) := if t then Interactions.flip i x else x
  have step (i : Fin 4) (x : Point) (t : Bool) :
      label s (F i x t) = ((s i && t) ^^ label s x) := by
    cases t <;> simp [F,label_flip]
  have mk : pt a b c d = F 3 (F 2 (F 1 (F 0 (zero _) a) b) c) d := by
    funext i
    rcases point_cases i with rfl|rfl|rfl|rfl <;>
      cases a <;> cases b <;> cases c <;> cases d <;> rfl
  rw [mk,step,step,step,step,label_swap s (zero _),label_zero]
  simp [Bool.xor_comm]

/-- Add an affine function. The induced shift permutes the parity coefficients. -/
def twist (c : Bool) (l : Point) (e : Table) : Table :=
  fun x => e x ^^ (c ^^ label l x)

theorem twice (c : Bool) (l : Point) (e : Table) : twist c l (twist c l e) = e := by
  funext x
  simp [twist]

theorem flat_twist (c : Bool) (l : Point) (e : Table) (he : Flat e) : Flat (twist c l e) := by
  intro s
  have eq : coefficient (twist c l e) s = sign c * coefficient e (plus l s) := by
    rw [coefficient,coefficient,inner,inner,mul_sum]
    refine sum_congr rfl fun x _ => ?_
    simp only [Function.comp_apply,twist,sign_xor,chi,label_plus]
    ring
  rw [eq,mul_pow,he]
  cases c <;> simp [sign]

theorem flat_twist_iff (c : Bool) (l : Point) (e : Table) :
    Flat (twist c l e) ↔ Flat e := by
  exact ⟨fun h => (twice c l e) ▸ flat_twist c l _ h, flat_twist c l e⟩

/-- Coefficients of 01, 02, 03 in u, and of 23, 13, 12 in v. -/
def quad (h : Shape) (x : Point) : Bool :=
  (h.1.1 && x 0 && x 1) ^^ (h.1.2.1 && x 0 && x 2) ^^ (h.1.2.2 && x 0 && x 3) ^^
    (h.2.1 && x 2 && x 3) ^^ (h.2.2.1 && x 1 && x 3) ^^ (h.2.2.2 && x 1 && x 2)

def valid (h : Shape) : Bool :=
  (h.1.1 && h.2.1) ^^ (h.1.2.1 && h.2.2.1) ^^ (h.1.2.2 && h.2.2.2)

def polar (h : Shape) (x : Point) : Point :=
  pt ((h.1.1 && x 1) ^^ (h.1.2.1 && x 2) ^^ (h.1.2.2 && x 3))
     ((h.1.1 && x 0) ^^ (h.2.2.1 && x 3) ^^ (h.2.2.2 && x 2))
     ((h.1.2.1 && x 0) ^^ (h.2.1 && x 3) ^^ (h.2.2.2 && x 1))
     ((h.1.2.2 && x 0) ^^ (h.2.1 && x 2) ^^ (h.2.2.1 && x 1))

theorem label_four (s x : Point) :
    label s x = ((s 0 && x 0) ^^ (s 1 && x 1) ^^ (s 2 && x 2) ^^ (s 3 && x 3)) := by
  exact (congrArg (label s) (expand x)).symm.trans (label_pt _ _ _ _ _)

local instance : Std.Commutative Bool.xor := ⟨Bool.xor_comm⟩

theorem polar_identity (h : Shape) (a x : Point) :
    (quad h x ^^ quad h (plus a x)) = (quad h a ^^ label (polar h a) x) := by
  have distribute : ∀ c u v b d : Bool,
      (c && (u ^^ b) && (v ^^ d)) = ((c && b && d) ^^ (c && u && v) ^^
        (c && u && d) ^^ (c && v && b)) := by decide
  have eq : quad h (plus a x) = (quad h x ^^ (quad h a ^^ label (polar h a) x)) := by
    rw [label_four]
    simp [quad,polar,plus,pt,distribute,Bool.and_xor_distrib_right]
    ac_rfl
  rw [eq]
  simp

def active (x : Point) := x 0 || x 1 || x 2 || x 3

theorem active_iff (x : Point) : active x = true ↔ x ≠ zero _ := by
  constructor
  · rintro _ rfl
    contradiction
  · intro h
    by_contra bad
    apply h
    simp [active] at bad
    funext i
    rcases point_cases i with rfl|rfl|rfl|rfl <;> simp [zero,bad]

set_option maxRecDepth 2000 in
theorem rank_check : ∀ h : Shape,
    (∀ a b c d : Bool, active (pt a b c d) = true →
      active (polar h (pt a b c d)) = true) ↔ valid h = true := by
  decide +kernel

theorem polar_injective (h : Shape) :
    (∀ a, a ≠ zero _ → polar h a ≠ zero _) ↔ valid h = true := by
  rw [← rank_check]
  constructor
  · intro h a b c d ne
    exact (active_iff _).mpr (h _ ((active_iff _).mp ne))
  · intro hyp x ne
    have atx := hyp (x 0) (x 1) (x 2) (x 3)
    rw [expand,active_iff,active_iff] at atx
    exact atx ne

theorem quad_shift (h : Shape) (a : Point) :
    autocorrelation (quad h) a = sign (quad h a) * ∑ x, chi x (polar h a) := by
  rw [autocorrelation,inner,mul_sum]
  refine sum_congr rfl fun x _ => ?_
  simp only [Function.comp_apply,← sign_xor,polar_identity,chi,label_swap x _]

theorem flat_quad (h : Shape) : Flat (quad h) ↔ valid h = true := by
  rw [flat_iff,half_iff,← polar_injective]
  constructor
  · intro ok a ne bad
    have eq := ok a ne
    have unit (x : Point) : chi x (zero _) = 1 := by
      rw [chi,Function.comp_apply,label_swap,label_zero]
      rfl
    rw [quad_shift,bad] at eq
    cases ha : quad h a <;> simp [ha,unit,sign,Word] at eq
  · intro ok a ne
    rw [quad_shift,character_sum _ (ok _ ne),mul_zero]

def add3 (u v : Triple) : Triple := (u.1 ^^ v.1,u.2.1 ^^ v.2.1,u.2.2 ^^ v.2.2)

def combine (h k : Shape) : Shape := (add3 h.1 k.1,add3 h.2 k.2)

theorem quad_combine (h k : Shape) (x : Point) :
    quad (combine h k) x = (quad h x ^^ quad k x) := by
  simp only [quad,combine,add3,Bool.and_xor_distrib_right]
  ac_rfl

set_option maxRecDepth 2000 in
theorem covers : ∀ h : Shape, ∃ k : Shape, valid k = true ∧ valid (combine h k) = true := by
  decide +kernel

theorem good_count : Fintype.card {h : Shape // valid h = true} = 28 := by
  rw [Fintype.card_subtype,card_filter]
  simp only [Shape,Triple,Fintype.sum_prod_type,Fintype.sum_bool]
  decide +kernel

end Neo.Geometry.Parity.Four
