/-
D4 × D3 — related keys across *different* messages in the Merkle–Damgård iteration.

`Neo/D4Reduced.lean` proves that for `R ≤ 7` a difference confined to word 7 of the masked secret gives
*identical* nonces (`tweak_nonce_eq_word7`) and that two signatures then reveal the secret
(`two_sig_recover`).  D3 (REPORT §10) catalogues the relations the iteration creates between nonce
computations: after the first block every message block is an attacker-chosen public continuation of the
chaining value.  This module states exactly what the two directions give together, for the real round
function of `D4Reduced`:

  * `mdR`, `mdR_append`                    the Merkle–Damgård iteration over a list of blocks and its
                                           continuation identity (D3 R1, abstract form);
  * `tweakBlock_eq`                        for `R ≤ 7` the two related keys share the chaining value after
                                           block 1, hence *every* message block sequence is processed from the
                                           same state (`tweak_coincide`);
  * `rounds_tweakBlock_eight`,             for `R = 8` the two chaining values differ by *exactly*
    `rounds_tweakBlock_shift`              `(α, 0, 0, 0, α, 0, 0, 0)`, and for `8 ≤ R ≤ 11` words `R−8` and
                                           `R−4` of the difference are exactly `α` — so the identical-nonce
                                           regime ends at `R = 8` (`tweakBlock_entry_ne`);
  * `two_meas_fiber`                       two scalar measurements linked by a public relation `k ↦ f k`
                                           between the two nonces are compatible with exactly the fibre of
                                           `k ↦ f k − a·k` (D3 Lemma 7, with the tweak term); `f = id` is
                                           `two_sig_recover`'s case.

Nothing here is probabilistic. -/

import Neo.D4Reduced
import Mathlib.Data.Fintype.Basic
import Mathlib.Tactic.FinCases
import Mathlib.Tactic.LinearCombination

namespace Neo
namespace Reduced

/-! ### The iteration over a list of blocks -/

/-- Merkle–Damgård iteration of the `R`-round compression over a list of blocks. -/
def mdR (R : ℕ) : State → List Block → State
  | s, [] => s
  | s, B :: Bs => mdR R (compressR s B R) Bs

/-- **Continuation identity** (D3 R1): iterating `l₁ ++ l₂` is iterating `l₂` from the value after `l₁`. -/
theorem mdR_append (R : ℕ) (s : State) (l₁ l₂ : List Block) :
    mdR R s (l₁ ++ l₂) = mdR R (mdR R s l₁) l₂ := by
  induction l₁ generalizing s with
  | nil => rfl
  | cons B Bs ih => simp [mdR, ih]

/-! ### One round, in two forms -/

/-- `T1` of the round with input state `s`, constant `k` and message word `w`. -/
def T1 (s : State) (k w : W32) : W32 := s 7 + bigSigma1 (s 4) + Ch (s 4) (s 5) (s 6) + k + w

/-- `T2` of the round with input state `s`. -/
def T2 (s : State) : W32 := bigSigma0 (s 0) + Maj (s 0) (s 1) (s 2)

theorem sha256Round_eq (s : State) (k w : W32) :
    sha256Round s k w = ![T1 s k w + T2 s, s 0, s 1, s 2, s 3 + T1 s k w, s 4, s 5, s 6] := rfl

/-- Six of the eight output words of a round are the input words shifted by one position. -/
theorem sha256Round_shift (s : State) (k w : W32) {i : Fin 8}
    (hi : i.val = 1 ∨ i.val = 2 ∨ i.val = 3 ∨ i.val = 5 ∨ i.val = 6 ∨ i.val = 7) :
    sha256Round s k w i = s ⟨i.val - 1, by omega⟩ := by
  simp only [sha256Round_eq]
  fin_cases i <;> simp_all

/-- Increasing the message word by `α` increases words 0 and 4 of the round's output by exactly `α`
  (mod 2³²): the signed modular difference enters through `T1` only. -/
theorem sha256Round_add_w (s : State) (k w α : W32) :
    sha256Round s k (w + α) = sha256Round s k w + (![α, 0, 0, 0, α, 0, 0, 0] : State) := by
  funext i
  simp only [sha256Round_eq, Pi.add_apply]
  fin_cases i <;> simp [T1, T2] <;> ac_rfl

/-! ### Peeling the last round -/

theorem rounds_succ (s : State) (B : Block) {R : ℕ} (h : R < 64) :
    rounds s B (R + 1) = sha256Round (rounds s B R) (K ⟨R, h⟩) (schedule B R) := by
  unfold rounds
  rw [List.range_succ, List.foldl_append, List.foldl_cons, List.foldl_nil]
  simp [Nat.mod_eq_of_lt h]

