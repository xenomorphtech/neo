import Mathlib

open Finset
open scoped BigOperators

namespace Neo.T21

/-! ### Harmonic Flatness Floor (Cauchy–Schwarz / Parseval Inverse Participation Ratio) -/

/-- Harmonic flatness floor: any nonnegative power spectrum `p` on a finite frequency set `s`
with Parseval mass `∑_{k ∈ s} p k = 1` satisfies the quartic energy lower bound
`1 / |s| ≤ ∑_{k ∈ s} (p k)^2`, with equality iff the spectrum is completely flat. -/
theorem parseval_l4_cauchy_schwarz_floor {ι : Type*} (s : Finset ι)
    (p : ι → ℝ) (hsum : (∑ k ∈ s, p k) = 1) :
    (1 : ℝ) ≤ (s.card : ℝ) * ∑ k ∈ s, (p k) ^ 2 := by
  have hnn : 0 ≤ ∑ a ∈ s, ∑ b ∈ s, (p a - p b) ^ 2 :=
    Finset.sum_nonneg (fun a _ => Finset.sum_nonneg (fun b _ => sq_nonneg _))
  have hexp :
      (∑ a ∈ s, ∑ b ∈ s, (p a - p b) ^ 2) =
        2 * ((s.card : ℝ) * ∑ k ∈ s, (p k) ^ 2 - (∑ k ∈ s, p k) ^ 2) := by
    have h1 : ∀ a ∈ s, (∑ b ∈ s, (p a - p b) ^ 2) =
        (s.card : ℝ) * (p a) ^ 2 - 2 * p a * (∑ b ∈ s, p b) + ∑ b ∈ s, (p b) ^ 2 := by
      intro a _
      have hpt : ∀ b ∈ s, (p a - p b) ^ 2 = (p a) ^ 2 - 2 * p a * p b + (p b) ^ 2 :=
        fun b _ => by ring
      rw [Finset.sum_congr rfl hpt, Finset.sum_add_distrib, Finset.sum_sub_distrib,
          Finset.sum_const, nsmul_eq_mul, ← Finset.mul_sum]
    rw [Finset.sum_congr rfl h1, Finset.sum_add_distrib, Finset.sum_sub_distrib,
        ← Finset.mul_sum, ← Finset.sum_mul, Finset.sum_const, nsmul_eq_mul, ← Finset.mul_sum]
    ring
  rw [hexp, hsum, one_pow] at hnn
  linarith

/-! ### Binary Zero-Mean Channel Divergences & Blackwell Dominance (Theorem 21.2) -/

