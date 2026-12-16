/-
Random-oracle analysis of the masked two-step construction  nonce h H d = H (d ⊕ h).

Words are `BitVec w` (w = 256 for BIP-340); the second hash is a uniformly random table
`H : Word w → Word w`; the mask `h = hash_aux(a)` is a word.  All statements are exact
theorems over the counting measure `P` of `Neo.Probability`; nothing about the real
SHA-256 is assumed here.  The role of these theorems is to pin down exactly which
hypotheses are consumed (see `REPORT.md`): the mask must be independent of the oracle.

T1  `mask_uniform`            OTP: d ⊕ h is uniform; the law does not depend on d.
T2  `table_eval_uniform`      A uniform random table evaluated at a fixed point is uniform.
T3  `nonce_uniform`           Composition: H(d ⊕ h) is uniform for fixed d (uniform h, H).
T4  `table_pair_uniform`      Pairwise independence of H at distinct points.
T5  `nonce_indep_secret`      With d uniform too, the nonce is independent of the secret.
T6  `fixed_mask_uniform`       BIP-340's "security does not depend on the RNG quality":
                               even a constant mask gives a uniform nonce in the ROM.
-/
import Mathlib.Data.FinEnum
import Neo.Nonce
import Neo.Probability

namespace Neo

open scoped Classical

variable {w : ℕ}

/-! ### XOR helpers -/

theorem xor_cancel_left' {w : ℕ} (a b : Word w) : a ^^^ (a ^^^ b) = b := by
  rw [← BitVec.xor_assoc, BitVec.xor_self, BitVec.zero_xor]

theorem xor_cancel_right' {w : ℕ} (b a : Word w) : b ^^^ a ^^^ a = b := by
  rw [BitVec.xor_assoc, BitVec.xor_self, BitVec.xor_zero]

/-! ### T1 — one-time pad -/

/-- XOR with a fixed word is an involution, hence a bijection. -/
def xorEquiv (d : Word w) : Word w ≃ Word w :=
  ⟨fun a => d ^^^ a, fun a => d ^^^ a, fun a => xor_cancel_left' _ _, fun a => xor_cancel_left' _ _⟩

/-- **T1.** For a uniform mask, `d ⊕ h` is uniform; the law is the same for every `d`. -/
theorem mask_uniform (d : Word w) : Uniform (fun h : Word w => mask d h) :=
  uniform_of_equiv (xorEquiv d)

/-! ### T2 — evaluating a uniform random table -/

