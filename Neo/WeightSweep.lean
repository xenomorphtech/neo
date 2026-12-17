import Neo.SpectralScales

namespace Neo.LossMargin

/-- The response of the fourth power filter is dominated by a
difference of resolvents, including at zero. -/
theorem sweep_envelope (u h : ℝ) (hu : 0 ≤ u) (hh : h^2 ≤ 1)
    (he : u*h^2 ≤ 1) :
    u*h^4 ≤ 6*(1/(1+u)-1/(1+2*u)) := by
  have h1 : (1+u)*h^2 ≤ 2 := by linarith
  have h2 : (1+2*u)*h^2 ≤ 3 := by linarith
  have h3 := mul_le_mul h1 h2 (by positivity) (by norm_num)
  have h4 := mul_le_mul_of_nonneg_left h3 hu
  field_simp
  linarith

theorem sweep_signed (n a b c d : ℝ)
    (ha : n/4 < a) (hb : a ≤ b-c) (hc : 0 ≤ c)
    (hd : b ≤ d) : n/4 < d := by linarith

/-- One rank-r perturbation costs r at each resolvent endpoint. -/
theorem sweep_step (x y a b r : ℝ)
    (hx : x ≤ a) (hy : b-r ≤ y) :
    x-y ≤ a-b+r := by linarith

/-- A trace bound for one choice of weights follows by averaging. -/
theorem sweep_average {ι : Type*} [Fintype ι] [Nonempty ι]
    (v : ι → ℝ) (b : ℝ) (h : ∑ i, v i ≤ Fintype.card ι * b) :
    ∃ i, v i ≤ b := by
  by_contra! he
  have hs := Finset.sum_lt_sum_of_nonempty Finset.univ_nonempty
    (fun i _ => he i)
  simp only [Finset.sum_const, Finset.card_univ, nsmul_eq_mul] at hs
  exact (not_lt_of_ge h) hs

end Neo.LossMargin
