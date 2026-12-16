/-
E2.2 — Continuation reduction, converse direction (D3.4).

The real construction (Merkle–Damgård) has an identity `k₂ = f(k₁)` between two nonces on
pad-extension (D3 R1, `Neo/D4Cross.lean`: `mdR_append`, `two_meas_fiber`). This file proves the
*converse* statement for the random-oracle model, which documents exactly what the real scheme loses:

  `rom_no_relation`   for any function f and any two distinct inputs x ≠ x',
                     P[ H x' = f (H x) ] = 1/N  — no deterministic relation between the two outputs
                     holds with probability above the trivial 1/N;
  `rom_relation_indep` P[H x' = f (H x) ∧ H x = y₀] = 1/N² for every f and y₀ — the pair is independent
                     through the relation.

Together with `Neo/DomainSep.lean` (distinct prefixes ⇒ distinct points) this is the statement that
the pad-extension relation has no analogue in the model the security proof uses.
-/
import Neo.DomainSep

namespace Neo

open scoped Classical

/-- **Converse (D3.4).** For distinct inputs `x ≠ x'` and every `f : Word n → Word n`, the second
output equals `f` of the first with probability exactly `1/N`. -/
theorem rom_no_relation {m n : ℕ} {x x' : Word m} (hne : x ≠ x') (f : Word n → Word n) :
    P (fun H : Word m → Word n => H x' = f (H x)) = 1 / ((2 : ℕ) ^ n) := by
  have hc : Fintype.card (Word n × Word n) = (2 : ℕ) ^ n * (2 : ℕ) ^ n := by
    rw [Fintype.card_prod, card_word]
  rw [P_split_eval (q := fun H : Word m → Word n => H x) (E := fun H => H x' = f (H x))]
  have e : ∀ v : Word n,
      P (fun H : Word m → Word n => H x = v ∧ H x' = f (H x)) = 1 / ((2 : ℕ) ^ n) * 1 / ((2 : ℕ) ^ n) := by
    intro v
    have h := table_pair_uniform (m := m) (n := n) (x := x) (x' := x') hne (v, f v)
    unfold Uniform at h
    rw [P_congr (fun H => by
      show (H x = v ∧ H x' = f (H x)) ↔ (H x, H x') = (v, f v)
      constructor
      · rintro ⟨h1, h2⟩
        rw [h1] at h2
        exact Prod.ext h1 h2
      · intro hh
        have h1 : H x = v := congrArg Prod.fst hh
        have h2 : H x' = f v := congrArg Prod.snd hh
        exact ⟨h1, by rw [h1]; exact h2⟩), h, hc, mul_one, div_div, Nat.cast_mul, Nat.cast_pow]
  rw [Finset.sum_congr rfl (fun v _ => e v), Finset.sum_const, nsmul_eq_mul, Finset.card_univ, card_word]
  have hN : ((2 : ℕ) ^ n : ℚ) ≠ 0 := by positivity
  field_simp
  push_cast
  ring

/-- **Independence through the relation.** For distinct inputs, every `f` and every `y₀`. -/
theorem rom_relation_indep {m n : ℕ} {x x' : Word m} (hne : x ≠ x') (f : Word n → Word n) (y₀ : Word n) :
    P (fun H : Word m → Word n => H x' = f (H x) ∧ H x = y₀)
      = 1 / ((2 : ℕ) ^ n) * 1 / ((2 : ℕ) ^ n) := by
  have hc : Fintype.card (Word n × Word n) = (2 : ℕ) ^ n * (2 : ℕ) ^ n := by
    rw [Fintype.card_prod, card_word]
  have h := table_pair_uniform (m := m) (n := n) (x := x) (x' := x') hne (y₀, f y₀)
  unfold Uniform at h
  rw [P_congr (fun H => by
    show (H x' = f (H x) ∧ H x = y₀) ↔ (H x, H x') = (y₀, f y₀)
    constructor
    · rintro ⟨h1, h2⟩
      rw [h2] at h1
      exact Prod.ext h2 h1
    · intro hh
      have h1 : H x = y₀ := congrArg Prod.fst hh
      have h2 : H x' = f y₀ := congrArg Prod.snd hh
      exact ⟨by rw [h1]; exact h2, h1⟩), h, hc, mul_one, div_div, Nat.cast_mul, Nat.cast_pow]

end Neo
