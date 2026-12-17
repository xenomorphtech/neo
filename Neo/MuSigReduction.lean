/-
Formal version of the MuSig2 instantiation reduction (REPORT.md §15.4's paper version; `musig/REPORT.md`).

Question: what does the AGM proof of BIP-327 buy when the two nonces are *not* independent but the two
evaluations of one hash on inputs differing in one bit?  Exactly this: the AGM proof (taken as a
hypothesis, `hAGM`) bounds the forgery probability by the event that the adversary obtains `ℓ` *linked*
sessions; a session is linked when its true word-wise modular offset `k₂ − k₁` equals one of the `q`
offsets the adversary tests (one point comparison per candidate, `R₂ − R₁ = Δ·G`); the per-session
probability of that is bounded by the two-query related-block PRF assumption on the keyed one-block
compression (`Neo.MuSigDelta.fiber` and `partial_offset_no_collapse` say why only *exact* offsets
count).  The composition is proven here with its constants:

  * `ideal_offset_uniform`        in the ideal experiment (uniform random function) the offset of two
                                  distinct blocks is uniform: probability `1/|Out|` (= `2⁻²⁵⁶`);
  * `predictor_bound`             real probability ≤ `1/|Out| + Adv` for every predictor (PRF bound);
  * `union_bound`                 `q` candidates ⇒ `q·(1/|Out| + ε)` per session;
  * `markov_sessions`             `Pr[≥ ℓ linked among n] ≤ Σᵢ Pr[linkedᵢ] / ℓ`  (no independence used);
  * `instantiation`               `Pr[forgery] ≤ ε_AGM + n·q·(2⁻²⁵⁶ + ε)/ℓ`.

`Out` is the ring of word-wise modular offsets `(Z/2³²)⁸`.  The independence and uniformity of the
session states enters through the marginal hypothesis `hlink` (the product-measure marginal of the
per-session event equals the single-session probability).  Everything is counting probability on
finite spaces (`Neo/Probability.lean`).
-/

import Neo.Probability
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.LinearCombination
import Mathlib.Tactic.Ring
import Mathlib.Tactic.Linarith

namespace Neo
namespace MuSigReduction

open scoped Classical

variable {State Block Out : Type*} [Fintype State] [Fintype Block] [Fintype Out] [CommRing Out]

/-! ### The ideal two-query experiment -/

/-- **Ideal offset is uniform.**  For `F` a uniform random function `Block → Out` and distinct blocks
`B ≠ B'`, the offset `F B − F B'` takes every value `z` with probability exactly `1 / |Out|`. -/
theorem ideal_offset_uniform {B B' : Block} (hne : B' ≠ B) (z : Out) :
    P (fun F : Block → Out => F B - F B' = z) = 1 / Fintype.card Out := by
  set G : (Block → Out) → Out := fun F => F B - F B' with hG
  -- shifting `F B` by a constant permutes the function space and translates the offset
  have hall : ∀ z z' : Out, P (fun F => G F = z') = P (fun F => G F = z) := by
    intro z z'
    let e : (Block → Out) ≃ (Block → Out) :=
      ⟨fun F i => if i = B then F i + (z' - z) else F i,
       fun F i => if i = B then F i - (z' - z) else F i,
       fun F => funext (fun i => by by_cases h : i = B <;> simp [h]),
       fun F => funext (fun i => by by_cases h : i = B <;> simp [h])⟩
    have hB : ∀ F : Block → Out, e F B = F B + (z' - z) := by intro F; simp [e]
    have hB' : ∀ F : Block → Out, e F B' = F B' := by intro F; simp [e, hne]
    have step1 : P (fun F => G F = z') = P (fun F => G (e F) = z') :=
      (P_comp_equiv e (fun F => G F = z')).symm
    rw [step1]
    apply P_congr
    intro F
    have heq : G (e F) = G F + (z' - z) := by
      simp only [G, hB, hB']
      ring
    constructor
    · intro h
      rw [heq] at h
      linear_combination h
    · intro h
      rw [heq, h]
      ring
  -- the fibres partition the function space, and they all have the same size
  set c := (fibers G z).card with hc
  set N := Fintype.card (Block → Out) with hN
  have hNpos : (0 : ℚ) < N := by
    have h : 0 < Fintype.card (Block → Out) := Fintype.card_pos_iff.mpr ⟨fun _ => 0⟩
    exact_mod_cast h
  have hcard_eq : ∀ z' : Out, (fibers G z').card = c := by
    intro z'
    have h := hall z z'
    rw [P_fibers, P_fibers] at h
    have h' := (div_eq_div_iff (ne_of_gt hNpos) (ne_of_gt hNpos)).mp h
    have h'' : ((fibers G z').card : ℚ) = c := mul_right_cancel₀ (ne_of_gt hNpos) h'
    exact_mod_cast h''
  have hpart : N = ∑ z' : Out, (fibers G z').card := by
    have h1 := Finset.card_eq_sum_card_fiberwise (f := G) (s := (Finset.univ : Finset (Block → Out)))
      (t := (Finset.univ : Finset Out))
    have h2 : N = ∑ z' : Out, (Finset.univ.filter (fun F => G F = z')).card := by
      rw [hN]; simpa using h1
    rw [h2]
    refine Finset.sum_congr rfl (fun z' _ => ?_)
    unfold fibers
    rw [Finset.filter_congr_decidable]
  have hsum : N = Fintype.card Out • c := by
    rw [hpart, Finset.sum_congr rfl (fun z' _ => hcard_eq z'), Finset.sum_const, Finset.card_univ]
  have hcpos : (0 : ℚ) < c := by
    rcases eq_or_ne c 0 with h | h
    · rw [h] at hsum
      simp at hsum
      exact absurd hsum.symm (by positivity)
    · exact_mod_cast Nat.pos_of_ne_zero h
  have hfib : P (fun F => G F = z) = c / N := by rw [P_fibers]
  have hOut : (0 : ℚ) < Fintype.card Out := by exact_mod_cast Fintype.card_pos_iff.mpr ⟨0⟩
  rw [hfib, hsum, nsmul_eq_mul]
  field_simp [ne_of_gt hcpos, ne_of_gt hOut]; push_cast; ring

/-! ### The real experiment: predictor bound and the union over a set of candidates -/

/-- In the real experiment (uniform secret chaining value `S`), a predictor of the offset of two
distinct related blocks succeeds with probability at most `1/|Out| + Adv`, where `Adv` is the absolute
gap between the real and the ideal two-query experiments — the quantity bounded by the related-block
PRF assumption. -/
theorem predictor_bound (C : State → Block → Out) (B B' : Block) (z : Out) :
    P (fun S => C S B - C S B' = z) ≤
      1 / Fintype.card Out + |P (fun S => C S B - C S B' = z) - 1 / Fintype.card Out| := by
  have h := le_abs_self (P (fun S => C S B - C S B' = z) - 1 / Fintype.card Out)
  linarith

/-- Union bound for two events (counting). -/
theorem P_or_le (A B : State → Prop) : P (fun S => A S ∨ B S) ≤ P A + P B := by
  set cAB := (@Finset.filter State (fun S => A S ∨ B S) (Classical.decPred _) Finset.univ).card with hcAB
  set cA := (@Finset.filter State A (Classical.decPred A) Finset.univ).card with hcA
  set cB := (@Finset.filter State B (Classical.decPred B) Finset.univ).card with hcB
  have hsub : @Finset.filter State (fun S => A S ∨ B S) (Classical.decPred _) Finset.univ ⊆
      @Finset.filter State A (Classical.decPred A) Finset.univ ∪
      @Finset.filter State B (Classical.decPred B) Finset.univ := by
    intro S hS
    have hS' : A S ∨ B S := by
      have h := hS
      simp only [Finset.mem_filter, Finset.mem_univ, true_and] at h
      exact h
    simp only [Finset.mem_union, Finset.mem_filter, Finset.mem_univ, true_and]
    exact hS'
  have hle : cAB ≤ cA + cB := (Finset.card_le_card hsub).trans (Finset.card_union_le _ _)
  unfold P
  rw [← add_div]
  exact div_le_div_of_nonneg_right (by exact_mod_cast hle) (by positivity)

/-- Union bound over a finite set of candidate events. -/
theorem union_bound (E : Finset (State → Prop)) :
    P (fun S => ∃ e ∈ E, e S) ≤ ∑ e ∈ E, P e := by
  classical
  induction E using Finset.induction_on with
  | empty =>
    have h0 : P (fun S => ∃ e ∈ (∅ : Finset (State → Prop)), e S) = 0 := P_eq_zero (fun S => by simp)
    rw [h0]
    simp
  | insert a s ha ih =>
    have hsplit : P (fun S => ∃ e ∈ insert a s, e S) ≤ P (fun S => a S ∨ ∃ e ∈ s, e S) :=
      le_of_eq (P_congr (fun S => by
        constructor
        · rintro ⟨e, he, hS⟩
          rcases Finset.mem_insert.mp he with h | h
          · exact Or.inl (h ▸ hS)
          · exact Or.inr ⟨e, h, hS⟩
        · rintro (h | ⟨e, he, hS⟩)
          · exact ⟨a, Finset.mem_insert_self a s, h⟩
          · exact ⟨e, Finset.mem_insert_of_mem he, hS⟩))
    calc P (fun S => ∃ e ∈ insert a s, e S) ≤ P (fun S => a S ∨ ∃ e ∈ s, e S) := hsplit
      _ ≤ P a + P (fun S => ∃ e ∈ s, e S) := P_or_le a _
      _ ≤ P a + ∑ e ∈ s, P e := add_le_add le_rfl ih
      _ = ∑ e ∈ insert a s, P e := (Finset.sum_insert ha).symm

/-! ### Sessions: Markov on the number of linked sessions -/

/-- Number of linked sessions among the `n` sessions of a transcript. -/
noncomputable def Nlinked {n : ℕ} {Ω : Type*} (linked : Ω → Fin n → Prop) (ω : Ω) : ℕ :=
  (Finset.univ.filter (fun i => linked ω i)).card

variable {n : ℕ} {Ω : Type*} [Fintype Ω] [Nonempty Ω]

/-- The counting probability of an event, spelled with the scoped decidability instance. -/
lemma P_div (E : Ω → Prop) :
    P E = (Finset.univ.filter E).card / Fintype.card Ω := by
  unfold P
  exact congrArg (fun s : Finset Ω => (s.card : ℚ) / Fintype.card Ω)
    (Finset.filter_congr_decidable Finset.univ E (Classical.decPred E))

/-- Monotonicity of the counting probability along an implication. -/
lemma P_mono {E F : Ω → Prop} (h : ∀ ω, E ω → F ω) : P E ≤ P F := by
  unfold P
  have hsub : @Finset.filter Ω E (Classical.decPred E) Finset.univ ⊆
      @Finset.filter Ω F (Classical.decPred F) Finset.univ := fun ω hω =>
    Finset.mem_filter.mpr ⟨Finset.mem_univ _, h ω (Finset.mem_filter.mp hω).2⟩
  exact div_le_div_of_nonneg_right (by exact_mod_cast Finset.card_le_card hsub) (by positivity)

/-- **Markov, finite form.**  For any family of session events `linked ω i` on any finite space,
`Pr[ℓ ≤ #linked] ≤ Σᵢ Pr[linked i] / ℓ`.  No independence is used. -/
theorem markov_sessions (linked : Ω → Fin n → Prop) (ℓ : ℕ) (hℓ : 0 < ℓ) :
    P (fun ω => ℓ ≤ Nlinked linked ω) ≤ (∑ i, P (fun ω => linked ω i)) / ℓ := by
  have hΩpos : (0 : ℚ) < Fintype.card Ω := by positivity
  have hℓ' : (0 : ℚ) < ℓ := by exact_mod_cast hℓ
  set T := Finset.univ.filter (fun ω => ℓ ≤ Nlinked linked ω) with hT
  -- counting: |T| · ℓ ≤ Σ_{ω ∈ T} N ω ≤ Σ_ω N ω = Σ_i |{ω : linked ω i}|
  have h1 : T.card * ℓ ≤ ∑ ω ∈ T, Nlinked linked ω := by
    calc T.card * ℓ = ∑ _ω ∈ T, ℓ := by simp
      _ ≤ ∑ ω ∈ T, Nlinked linked ω := Finset.sum_le_sum (fun ω hω => (Finset.mem_filter.mp hω).2)
  have h2 : ∑ ω ∈ T, Nlinked linked ω ≤ ∑ ω ∈ Finset.univ, Nlinked linked ω :=
    Finset.sum_le_sum_of_subset (Finset.filter_subset _ _)
  have hswap : ∀ ω : Ω, Nlinked linked ω = ∑ i, (if linked ω i then (1 : ℕ) else 0) := fun ω => by
    rw [Nlinked, Finset.card_eq_sum_ones, Finset.sum_boole]
    simp
  have h3 : ∑ ω ∈ Finset.univ, Nlinked linked ω = ∑ i, ((Finset.univ.filter (fun ω => linked ω i)).card) := by
    rw [Finset.sum_congr rfl (fun ω _ => hswap ω), Finset.sum_comm]
    exact Finset.sum_congr rfl (fun i _ => by rw [Finset.card_eq_sum_ones, Finset.sum_boole]; simp)
  have hmul : (((T.card * ℓ : ℕ) : ℚ)) ≤
      ∑ i, (((Finset.univ.filter (fun ω => linked ω i)).card : ℕ) : ℚ) := by
    have hnat : T.card * ℓ ≤ ∑ i, (Finset.univ.filter (fun ω => linked ω i)).card :=
      h1.trans (h2.trans_eq h3)
    exact_mod_cast hnat
  have hgoal : P (fun ω => ℓ ≤ Nlinked linked ω) = (T.card : ℚ) / Fintype.card Ω := by
    rw [P_div]
    congr 1
    exact congrArg (fun s : Finset Ω => ((s.card : ℕ) : ℚ))
      (Finset.filter_congr_decidable Finset.univ (fun ω => ℓ ≤ Nlinked linked ω) _)
  rw [Finset.sum_congr rfl (fun i _ => P_div _), hgoal]
  apply (le_div_iff₀ hℓ').mpr
  have hstep : ((T.card : ℚ) / Fintype.card Ω) * ℓ ≤
      ∑ i, (((Finset.univ.filter (fun ω => linked ω i)).card : ℕ) : ℚ) / Fintype.card Ω := by
    calc ((T.card : ℚ) / Fintype.card Ω) * ℓ = ((T.card * ℓ : ℕ) : ℚ) / Fintype.card Ω := by
          rw [div_mul_eq_mul_div, Nat.cast_mul]
      _ ≤ (∑ i, (((Finset.univ.filter (fun ω => linked ω i)).card : ℕ) : ℚ)) / Fintype.card Ω :=
          div_le_div_of_nonneg_right hmul hΩpos.le
      _ = ∑ i, (((Finset.univ.filter (fun ω => linked ω i)).card : ℕ) : ℚ) / Fintype.card Ω := by
          rw [Finset.sum_div]
  exact hstep

/-! ### The composition -/

/-- **Instantiation bound (explicit loss).**  Suppose each session is linked with probability at most `p`
(hypothesis `hlink`: the product-measure marginal of the per-session event; `p = q·(2⁻²⁵⁶ + ε)` by
`predictor_bound` and `union_bound` for `q` tested offsets), and that the AGM proof gives
`Pr[forgery ∧ fewer than ℓ linked] ≤ ε_AGM`.  Then `Pr[forgery] ≤ ε_AGM + n·p/ℓ`. -/
theorem instantiation (linked : Ω → Fin n → Prop) (forgery : Ω → Prop) (ε_AGM p : ℚ) (hℓ : 0 < ℓ)
    (hlink : ∀ i, P (fun ω => linked ω i) ≤ p)
    (hAGM : P (fun ω => forgery ω ∧ ¬ ℓ ≤ Nlinked linked ω) ≤ ε_AGM) :
    P forgery ≤ ε_AGM + n * p / ℓ := by
  have hmark := markov_sessions linked ℓ hℓ
  have hsum : (∑ i, P (fun ω => linked ω i)) ≤ ∑ _i : Fin n, p :=
    Finset.sum_le_sum (fun i _ => hlink i)
  have hsum2 : ∑ _i : Fin n, p = (n : ℚ) * p := by
    rw [Finset.sum_const, Finset.card_fin, nsmul_eq_mul]
  have hmark' : P (fun ω => ℓ ≤ Nlinked linked ω) ≤ n * p / ℓ := by
    have h1 := div_le_div_of_nonneg_right (c := (ℓ : ℚ)) hsum (by exact_mod_cast le_of_lt hℓ)
    rw [hsum2] at h1
    exact hmark.trans h1
  have hsplit : P forgery ≤ P (fun ω => (forgery ω ∧ ¬ ℓ ≤ Nlinked linked ω) ∨ ℓ ≤ Nlinked linked ω) :=
    P_mono (fun ω h => by
      by_cases hl : ℓ ≤ Nlinked linked ω
      · exact Or.inr hl
      · exact Or.inl ⟨h, hl⟩)
  exact hsplit.trans ((P_or_le (State := Ω) _ _).trans (add_le_add hAGM hmark'))

end MuSigReduction
end Neo

#print axioms Neo.MuSigReduction.ideal_offset_uniform
#print axioms Neo.MuSigReduction.predictor_bound
#print axioms Neo.MuSigReduction.union_bound
#print axioms Neo.MuSigReduction.markov_sessions
#print axioms Neo.MuSigReduction.instantiation