/-- Word `j` (`j.val ∈ {1,2,3,5,6,7}`) of the state after `R + 1` rounds is word `j.val − 1` after `R` rounds. -/
theorem rounds_succ_shift (s : State) (B : Block) {R : ℕ} (h : R < 64) {j : Fin 8}
    (hj : j.val = 1 ∨ j.val = 2 ∨ j.val = 3 ∨ j.val = 5 ∨ j.val = 6 ∨ j.val = 7) :
    rounds s B (R + 1) j = rounds s B R ⟨j.val - 1, by omega⟩ := by
  rw [rounds_succ s B h]
  exact sha256Round_shift _ _ _ hj

/-! ### A difference confined to word 7 of the first block -/

/-- Block `B` with word 7 increased by `α`. -/
def tweakBlock (B : Block) (α : W32) : Block := fun i => if i = 7 then B i + α else B i

theorem tweakBlock_ne (B : Block) (α : W32) {i : Fin 16} (h : i ≠ 7) : tweakBlock B α i = B i := by
  simp [tweakBlock, h]

theorem fin_val_ne_seven {t : ℕ} (ht : t < 16) (h : t ≠ 7) : (⟨t, ht⟩ : Fin 16) ≠ 7 := by
  intro he
  exact h (by simpa using Fin.ext_iff.mp he)

theorem schedule_tweakBlock_ne (B : Block) (α : W32) {t : ℕ} (ht : t < 16) (h : t ≠ 7) :
    schedule (tweakBlock B α) t = schedule B t :=
  ((schedule_lt _ ht).trans (tweakBlock_ne B α (fin_val_ne_seven ht h))).trans (schedule_lt B ht).symm

theorem schedule_tweakBlock_seven (B : Block) (α : W32) :
    schedule (tweakBlock B α) 7 = schedule B 7 + α := by
  rw [schedule_lt _ (by norm_num), schedule_lt _ (by norm_num)]; simp [tweakBlock]

theorem tweakBlock_congr (B : Block) (α : W32) {R : ℕ} (hR : R ≤ 7) (i : Fin 16) (hi : i.val < R) :
    tweakBlock B α i = B i := tweakBlock_ne B α (by omega)

/-- For `R ≤ 7` word 7 is never read: the two compressions coincide. -/
theorem tweakBlock_eq (S : State) (B : Block) (α : W32) {R : ℕ} (hR : R ≤ 7) :
    compressR S (tweakBlock B α) R = compressR S B R :=
  compressR_congr_prefix S (le_trans hR (by norm_num)) (tweakBlock_congr B α hR)

/-- **Coinciding iterations.** For `R ≤ 7` every list of message blocks is processed from the same chaining
  value under the two related keys: the two nonce *functions* on messages coincide. -/
theorem tweak_coincide (S : State) (B : Block) (α : W32) {R : ℕ} (hR : R ≤ 7) (Ms : List Block) :
    mdR R (compressR S (tweakBlock B α) R) Ms = mdR R (compressR S B R) Ms := by
  rw [tweakBlock_eq S B α hR]

/-- **The exact law at `R = 8`.** After eight rounds the two states differ by exactly
  `(α, 0, 0, 0, α, 0, 0, 0)`. -/
theorem rounds_tweakBlock_eight (s : State) (B : Block) (α : W32) :
    rounds s (tweakBlock B α) 8 = rounds s B 8 + (![α, 0, 0, 0, α, 0, 0, 0] : State) := by
  show rounds s (tweakBlock B α) (7 + 1) = rounds s B (7 + 1) + (![α, 0, 0, 0, α, 0, 0, 0] : State)
  rw [rounds_succ (R := 7) s (tweakBlock B α) (by norm_num), rounds_succ (R := 7) s B (by norm_num),
    rounds_congr_prefix s (by norm_num) (tweakBlock_congr B α (le_refl 7)), schedule_tweakBlock_seven]
  exact sha256Round_add_w _ _ _ _

