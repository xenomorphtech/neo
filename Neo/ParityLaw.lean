import Neo.Canonical
import Neo.Bias

/-! Deterministic sign selection after rejecting zero. The curve-specific
hypothesis is that one member of every nonzero pair is selected. -/
namespace Neo.Parity
open Finset Canonical

abbrev H := (order - 1) / 2
abbrev B := 2^256 - order - 1
abbrev D : ℕ := 2^256 - 2
noncomputable def labels : Finset ℕ := Ico 1 (H+1)
def residue (y : Word 256) := y.toNat % order
noncomputable def accepted := (fibers residue 0)ᶜ
def label (y : Word 256) := min (residue y) (order - residue y)
def Selects (r : ℕ → ℕ) := ∀ i ∈ labels, r i = i ∨ r i = order - i

lemma size_eq : order = 2 * H + 1 := by decide
lemma extra : 2^256 - order = B + 1 := by decide
lemma small : B ≤ H := by decide

theorem accepted_card : accepted.card = D := by
  have hc : (fibers residue 0).card = 2 :=
    (nonce_residue_fiber_card 0 order_pos).trans (ite_eq_left (by decide))
  have h : Fintype.card (Word 256) - (fibers residue 0).card = D := by
    rw [hc, card_bitVec_256]
  exact (card_compl (fibers residue 0)).trans h

lemma valid (y : Word 256) : residue y < order := Nat.mod_lt _ order_pos

lemma label_mem (y : Word 256) (hy : y ∈ accepted) : label y ∈ labels := by
  rw [accepted, mem_compl, mem_fibers] at hy
  have := valid y
  rw [labels, mem_Ico, label]
  have hn := size_eq
  omega

/-- The representative indexed by the smaller member of a sign pair. -/
def choose (evenY : ℕ → Bool) (x : ℕ) := if evenY x then x else order - x

theorem choose_selects (evenY : ℕ → Bool) : Selects (choose evenY) := by
  intro i _
  unfold choose
  split <;> simp

/-- The only geometric input is opposite parity at opposite nonzero points. -/
theorem choose_agrees (evenY : ℕ → Bool)
    (opp : ∀ x, 0 < x → x < order → evenY (order - x) = !evenY x)
    (y : Word 256) (hy : y ∈ accepted) :
    choose evenY (label y) = choose evenY (residue y) := by
  rw [accepted, mem_compl, mem_fibers] at hy
  have hv := valid y
  unfold label
  rcases le_total (residue y) (order - residue y) with h | h
  · rw [min_eq_left h]
  · rw [min_eq_right h]
    unfold choose
    rw [opp _ (Nat.pos_of_ne_zero hy) hv, Nat.sub_sub_self hv.le]
    cases evenY (residue y) <;> rfl

lemma injective {r : ℕ → ℕ} (hr : Selects r) : Set.InjOn r (↑labels : Set ℕ) := by
  intro i hi j hj eq
  have a := hr i hi
  have b := hr j hj
  change i ∈ labels at hi
  change j ∈ labels at hj
  rw [labels, mem_Ico] at hi hj
  have := size_eq
  omega

noncomputable def law (r : ℕ → ℕ) :=
  push accepted (r ∘ label) (fun _ => 1 / (accepted.card : ℚ))

theorem law_mass (r : ℕ → ℕ) : ∑ x ∈ labels.image r, law r x = 1 := by
  have hm : ∀ y ∈ accepted, (r ∘ label) y ∈ labels.image r :=
    fun y hy => mem_image_of_mem r (label_mem y hy)
  unfold law
  rw [mass hm, sum_const, nsmul_eq_mul, accepted_card]
  decide +kernel

lemma support {r : ℕ → ℕ} {x : ℕ} (hx : x ∉ labels.image r) : law r x = 0 := by
  unfold law push
  apply sum_eq_zero
  intro y hy
  obtain ⟨hy, e⟩ := mem_filter.mp hy
  exact False.elim (hx (mem_image.mpr ⟨label y, label_mem y hy, e⟩))

