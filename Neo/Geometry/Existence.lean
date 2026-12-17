module

public import Mathlib.Data.Fintype.Prod
public import Mathlib.Data.Fintype.Card

@[expose] public section

namespace Neo.Geometry

abbrev Cube := Bool × Bool × Bool

def twist : Cube → Cube
  | (a,b,c) => (a,b,xor c (a && b))

def plus (x y : Cube) : Cube :=
  (xor x.1 y.1, xor x.2.1 y.2.1, xor x.2.2 y.2.2)

def dist (x y : Cube) : Nat :=
  (plus x y).1.toNat + (plus x y).2.1.toNat + (plus x y).2.2.toNat

def PreservesEdges (f : Cube → Cube) : Prop :=
  ∀ x y, dist x y = 1 → dist (f x) (f y) = 1

theorem twist_inverse : Function.Involutive twist := by
  rintro ⟨a,b,c⟩
  cases a <;> cases b <;> cases c <;> rfl

theorem twist_nonlinear : ¬ ∀ x y, twist (plus x y) = plus (twist x) (twist y) := by
  intro h
  have bad := h (true,false,false) (false,true,false)
  exact (by decide : twist (plus (true,false,false) (false,true,false)) ≠
    plus (twist (true,false,false)) (twist (false,true,false))) bad

theorem twist_stretches : ¬ PreservesEdges twist := by
  intro h
  exact (by decide : dist (twist (false,true,false)) (twist (true,true,false)) ≠ 1)
    (h (false,true,false) (true,true,false) rfl)

/-- Count ordered pairs, so each undirected edge contributes twice. -/
def edgeCount (f : Cube → Cube) (d : Nat) : Nat :=
  (Finset.univ.filter (fun p : Cube × Cube =>
    dist p.1 p.2 = 1 ∧ dist (f p.1) (f p.2) = d)).card

set_option maxRecDepth 4096 in
set_option maxHeartbeats 800000 in
theorem cube_counts :
    edgeCount id 1 = 24 ∧ edgeCount twist 1 = 16 ∧ edgeCount twist 2 = 8 := by
  decide +kernel

end Neo.Geometry
