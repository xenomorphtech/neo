import Neo.LossMargin

namespace Neo.LossMargin

/-- A translated query recovers the projected value, including for odd order groups. -/
theorem query_difference {A B C : Type*} [AddGroup A] [AddCommGroup B] [AddGroup C]
    (f : A →+ B) (s : B →+ C) (x y : A) :
    s (f (x+y) - f x) = s (f y) := by
  rw [map_add]
  rw [add_comm, add_sub_cancel_right]

/-- Union bound over adaptive second answers and their output lists. -/
theorem query_lists {α β γ : Type*} [DecidableEq γ]
    (a : Finset α) (b : α → Finset β) (l : α → β → Finset γ) (j k : ℕ)
    (ha : a.card ≤ j) (hb : ∀ i, (b i).card ≤ j)
    (hl : ∀ i t, (l i t).card ≤ k) :
    (a.biUnion fun i => (b i).biUnion (l i)).card ≤ j*j*k := by
  rw [mul_assoc]
  refine Finset.card_biUnion_le.trans ?_
  calc
    _ ≤ ∑ _i ∈ a, j*k := by
      refine Finset.sum_le_sum fun i _ => Finset.card_biUnion_le.trans ?_
      calc
        _ ≤ ∑ _t ∈ b i, k := Finset.sum_le_sum fun t _ => hl i t
        _ = (b i).card*k := by simp
        _ ≤ j*k := Nat.mul_le_mul_right _ (hb i)
    _ = a.card*(j*k) := by simp
    _ ≤ j*(j*k) := Nat.mul_le_mul_right _ ha

theorem query_cutoff :
    (2 - (1.80032 : ℝ))/2 = 0.09984 ∧
    (3.5008 : ℝ)-2*1.80032 = -0.09984 := by
  norm_num

theorem query_residual (f : ℝ) (hf : 0 ≤ f) (hu : f ≤ 0.044) :
    f-0.09984 < -0.04912 ∧
    0.0008-2*f+(f-0.09984)/2 ≤ -0.04912 := by
  constructor <;> linarith

theorem query_endpoint (b m : ℝ) (hb : b ≤ 0.2) (hm : 0.4992 ≤ m) :
    (0.0128 : ℝ)+0.03632 = 0.04912 ∧
    b-2+0.09984+0.5008+1.4976-m < -0.04912 := by
  exact ⟨by norm_num, by linarith⟩

end Neo.LossMargin
