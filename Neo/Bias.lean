/-
The scalar  k' = int(rand) mod n  (BIP-340 step "Let k' = int(rand) mod n").

For a uniform 256-bit `rand`, each residue `k < n` has one preimage in `[0, 2^256)`, plus a
second one exactly when `k < 2^256 - n`.  Hence the law of `k'` is uniform up to a total
variation distance of exactly  `r (n - r) / (n 2^256)`  with `r = 2^256 - n`, which for the
secp256k1 Reduction.order is between `1.27 · 2^-128` and `1.28 · 2^-128` (BIP-340 footnote: "1.27 * 2^-128").
-/
import Mathlib.Data.FinEnum
import Neo.Nonce
import Neo.Probability
import Neo.Reduction

namespace Neo

open scoped Classical

lemma range_filter_lt' {n r : ℕ} (h : r ≤ n) : (Finset.range n).filter (· < r) = Finset.range r := by
  ext x
  simp only [Finset.mem_range, Finset.mem_filter]
  omega

lemma range_filter_ge' {n r : ℕ} (h : r ≤ n) :
    (Finset.range n).filter (fun x => ¬ x < r) = Finset.Ico r n := by
  ext x
  simp only [Finset.mem_range, Finset.mem_filter, Finset.mem_Ico]
  omega

/-- `BitVec n ≃ Fin (2^n)` via the core `toFin`/`ofFin` maps. -/
def bitVecFinEquiv (n : ℕ) : BitVec n ≃ Fin (2 ^ n) :=
  ⟨BitVec.toFin, BitVec.ofFin, fun x => BitVec.ofFin_toFin x, fun i => BitVec.toFin_ofFin i⟩

lemma card_bitVec_256 : Fintype.card (Word 256) = 2 ^ 256 := by
  rw [Fintype.card_congr (bitVecFinEquiv 256), Fintype.card_fin]

lemma order_pos : 0 < Reduction.order := by decide
lemma order_lt : Reduction.order < 2 ^ 256 := by decide
lemma two_order_gt : 2 ^ 256 < 2 * Reduction.order := by decide

lemma order_pos_ℚ : (0 : ℚ) < (Reduction.order : ℚ) := by exact_mod_cast order_pos
lemma two_pow_pos_ℚ : (0 : ℚ) < ((2 ^ 256 : ℕ) : ℚ) := by positivity

/-- The fiber of the residue map `y ↦ y.toNat % n` over `k < n` is `{k}`, plus `{n + k}`
exactly when `k < 2^256 - n` (uses `Reduction.digest_fiber`). -/
theorem nonce_residue_fiber (k : ℕ) (hk : k < Reduction.order) :
    fibers (fun y : Word 256 => y.toNat % Reduction.order) k
      = if k < 2 ^ 256 - Reduction.order then {BitVec.ofNat 256 k, BitVec.ofNat 256 (Reduction.order + k)}
        else {BitVec.ofNat 256 k} := by
  have hN := order_lt
  have hkN : k < 2 ^ 256 := by omega
  have hsum : k < 2 ^ 256 - Reduction.order → Reduction.order + k < 2 ^ 256 := by intro h; omega
  ext y
  rw [mem_fibers]
  have hlt : y.toNat < 2 ^ 256 := BitVec.isLt y
  have h1 : ∀ m : ℕ, m < 2 ^ 256 → (y.toNat = m ↔ y = BitVec.ofNat 256 m) := by
    intro m hm
    rw [← BitVec.toNat_inj, BitVec.toNat_ofNat, Nat.mod_eq_of_lt hm]
  rw [show y.toNat % Reduction.order = k ↔ (y.toNat < 2 ^ 256 ∧ y.toNat % Reduction.order = k) from
    ⟨fun h => ⟨hlt, h⟩, fun h => h.2⟩, Reduction.digest_fiber hk]
  by_cases hkr : k < 2 ^ 256 - Reduction.order
  · rw [if_pos hkr, h1 k hkN, h1 (Reduction.order + k) (hsum hkr)]
    simp only [Finset.mem_insert, Finset.mem_singleton]
    tauto
  · rw [if_neg hkr, h1 k hkN]
    simp only [Finset.mem_singleton]
    exact ⟨fun h => h.elim id (fun hc => absurd hc.1 hkr), Or.inl⟩

