module

public import Neo.Geometry.Existence
public import Mathlib.GroupTheory.Perm.Cycle.Type

/-!
# Which properties survive a change of coordinates?

A relabeling acts on both the input and the output of a self-map.
The classification for permutations uses Mathlib's cycle-type theorem.
The cube examples give opposite answers to the linearization question.
-/

@[expose] public section

namespace Neo.Geometry.Coordinates

variable {X Y : Type*} {f : X → X} {g : Y → Y}

/-- Relabel both ends of an arrow by the same bijection. -/
def change (e : X ≃ Y) (f : X → X) : Y → Y :=
  e ∘ f ∘ e.symm

theorem change_iff (e : X ≃ Y) :
    change e f = g ↔ Function.Semiconj e f g := by
  constructor
  · rintro rfl x
    simp [change]
  · intro h
    funext y
    simpa [change] using h (e.symm y)

/-- All return times, including returns after repeated periods, are preserved. -/
theorem returns (e : X ≃ Y) (h : Function.Semiconj e f g) (n : ℕ) (x : X) :
    f^[n] x = x ↔ g^[n] (e x) = e x := by
  rw [← h.iterate_right n x, e.injective.eq_iff]

theorem fixed_card [Fintype X] [Fintype Y] [DecidableEq X] [DecidableEq Y]
    (e : X ≃ Y) (h : Function.Semiconj e f g) :
    Fintype.card {x // f x = x} = Fintype.card {y // g y = y} :=
  Fintype.card_congr (e.subtypeEquiv fun x => by rw [← h x, e.injective.eq_iff])

/-- Mathlib omits one-cycles. Both permutations here act on the same finite type. -/
theorem classified [Fintype X] [DecidableEq X] (p q : Equiv.Perm X) :
    (∃ e : Equiv.Perm X, change e p = q) ↔ p.cycleType = q.cycleType := by
  rw [← Equiv.Perm.isConj_iff_cycleType_eq, isConj_iff]
  apply exists_congr
  intro e
  rw [change_iff, mul_inv_eq_iff_eq_mul, Equiv.Perm.ext_iff]
  rfl

/-- Over the binary field, affine maps preserve ternary sums. -/
def Affine (f : Cube → Cube) : Prop :=
  ∀ x y z, f (plus (plus x y) z) = plus (plus (f x) (f y)) (f z)

def Additive (f : Cube → Cube) : Prop := ∀ x y, f (plus x y) = plus (f x) (f y)

theorem affine_of_additive {a : Cube → Cube} (ha : Additive a) : Affine a := by
  intro x y z
  rw [ha, ha]

def exchange (x : Cube) : Cube := (x.2.2, x.2.1, x.1)
def chart : Equiv.Perm Cube := twist_inverse.toPerm
def bent : Cube → Cube := change chart exchange

theorem exchange_additive : Additive exchange := fun _ _ => rfl

theorem straighten : change chart bent = exchange := by
  funext x
  change twist (twist (exchange (twist (twist x)))) = _
  rw [twist_inverse, twist_inverse]

theorem bent_not_affine : ¬ Affine bent := by
  let x : Cube := (false,false,true)
  let y : Cube := (false,true,false)
  let z : Cube := (false,false,false)
  have ne : bent (plus (plus x y) z) ≠ plus (plus (bent x) (bent y)) (bent z) := by
    decide +revert
  exact fun h => ne (h x y z)

private theorem cancel (x : Cube) : Function.Injective (plus x) := by
  suffices h : Function.Involutive (plus x) from h.injective
  rcases x with ⟨a,b,c⟩
  rintro ⟨d,e,k⟩
  simp [plus]

/-- Translating by the sum of a fixed and a moved point injects the fixed set
into its complement. In particular, six fixed points rule out an affine cube map. -/
theorem affine_fixed_bound (a : Cube → Cube) (ha : Affine a) (p q : Cube)
    (hp : a p = p) (hq : a q ≠ q) :
    Fintype.card {x // a x = x} ≤ Fintype.card {x // a x ≠ x} := by
  let j : {x // a x = x} → {x // a x ≠ x} := fun x =>
    ⟨plus (plus q p) x.val, by
      have h : plus (plus q p) x.val = plus (plus x.val p) q := by
        simp [plus, Bool.xor_comm, Bool.xor_left_comm]
      rw [h, ha, x.property, hp]
      exact fun eq => hq (cancel _ eq)⟩
  exact Fintype.card_le_of_injective j fun x y eq =>
    Subtype.ext (cancel (plus q p) (congrArg Subtype.val eq))

theorem twist_fixed : Fintype.card {x // twist x = x} = 6 := by decide +kernel

theorem twist_cannot_straighten (e : Equiv.Perm Cube) :
    ¬ Affine (change e twist) := by
  intro ha
  let a := change e twist
  have h : Function.Semiconj e twist a := (change_iff e).mp rfl
  have card : Fintype.card {x // a x = x} = 6 := (fixed_card e h).symm.trans twist_fixed
  have hbound := affine_fixed_bound a ha (e (false,false,false)) (e (true,true,false))
    ((h (false,false,false)).symm) (by rw [← h _]; exact e.injective.ne (by decide))
  have hc : Fintype.card Cube = 8 := by decide
  rw [Fintype.card_subtype_compl (fun x => a x = x), hc, card] at hbound
  contradiction

end Neo.Geometry.Coordinates