/-- **Shift law.** For `8 ≤ R ≤ 11`, word `R − 8` and word `R − 4` of the two states differ by exactly `α`. -/
theorem rounds_tweakBlock_shift (s : State) (B : Block) (α : W32) (R : ℕ) (h8 : 8 ≤ R) (h11 : R ≤ 11) :
    ∀ j : Fin 8, j.val = R - 8 ∨ j.val = R - 4 →
      rounds s (tweakBlock B α) R j = rounds s B R j + α := by
  induction R with
  | zero => omega
  | succ R ih =>
    intro j hj
    rcases Nat.lt_or_ge R 8 with hR | hR
    · have hR7 : R = 7 := by omega
      subst hR7
      rw [show (7 + 1 : ℕ) = 8 from rfl, rounds_tweakBlock_eight s B α]
      have hv : (![α, 0, 0, 0, α, 0, 0, 0] : State) j = α := by
        fin_cases j <;> simp_all
      simp only [Pi.add_apply, hv]
    · have hlt : R < 64 := by omega
      have hj6 : j.val = 1 ∨ j.val = 2 ∨ j.val = 3 ∨ j.val = 5 ∨ j.val = 6 ∨ j.val = 7 := by omega
      have hj' : (j.val - 1 : ℕ) < 8 := by omega
      have hjm : (⟨j.val - 1, hj'⟩ : Fin 8).val = R - 8 ∨ (⟨j.val - 1, hj'⟩ : Fin 8).val = R - 4 := by
        have : (⟨j.val - 1, hj'⟩ : Fin 8).val = j.val - 1 := rfl
        rw [this]; omega
      have key := ih hR (by omega) ⟨j.val - 1, hj'⟩ hjm
      rw [rounds_succ_shift s _ hlt hj6, rounds_succ_shift s _ hlt hj6]
      exact key

/-- **The identical-nonce regime ends at `R = 8`.** For `8 ≤ R ≤ 11` the chaining values entering the
  message blocks differ (word `R − 8` differs by exactly `α ≠ 0`), so from here on a coincidence of the two
  nonces is an event, not an identity. -/
theorem tweakBlock_entry_ne (S : State) (B : Block) {α : W32} (hα : α ≠ 0) {R : ℕ} (h8 : 8 ≤ R)
    (h11 : R ≤ 11) : compressR S (tweakBlock B α) R ≠ compressR S B R := by
  intro h
  have h1 := congrFun h ⟨R - 8, by omega⟩
  have h2 := rounds_tweakBlock_shift S B α R h8 h11 ⟨R - 8, by omega⟩ (Or.inl rfl)
  unfold compressR at h1
  rw [h2] at h1
  simp at h1
  exact hα h1

/-! ### Two measurements linked by a public relation (D3 Lemma 7 with the tweak term) -/

/-- Measurement 1: `s₁ = k + e₁·d`.  Measurement 2: `s₂ = f k + e₂·(d + δ)` — the second nonce is a public
function `f` of the first and the second unknown is the first shifted by the public `δ`.  With `e₁ ≠ 0`, the
pairs `(k, d)` compatible with both measurements are exactly
`{(k, (s₁ − k)/e₁) | f k − (e₂/e₁)·k = s₂ − e₂·δ − (e₂/e₁)·s₁}`: a fibre of `k ↦ f k − a·k`. -/
theorem two_meas_fiber {F : Type*} [Field F] (f : F → F) (e₁ e₂ δ s₁ s₂ k d : F) (he₁ : e₁ ≠ 0) :
    (s₁ = k + e₁ * d ∧ s₂ = f k + e₂ * (d + δ)) ↔
      (f k - (e₂ / e₁) * k = s₂ - e₂ * δ - (e₂ / e₁) * s₁ ∧ d = (s₁ - k) / e₁) := by
  constructor
  · rintro ⟨h1, h2⟩
    have hd : d = (s₁ - k) / e₁ := by
      rw [eq_div_iff he₁, h1]; ring
    refine ⟨?_, hd⟩
    rw [h1, h2]
    field_simp
    ring
  · rintro ⟨hg, hd⟩
    have h1 : s₁ = k + e₁ * d := by
      rw [hd]; field_simp; ring
    refine ⟨h1, ?_⟩
    rw [h1] at hg
    field_simp at hg
    have hg' : e₁ * (f k + e₂ * (d + δ) - s₂) = e₁ * 0 := by
      linear_combination hg
    have hz := mul_left_cancel₀ he₁ hg'
    rw [sub_eq_zero] at hz
    exact hz.symm

/-- The case `f = id` (identical nonces, `R ≤ 7`): exactly one compatible pair when `e₁ ≠ e₂`. -/
theorem two_meas_fiber_id {F : Type*} [Field F] (e₁ e₂ δ s₁ s₂ k d : F) (hne : e₁ ≠ e₂) :
    (s₁ = k + e₁ * d ∧ s₂ = k + e₂ * (d + δ)) ↔
      (k, d) = ((e₂ * s₁ - e₁ * s₂ + e₁ * e₂ * δ) / (e₂ - e₁), (s₂ - s₁ - e₂ * δ) / (e₂ - e₁)) := by
  have hne' : e₂ - e₁ ≠ 0 := sub_ne_zero.mpr (Ne.symm hne)
  constructor
  · rintro ⟨h1, h2⟩
    have hd : d = (s₂ - s₁ - e₂ * δ) / (e₂ - e₁) := by
      rw [eq_div_iff hne', h1, h2]; ring
    have hk : k = (e₂ * s₁ - e₁ * s₂ + e₁ * e₂ * δ) / (e₂ - e₁) := by
      rw [eq_div_iff hne', h1, h2]; ring
    exact Prod.ext hk hd
  · rintro ⟨rfl, rfl⟩
    constructor <;> field_simp <;> ring

end Reduced
end Neo