/-- Exact binary KL divergence lower bound `ρ^2 / 2 ≤ d(ρ)` for `-1 < ρ < 1`. -/
theorem kl_ge_half_sq (ρ : ℝ) (hl : -1 < ρ) (hu : ρ < 1) :
    ρ ^ 2 / 2 ≤
      (1 + ρ) / 2 * Real.log (1 + ρ) +
      (1 - ρ) / 2 * Real.log (1 - ρ) := by
  let g : ℝ → ℝ := fun x =>
    (1 + x) / 2 * Real.log (1 + x) + (1 - x) / 2 * Real.log (1 - x) - x ^ 2 / 2
  let g' : ℝ → ℝ := fun x => (Real.log (1 + x) - Real.log (1 - x)) / 2 - x
  have hderiv_g : ∀ x ∈ Set.Ioo (-1 : ℝ) 1, HasDerivAt g (g' x) x := by
    intro x hx
    have h1 : 1 + x ≠ 0 := by linarith [hx.1]
    have h2 : 1 - x ≠ 0 := by linarith [hx.2]
    have d1 : HasDerivAt (fun t => (1 + t) / 2) (1 / 2) x := by
      simpa using ((hasDerivAt_const x (1 : ℝ)).add (hasDerivAt_id x)).div_const 2
    have d2 : HasDerivAt (fun t => Real.log (1 + t)) (1 / (1 + x)) x := by
      simpa using ((hasDerivAt_const x (1 : ℝ)).add (hasDerivAt_id x)).log h1
    have d3 : HasDerivAt (fun t => (1 - t) / 2) (-1 / 2) x := by
      simpa using ((hasDerivAt_const x (1 : ℝ)).sub (hasDerivAt_id x)).div_const 2
    have d4 : HasDerivAt (fun t => Real.log (1 - t)) (-1 / (1 - x)) x := by
      simpa using ((hasDerivAt_const x (1 : ℝ)).sub (hasDerivAt_id x)).log h2
    have d5 : HasDerivAt (fun t => t ^ 2 / 2) x x := by
      have := (hasDerivAt_pow 2 x).div_const 2
      simpa [mul_comm] using this
    have dsum := ((d1.mul d2).add (d3.mul d4)).sub d5
    convert dsum using 1
    field_simp [h1, h2]
    ring
  have hderiv_g' :
      ∀ x ∈ Set.Ioo (-1 : ℝ) 1, HasDerivAt g' (x ^ 2 / (1 - x ^ 2)) x := by
    intro x hx
    have h1 : 1 + x ≠ 0 := by linarith [hx.1]
    have h2 : 1 - x ≠ 0 := by linarith [hx.2]
    have h12 : 1 - x ^ 2 ≠ 0 := by nlinarith [hx.1, hx.2]
    have d1 : HasDerivAt (fun t => Real.log (1 + t)) (1 / (1 + x)) x := by
      simpa using ((hasDerivAt_const x (1 : ℝ)).add (hasDerivAt_id x)).log h1
    have d2 : HasDerivAt (fun t => Real.log (1 - t)) (-1 / (1 - x)) x := by
      simpa using ((hasDerivAt_const x (1 : ℝ)).sub (hasDerivAt_id x)).log h2
    have d : HasDerivAt g' (((1 / (1 + x) - (-1 / (1 - x))) / 2) - 1) x :=
      ((d1.sub d2).div_const 2).sub (hasDerivAt_id x)
    convert d using 1
    field_simp [h1, h2, h12]
    ring
  have hg'_mono : MonotoneOn g' (Set.Ioo (-1 : ℝ) 1) := by
    refine monotoneOn_of_deriv_nonneg (convex_Ioo (-1 : ℝ) 1) ?_ ?_ ?_
    · exact fun x hx => (hderiv_g' x hx).continuousAt.continuousWithinAt
    · exact fun x hx => (hderiv_g' x (interior_subset hx)).differentiableAt.differentiableWithinAt
    · intro x hx
      have hx' : x ∈ Set.Ioo (-1 : ℝ) 1 := interior_subset hx
      rw [(hderiv_g' x hx').deriv]
      have hden : 0 < 1 - x ^ 2 := by nlinarith [hx'.1, hx'.2]
      exact div_nonneg (sq_nonneg x) hden.le
  have hg'_zero : g' 0 = 0 := by simp [g']
  have hg_zero : g 0 = 0 := by simp [g]
  have h0mem : (0 : ℝ) ∈ Set.Ioo (-1 : ℝ) 1 := ⟨by norm_num, by norm_num⟩
  have hgoal : 0 ≤ g ρ := by
    rcases le_total 0 ρ with h0ρ | hρ0
    · have hmono : MonotoneOn g (Set.Icc 0 ρ) := by
        refine monotoneOn_of_deriv_nonneg (convex_Icc 0 ρ) ?_ ?_ ?_
        · intro x hx
          have hxo : x ∈ Set.Ioo (-1 : ℝ) 1 := ⟨by linarith [hx.1], by linarith [hx.2, hu]⟩
          exact (hderiv_g x hxo).continuousAt.continuousWithinAt
        · intro x hx
          rw [interior_Icc] at hx
          have hxo : x ∈ Set.Ioo (-1 : ℝ) 1 := ⟨by linarith [hx.1], by linarith [hx.2, hu]⟩
          exact (hderiv_g x hxo).differentiableAt.differentiableWithinAt
        · intro x hx
          rw [interior_Icc] at hx
          have hxo : x ∈ Set.Ioo (-1 : ℝ) 1 := ⟨by linarith [hx.1], by linarith [hx.2, hu]⟩
          rw [(hderiv_g x hxo).deriv, ← hg'_zero]
          exact hg'_mono h0mem hxo hx.1.le
      have := hmono ⟨le_rfl, h0ρ⟩ ⟨h0ρ, le_rfl⟩ h0ρ
      linarith [hg_zero]
    · have hanti : AntitoneOn g (Set.Icc ρ 0) := by
        refine antitoneOn_of_deriv_nonpos (convex_Icc ρ 0) ?_ ?_ ?_
        · intro x hx
          have hxo : x ∈ Set.Ioo (-1 : ℝ) 1 := ⟨by linarith [hx.1, hl], by linarith [hx.2]⟩
          exact (hderiv_g x hxo).continuousAt.continuousWithinAt
        · intro x hx
          rw [interior_Icc] at hx
          have hxo : x ∈ Set.Ioo (-1 : ℝ) 1 := ⟨by linarith [hx.1, hl], by linarith [hx.2]⟩
          exact (hderiv_g x hxo).differentiableAt.differentiableWithinAt
        · intro x hx
          rw [interior_Icc] at hx
          have hxo : x ∈ Set.Ioo (-1 : ℝ) 1 := ⟨by linarith [hx.1, hl], by linarith [hx.2]⟩
          rw [(hderiv_g x hxo).deriv, ← hg'_zero]
          exact hg'_mono hxo h0mem hx.2.le
      have := hanti ⟨le_rfl, hρ0⟩ ⟨hρ0, le_rfl⟩ hρ0
      linarith [hg_zero]
  simp only [g] at hgoal
  linarith

/-- Exact squared Bhattacharyya upper bound `((√(1+ρ) + √(1-ρ)) / 2)^2 ≤ 1 - ρ^2 / 4`
for `|ρ| ≤ 1` (immediately yielding `b(ρ) ≥ ρ^2 / 8`). -/
theorem bhattacharyya_sq_le (ρ : ℝ) (hρ : |ρ| ≤ 1) :
    ((Real.sqrt (1 + ρ) + Real.sqrt (1 - ρ)) / 2) ^ 2 ≤ 1 - ρ ^ 2 / 4 := by
  have h1p : 0 ≤ 1 + ρ := by linarith [(abs_le.mp hρ).1]
  have h1m : 0 ≤ 1 - ρ := by linarith [(abs_le.mp hρ).2]
  have hprod : Real.sqrt (1 + ρ) * Real.sqrt (1 - ρ) = Real.sqrt (1 - ρ ^ 2) := by
    rw [← Real.sqrt_mul h1p]
    congr 1
    ring
  have hsqrt_le : Real.sqrt (1 - ρ ^ 2) ≤ 1 - ρ ^ 2 / 2 := by
    have hnn : 0 ≤ 1 - ρ ^ 2 / 2 := by nlinarith [(abs_le.mp hρ).1, (abs_le.mp hρ).2]
    rw [Real.sqrt_le_iff]
    refine ⟨hnn, ?_⟩
    nlinarith [sq_nonneg (ρ ^ 2)]
  have hexp :
      ((Real.sqrt (1 + ρ) + Real.sqrt (1 - ρ)) / 2) ^ 2 =
        (1 + Real.sqrt (1 - ρ ^ 2)) / 2 := by
    calc
      ((Real.sqrt (1 + ρ) + Real.sqrt (1 - ρ)) / 2) ^ 2
          = ((Real.sqrt (1 + ρ)) ^ 2 + (Real.sqrt (1 - ρ)) ^ 2 +
              2 * (Real.sqrt (1 + ρ) * Real.sqrt (1 - ρ))) / 4 := by ring
      _ = ((1 + ρ) + (1 - ρ) + 2 * Real.sqrt (1 - ρ ^ 2)) / 4 := by
            rw [Real.sq_sqrt h1p, Real.sq_sqrt h1m, hprod]
      _ = (1 + Real.sqrt (1 - ρ ^ 2)) / 2 := by ring
  rw [hexp]
  linarith

/-- Exact Blackwell degradation on zero-mean binary channels: if `|s| ≤ |r|` and `r ≠ 0`,
passing a `Bern((1 + r) / 2)` bit through a binary symmetric channel with flip probability
`ε = (1 - s / r) / 2 ∈ [0, 1]` yields exact `Bern((1 + s) / 2)` while preserving
`Bern(1 / 2)` under `H_1`. -/
theorem blackwell_zero_mean_degradation (r s : ℝ) (hr : r ≠ 0) (hle : |s| ≤ |r|) :
    let ε := (1 - s / r) / 2
    (0 ≤ ε ∧ ε ≤ 1) ∧
    ((1 - ε) * ((1 + r) / 2) + ε * ((1 - r) / 2) = (1 + s) / 2) ∧
    ((1 - ε) * (1 / 2) + ε * (1 / 2) = 1 / 2) := by
  intro ε
  have hdiv : |s / r| ≤ 1 := by
    rw [abs_div]
    exact (div_le_one (abs_pos.mpr hr)).mpr hle
  have hbounds := abs_le.mp hdiv
  refine ⟨⟨by dsimp only [ε]; linarith [hbounds.2], by dsimp only [ε]; linarith [hbounds.1]⟩, ?_, ?_⟩
  · dsimp [ε]
    field_simp [hr]
    ring
  · ring

end Neo.T21
