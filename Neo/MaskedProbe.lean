import Neo.JointProbe

namespace Neo.LossMargin

/-- Close to a distribution invariant by a displacement, almost all
the output mass still has an occupied partner at that displacement. -/
theorem mask_overlap {I : Type*} [Fintype I] (p q : I → ℝ) (e : I ≃ I)
    (mass : ∑ i, p i = 1)
    (inv : ∀ i, q (e i) = q i)
    (close : ∑ i, |p i - q i| ≤ 1/4) :
    1/2 ≤ ∑ i, min (p i) (p (e i)) := by
  have h : ∑ i, (p i - |p i - q i| - |p (e i) - q (e i)|) ≤
      ∑ i, min (p i) (p (e i)) := by
    apply Finset.sum_le_sum
    intro i _
    apply le_min
    · linarith [abs_nonneg (p i - q i), abs_nonneg (p (e i) - q (e i))]
    · rw [inv i]
      linarith [le_abs_self (p i - q i), neg_le_abs (p (e i) - q i)]
  have r := Equiv.sum_comp e (fun i => |p i - q i|)
  rw [Finset.sum_sub_distrib, Finset.sum_sub_distrib, mass, r] at h
  linarith

/-- The union of active output sites must be large when each site
has small mass after averaging within cosets. -/
theorem mask_sites (s v n a : ℝ) (hs : 0 < s) (hv : 0 < v)
    (ha : 1/2 ≤ a) (cap : a ≤ n * (s/v) + 1/8) :
    3*v/(8*s) ≤ n := by
  have h : 3/8 ≤ n * (s/v) := by linarith
  field_simp at h ⊢
  linarith

/-- First two alternating coordinates determine a polynomial
vanishing on the original pair. -/
theorem mask_root {K : Type*} [Field K] (x y u v w z : K) :
    (u*y-x*v)*w - (w*y-x*z)*u + (w*v-u*z)*x = 0 := by ring
end Neo.LossMargin
