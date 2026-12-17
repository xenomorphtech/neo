import Neo.ProbeCone

namespace Neo.LossMargin

/-- Tangent inequality for the scalar quadratic-over-linear penalty. -/
theorem slice_tangent (x r : ℝ) (hx : 0 ≤ x) (hr : 0 ≤ r) :
    r^2/(1+r) + (r*(2+r)/(1+r)^2)*(x-r) ≤ x^2/(1+x) := by
  field_simp
  nlinarith [sq_nonneg (x-r)]

/-- The cost of averaging conditional laws over a binary partition. -/
theorem slice_merge (p q a b : ℝ) (ha : 0 < a) (hb : 0 < b) :
    (p+q)^2/(a+b) ≤ p^2/a + q^2/b := by
  field_simp
  nlinarith [sq_nonneg (p*b-q*a)]

/-- The load of r sites carrying mass m under the scalar penalty. -/
theorem slice_mass (m r : ℝ) (hm : 0 ≤ m) (hr : 0 < r) :
    r*((m/r)^2/(1+m/r)) = m^2/(r+m) := by
  have h : 0 < 1+m/r := by positivity
  field_simp

/-- The total collision after revealing a transpose value. -/
theorem slice_budget (b q w p : ℝ)
    (h : 1+2*p ≤ b+(q-b)*q*w) :
    p ≤ (b-1+(q-b)*q*w)/2 := by linarith

/-- Exact scalar minorant for mass above a per-site cap. -/
theorem slice_cap (p b k : ℝ) (hp : 0 ≤ p) (hb : 0 ≤ b) (hk : 0 ≤ k) :
    4*b*max (p-b) 0/(1+k*b)^2 ≤ p^2/(1+k*p) := by
  rcases le_total (p-b) 0 with h | h
  · rw [max_eq_right h, mul_zero, zero_div]
    positivity
  · rw [max_eq_left h]
    field_simp
    nlinarith [sq_nonneg ((1-k*b)*p-2*b)]

/-- Finite Bessel bound for an orthonormal bank of tests under a
reference distribution, with its change of density f. -/
theorem slice_bessel {I J : Type*} [Fintype I] [Fintype J] [DecidableEq J]
    (w f : I → ℝ) (e : J → I → ℝ) (hw : ∀ i, 0 ≤ w i)
    (ho : ∀ j k, ∑ i, w i * e j i * e k i = if j = k then 1 else 0) :
    (∑ j, (∑ i, w i * f i * e j i)^2) ≤ ∑ i, w i * (f i)^2 := by
  let c := fun j => ∑ i, w i * f i * e j i
  let g := fun i => ∑ j, c j * e j i
  have hg (j : J) : ∑ i, w i * g i * e j i = c j := by
    simp only [g, Finset.mul_sum, Finset.sum_mul]
    rw [Finset.sum_comm]
    have he (k : J) : (∑ i, w i * (c k * e k i) * e j i) =
        c k * (if k = j then 1 else 0) := by
      rw [← ho k j, Finset.mul_sum]
      exact Finset.sum_congr rfl fun i _ => by ring
    simp [he]
  have inner (a : I → ℝ) :
      ∑ i, w i * a i * g i = ∑ j, c j * ∑ i, w i * a i * e j i := by
    simp only [g, Finset.mul_sum]
    rw [Finset.sum_comm]
    exact Finset.sum_congr rfl fun j _ =>
      Finset.sum_congr rfl fun i _ => by ring
  have h : ∑ i, (2*(w i * f i * g i) - w i * g i * g i) ≤ ∑ i, w i * (f i)^2 := by
    apply Finset.sum_le_sum
    intro i _
    nlinarith [mul_nonneg (hw i) (sq_nonneg (f i - g i))]
  rw [Finset.sum_sub_distrib, ← Finset.mul_sum, inner f, inner g] at h
  simp only [hg, ← pow_two] at h
  change 2 * (∑ j, c j * c j) - (∑ j, (c j)^2) ≤ _ at h
  simp only [← pow_two] at h
  change (∑ j, (c j)^2) ≤ _
  linarith

end Neo.LossMargin