theorem nonce_residue_fiber_card (k : ℕ) (hk : k < Reduction.order) :
    (fibers (fun y : Word 256 => y.toNat % Reduction.order) k).card = if k < 2 ^ 256 - Reduction.order then 2 else 1 := by
  rw [nonce_residue_fiber k hk]
  by_cases hkr : k < 2 ^ 256 - Reduction.order
  · rw [if_pos hkr, if_pos hkr]
    have hne : BitVec.ofNat 256 k ∉ ({BitVec.ofNat 256 (Reduction.order + k)} : Finset (Word 256)) := by
      intro h
      have hh := congrArg BitVec.toNat (Finset.mem_singleton.mp h)
      rw [BitVec.toNat_ofNat, BitVec.toNat_ofNat] at hh
      rw [Nat.mod_eq_of_lt (show k < 2 ^ 256 by omega),
        Nat.mod_eq_of_lt (show Reduction.order + k < 2 ^ 256 by omega)] at hh
      omega
    rw [Finset.card_insert_of_notMem hne, Finset.card_singleton]
  · rw [if_neg hkr, if_neg hkr, Finset.card_singleton]

/-- **T5 (law of k').** `P[k' = k] = 2 / 2^256` for `k < 2^256 - n` and `1 / 2^256` otherwise. -/
theorem nonce_residue_prob (k : ℕ) (hk : k < Reduction.order) :
    P (fun y : Word 256 => y.toNat % Reduction.order = k)
      = ((if k < 2 ^ 256 - Reduction.order then 2 else 1 : ℕ) : ℚ) / ((2 ^ 256 : ℕ) : ℚ) := by
  rw [P_fibers, nonce_residue_fiber_card k hk, card_bitVec_256]

/-- Total variation distance between the law of `k'` and the uniform law on `Z_n`. -/
noncomputable def tv : ℚ :=
  (∑ k ∈ Finset.range Reduction.order, |P (fun y : Word 256 => y.toNat % Reduction.order = k) - 1 / ((Reduction.order : ℕ) : ℚ)|) / 2

