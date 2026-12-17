/-
I1 — the last-round word offset (the "a–e law") on the real SHA-256 round of `Neo/D4Reduced.lean`.

`direction4.md` §3 / REPORT §38: with `1 ≤ R ≤ 16`, two blocks that agree on words `0 … R−2` and
differ by `δ` in word `R−1` compress from the same state to outputs whose difference is confined to
words `a` (index 0) and `e` (index 4), both equal to `δ`.  Applied to the last block of the nonce
hash this is the only attacker-triggerable relation of the construction that the group lens finds
(`experiments/i1_lastword.py`: key recovery for R ≤ 14, nothing from R = 15).
-/
import Neo.D4Reduced
import Mathlib.Data.Fintype.Basic
import Mathlib.Tactic.FinCases

namespace Neo.Reduced

/-- One more round applies the round function to word `n` of the schedule. -/
theorem rounds_succ (s : State) (B : Block) (n : ℕ) :
    rounds s B (n + 1) =
      sha256Round (rounds s B n) (K ⟨n % 64, Nat.mod_lt _ (by norm_num)⟩) (schedule B n) := by
  unfold rounds
  rw [List.range_succ, List.foldl_append]
  simp

/-- **One round with an offset message word.**  The new head `a` and the new `e` move by exactly `δ`;
every other register word is a copy of the old state. -/
theorem sha256Round_add_w (st : State) (k w δ : W32) :
    sha256Round st k (w + δ) 0 = sha256Round st k w 0 + δ ∧
    sha256Round st k (w + δ) 4 = sha256Round st k w 4 + δ ∧
    ∀ i, i ≠ 0 ∧ i ≠ 4 → sha256Round st k (w + δ) i = sha256Round st k w i := by
  refine ⟨?_, ?_, fun i hi => ?_⟩
  · simp only [sha256Round, Matrix.cons_val_zero]
    ac_rfl
  · show (st 3 + (st 7 + bigSigma1 (st 4) + Ch (st 4) (st 5) (st 6) + k + (w + δ))) =
        (st 3 + (st 7 + bigSigma1 (st 4) + Ch (st 4) (st 5) (st 6) + k + w)) + δ
    ac_rfl
  · fin_cases i
    · exact absurd rfl hi.1
    all_goals (try exact absurd rfl hi.2)
    all_goals simp [sha256Round]

/-- **Last-round word offset (the a–e law).**  For `1 ≤ R ≤ 16`, blocks agreeing on words `< R−1`
and with `B'_{R−1} = B_{R−1} + δ` give, from the same state `s`, Davies–Meyer outputs (feed-forward
included) that differ by `δ` in words `a` and `e` and agree on the other six words. -/
theorem last_word_offset (s : State) {B B' : Block} {R : ℕ} (h1 : 1 ≤ R) (hR : R ≤ 16) (δ : W32)
    (hag : ∀ i : Fin 16, i.val < R - 1 → B i = B' i)
    (hlast : B ⟨R - 1, by omega⟩ + δ = B' ⟨R - 1, by omega⟩) :
    compressR s B' R 0 = compressR s B R 0 + δ ∧
    compressR s B' R 4 = compressR s B R 4 + δ ∧
    ∀ i, i ≠ 0 ∧ i ≠ 4 → compressR s B' R i = compressR s B R i := by
  obtain ⟨n, rfl⟩ : ∃ n, R = n + 1 := ⟨R - 1, by omega⟩
  have hprefix : rounds s B n = rounds s B' n :=
    rounds_congr_prefix s (by omega) (fun i hi => hag i (by omega))
  have hsB : schedule B n = B ⟨n, by omega⟩ := schedule_lt B (by omega)
  have hsB' : schedule B' n = B' ⟨n, by omega⟩ := schedule_lt B' (by omega)
  have hw : B' ⟨n, by omega⟩ = B ⟨n, by omega⟩ + δ := by simpa using hlast.symm
  unfold compressR
  rw [rounds_succ, rounds_succ, hprefix, hsB, hsB', hw]
  obtain ⟨h0, h4, hrest⟩ := sha256Round_add_w (rounds s B' n) (K ⟨n % 64, Nat.mod_lt _ (by norm_num)⟩) (B ⟨n, by omega⟩) δ
  refine ⟨?_, ?_, fun i hi => ?_⟩
  · rw [h0]; ac_rfl
  · rw [h4]; ac_rfl
  · rw [hrest i hi]

/-- The same for the nonce hash when the difference sits in the last block: the tag state and block
1 are common, so the inner chaining value is common and `last_word_offset` applies to it. -/
theorem nonceR_last_word_offset (S1 : State) (t P : Words8) {M M' : Block} {R : ℕ} (h1 : 1 ≤ R)
    (hR : R ≤ 16) (δ : W32) (hag : ∀ i : Fin 16, i.val < R - 1 → M i = M' i)
    (hlast : M ⟨R - 1, by omega⟩ + δ = M' ⟨R - 1, by omega⟩) :
    nonceR S1 t P M' R 0 = nonceR S1 t P M R 0 + δ ∧
    nonceR S1 t P M' R 4 = nonceR S1 t P M R 4 + δ ∧
    ∀ i, i ≠ 0 ∧ i ≠ 4 → nonceR S1 t P M' R i = nonceR S1 t P M R i :=
  last_word_offset (compressR S1 (block1 t P) R) h1 hR δ hag hlast

end Neo.Reduced
