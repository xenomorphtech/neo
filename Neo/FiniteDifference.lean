module

public import Mathlib.Tactic.Abel

@[expose] public section

/-!
Finite differences on additive commutative groups.
Reference: Biryukov et al., Second-Order Differential Collisions for Reduced SHA-256,
§2, definitions 1–3 and equations (1)–(5).
https://orbilu.uni.lu/handle/10993/13070

The definitions include degenerate solutions. They make no query-cost claims.
-/

namespace Neo.FiniteDifference

variable {S T : Type*} [AddCommGroup S] [AddCommGroup T]

def delta (f : S → T) (a x : S) : T := f (x + a) - f x

/-- Directions are applied in list order. The empty list leaves f unchanged. -/
def iterated (f : S → T) : List S → S → T
  | [] => f
  | a :: ds => iterated (delta f a) ds

def Differential (f : S → T) (ds : List S) (x : S) (b : T) : Prop :=
  iterated f ds x = b

def Collision (f : S → T) (ds : List S) (x : S) : Prop :=
  Differential f ds x 0

variable (f : S → T) (x a b : S)

/-- Appending the final direction gives the paper's recursion (2). -/
theorem iterated_append_singleton (ds : List S) :
    iterated f (ds ++ [a]) = delta (iterated f ds) a := by
  induction ds generalizing f with
  | nil => rfl
  | cons d ds ih => exact ih (delta f d)

theorem first_iff : Collision f [a] x ↔ f (x + a) = f x :=
  sub_eq_zero

theorem second_eq :
    iterated f [a, b] x = f x - f (x + b) + f (x + a + b) - f (x + a) := by
  change f (x + b + a) - f (x + b) - (f (x + a) - f x) = _
  rw [add_right_comm x b a]
  abel

/-- Equation (5). -/
theorem second_iff : Collision f [a, b] x ↔
    f x - f (x + b) + f (x + a + b) - f (x + a) = 0 := by
  unfold Collision Differential
  rw [second_eq]

theorem equal_differences_iff : Collision f [a, b] x ↔
    delta f a (x + b) = delta f a x := sub_eq_zero

theorem swap : iterated f [a, b] x = iterated f [b, a] x := by
  rw [second_eq, second_eq, add_right_comm x b a]
  abel

theorem zero_direction (h : a = 0 ∨ b = 0) : Collision f [a, b] x := by
  rw [equal_differences_iff]
  rcases h with rfl | rfl <;> simp [delta]

theorem affine (L : S →+ T) (c : T) :
    Collision (fun y => L y + c) [a, b] x := by
  rw [equal_differences_iff]
  simp [delta, map_add]

/-- Four distinct inputs satisfy (5) for an injective function.
The identity on ℤ has no ordinary collisions between distinct inputs. -/
theorem injective_example :
    Function.Injective (id : ℤ → ℤ) ∧
    ([0, 0 + 1, 0 + 2, 0 + 1 + 2] : List ℤ).Nodup ∧
    Collision (id : ℤ → ℤ) [1, 2] 0 := by
  refine ⟨Function.injective_id, by decide, ?_⟩
  rw [second_iff]
  decide

end Neo.FiniteDifference
