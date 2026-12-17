import Neo.DesignMargin

namespace Neo.LossMargin
open Finset

/-- Trace of the projected interpolation identity controls total row size. -/
theorem surplus_trace {ι κ : Type*} [Fintype ι] [Fintype κ]
    (r a : ι → κ → ℝ) (b : ι → ℝ) (h t : ℝ)
    (ht : t = ∑ j, ∑ i, r i j * a i j)
    (hr : ∀ i, ∑ j, r i j * a i j ≤ h * b i) :
    t ≤ h * ∑ i, b i := by
  rw [ht, sum_comm, mul_sum]
  exact sum_le_sum fun i _ => hr i

/-- The row-dependent tests can use one fixed omitted coordinate. -/
theorem surplus_mix {ι : Type*} [Fintype ι] [DecidableEq ι]
    {K : Set (ι → ℝ)} (hK : Convex ℝ K)
    (a : ι → ι → ℝ) (z : ι → ℝ) (w : ι → ι → ℝ) (j : ι)
    (hj : ∀ i, a i j = 0)
    (hw : ∀ i, w i ∈ K) (hm : ∀ i k, i ≠ k → w i k = z k)
    (hd : ∀ i, ∀ x ∈ K, ∀ y ∈ K, |score (a i) x - score (a i) y| ≤ 4)
    {t h : ℝ} (ht : 0 < t) (hh : 0 < h)
    (hb : t ≤ h * ∑ i, |a i i|) :
    ∃ x ∈ K, ∀ i, |z i - x i| ≤ 4*h/t := by
  have hs : 0 < ∑ i, |a i i| := by
    by_contra! hn
    exact (not_lt_of_ge (mul_nonpos_of_nonneg_of_nonpos hh.le hn)) (ht.trans_le hb)
  have he (i : ι) : score (a i) z = score (a i) (w j) := by
    unfold score
    refine sum_congr rfl fun k _ => ?_
    by_cases h : j = k
    · subst k
      simp [hj]
    rw [hm j k h]
  obtain ⟨x,hx,hx'⟩ := row_bound hK a z w hw hm hs (D:=4)
    (fun i => by rw [he]; exact hd i _ (hw j) _ (hw i))
  refine ⟨x,hx,fun i => (hx' i).trans ?_⟩
  rw [div_le_div_iff₀ hs ht]
  linarith

/-- Residual budget at cutoff m/L², fine radius m/(d² L²). -/
theorem surplus_budget (m d L : ℝ) (hm : 0 < m) (hd : 0 < d) (hl : 0 < L) :
    L^2 / ((m/L^2)^2 * (m/(d^2*L^2))^2) = (d/m)^4 * L^10 := by
  field_simp

theorem surplus_threshold (b : ℝ) (hb : b ≤ 2.5566) :
    b < 4 - 1.5 * 0.96 := by
  linarith

end Neo.LossMargin