theorem tv_eq : tv = (((2 ^ 256 - Reduction.order) * (Reduction.order - (2 ^ 256 - Reduction.order)) : ℕ) : ℚ)
    / ((Reduction.order * 2 ^ 256 : ℕ) : ℚ) := by
  have hN := order_lt
  have h2N := two_order_gt
  have hr : 0 < 2 ^ 256 - Reduction.order := by omega
  have key2 : ((2 : ℕ) : ℚ) / ((2 ^ 256 : ℕ) : ℚ) - (1 : ℚ) / ((Reduction.order : ℕ) : ℚ)
      = ((Reduction.order - (2 ^ 256 - Reduction.order) : ℕ) : ℚ) / ((Reduction.order * 2 ^ 256 : ℕ) : ℚ) := by
    have hnn : 2 * Reduction.order - 1 * 2 ^ 256 = Reduction.order - (2 ^ 256 - Reduction.order) := by omega
    have hsub : ((2 * Reduction.order - 1 * 2 ^ 256 : ℕ) : ℚ)
        = ((2 : ℕ) : ℚ) * (Reduction.order : ℚ) - (1 : ℚ) * ((2 ^ 256 : ℕ) : ℚ) := by
      rw [Nat.cast_sub (show 1 * 2 ^ 256 ≤ 2 * Reduction.order by omega), Nat.cast_mul, Nat.cast_mul,
        Nat.cast_one]
    rw [div_sub_div _ _ (ne_of_gt two_pow_pos_ℚ) (ne_of_gt order_pos_ℚ), ← hnn, hsub]
    congr 1 <;> (try simp only [Nat.cast_mul]) <;> ring
  have key1 : (1 : ℚ) / ((Reduction.order : ℕ) : ℚ) - (1 : ℚ) / ((2 ^ 256 : ℕ) : ℚ)
      = ((2 ^ 256 - Reduction.order : ℕ) : ℚ) / ((Reduction.order * 2 ^ 256 : ℕ) : ℚ) := by
    have hnn : 1 * 2 ^ 256 - 1 * Reduction.order = 2 ^ 256 - Reduction.order := by omega
    have hsub : ((1 * 2 ^ 256 - 1 * Reduction.order : ℕ) : ℚ)
        = (1 : ℚ) * ((2 ^ 256 : ℕ) : ℚ) - (1 : ℚ) * ((Reduction.order : ℕ) : ℚ) := by
      rw [Nat.cast_sub (show 1 * Reduction.order ≤ 1 * 2 ^ 256 by omega), Nat.cast_mul, Nat.cast_mul,
        Nat.cast_one]
    rw [div_sub_div _ _ (ne_of_gt order_pos_ℚ) (ne_of_gt two_pow_pos_ℚ), ← hnn, hsub]
    congr 1 <;> (try simp only [Nat.cast_mul]) <;> ring
  have hterm : ∀ k ∈ Finset.range Reduction.order,
      |P (fun y : Word 256 => y.toNat % Reduction.order = k) - 1 / ((Reduction.order : ℕ) : ℚ)|
        = (if k < 2 ^ 256 - Reduction.order then ((Reduction.order - (2 ^ 256 - Reduction.order) : ℕ) : ℚ)
            else ((2 ^ 256 - Reduction.order : ℕ) : ℚ)) / ((Reduction.order * 2 ^ 256 : ℕ) : ℚ) := by
    intro k hk
    have hk' : k < Reduction.order := Finset.mem_range.mp hk
    rw [nonce_residue_prob k hk', Nat.cast_ite]
    by_cases hkr : k < 2 ^ 256 - Reduction.order
    · rw [if_pos hkr, if_pos hkr]
      have hpos : 0 < ((2 : ℕ) : ℚ) / ((2 ^ 256 : ℕ) : ℚ) - (1 : ℚ) / ((Reduction.order : ℕ) : ℚ) := by
        rw [sub_pos, div_lt_div_iff₀ order_pos_ℚ two_pow_pos_ℚ]
        exact_mod_cast (show (1 : ℕ) * 2 ^ 256 < 2 * Reduction.order by omega)
      rw [abs_of_pos hpos, key2]
    · rw [if_neg hkr, if_neg hkr]
      have hneg : ((1 : ℕ) : ℚ) / ((2 ^ 256 : ℕ) : ℚ) - (1 : ℚ) / ((Reduction.order : ℕ) : ℚ) < 0 := by
        rw [sub_neg, div_lt_div_iff₀ two_pow_pos_ℚ order_pos_ℚ]
        exact_mod_cast (show (1 : ℕ) * Reduction.order < 1 * 2 ^ 256 by omega)
      rw [abs_of_neg hneg, neg_sub, Nat.cast_one, key1]
  show (∑ k ∈ Finset.range Reduction.order, |P (fun y : Word 256 => y.toNat % Reduction.order = k) - 1 / Reduction.order|) / 2 = _
  rw [Finset.sum_congr rfl hterm, ← Finset.sum_div, Finset.sum_ite,
    range_filter_lt' (by omega), range_filter_ge' (by omega), Finset.sum_const,
    Finset.sum_const, Finset.card_range, Nat.card_Ico, nsmul_eq_mul, nsmul_eq_mul]
  have hden : ((Reduction.order * 2 ^ 256 : ℕ) : ℚ) ≠ 0 :=
    ne_of_gt (by exact_mod_cast (mul_pos order_pos (by positivity : (0:ℕ) < 2 ^ 256)))
  have h2 : (2 : ℚ) ≠ 0 := by decide
  field_simp [hden, h2]
  push_cast
  ring

theorem tv_bounds : (127 : ℚ) / (100 * 2 ^ 128) < tv ∧ tv < (128 : ℚ) / (100 * 2 ^ 128) := by
  rw [tv_eq]
  constructor <;> · decide +kernel

/-- The distance is tiny: less than one part in 2^127. -/
theorem tv_lt : tv < 1 / 2 ^ 127 := by
  rw [tv_eq]
  decide +kernel

end Neo
