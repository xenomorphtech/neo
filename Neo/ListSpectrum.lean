import Neo.LossMargin

namespace Neo.LossMargin

/-- List Cauchy on a finite collection of input and prediction pairs. -/
theorem spectrum_list_cauchy {ι : Type*} (s : Finset ι) (q : ι → ℝ)
    (N energy : ℝ) (hn : (s.card : ℝ) ≤ N)
    (he : ∑ i ∈ s, q i ^ 2 ≤ energy) :
    (∑ i ∈ s, q i)^2 ≤ N * energy := by
  have h := Finset.sum_mul_sq_le_sq_mul_sq s (fun _ => (1 : ℝ)) q
  simp only [one_mul, one_pow, Finset.sum_const, nsmul_eq_mul, mul_one] at h
  exact h.trans (mul_le_mul hn he (by positivity) (le_trans (by positivity) hn))

/-- The light label blocks have operator norm at most one. -/
theorem spectrum_block {ι : Type*} (s : Finset ι) (v : ι → ℝ)
    (cap : ℝ) (hc : (s.card : ℝ) ≤ cap) :
    (∑ i ∈ s, v i)^2 ≤ cap * ∑ i ∈ s, v i ^ 2 :=
  spectrum_list_cauchy s v cap _ hc le_rfl

/-- Absorption of the square-root term in the second transfer. -/
theorem spectrum_transfer (w L n m h t : ℝ)
    (hL : 0 < L) (hn : 0 < n) (hh : 0 ≤ h)
    (hcost : (L*n)^2*h ≤ t*w) (hwide : w^2 ≤ L^4*n^3*m) :
    h^2*n ≤ t^2*m := by
  have hs := pow_le_pow_left₀ (by positivity) hcost 2
  apply le_of_mul_le_mul_left _ (show 0 < L^4*n^3 by positivity)
  calc
    _ = ((L*n)^2*h)^2 := by ring
    _ ≤ (t*w)^2 := hs
    _ = t^2*w^2 := by ring
    _ ≤ t^2*(L^4*n^3*m) := by gcongr
    _ = _ := by ring

/-- The powers in the list lower bound meet the error exponent exactly. -/
theorem spectrum_balance (u v m c : ℝ)
    (hu : 2*u ≤ 3.5008+c) (hc : 0.4992 ≤ c) (hv : 1.4976 ≤ v)
    (hn : 4*c+3*v+m ≤ 2*3.5008) :
    2*(u-1+v-1.9984)+m-1.4976 ≤ 0.0128 := by
  linarith

theorem spectrum_slack (b m : ℝ) (hb : b ≤ 0.2) (hm : 0.4992 ≤ m) :
    (2 : ℝ)*0.992+1.56155*(1.4976-0.5056) > 3.5008 ∧
    b-1.4208+1.4976-m < -0.0128 := by
  exact ⟨by norm_num, by linarith⟩

end Neo.LossMargin