theorem pair_count {r : ℕ → ℕ} (hr : Selects r) {i : ℕ} (hi : i ∈ labels) :
    (accepted.filter fun y => (r ∘ label) y = r i).card =
      if i ≤ B then 3 else 2 := by
  have hi' := hi
  rw [labels, mem_Ico] at hi'
  have hn := size_eq
  have hpair : (accepted.filter fun y => (r ∘ label) y = r i) =
      fibers residue i ∪ fibers residue (order - i) := by
    ext y
    rw [mem_filter, mem_union, mem_fibers, mem_fibers]
    constructor
    · rintro ⟨hy, eq⟩
      have he : label y = i := injective hr (label_mem y hy) hi eq
      unfold label at he
      have := valid y
      omega
    · intro h
      have he : label y = i := by unfold label; omega
      rw [Function.comp_apply, he, accepted, mem_compl, mem_fibers]
      exact ⟨by omega, rfl⟩
  have hd : Disjoint (fibers residue i) (fibers residue (order-i)) := by
    apply disjoint_left.mpr
    intro y h1 h2
    rw [mem_fibers] at h1 h2
    omega
  rw [hpair, card_union_of_disjoint hd]
  have count (x : ℕ) (hx : x < order) : (fibers residue x).card =
      if x < B + 1 then 2 else 1 := by
    rw [← extra]
    exact nonce_residue_fiber_card x hx
  rw [count i (by omega), count (order-i) (by omega)]
  have hs := small
  split_ifs <;> omega

theorem conditional_law {r : ℕ → ℕ} (hr : Selects r) {i : ℕ} (hi : i ∈ labels) :
    law r (r i) = (if i ≤ B then 3 else 2) / (D : ℚ) := by
  unfold law
  rw [uniform, pair_count hr hi, accepted_card]
  split <;> norm_num

theorem support_card {r : ℕ → ℕ} (hr : Selects r) : (labels.image r).card = H := by
  rw [card_image_of_injOn (injective hr), labels, Nat.card_Ico]
  omega

theorem tv_exact {r : ℕ → ℕ} (hr : Selects r) :
    dist (labels.image r) (law r) (fun _ => 1 / (H : ℚ)) =
      (B : ℚ) * (H - (B : ℚ)) / (H * (D : ℚ)) := by
  unfold Canonical.dist
  rw [sum_image (injective hr)]
  have h1 : 1 ≤ B+1 := by decide
  have h2 : B+1 ≤ H+1 := by decide
  rw [labels, ← sum_Ico_consecutive _ h1 h2]
  have a : ∀ i ∈ Ico 1 (B+1), |law r (r i) - 1 / (H : ℚ)| =
      |3 / (D : ℚ) - 1 / (H : ℚ)| := by
    intro i hi
    rw [mem_Ico] at hi
    rw [conditional_law hr (show i ∈ labels by rw [labels, mem_Ico]; omega), ite_eq_left (by omega)]
  have b : ∀ i ∈ Ico (B+1) (H+1), |law r (r i) - 1 / (H : ℚ)| =
      |2 / (D : ℚ) - 1 / (H : ℚ)| := by
    intro i hi
    rw [mem_Ico] at hi
    rw [conditional_law hr (show i ∈ labels by rw [labels, mem_Ico]; omega), ite_eq_right (by omega)]
  rw [sum_congr rfl a, sum_congr rfl b, sum_const, sum_const,
      Nat.card_Ico, Nat.card_Ico, nsmul_eq_mul, nsmul_eq_mul]
  decide +kernel

/-- Nonzero residues, still before the choice of sign. -/
noncomputable def before := push accepted residue (fun _ => 1 / (accepted.card : ℚ))

