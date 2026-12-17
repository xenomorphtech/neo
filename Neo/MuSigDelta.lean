/-
MuSig2 (BIP-327) under a known affine relation between the two nonces of one `NonceGen` call
(E1, MuSig2 rung; `musig/REPORT.md`).

BIP-327 `Sign` releases the two-nonce share

    s = k₁' + b·k₂' + e·a·d,      (k₁', k₂') = σ·(k₁, k₂),  σ = ±1 a public sign (parity of R),

with public `b, e, a` and secret `k₁, k₂, d`.  The two nonces come from one tagged hash on inputs
differing in one bit, so the question E1 asks is what a *known* modular offset `k₂ = k₁ + Δ`
(the adversary sees it: `R₂ − R₁ = Δ·G`) gives.  Everything below is algebra over a field; the
group, the hashes and the probability of the relation are outside this file.

  * `collapse`            the share becomes a ONE-nonce share after division by `1 + b`:
                          `(σ·s − b·Δ)/(1+b) = k₁ + (σ·e/(1+b))·a·d`, and the nonce point `R₁` of the
                          unknown `k₁` does not depend on `b` — only the challenge does.  This is the
                          single-nonce setting of the two-round multisignature the second nonce exists
                          to leave (MuSig2 paper §2.1); the concurrent-session construction applies
                          to it verbatim (`musig/attack.py`).
  * `direction_indep`     without the relation the unknown part of every linear combination of shares
                          is a multiple of `(1, b_j)` in `(k₁, k₂)`-space, and `(1, b)`, `(1, b')` are
                          linearly independent for `b ≠ b'`: the direction of the unknown part moves
                          with `b`, so no `b`-independent target exists (the published defence).
  * `fiber`               what the relation does NOT give: the collapsed shares are consistent with
                          every candidate `d` (exactly one `k₁` per session for each `d`), so no
                          algorithm extracts `d` from them; what it yields is unauthorised signatures.
  * `reuse_unique`        with the relation, a single *state reuse* (same `(k₁, k₂)` in two sessions)
                          determines `(k₁, d)` uniquely; `reuse_underdetermined` shows that without the
                          relation every `d` is still possible.
-/

import Mathlib.Data.Fintype.Basic
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.LinearCombination
import Mathlib.Tactic.Ring
import Mathlib.Tactic.Linarith

namespace Neo
namespace MuSigDelta

variable {F : Type*} [Field F]

/-! ### The collapse: a known offset turns the two-nonce share into a one-nonce share -/

/-- **Collapse lemma.**  If `k₂ = k₁ + Δ` with `Δ` known and `b ≠ −1`, the two-nonce share, after the
public transformation `(σ·s − b·Δ)/(1+b)`, is a one-nonce share with nonce `k₁` and challenge
`σ·e/(1+b)`.  The unknown scalar is multiplied by nothing that depends on `b`. -/
theorem collapse (σ k₁ k₂ Δ b e a d s : F) (hσ : σ * σ = 1) (hb : 1 + b ≠ 0)
    (hs : s = σ * (k₁ + b * k₂) + e * a * d) (hk : k₂ = k₁ + Δ) :
    (σ * s - b * Δ) / (1 + b) = k₁ + (σ * e / (1 + b)) * a * d := by
  have key : σ * s - b * Δ = (1 + b) * k₁ + σ * e * a * d := by
    rw [hs, hk]
    calc σ * (σ * (k₁ + b * (k₁ + Δ)) + e * a * d) - b * Δ
        = σ * σ * (k₁ + b * (k₁ + Δ)) + σ * e * a * d - b * Δ := by ring
      _ = (k₁ + b * (k₁ + Δ)) + σ * e * a * d - b * Δ := by rw [hσ, one_mul]
      _ = (1 + b) * k₁ + σ * e * a * d := by ring
  rw [key]
  field_simp

