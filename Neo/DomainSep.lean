/-
D7.1 — Single oracle with domain separation.

Phase 1 modelled the two tagged hashes as two independent tables. Reality is *one* table
`H : Word (512 + ℓ) → Word 256` applied to inputs that start with two distinct public 64-byte
prefixes (the doubled tag hashes). This file proves that the two restrictions are independent
uniform tables, and that the nonce built from the single table is uniform, independent of the
secret, and independent of the aux value. T3/T5's "mask independent of the oracle" hypothesis
is therefore a *theorem* in the single-oracle model, not an assumption.

Encoding: `enc p x = ofNat (m + n) (p * 2^n + x)` for the prefix `p : Word m` and the
variable part `x : Word n` (arithmetic encoding so that injectivity is div/mod uniqueness).
-/
import Neo.Rom

namespace Neo

open scoped Classical

/-- `Fintype.card (Word w) = 2^w`. -/
def bitVecFinEquiv' (w : ℕ) : BitVec w ≃ Fin (2 ^ w) :=
  ⟨BitVec.toFin, BitVec.ofFin, fun x => BitVec.ofFin_toFin x, fun i => BitVec.toFin_ofFin i⟩

lemma card_word (w : ℕ) : Fintype.card (Word w) = (2 : ℕ) ^ w := by
  rw [Fintype.card_congr (bitVecFinEquiv' w), Fintype.card_fin]

/-- Arithmetic prefix encoding. -/
def enc {m n : ℕ} (p : Word m) (x : Word n) : Word (m + n) :=
  BitVec.ofNat (m + n) (p.toNat * 2 ^ n + x.toNat)

lemma toNat_enc {m n : ℕ} (p : Word m) (x : Word n) :
    (enc p x).toNat = p.toNat * 2 ^ n + x.toNat := by
  unfold enc
  rw [BitVec.toNat_ofNat, Nat.mod_eq_of_lt]
  have hp : p.toNat < 2 ^ m := BitVec.isLt p
  have hx : x.toNat < 2 ^ n := BitVec.isLt x
  have hA : (0 : ℕ) < 2 ^ n := Nat.two_pow_pos n
  have h1 : p.toNat * 2 ^ n + x.toNat < p.toNat * 2 ^ n + 2 ^ n := Nat.add_lt_add_left hx _
  have h2 : p.toNat * 2 ^ n + 2 ^ n = (p.toNat + 1) * 2 ^ n := by rw [Nat.add_mul]; ring
  have h3 : (p.toNat + 1) * 2 ^ n ≤ 2 ^ m * 2 ^ n := Nat.mul_le_mul_right _ hp
  have h4 : 2 ^ m * 2 ^ n = 2 ^ (m + n) := (Nat.pow_add 2 m n).symm
  omega

/-- Different prefixes give different inputs, whatever the variable parts. -/
theorem enc_ne_of_ne {m n : ℕ} {p p' : Word m} (h : p ≠ p') (x x' : Word n) :
    enc p x ≠ enc p' x' := by
  intro he
  apply h
  have ht := congrArg BitVec.toNat he
  rw [toNat_enc, toNat_enc] at ht
  have hx : x.toNat < 2 ^ n := BitVec.isLt x
  have hx' : x'.toNat < 2 ^ n := BitVec.isLt x'
  have hA : (0 : ℕ) < 2 ^ n := Nat.two_pow_pos n
  have h1 : (p.toNat * 2 ^ n + x.toNat) / 2 ^ n = p.toNat := by
    have : x.toNat + p.toNat * 2 ^ n = p.toNat * 2 ^ n + x.toNat := Nat.add_comm _ _
    rw [← this, Nat.add_mul_div_right _ _ hA, Nat.div_eq_of_lt hx, Nat.zero_add]
  have h2 : (p'.toNat * 2 ^ n + x'.toNat) / 2 ^ n = p'.toNat := by
    have : x'.toNat + p'.toNat * 2 ^ n = p'.toNat * 2 ^ n + x'.toNat := Nat.add_comm _ _
    rw [← this, Nat.add_mul_div_right _ _ hA, Nat.div_eq_of_lt hx', Nat.zero_add]
  have : p.toNat = p'.toNat := by rw [← h1, ← h2, ht]
  exact BitVec.toNat_inj.mp this

/-- **D7.1 (a).** The two prefix restrictions of a single uniform table are independent and
uniform: for any `x x'` and `y y'`, `P[H(enc p x) = y ∧ H(enc p' x') = y'] = 1/N²`. -/
theorem prefix_restrictions_independent {n : ℕ} {p p' : Word 512} (h : p ≠ p')
    (x x' : Word n) (y y' : Word 256) :
    P (fun H : Word (512 + n) → Word 256 => H (enc p x) = y ∧ H (enc p' x') = y')
      = 1 / ((2 : ℕ) ^ 256) * 1 / ((2 : ℕ) ^ 256) := by
  have hu : P (fun H : Word (512 + n) → Word 256 => (H (enc p x), H (enc p' x')) = (y, y'))
      = 1 / Fintype.card (Word 256 × Word 256) :=
    table_pair_uniform (m := 512 + n) (n := 256) (x := enc p x) (x' := enc p' x')
      (enc_ne_of_ne h x x') (y, y')
  have e : P (fun H : Word (512 + n) → Word 256 => H (enc p x) = y ∧ H (enc p' x') = y')
      = P (fun H : Word (512 + n) → Word 256 => (H (enc p x), H (enc p' x')) = (y, y')) :=
    P_congr (fun H => by simp [Prod.ext_iff])
  rw [e, hu, Fintype.card_prod, card_word, Nat.cast_mul]
  rw [div_eq_div_iff (by positivity) (by positivity)]
  ring

/-- Split an event over the value of an evaluation: `P E = Σ_v P[q = v ∧ E]`. -/
lemma P_split_eval {Ω α : Type*} [Fintype Ω] [Nonempty Ω] [Fintype α] (q : Ω → α) (E : Ω → Prop) :
    P E = ∑ v : α, P (fun ω => q ω = v ∧ E ω) := by
  classical
  unfold P
  have hf : (Finset.univ.filter E).card
      = ∑ v : α, ((Finset.univ.filter E).filter fun ω => q ω = v).card := by
    refine Finset.card_eq_sum_card_fiberwise (t := Finset.univ) (f := q) (fun a _ => Finset.mem_univ _)
  have hff : ∀ v : α, ((Finset.univ.filter E).filter fun ω => q ω = v).card
      = (@Finset.filter Ω (fun ω => q ω = v ∧ E ω) (Classical.decPred (fun ω => q ω = v ∧ E ω))
          Finset.univ).card := by
    intro v
    congr 1
    ext ω
    simp only [Finset.mem_filter, Finset.mem_univ, true_and, and_comm]
  rw [Finset.sum_congr rfl (fun v _ => hff v)] at hf
  rw [hf]
  push_cast
  rw [Finset.sum_div]

/-- The single-oracle nonce: mask from the aux prefix, nonce from the nonce prefix, both from
the same table. The aux input is padded to the common width. -/
def stNonce {ℓ : ℕ} (H : Word (512 + (256 + ℓ)) → Word 256) (pa pn : Word 512)
    (d a : Word 256) (sfx : Word ℓ) : Word 256 :=
  H (enc (m := 512) pn (mask d (H (enc (m := 512) pa (a ++ BitVec.ofNat ℓ 0))) ++ sfx))

set_option maxRecDepth 8000 in
/-- **D7.1 (b).** The single-oracle nonce is uniform for every `(d, a, sfx)`. -/
theorem stNonce_uniform {ℓ : ℕ} {pa pn : Word 512} (h : pa ≠ pn) (d a : Word 256) (sfx : Word ℓ) :
    Uniform (fun H : Word (512 + (256 + ℓ)) → Word 256 => stNonce H pa pn d a sfx) := by
  intro y
  show P (fun H : Word (512 + (256 + ℓ)) → Word 256 => stNonce H pa pn d a sfx = y)
      = 1 / Fintype.card (Word 256)
  rw [P_split_eval (q := fun H : Word (512 + (256 + ℓ)) → Word 256 => H (enc (m := 512) pa (a ++ BitVec.ofNat ℓ 0)))
    (E := fun H => stNonce H pa pn d a sfx = y)]
  have hterm : ∀ v : Word 256,
      P (fun H : Word (512 + (256 + ℓ)) → Word 256 =>
        H (enc (m := 512) pa (a ++ BitVec.ofNat ℓ 0)) = v ∧ stNonce H pa pn d a sfx = y)
        = 1 / ((2 : ℕ) ^ 256) * 1 / ((2 : ℕ) ^ 256) := by
    intro v
    have e : P (fun H : Word (512 + (256 + ℓ)) → Word 256 =>
          H (enc (m := 512) pa (a ++ BitVec.ofNat ℓ 0)) = v ∧ stNonce H pa pn d a sfx = y)
        = P (fun H : Word (512 + (256 + ℓ)) → Word 256 =>
          (H (enc (m := 512) pa (a ++ BitVec.ofNat ℓ 0)), H (enc (m := 512) pn (mask d v ++ sfx))) = (v, y)) :=
      P_congr (fun H => by
        constructor
        · rintro ⟨h1, h2⟩
          have hs : stNonce H pa pn d a sfx = H (enc (m := 512) pn (mask d v ++ sfx)) := by
            unfold stNonce; rw [h1]
          rw [hs] at h2
          exact Prod.ext h1 h2
        · intro h
          have h1 : H (enc (m := 512) pa (a ++ BitVec.ofNat ℓ 0)) = v := (Prod.ext_iff.mp h).1
          have h2 : H (enc (m := 512) pn (mask d v ++ sfx)) = y := (Prod.ext_iff.mp h).2
          exact ⟨h1, by unfold stNonce; rw [h1]; exact h2⟩)
    rw [e, table_pair_uniform (m := 512 + (256 + ℓ)) (n := 256)
      (x := enc (m := 512) pa (a ++ BitVec.ofNat ℓ 0)) (x' := enc (m := 512) pn (mask d v ++ sfx))
      (enc_ne_of_ne h _ _) (v, y), Fintype.card_prod, card_word, Nat.cast_mul]
    rw [div_eq_div_iff (by positivity) (by positivity)]
    ring
  rw [Finset.sum_congr rfl (fun v _ => hterm v), Finset.sum_const, nsmul_eq_mul, Finset.card_univ, card_word]
  have hN : ((2 : ℕ) ^ 256 : ℚ) ≠ 0 := by positivity
  field_simp
  rw [← Nat.cast_pow, ← Nat.pow_mul]
  norm_num

/-- The first component of a product is uniform: `P[p.1 = x] = 1 / |α|`. -/
lemma P_fst_eq {α β : Type*} [Fintype α] [Nonempty α] [Fintype β] [Nonempty β] (x : α) :
    P (fun p : α × β => p.1 = x) = 1 / Fintype.card α :=
  Uniform.fst_prod' (α := α) (β := β) x

/-- The single-oracle nonce as a random variable on `secret × table`. -/
def stNonceVar {ℓ : ℕ} (pa pn : Word 512) (a : Word 256) (sfx : Word ℓ) :
    Word 256 × (Word (512 + (256 + ℓ)) → Word 256) → Word 256 :=
  fun p => stNonce p.2 pa pn p.1 a sfx

set_option maxRecDepth 8000 in
/-- **D7.1 (c).** With a uniform secret, the single-oracle nonce is independent of the secret. -/
theorem stNonce_indep_secret {ℓ : ℕ} {pa pn : Word 512} (h : pa ≠ pn) (a : Word 256) (sfx : Word ℓ) :
    Indep (stNonceVar pa pn a sfx) Prod.fst := by
  unfold Indep
  intro y x
  have hc : Fintype.card (Word 256) = (2 : ℕ) ^ 256 := card_word 256
  have hd : P (fun p : Word 256 × (Word (512 + (256 + ℓ)) → Word 256) => Prod.fst p = x) = 1 / ((2 : ℕ) ^ 256) := by
    rw [P_fst_eq x, hc, Nat.cast_pow]
  have hjoint : ∀ x : Word 256,
      P (fun p : Word 256 × (Word (512 + (256 + ℓ)) → Word 256) => stNonceVar pa pn a sfx p = y ∧ Prod.fst p = x)
        = 1 / ((2 : ℕ) ^ 256) / ((2 : ℕ) ^ 256) := by
    intro x
    have e : P (fun p : Word 256 × (Word (512 + (256 + ℓ)) → Word 256) => stNonceVar pa pn a sfx p = y ∧ Prod.fst p = x)
        = P (fun p : Word 256 × (Word (512 + (256 + ℓ)) → Word 256) => stNonce p.2 pa pn x a sfx = y ∧ p.1 = x) :=
      P_congr (fun p => by
        constructor
        · rintro ⟨h1, h2⟩
          have he : stNonceVar pa pn a sfx p = stNonce p.2 pa pn x a sfx := by unfold stNonceVar; rw [h2]
          exact ⟨by rw [← he]; exact h1, h2⟩
        · rintro ⟨h1, h2⟩
          have he : stNonceVar pa pn a sfx p = stNonce p.2 pa pn x a sfx := by unfold stNonceVar; rw [h2]
          exact ⟨by rw [he]; exact h1, h2⟩)
    rw [e, P_prod_fst (X := fun H : Word (512 + (256 + ℓ)) → Word 256 => stNonce H pa pn x a sfx) y x,
      stNonce_uniform h x a sfx y, hc]
    rw [Nat.cast_pow, one_div_mul_one_div, div_div]
  have hu' : P (fun p : Word 256 × (Word (512 + (256 + ℓ)) → Word 256) => stNonceVar pa pn a sfx p = y)
      = 1 / ((2 : ℕ) ^ 256) := by
    rw [P_split_eval (q := fun p : Word 256 × (Word (512 + (256 + ℓ)) → Word 256) => p.1)
      (E := fun p => stNonceVar pa pn a sfx p = y)]
    have e : ∀ x : Word 256, P (fun p : Word 256 × (Word (512 + (256 + ℓ)) → Word 256) => p.1 = x ∧ stNonceVar pa pn a sfx p = y)
        = 1 / ((2 : ℕ) ^ 256) / ((2 : ℕ) ^ 256) := by
      intro x
      rw [P_congr (fun p => (and_comm : (p.1 = x ∧ stNonceVar pa pn a sfx p = y) ↔ _))]
      exact hjoint x
    rw [Finset.sum_congr rfl (fun x _ => e x), Finset.sum_const, nsmul_eq_mul, Finset.card_univ, hc]
    rw [Nat.cast_pow]
    field_simp
  show P (fun p : Word 256 × (Word (512 + (256 + ℓ)) → Word 256) => stNonceVar pa pn a sfx p = y ∧ Prod.fst p = x)
      = P (fun p : Word 256 × (Word (512 + (256 + ℓ)) → Word 256) => stNonceVar pa pn a sfx p = y)
        * P (fun p : Word 256 × (Word (512 + (256 + ℓ)) → Word 256) => Prod.fst p = x)
  rw [hjoint x, hu', hd]
  have hN : ((2 : ℕ) ^ 256 : ℚ) ≠ 0 := by positivity
  field_simp

/-- **D7.1 (d).** The nonce value is independent of the aux value, although the nonce *input*
depends on it (pairwise independence at distinct points of a single table). -/
theorem stNonce_indep_aux {ℓ : ℕ} {pa pn : Word 512} (h : pa ≠ pn) (d a : Word 256) (sfx : Word ℓ) :
    Indep (fun H : Word (512 + (256 + ℓ)) → Word 256 => stNonce H pa pn d a sfx)
      (fun H : Word (512 + (256 + ℓ)) → Word 256 => H (enc (m := 512) pa (a ++ BitVec.ofNat ℓ 0))) := by
  unfold Indep
  intro y v
  have e : P (fun H : Word (512 + (256 + ℓ)) → Word 256 =>
      stNonce H pa pn d a sfx = y ∧ H (enc (m := 512) pa (a ++ BitVec.ofNat ℓ 0)) = v)
      = P (fun H : Word (512 + (256 + ℓ)) → Word 256 =>
        (H (enc (m := 512) pa (a ++ BitVec.ofNat ℓ 0)), H (enc (m := 512) pn (mask d v ++ sfx))) = (v, y)) :=
    P_congr (fun H => by
      constructor
      · rintro ⟨h1, h2⟩
        have hs : stNonce H pa pn d a sfx = H (enc (m := 512) pn (mask d v ++ sfx)) := by
          unfold stNonce; rw [h2]
        rw [hs] at h1
        exact Prod.ext h2 h1
      · intro hh
        have h1 : H (enc (m := 512) pa (a ++ BitVec.ofNat ℓ 0)) = v := (Prod.ext_iff.mp hh).1
        have h2 : H (enc (m := 512) pn (mask d v ++ sfx)) = y := (Prod.ext_iff.mp hh).2
        exact ⟨by unfold stNonce; rw [h1]; exact h2, h1⟩)
  have hu := stNonce_uniform h d a sfx y
  have hp : P (fun H : Word (512 + (256 + ℓ)) → Word 256 =>
      (H (enc (m := 512) pa (a ++ BitVec.ofNat ℓ 0)), H (enc (m := 512) pn (mask d v ++ sfx))) = (v, y))
      = 1 / ((2 : ℕ) ^ 256) * 1 / ((2 : ℕ) ^ 256) := by
    rw [table_pair_uniform (m := 512 + (256 + ℓ)) (n := 256)
      (x := enc (m := 512) pa (a ++ BitVec.ofNat ℓ 0)) (x' := enc (m := 512) pn (mask d v ++ sfx))
      (enc_ne_of_ne h _ _) (v, y), Fintype.card_prod, card_word, Nat.cast_mul,
      div_eq_div_iff (by positivity) (by positivity)]
    ring
  have ha : P (fun H : Word (512 + (256 + ℓ)) → Word 256 => H (enc (m := 512) pa (a ++ BitVec.ofNat ℓ 0)) = v)
      = 1 / Fintype.card (Word 256) :=
    table_eval_uniform (enc (m := 512) pa (a ++ BitVec.ofNat ℓ 0)) v
  rw [e, hp]
  unfold Uniform at hu
  rw [hu, ha, card_word, ← Nat.cast_pow]
  ring

/-- **D7.3.** Multi-point uniformity of a single table: for an injective list of `r` distinct
points, the vector of values is uniform on `(Word n)^r`. Any two slices of the construction
(distinct `(P, m)`) are therefore independent uniform values. -/
theorem table_multi_uniform {m n r : ℕ} (xs : Fin r → Word m) (hinj : Function.Injective xs) :
    Uniform (fun H : Word m → Word n => fun i => H (xs i)) := by
  classical
  refine uniform_of_fibers_eq _ (fun y₀ y₁ => ?_)
  have hxor : ∀ (a u : Word n), a ^^^ (u ^^^ a) = u := by
    intro a u
    rw [← BitVec.xor_assoc, BitVec.xor_comm a u, BitVec.xor_assoc, BitVec.xor_self, BitVec.xor_zero]
  refine Finset.card_bij
    (s := fibers (fun H : Word m → Word n => fun i => H (xs i)) y₀)
    (t := fibers (fun H : Word m → Word n => fun i => H (xs i)) y₁)
    (fun H _ => fun z =>
      H z ^^^ if h : ∃ i, xs i = z then y₁ (Classical.choose h) ^^^ y₀ (Classical.choose h) else 0)
    (fun H hH => ?_) (fun H _ H' _ h => ?_) (fun H₁ hH₁ => ?_)
  · rw [mem_fibers] at hH ⊢
    funext j
    have hHj : H (xs j) = y₀ j := congrFun hH j
    show H (xs j) ^^^ (if h : ∃ i, xs i = xs j then y₁ (Classical.choose h) ^^^ y₀ (Classical.choose h) else 0)
      = y₁ j
    rw [dif_pos ⟨j, rfl⟩]
    have hc := hinj (Classical.choose_spec (⟨j, rfl⟩ : ∃ i, xs i = xs j))
    rw [hc, hHj, hxor]
  · funext z
    exact (BitVec.xor_left_inj _).mp (congrFun h z)
  · refine ⟨fun z =>
      H₁ z ^^^ if h : ∃ i, xs i = z then y₁ (Classical.choose h) ^^^ y₀ (Classical.choose h) else 0, ?_, ?_⟩
    · rw [mem_fibers] at hH₁ ⊢
      funext j
      have hHj : H₁ (xs j) = y₁ j := congrFun hH₁ j
      show H₁ (xs j) ^^^ (if h : ∃ i, xs i = xs j then y₁ (Classical.choose h) ^^^ y₀ (Classical.choose h) else 0)
        = y₀ j
      rw [dif_pos ⟨j, rfl⟩]
      have hc := hinj (Classical.choose_spec (⟨j, rfl⟩ : ∃ i, xs i = xs j))
      rw [hc, hHj, xor_cancel_left']
    · funext z
      exact xor_cancel_right' _ _

end Neo
