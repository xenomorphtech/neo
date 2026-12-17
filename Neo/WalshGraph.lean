import Neo.Dictionary

namespace Neo.LossMargin
open Finset

/-- Walsh summation on a graph, assuming character orthogonality and
the adjoint relation for the chosen binary dot products. -/
theorem walsh_graph {I J : Type*} [Fintype I] [DecidableEq I]
    (w : I → I → ℝ) (v : J → J → ℝ) (f : I → J) (g : J → I)
    (ho : ∀ a b, ∑ x, w a x * w b x =
      if a = b then (Fintype.card I : ℝ) else 0)
    (ha : ∀ z x, v z (f x) = w (g z) x) (a : I) (z : J) :
    ∑ x, w a x * v z (f x) =
      if a = g z then (Fintype.card I : ℝ) else 0 := by
  simp_rw [ha]
  exact ho a (g z)

/-- Left orthogonal changes preserve the correction itself. -/
theorem walsh_reset {I J K : Type*} [Fintype J] [Fintype K] [DecidableEq J]
    (G : Matrix J I ℝ) (Q : Matrix K J ℝ) (hq : Q.transpose * Q = 1) :
    (Q * G).transpose * (Q * G) = G.transpose * G := by
  rw [Matrix.transpose_mul, Matrix.mul_assoc, ← Matrix.mul_assoc Q.transpose,
    hq, Matrix.one_mul]

/-- The quadratic recurrence implies the width update. -/
theorem walsh_schedule (r u v w x : ℝ) (hr : r^3 - 5*r^2 + 2 = 0)
    (hw : w = (5-r)*v + (5*r-r^2)*u)
    (hx : x = (5-r)*w + (5*r-r^2)*v) :
    x = 5*w - 2*u := by
  rw [hx, hw]
  linear_combination u * hr

end Neo.LossMargin