/-- Fibers of `H ↦ H x` all have the same size: XOR with `y' ⊕ y` at `x` is an involution
that maps the fiber of `y` onto the fiber of `y'`. -/
theorem table_eval_fibers {m n : ℕ} (x : Word m) (y y' : Word n) :
    (fibers (fun H : Word m → Word n => H x) y).card
      = (fibers (fun H : Word m → Word n => H x) y').card := by
  refine Finset.card_bij (fun H _ => fun z => if z = x then y' ^^^ y ^^^ H x else H z)
    (fun H hH => ?_) (fun H _ H' _ h => ?_) (fun H' hH' => ?_)
  · rw [mem_fibers]
    show (if x = x then y' ^^^ y ^^^ H x else H x) = y'
    rw [if_pos rfl, (mem_fibers _ _ _).mp hH, xor_cancel_right']
  · funext z
    have hz : (if z = x then y' ^^^ y ^^^ H x else H z)
        = (if z = x then y' ^^^ y ^^^ H' x else H' z) := congrFun h z
    by_cases hzx : z = x
    · rw [hzx] at hz ⊢
      rw [if_pos rfl, if_pos rfl] at hz
      exact (xorEquiv (y' ^^^ y)).injective hz
    · rw [if_neg hzx, if_neg hzx] at hz
      exact hz
  · refine ⟨fun z => if z = x then y ^^^ y' ^^^ H' x else H' z, ?_, ?_⟩
    · rw [mem_fibers]
      show (if x = x then y ^^^ y' ^^^ H' x else H' x) = y
      rw [if_pos rfl, (mem_fibers _ _ _).mp hH', xor_cancel_right']
    · funext z
      by_cases hzx : z = x
      · rw [hzx]
        dsimp only
        rw [if_pos rfl, if_pos rfl, (mem_fibers _ _ _).mp hH', xor_cancel_right',
          xor_cancel_right']
      · simp only [if_neg hzx]

/-- **T2.** A uniformly random table evaluated at any fixed point is uniform. -/
theorem table_eval_uniform {m n : ℕ} (x : Word m) : Uniform (fun H : Word m → Word n => H x) :=
  uniform_of_fibers_eq _ (fun y y' => table_eval_fibers x y y')

/-! ### T3 — composition of mask and oracle -/

/-- Shifting a table: `H ↦ H(· ⊕ (a ⊕ x₀))` turns the diagonal evaluation at `a` into `H x₀`. -/
def shiftTable (a x₀ : Word w) : Table w → Table w := fun H z => H (z ^^^ (a ^^^ x₀))

/-- The involution `(a, H) ↦ (a, H(· ⊕ (a ⊕ x₀)))` on the mask space. -/
def diagEquiv (x₀ : Word w) : MaskSpace w ≃ MaskSpace w where
  toFun p := (p.1, shiftTable p.1 x₀ p.2)
  invFun p := (p.1, shiftTable p.1 x₀ p.2)
  left_inv p := by
    obtain ⟨p1, p2⟩ := p
    exact Prod.ext rfl (funext fun z => by simp [shiftTable, xor_cancel_right'])
  right_inv p := by
    obtain ⟨p1, p2⟩ := p
    exact Prod.ext rfl (funext fun z => by simp [shiftTable, xor_cancel_right'])

/-- Diagonal evaluation `(a, H) ↦ H a` on the product space is uniform: compose the uniform
evaluation `H ↦ H 0` with the involution `diagEquiv 0`. -/
theorem diagonal_uniform : Uniform (fun p : Word w × Table w => p.2 p.1) :=
  Uniform.congr (fun _ => by simp [diagEquiv, shiftTable])
    (Uniform.comp_equiv (X := fun p : Word w × Table w => p.2 0) (diagEquiv (w := w) 0)
      (Uniform.fst_prod (table_eval_uniform 0)))

/-- Translation of the mask by `d`: `(a, H) ↦ (d ⊕ a, H)`. -/
def maskTranslate (d : Word w) : MaskSpace w ≃ MaskSpace w where
  toFun p := (d ^^^ p.1, p.2)
  invFun p := (d ^^^ p.1, p.2)
  left_inv p := by
    obtain ⟨p1, p2⟩ := p
    exact Prod.ext (xor_cancel_left' _ _) rfl
  right_inv p := by
    obtain ⟨p1, p2⟩ := p
    exact Prod.ext (xor_cancel_left' _ _) rfl

/-- **T3.** For a fixed secret `d`, with mask and table uniform and independent, the nonce
`H(d ⊕ h)` is uniform. -/
theorem nonce_uniform (d : Word w) : Uniform (maskVar d) :=
  Uniform.congr (fun _ => rfl)
    (Uniform.comp_equiv (X := fun q : MaskSpace w => q.2 q.1) (maskTranslate d) diagonal_uniform)

/-! ### T4 — pairwise independence at distinct inputs -/

theorem table_pair_fibers {m n : ℕ} {x x' : Word m} (hne : x ≠ x') (y y' : Word n × Word n) :
    (fibers (fun H : Word m → Word n => (H x, H x')) y).card
      = (fibers (fun H : Word m → Word n => (H x, H x')) y').card := by
  obtain ⟨u, v⟩ := y
  obtain ⟨u', v'⟩ := y'
  refine Finset.card_bij
    (fun H _ => fun z => if z = x then u' ^^^ u ^^^ H x
      else if z = x' then v' ^^^ v ^^^ H x' else H z)
    (fun H hH => ?_) (fun H _ H'' _ h => ?_) (fun H'' hH'' => ?_)
  · rw [mem_fibers] at hH ⊢
    obtain ⟨h1, h2⟩ := Prod.ext_iff.mp hH
    dsimp only at h1 h2 ⊢
    simp only [if_true, if_neg hne.symm, h1, h2, xor_cancel_right']
  · funext z
    have hz : (if z = x then u' ^^^ u ^^^ H x else if z = x' then v' ^^^ v ^^^ H x' else H z)
        = (if z = x then u' ^^^ u ^^^ H'' x else if z = x' then v' ^^^ v ^^^ H'' x' else H'' z) :=
      congrFun h z
    by_cases hzx : z = x
    · rw [hzx] at hz ⊢
      simp only [if_pos rfl] at hz
      exact (xorEquiv (u' ^^^ u)).injective hz
    · by_cases hzx' : z = x'
      · rw [hzx'] at hz ⊢
        simp only [if_neg hne.symm, if_pos rfl] at hz
        exact (xorEquiv (v' ^^^ v)).injective hz
      · simp only [if_neg hzx, if_neg hzx'] at hz
        exact hz
  · refine ⟨fun z => if z = x then u ^^^ u' ^^^ H'' x
      else if z = x' then v ^^^ v' ^^^ H'' x' else H'' z, ?_, ?_⟩
    · rw [mem_fibers] at hH'' ⊢
      obtain ⟨h1, h2⟩ := Prod.ext_iff.mp hH''
      dsimp only at h1 h2 ⊢
      simp only [if_true, if_neg hne.symm, h1, h2, xor_cancel_right']
    · funext z
      obtain ⟨h1, h2⟩ := Prod.ext_iff.mp ((mem_fibers _ _ _).mp hH'')
      dsimp only at h1 h2
      by_cases hzx : z = x
      · rw [hzx]
        dsimp only
        simp only [if_true, if_neg hne, h1, xor_cancel_right']
      · by_cases hzx' : z = x'
        · rw [hzx']
          dsimp only
          simp only [if_true, if_neg hne.symm, h2, xor_cancel_right']
        · dsimp only
          simp only [if_neg hzx, if_neg hzx']

/-- **T4.** At two distinct points, a uniform random table gives independent uniform words. -/
theorem table_pair_uniform {m n : ℕ} {x x' : Word m} (hne : x ≠ x') :
    Uniform (fun H : Word m → Word n => (H x, H x')) :=
  uniform_of_fibers_eq _ (table_pair_fibers hne)

/-- **T4'.** Consequently, for two distinct masks the two nonces are independent and each is
uniform, so the collision probability is exactly `1 / |Word w|`. -/
theorem nonce_pair_indep {d : Word w} {h h' : Word w} (hne : h ≠ h') (y y' : Word w) :
    P (fun H : Table w => nonce H d h = y ∧ nonce H d h' = y')
      = P (fun H : Table w => nonce H d h = y) * P (fun H : Table w => nonce H d h' = y') := by
  have hx : d ^^^ h ≠ d ^^^ h' := by simpa using hne
  have hu := table_pair_uniform (x := d ^^^ h) (x' := d ^^^ h') hx (y, y')
  have e1 : P (fun H : Table w => nonce H d h = y ∧ nonce H d h' = y')
      = P (fun H : Table w => (H (d ^^^ h), H (d ^^^ h')) = (y, y')) :=
    P_congr (fun H => by simp [nonce, mask, Prod.mk.injEq])
  have e2 : P (fun H : Table w => nonce H d h = y) = P (fun H : Table w => H (d ^^^ h) = y) :=
    P_congr (fun H => by simp [nonce, mask])
  have e2' : P (fun H : Table w => nonce H d h' = y') = P (fun H : Table w => H (d ^^^ h') = y') :=
    P_congr (fun H => by simp [nonce, mask])
  rw [e1, hu, e2, e2', table_eval_uniform _ y, table_eval_uniform _ y', Fintype.card_prod]
  rw [one_div_mul_one_div]; push_cast; rfl

/-! ### T5 — independence from the secret -/

/-- The involution `(d, (a, H)) ↦ (d, (d ⊕ a, H))` on the key space. -/
def keyPerm : KeySpace w ≃ KeySpace w where
  toFun p := (p.1, (p.1 ^^^ p.2.1, p.2.2))
  invFun p := (p.1, (p.1 ^^^ p.2.1, p.2.2))
  left_inv p := by
    obtain ⟨d, a, H⟩ := p
    exact Prod.ext rfl (Prod.ext (xor_cancel_left' _ _) rfl)
  right_inv p := by
    obtain ⟨d, a, H⟩ := p
    exact Prod.ext rfl (Prod.ext (xor_cancel_left' _ _) rfl)

/-- `nonceVar` on `KeySpace = secret × MaskSpace` is uniform. -/
theorem nonceVar_uniform : Uniform (nonceVar : KeySpace w → Word w) :=
  Uniform.congr (fun _ => rfl)
    (Uniform.comp_equiv (X := fun p : KeySpace w => p.2.2 p.2.1) (keyPerm (w := w))
      (Uniform.fst_prod (γ := Word w) diagonal_uniform))

/-- The first component of a product is uniform. -/
theorem Uniform.fst_prod' {α β : Type*} [Fintype α] [Nonempty α] [Fintype β] [Nonempty β] :
    Uniform (fun p : α × β => p.1) := by
  rw [uniform_iff_fibers]
  intro a
  have hf : (fibers (fun p : α × β => p.1) a).card = Fintype.card β := by
    have hf0 : (fibers (fun p : α × β => p.1) a).card
        = (({a} : Finset α) ×ˢ (Finset.univ : Finset β)).card := by
      refine Finset.card_bij (fun p _ => p) (fun p hp => ?_) (fun p _ q _ h => h) (fun b hb => ?_)
      · exact Finset.mem_product.mpr
          ⟨Finset.mem_singleton.mpr ((mem_fibers _ _ _).mp hp), Finset.mem_univ _⟩
      · exact ⟨b, (mem_fibers _ _ _).mpr (Finset.mem_singleton.mp (Finset.mem_product.mp hb).1), rfl⟩
    rw [hf0, Finset.card_product, Finset.card_singleton, Finset.card_univ, one_mul]
  rw [hf, Fintype.card_prod, Nat.mul_comm]

/-- **T5.** With a uniform independent secret, the nonce is independent of the secret. -/
theorem nonce_indep_secret (w : ℕ) : Indep (nonceVar (w := w)) (secretVar (w := w)) := by
  have hsec : Uniform (secretVar (w := w)) :=
    Uniform.congr (X := fun p : KeySpace w => p.1) (Y := secretVar (w := w)) (fun _ => rfl)
      (Uniform.fst_prod' (α := Word w) (β := MaskSpace w))
  unfold Indep
  intro y d₀
  have e1 : P (fun p : KeySpace w => nonceVar p = y ∧ secretVar p = d₀)
      = P (fun p : KeySpace w => nonce p.2.2 d₀ p.2.1 = y ∧ p.1 = d₀) :=
    P_congr (fun p => by
      constructor
      · rintro ⟨h1, h2⟩
        have h1' : nonce p.2.2 p.1 p.2.1 = y := h1
        have h2' : p.1 = d₀ := h2
        rw [h2'] at h1'
        exact ⟨h1', h2'⟩
      · rintro ⟨h1, h2⟩
        have h1' : nonce p.2.2 p.1 p.2.1 = y := by rw [h2]; exact h1
        exact ⟨h1', h2⟩)
  have hX : P (fun q : MaskSpace w => nonce q.2 d₀ q.1 = y) = 1 / Fintype.card (Word w) :=
    nonce_uniform d₀ y
  rw [e1, P_prod_fst (X := fun q : MaskSpace w => nonce q.2 d₀ q.1) (y := y) (c := d₀),
    hX, nonceVar_uniform y, hsec d₀]

/-! ### T6 — constant mask (deterministic nonces) -/

/-- **T6.** For a *constant* mask `h₀` the nonce `H(d ⊕ h₀)` is still uniform in the ROM;
this is the formal content of BIP-340's remark that the normal security properties do not
depend on the quality of the signing-time randomness. -/
theorem fixed_mask_uniform (d h₀ : Word w) : Uniform (fun H : Table w => nonce H d h₀) :=
  table_eval_uniform (d ^^^ h₀)

end Neo
