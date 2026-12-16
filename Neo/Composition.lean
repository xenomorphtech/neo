import Std

namespace Composition

structure Permutation (α : Type) where
  forward : α → α
  backward : α → α
  left : ∀ x, backward (forward x) = x
  right : ∀ x, forward (backward x) = x

variable {α : Type}

def inverse (p : Permutation α) : Permutation α :=
  ⟨p.backward, p.forward, p.right, p.left⟩

-- Inversion pairs each permutation with exactly one inverse.
theorem inverse_twice (p : Permutation α) : inverse (inverse p) = p := rfl

theorem coupled (p : Permutation α) (x : α) :
    (inverse p).forward (p.forward x) = x := p.left x

def compose (q p : Permutation α) : Permutation α where
  forward x := q.forward (p.forward x)
  backward x := p.backward (q.backward x)
  left x := by simp only [q.left, p.left]
  right x := by simp only [p.right, q.right]

-- For fixed p, every target composite has exactly one second factor.
theorem unique_factor (p target : Permutation α) :
    ∃ q, compose q p = target ∧ ∀ r, compose r p = target → r = q := by
  have cancel (a b : Permutation α) :
      compose (compose a b) (inverse b) = a := by
    have hf : (fun x => a.forward (b.forward (b.backward x))) = a.forward :=
      funext fun x => congrArg a.forward (b.right x)
    have hb : (fun x => b.forward (b.backward (a.backward x))) = a.backward :=
      funext fun x => b.right (a.backward x)
    unfold compose inverse
    simp only [hf, hb]
  refine ⟨compose target (inverse p), cancel target (inverse p), ?_⟩
  intro r h
  rw [← h, cancel]

-- Count the possible ordered images of two distinct symbols.
def pairs := (List.range 8).flatMap fun i =>
  ((List.range 8).filter fun j => i != j).map fun j => (i, j)

theorem pair_counts :
    pairs.length = 56 ∧ (pairs.filter (· == (0, 1))).length = 1 := by decide

end Composition