theorem before_law {i : ℕ} (hi : 0 < i) (hi' : i < order) :
    before i = (if i ≤ B then 2 else 1) / (D : ℚ) := by
  have he : (accepted.filter fun y => residue y = i) = fibers residue i := by
    ext y
    rw [mem_filter, accepted, mem_compl, mem_fibers, mem_fibers]
    exact ⟨And.right, fun h => ⟨by omega, h⟩⟩
  have hc : (fibers residue i).card = if i < B+1 then 2 else 1 := by
    rw [← extra]
    exact nonce_residue_fiber_card i hi'
  unfold before
  rw [uniform, he, hc, accepted_card]
  simp only [Nat.lt_succ_iff]
  split <;> norm_num

noncomputable def beforeTV :=
  Canonical.dist (Ico 1 order) before (fun _ => 1 / ((order - 1 : ℕ) : ℚ))

theorem before_tv : beforeTV =
    (B : ℚ) * (2 * H - (B : ℚ)) / (2 * H * (D : ℚ)) := by
  unfold beforeTV Canonical.dist
  have h1 : 1 ≤ B+1 := by decide
  have h2 : B+1 ≤ order := by decide
  rw [← sum_Ico_consecutive _ h1 h2]
  have a : ∀ i ∈ Ico 1 (B+1), |before i - 1 / ((order - 1 : ℕ) : ℚ)| =
      |2 / (D : ℚ) - 1 / ((order - 1 : ℕ) : ℚ)| := by
    intro i hi
    rw [mem_Ico] at hi
    rw [before_law (i := i) (by omega) (by omega), ite_eq_left (by omega)]
  have b : ∀ i ∈ Ico (B+1) order, |before i - 1 / ((order - 1 : ℕ) : ℚ)| =
      |1 / (D : ℚ) - 1 / ((order - 1 : ℕ) : ℚ)| := by
    intro i hi
    rw [mem_Ico] at hi
    rw [before_law (i := i) (by omega) (by omega), ite_eq_right (by omega)]
  rw [sum_congr rfl a, sum_congr rfl b, sum_const, sum_const,
      Nat.card_Ico, Nat.card_Ico, nsmul_eq_mul, nsmul_eq_mul]
  decide +kernel

theorem tv_drop {r : ℕ → ℕ} (hr : Selects r) :
    beforeTV - Canonical.dist (labels.image r) (law r) (fun _ => 1 / (H : ℚ)) =
      (B : ℚ)^2 / (2 * H * (D : ℚ)) := by
  rw [before_tv, tv_exact hr]
  decide +kernel

noncomputable def reference (_ : ℕ) : ℚ := 1 / ((order - 1 : ℕ) : ℚ)

/-- Exactly the first B classes mix opposite discrepancies. -/
theorem pair_loss {i : ℕ} (hi : i ∈ labels) :
    loss {i, order-i} before reference =
      if i ≤ B then (B : ℚ) / (2 * H * (D : ℚ)) else 0 := by
  rw [labels, mem_Ico] at hi
  have hn := size_eq
  have hs := small
  have ne : i ∉ ({order-i} : Finset ℕ) := by rw [mem_singleton]; omega
  have ha := before_law (i := i) (by omega) (by omega)
  have hb := before_law (i := order-i) (by omega) (by omega)
  rw [ite_eq_right (show ¬ order-i ≤ B by omega)] at hb
  unfold loss excess reference
  rw [sum_insert ne, sum_singleton, sum_insert ne, sum_singleton, ha, hb]
  split <;> decide +kernel

/-- A direct decomposition of the drop into its individual pair contributions. -/
theorem tv_drop_by_pair {r : ℕ → ℕ} (hr : Selects r) :
    beforeTV - Canonical.dist (labels.image r) (law r) (fun _ => 1 / (H : ℚ)) =
      ∑ i ∈ labels, loss {i, order-i} before reference := by
  rw [tv_drop hr, sum_congr rfl (fun _ hi => pair_loss hi), ← sum_filter]
  have he : (labels.filter fun i => i ≤ B) = Ico 1 (B+1) := by
    ext i
    rw [mem_filter, labels, mem_Ico, mem_Ico]
    have := small
    omega
  rw [he, sum_const, Nat.card_Ico, nsmul_eq_mul]
  decide +kernel

end Neo.Parity
