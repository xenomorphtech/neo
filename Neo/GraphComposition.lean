import Neo.WalshGraph

namespace Neo.LossMargin
open Finset

/-- The greedy basis step avoids one small set per power and one more
for the output coordinates. -/
theorem avoid_bad_sets {I K : Type*} [Fintype I] [Fintype K] [DecidableEq K]
    (bad : I → Finset K) (n : ℕ)
    (small : ∀ i, (bad i).card ≤ n)
    (room : Fintype.card I * n < Fintype.card K) :
    ∃ x : K, ∀ i, x ∉ bad i := by
  by_contra! h
  have sub : (univ : Finset K) ⊆ univ.biUnion bad := by
    intro x _
    obtain ⟨i,hi⟩ := h x
    exact mem_biUnion.mpr ⟨i,mem_univ _,hi⟩
  have hc := (card_le_card sub).trans (card_biUnion_le.trans
    (sum_le_sum (s := univ) (fun i _ => small i)))
  rw [card_univ, sum_const, card_univ, smul_eq_mul] at hc
  exact (Nat.not_le.mpr room) hc

/-- Either side may be replaced. The two surviving sizes dominate
the two newest benchmarks after reordering. -/
theorem graph_sizes (a b c s t : ℝ) (ha : s ≤ a) (hb : s ≤ b)
    (hc : t ≤ c) (hs : t ≤ s) :
    (t ≤ min a c ∧ s ≤ max a c) ∧ (t ≤ min b c ∧ s ≤ max b c) := by
  exact ⟨⟨le_min (hs.trans ha) hc, ha.trans (le_max_left _ _)⟩,
    ⟨le_min (hs.trans hb) hc, hb.trans (le_max_left _ _)⟩⟩

/-- If the new binary output space is strictly smaller then its
cardinality is at most half the old one. -/
theorem graph_collision (v b : ℝ) (hv : 1 < v) (hb : 0 < b) (h : 2*b ≤ v) :
    1/(2*b) ≤ (v/b-1)/(v-1) := by
  have h1 : 0 < v-1 := by linarith
  field_simp
  linarith

/-- The initial block leaves little budget if either graph axis is small. -/
theorem graph_budget (r : ℝ) (hr : 0 ≤ r) (hu : r ≤ 1) :
    4 * r^6 * (1-r)^3 ≤ 1/16 := by
  have h : r^2 * (1-r) ≤ 1/4 := by
    calc
      _ ≤ r * (1-r) := mul_le_mul_of_nonneg_right (by nlinarith) (by linarith)
      _ ≤ _ := by nlinarith [sq_nonneg (2*r-1)]
  have h' : (r^2 * (1-r))^3 ≤ (1/4 : ℝ)^3 :=
    pow_le_pow_left₀ (by have : 0 ≤ 1-r := by linarith
                         positivity) h _
  linarith

end Neo.LossMargin
