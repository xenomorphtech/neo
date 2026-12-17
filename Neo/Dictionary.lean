import Neo.DesignMargin

/-! Tensor products of finite decompositions of identity. Each atom carries
its full coefficient vector. Grouping atoms into blocks is optional. -/
namespace Neo.LossMargin
open Finset
variable {I J A B : Type*} [Fintype A] [Fintype B]

theorem tensor_sum (f : A → ℝ) (g : B → ℝ) :
    (∑ p : A × B, f p.1 * g p.2) = (∑ a, f a) * ∑ b, g b := by
  rw [Fintype.sum_prod_type, sum_mul]
  simp_rw [mul_sum]

theorem tensor_identity [DecidableEq I] [DecidableEq J]
    (u v : A → I → ℝ) (s t : B → J → ℝ)
    (h : ∀ i k, ∑ a, u a i * v a k = if i = k then 1 else 0)
    (g : ∀ j l, ∑ b, s b j * t b l = if j = l then 1 else 0)
    (x y : I × J) :
    (∑ p : A × B, (u p.1 x.1 * s p.2 x.2) * (v p.1 y.1 * t p.2 y.2)) =
      if x = y then 1 else 0 := by
  have e := tensor_sum (fun a => u a x.1 * v a y.1) (fun b => s b x.2 * t b y.2)
  rw [h, g] at e
  calc
    _ = _ := (sum_congr rfl fun p _ => mul_mul_mul_comm _ _ _ _).trans e
    _ = _ := by
      simp only [Prod.ext_iff]
      split_ifs <;> simp_all

theorem tensor_mass (f : A → ℝ) (g : B → ℝ) :
    (∑ p : A × B, |f p.1 * g p.2|) = (∑ a, |f a|) * ∑ b, |g b| := by
  simp_rw [abs_mul]
  exact tensor_sum (fun a => |f a|) (fun b => |g b|)

end Neo.LossMargin