/-- The unknown part of the share under the relation: `k₁ + b·k₂ = (1+b)·k₁ + b·Δ`, i.e. the unknown
scalar `k₁` carries the coefficient `1 + b` and the known offset `Δ` carries `b`. -/
theorem unknown_part (k₁ k₂ Δ b : F) (hk : k₂ = k₁ + Δ) : k₁ + b * k₂ = (1 + b) * k₁ + b * Δ := by
  rw [hk]; ring

/-! ### Without the relation: the direction of the unknown part moves with `b` -/

/-- The vectors `(1, b)` and `(1, b')` of `(k₁, k₂)`-space are linearly independent for `b ≠ b'`.
A cross-session linear combination of two-nonce shares can have a `b`-independent unknown part only
with zero coefficients on every share whose `b` varies with the adversary's choices: there is no
constant target for the sum, which is the published reason the second nonce defeats the
concurrent-session construction. -/
theorem direction_indep (c c' b b' : F) (h : b ≠ b') (h1 : c + c' = 0) (h2 : c * b + c' * b' = 0) :
    c = 0 ∧ c' = 0 := by
  have hb : b - b' ≠ 0 := sub_ne_zero.mpr h
  have hc : c * (b - b') = 0 := by
    linear_combination h2 - b' * h1
  have hc0 : c = 0 := (mul_eq_zero.mp hc).resolve_right hb
  rw [hc0, zero_add] at h1
  exact ⟨hc0, h1⟩

/-! ### What the relation does not give: the secret `d` -/

/-- **Fibre lemma (no key recovery).**  For one collapsed share `s̃ = k₁ + c̃·a·d`, a pair `(k₁, d)` is
compatible with it iff it is `(s̃ − c̃·a·x, x)` for `x = d`: one `k₁` per candidate `d`.  The same holds
session by session for any number of shares with the same `d`, so the share data is consistent with
every `d` and singles out none; the relation yields unauthorised signatures (`musig/attack.py`), not
the key. -/
theorem fiber (s c a : F) (p : F × F) :
    s = p.1 + c * a * p.2 ↔ ∃ x : F, (s - c * a * x, x) = p := by
  constructor
  · intro h
    exact ⟨p.2, Prod.ext (by linear_combination h) rfl⟩
  · rintro ⟨x, rfl⟩
    simp only
    ring

/-- The candidate-indexed solutions are pairwise distinct (the map `x ↦ (s̃ − c̃·a·x, x)` is injective),
so a system of `ℓ` collapsed shares has exactly `|F|` compatible values of `d`. -/
theorem fiber_injective (s c a : F) : Function.Injective (fun x : F => (s - c * a * x, x)) := by
  intro x y h
  exact congrArg Prod.snd h

/-- **FROST (BIP-445) has the same structure.**  The per-signer response is `z = d + ρ·e + c·s` with the
public binding factor `ρ`, and the secret pair `(d, e)` comes from one hash on inputs differing in the
index byte.  Under `e = d + Δ` the response collapses exactly like the MuSig2 share (`collapse` with
`σ = 1`, `a = 1`). -/
theorem collapse_frost (d e Δ ρ c s z : F) (hρ : 1 + ρ ≠ 0) (hz : z = d + ρ * e + c * s)
    (hk : e = d + Δ) : (z - ρ * Δ) / (1 + ρ) = d + (c / (1 + ρ)) * s := by
  simpa using collapse 1 d e Δ ρ c 1 s z (mul_one 1) hρ (by simpa using hz) hk

/-- **Only exact, identifiable offsets collapse the share.**  If the offset is known only up to a set
(`δ` ranges over the possible values), the unknown part of the share is `(1+b)·k₁ + b·δ`, whose
coefficient vector `(1+b, b)` in `(k₁, δ)`-space depends on `b`; two sessions with different `b` give
linearly independent directions, so no cross-session combination has a `b`-independent unknown part —
the same obstruction as without any relation (`direction_indep`).  The adversary is therefore confined
to offsets it can *identify* in a session (`R₂ − R₁ = Δ·G`, one point comparison per candidate), which
is what `musig/floors.py` measures (top-`q` mass for `q` tested candidates). -/
theorem partial_offset_no_collapse (b b' c c' : F) (h : b ≠ b')
    (h1 : (1 + b) * c + (1 + b') * c' = 0) (h2 : b * c + b' * c' = 0) : c = 0 ∧ c' = 0 :=
  direction_indep c c' b b' h (by linear_combination h1 - h2) (by linear_combination h2)

/-! ### State reuse: the relation turns "underdetermined" into "determined" -/

/-- Without the relation, two shares from the *same* `(k₁, k₂)` with `b₁ ≠ b₂` admit, for every
candidate `d`, exactly one `(k₁, k₂)`: the data is consistent with every `d`. -/
theorem reuse_underdetermined (b₁ b₂ c₁ c₂ a s₁ s₂ : F) (hb : b₁ ≠ b₂) (x : F) :
    ∃! p : F × F, s₁ = p.1 + b₁ * p.2 + c₁ * a * x ∧ s₂ = p.1 + b₂ * p.2 + c₂ * a * x := by
  have hb' : b₁ - b₂ ≠ 0 := sub_ne_zero.mpr hb
  set k₂ := (s₁ - s₂ - (c₁ - c₂) * a * x) / (b₁ - b₂) with hk₂def
  have hk₂ : (b₁ - b₂) * k₂ = s₁ - s₂ - (c₁ - c₂) * a * x := by
    rw [hk₂def, mul_comm, div_mul_cancel₀ _ hb']
  set k₁ := s₁ - b₁ * k₂ - c₁ * a * x with hk₁def
  have hex1 : s₁ = k₁ + b₁ * k₂ + c₁ * a * x := by rw [hk₁def]; ring
  have hex2 : s₂ = k₁ + b₂ * k₂ + c₂ * a * x := by
    rw [hk₁def]; linear_combination hk₂
  refine ⟨(k₁, k₂), ⟨hex1, hex2⟩, ?_⟩
  intro y hy
  obtain ⟨ka, kb⟩ := y
  obtain ⟨h1, h2⟩ := hy
  dsimp only at h1 h2
  have hsub : (b₁ - b₂) * kb = (b₁ - b₂) * k₂ := by
    linear_combination h2 - h1 - hk₂
  have e2 : kb = k₂ := mul_left_cancel₀ hb' hsub
  have e1 : ka = k₁ := by
    rw [e2] at h1
    rw [hk₁def]
    linear_combination -h1
  exact Prod.ext e1 e2

/-- With the relation `k₂ = k₁ + Δ` known, the same two shares determine `(k₁, d)` uniquely whenever
`a·((1+b₂)·c₁ − (1+b₁)·c₂) ≠ 0`. -/
theorem reuse_unique (b₁ b₂ c₁ c₂ a Δ s₁ s₂ : F)
    (hdet : a * ((1 + b₂) * c₁ - (1 + b₁) * c₂) ≠ 0) :
    ∃! p : F × F, s₁ = p.1 + b₁ * (p.1 + Δ) + c₁ * a * p.2 ∧
                 s₂ = p.1 + b₂ * (p.1 + Δ) + c₂ * a * p.2 := by
  have hdet' : (1 + b₂) * c₁ - (1 + b₁) * c₂ ≠ 0 := fun h => hdet (by rw [h, mul_zero])
  have hA : a ≠ 0 := fun h => hdet (by rw [h, zero_mul])
  set s₁' := s₁ - b₁ * Δ with hs₁'
  set s₂' := s₂ - b₂ * Δ with hs₂'
  set D := (1 + b₂) * c₁ - (1 + b₁) * c₂ with hD
  set k := (c₁ * s₂' - c₂ * s₁') / D with hkdef
  set d := ((1 + b₂) * s₁' - (1 + b₁) * s₂') / (a * D) with hddef
  have hkD : D * k = c₁ * s₂' - c₂ * s₁' := by rw [hkdef, mul_comm, div_mul_cancel₀ _ hdet']
  have hdD : a * D * d = (1 + b₂) * s₁' - (1 + b₁) * s₂' := by
    rw [hddef, mul_comm, div_mul_cancel₀ _ hdet]
  have hs₁ : s₁ = s₁' + b₁ * Δ := by rw [hs₁']; ring
  have hs₂ : s₂ = s₂' + b₂ * Δ := by rw [hs₂']; ring
  have h1 : (1 + b₁) * k + c₁ * a * d = s₁' := by
    apply (mul_left_cancel₀ hdet')
    calc D * ((1 + b₁) * k + c₁ * a * d)
        = (1 + b₁) * (D * k) + c₁ * (a * D * d) := by ring
      _ = (1 + b₁) * (c₁ * s₂' - c₂ * s₁') + c₁ * ((1 + b₂) * s₁' - (1 + b₁) * s₂') := by
            rw [hkD, hdD]
      _ = D * s₁' := by rw [hD]; ring
  have h2 : (1 + b₂) * k + c₂ * a * d = s₂' := by
    apply (mul_left_cancel₀ hdet')
    calc D * ((1 + b₂) * k + c₂ * a * d)
        = (1 + b₂) * (D * k) + c₂ * (a * D * d) := by ring
      _ = (1 + b₂) * (c₁ * s₂' - c₂ * s₁') + c₂ * ((1 + b₂) * s₁' - (1 + b₁) * s₂') := by
            rw [hkD, hdD]
      _ = D * s₂' := by rw [hD]; ring
  have hex1 : s₁ = k + b₁ * (k + Δ) + c₁ * a * d := by rw [hs₁, ← h1]; ring
  have hex2 : s₂ = k + b₂ * (k + Δ) + c₂ * a * d := by rw [hs₂, ← h2]; ring
  refine ⟨(k, d), ⟨hex1, hex2⟩, ?_⟩
  intro y hy
  obtain ⟨ka, da⟩ := y
  obtain ⟨h1, h2⟩ := hy
  dsimp only at h1 h2
  have h1' : (1 + b₁) * ka + c₁ * a * da = s₁' := by
    rw [hs₁']; linear_combination -h1
  have h2' : (1 + b₂) * ka + c₂ * a * da = s₂' := by
    rw [hs₂']; linear_combination -h2
  -- eliminate da: D * ka = c₁ s₂' − c₂ s₁'
  have hk' : D * ka = c₁ * s₂' - c₂ * s₁' := by
    calc D * ka = (1 + b₂) * ka * c₁ - (1 + b₁) * ka * c₂ := by rw [hD]; ring
      _ = (s₂' - c₂ * a * da) * c₁ - (s₁' - c₁ * a * da) * c₂ := by
            linear_combination c₁ * h2' - c₂ * h1'
      _ = c₁ * s₂' - c₂ * s₁' := by ring
  have ek : ka = k := mul_left_cancel₀ hdet' (hk'.trans hkD.symm)
  -- eliminate ka: a * D * da = (1+b₂) s₁' − (1+b₁) s₂'
  have hd' : a * D * da = (1 + b₂) * s₁' - (1 + b₁) * s₂' := by
    calc a * D * da = ((1 + b₂) * (c₁ * a * da) - (1 + b₁) * (c₂ * a * da)) := by rw [hD]; ring
      _ = (1 + b₂) * (s₁' - (1 + b₁) * ka) - (1 + b₁) * (s₂' - (1 + b₂) * ka) := by
            linear_combination (1 + b₂) * h1' - (1 + b₁) * h2'
      _ = (1 + b₂) * s₁' - (1 + b₁) * s₂' := by ring
  have ed : da = d := mul_left_cancel₀ hdet (hd'.trans hdD.symm)
  exact Prod.ext ek ed

end MuSigDelta
end Neo

#print axioms Neo.MuSigDelta.collapse
#print axioms Neo.MuSigDelta.direction_indep
#print axioms Neo.MuSigDelta.fiber
#print axioms Neo.MuSigDelta.reuse_underdetermined
#print axioms Neo.MuSigDelta.reuse_unique
