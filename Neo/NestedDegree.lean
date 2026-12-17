import Neo.LossMargin

namespace Neo.LossMargin
open Finset

/-- A large derivative of a bounded score forces a large coefficient norm. -/
theorem nested_derivative {ι : Type*} [Fintype ι] (a f : ι → ℝ) (H : ℝ)
    (hf : ∀ i, |f i| ≤ H) :
    |score a f| ≤ size a (fun _ => 1) * H := by
  unfold score size
  rw [sum_mul]
  refine (abs_sum_le_sum_abs _ _).trans (sum_le_sum fun i _ => ?_)
  rw [abs_mul, mul_one]
  exact mul_le_mul_of_nonneg_left (hf i) (abs_nonneg _)

/-- A test omitting one coordinate and its endpoint curvature certificate. -/
theorem nested_upper {ι : Type*} [Fintype ι] [DecidableEq ι]
    {K : Set (ι → ℝ)} (hK : Convex ℝ K)
    (a f z : ι → ℝ) (w : ι → ι → ℝ) (j : ι) (hj : a j = 0)
    (hw : ∀ i, w i ∈ K) (hm : ∀ i k, i ≠ k → w i k = z k)
    (hd : ∀ x ∈ K, ∀ y ∈ K, |score a x - score a y| ≤ 4)
    {H T : ℝ} (hH : 0 < H) (hT : 0 < T) (hf : ∀ i, |f i| ≤ H)
    (ht : T ≤ |score a f|) :
    ∃ x ∈ K, ∀ i, |z i - x i| ≤ 4*H/T := by
  have h := ht.trans (nested_derivative a f H hf)
  have hs : 0 < size a (fun _ => 1) := by
    by_contra! hn
    exact (not_lt_of_ge (mul_nonpos_of_nonpos_of_nonneg hn hH.le)) (hT.trans_le h)
  obtain ⟨x, hx, hb⟩ := projection_bound hK a (fun _ => 1) z w j hj
    (fun _ => zero_le_one) hs hw hm hd
  refine ⟨x, hx, fun i => (hb i).trans ?_⟩
  rw [mul_one, div_le_div_iff₀ hs hT]
  linarith

theorem nested_reserve (e idle left near : ℝ) (he : 0 < e)
    (hi : idle ≤ e/16) (hl : left ≤ e/32) (hn : near ≤ 128*e) :
    e/2 < e - 2*idle - 2*left - near/2048 := by
  linarith

end Neo.LossMargin
