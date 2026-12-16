/-
D4 — the faithful block: the public key is a function of the secret.

`Neo/Nonce.lean` fixes the public key `P` and models the second hash as a table on the masked
secret alone, `nonce H d h = H (d ⊕ h)`.  In BIP-340 the block is `t ‖ bytes(P) ‖ m` with
`P = x(d·G)`, so the secret enters the same compression twice: once XOR-masked (`d ⊕ h`) and once
through a public one-way map (`f d`).  Here the oracle is a table on pairs

    H : Word w × Word w' → Word w,        nonce' f H d h := H (d ⊕ h, f d),

with `f : Word w → Word w'` *arbitrary* unless a theorem says `Function.Injective f`.

Results (all exact over the counting measure of `Neo.Probability`, zero `sorry`):

  T1'  `mask_uniform'`            d ⊕ h uniform for fixed d                       — f not involved
  T2'  `table_eval_uniform'`      H x uniform for a fixed pair x                  — f not involved
  T3'  `nonce_uniform'`           H(d ⊕ h, f d) uniform for fixed d (h, H unif.)  — NO hypothesis on f
  T4'  `table_pair_uniform'`      (H x, H x') independent uniform for x ≠ x'      — f not involved
  T5'  `nonce_indep_secret'`      nonce independent of d (d, h, H unif. indep.)   — NO hypothesis on f
  T6'  `fixed_mask_uniform'`      constant mask still gives a uniform nonce       — NO hypothesis on f

Related keys (D4):  for d ≠ d' and the SAME mask h the two inputs `(d ⊕ h, f d)` and
`(d' ⊕ h, f d')` are distinct because the masked coordinate alone separates them
(`related_inputs_ne`, no hypothesis on f); hence in the table model the two nonces are
independent and uniform (`related_key_nonce_indep`), for additive tweaks d' = d + δ, δ ≠ 0
(`tweak_ne`, mod 2^w; `tweak_mod_ne`, mod n) and for the even-y negation d' = n − d
(`neg_mod_ne`).

Where injectivity of f DOES matter: two different secrets with *different* masks.  Without it,
`f d = f d'` and `h' = d' ⊕ d ⊕ h` make the two inputs identical and the two nonces equal for
every table (`cross_key_collision_of_not_injective`); with it the inputs are always distinct
(`inputs_ne_of_injective`).  This is the only place `f` injective is consumed, and it is the
model-level shadow of "two keys with the same x-only public key".
-/
import Neo.Rom

namespace Neo

open scoped Classical

variable {w w' : ℕ}

/-- The second hash restricted to one `m`-slice, as a table on (masked secret, public key). -/
abbrev Table2 (w w' : ℕ) := Word w × Word w' → Word w
/-- Sample space (mask, table). -/
abbrev MaskSpace2 (w w' : ℕ) := Word w × Table2 w w'
/-- Sample space (secret, (mask, table)). -/
abbrev KeySpace2 (w w' : ℕ) := Word w × MaskSpace2 w w'

/-- The nonce with the public key `f d` in the block: `H (d ⊕ h, f d)`. -/
def nonce' (f : Word w → Word w') (H : Table2 w w') (d h : Word w) : Word w := H (d ^^^ h, f d)

/-- Nonce as a random variable on `MaskSpace2` for a fixed secret `d`. -/
def maskVar' (f : Word w → Word w') (d : Word w) : MaskSpace2 w w' → Word w :=
  fun p => nonce' f p.2 d p.1

/-- Nonce as a random variable on `KeySpace2` (secret random too). -/
def nonceVar' (f : Word w → Word w') : KeySpace2 w w' → Word w :=
  fun p => nonce' f p.2.2 p.1 p.2.1

/-- The secret on `KeySpace2`. -/
def secretVar' : KeySpace2 w w' → Word w := fun p => p.1

/-- The phase-1 model is the special case of a constant public key. -/
theorem nonce'_const (c : Word w') (H : Table2 w w') (d h : Word w) :
    nonce' (fun _ => c) H d h = H (mask d h, c) := rfl

/-! ### T1' — one-time pad (unchanged: the mask coordinate does not see `f`) -/

/-- **T1'.** `d ⊕ h` is uniform for every fixed `d`. -/
theorem mask_uniform' (d : Word w) : Uniform (fun h : Word w => d ^^^ h) :=
  Uniform.congr (fun _ => rfl) (mask_uniform d)

/-! ### T2' — evaluating a uniform random table on an arbitrary finite domain -/

/-- Fibers of `H ↦ H x` all have the same size (general finite domain `α`). -/
theorem table_eval_fibers' {α : Type} [Fintype α] [DecidableEq α] (x : α) (y y' : Word w) :
    (fibers (fun H : α → Word w => H x) y).card
      = (fibers (fun H : α → Word w => H x) y').card := by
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

/-- **T2'.** A uniform random table on any finite domain, evaluated at a fixed point, is uniform. -/
theorem table_eval_uniform' {α : Type} [Fintype α] [DecidableEq α] (x : α) :
    Uniform (fun H : α → Word w => H x) :=
  uniform_of_fibers_eq _ (fun y y' => table_eval_fibers' x y y')

/-! ### T3' — composition, with the public-key coordinate fixed at `f d` -/

/-- Shift the masked coordinate of a pair-table. -/
def shiftTable2 (a x₀ : Word w) : Table2 w w' → Table2 w w' :=
  fun H z => H (z.1 ^^^ (a ^^^ x₀), z.2)

/-- The involution `(a, H) ↦ (a, H(· ⊕ (a ⊕ x₀), ·))` on `MaskSpace2`. -/
def diagEquiv2 (x₀ : Word w) : MaskSpace2 w w' ≃ MaskSpace2 w w' where
  toFun p := (p.1, shiftTable2 p.1 x₀ p.2)
  invFun p := (p.1, shiftTable2 p.1 x₀ p.2)
  left_inv p := by
    obtain ⟨p1, p2⟩ := p
    exact Prod.ext rfl (funext fun z => by simp [shiftTable2, xor_cancel_right'])
  right_inv p := by
    obtain ⟨p1, p2⟩ := p
    exact Prod.ext rfl (funext fun z => by simp [shiftTable2, xor_cancel_right'])

/-- Diagonal evaluation with the second coordinate held at any constant `c` is uniform. -/
theorem diagonal_uniform' (c : Word w') :
    Uniform (fun p : MaskSpace2 w w' => p.2 (p.1, c)) :=
  Uniform.congr (fun _ => by simp [diagEquiv2, shiftTable2])
    (Uniform.comp_equiv (X := fun p : MaskSpace2 w w' => p.2 (0, c)) (diagEquiv2 (w := w) 0)
      (Uniform.fst_prod (table_eval_uniform' ((0 : Word w), c))))

/-- Translation of the mask by `d` on `MaskSpace2`. -/
def maskTranslate2 (d : Word w) : MaskSpace2 w w' ≃ MaskSpace2 w w' where
  toFun p := (d ^^^ p.1, p.2)
  invFun p := (d ^^^ p.1, p.2)
  left_inv p := by
    obtain ⟨p1, p2⟩ := p
    exact Prod.ext (xor_cancel_left' _ _) rfl
  right_inv p := by
    obtain ⟨p1, p2⟩ := p
    exact Prod.ext (xor_cancel_left' _ _) rfl

/-- **T3'.** For a fixed secret `d`, with mask and table uniform and independent, the nonce
`H(d ⊕ h, f d)` is uniform.  No hypothesis on `f`: for fixed `d` the public key is a constant. -/
theorem nonce_uniform' (f : Word w → Word w') (d : Word w) : Uniform (maskVar' f d) :=
  Uniform.congr (fun _ => rfl)
    (Uniform.comp_equiv (X := fun q : MaskSpace2 w w' => q.2 (q.1, f d)) (maskTranslate2 d)
      (diagonal_uniform' (f d)))

/-! ### T4' — pairwise independence of a table at two distinct pairs -/

theorem table_pair_fibers' {α : Type} [Fintype α] [DecidableEq α] {x x' : α} (hne : x ≠ x')
    (y y' : Word w × Word w) :
    (fibers (fun H : α → Word w => (H x, H x')) y).card
      = (fibers (fun H : α → Word w => (H x, H x')) y').card := by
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

/-- **T4'.** At two distinct points a uniform random table gives independent uniform words. -/
theorem table_pair_uniform' {α : Type} [Fintype α] [DecidableEq α] {x x' : α} (hne : x ≠ x') :
    Uniform (fun H : α → Word w => (H x, H x')) :=
  uniform_of_fibers_eq _ (table_pair_fibers' hne)

/-! ### T5' — independence from the secret -/

/-- The involution `(d, (a, H)) ↦ (d, (d ⊕ a, H(·, · ⊕ f d)))` on the key space.  The second
shift moves the public-key coordinate `f d` to the constant `0`; it is a bijection on tables for
*any* `f` (it only uses XOR on `Word w'`), which is why T5' needs nothing about `f`. -/
def keyPerm2 (f : Word w → Word w') : KeySpace2 w w' ≃ KeySpace2 w w' where
  toFun p := (p.1, (p.1 ^^^ p.2.1, fun z => p.2.2 (z.1, z.2 ^^^ f p.1)))
  invFun p := (p.1, (p.1 ^^^ p.2.1, fun z => p.2.2 (z.1, z.2 ^^^ f p.1)))
  left_inv p := by
    obtain ⟨d, a, H⟩ := p
    exact Prod.ext rfl (Prod.ext (xor_cancel_left' _ _) (funext fun z => by
      simp [xor_cancel_right']))
  right_inv p := by
    obtain ⟨d, a, H⟩ := p
    exact Prod.ext rfl (Prod.ext (xor_cancel_left' _ _) (funext fun z => by
      simp [xor_cancel_right']))

/-- `nonceVar' f` is uniform on `KeySpace2`, for every `f`. -/
theorem nonceVar'_uniform (f : Word w → Word w') : Uniform (nonceVar' f) :=
  Uniform.congr (fun p => by simp [nonceVar', nonce', keyPerm2])
    (Uniform.comp_equiv (X := fun p : KeySpace2 w w' => p.2.2 (p.2.1, 0)) (keyPerm2 f)
      (Uniform.fst_prod (γ := Word w) (diagonal_uniform' (0 : Word w'))))

/-- **T5'.** With a uniform independent secret, the nonce `H(d ⊕ h, f d)` is independent of the
secret, for every `f` (injective or not). -/
theorem nonce_indep_secret' (f : Word w → Word w') :
    Indep (nonceVar' f) (secretVar' (w := w) (w' := w')) := by
  have hsec : Uniform (secretVar' (w := w) (w' := w')) :=
    Uniform.congr (X := fun p : KeySpace2 w w' => p.1) (Y := secretVar') (fun _ => rfl)
      (Uniform.fst_prod' (α := Word w) (β := MaskSpace2 w w'))
  unfold Indep
  intro y d₀
  have e1 : P (fun p : KeySpace2 w w' => nonceVar' f p = y ∧ secretVar' p = d₀)
      = P (fun p : KeySpace2 w w' => nonce' f p.2.2 d₀ p.2.1 = y ∧ p.1 = d₀) :=
    P_congr (fun p => by
      constructor
      · rintro ⟨h1, h2⟩
        have h1' : nonce' f p.2.2 p.1 p.2.1 = y := h1
        have h2' : p.1 = d₀ := h2
        rw [h2'] at h1'
        exact ⟨h1', h2'⟩
      · rintro ⟨h1, h2⟩
        have h1' : nonce' f p.2.2 p.1 p.2.1 = y := by rw [h2]; exact h1
        exact ⟨h1', h2⟩)
  have hX : P (fun q : MaskSpace2 w w' => nonce' f q.2 d₀ q.1 = y) = 1 / Fintype.card (Word w) :=
    nonce_uniform' f d₀ y
  rw [e1, P_prod_fst (X := fun q : MaskSpace2 w w' => nonce' f q.2 d₀ q.1) (y := y) (c := d₀),
    hX, nonceVar'_uniform f y, hsec d₀]

/-! ### T6' — constant mask -/

/-- **T6'.** A constant mask still gives a uniform nonce; no hypothesis on `f`. -/
theorem fixed_mask_uniform' (f : Word w → Word w') (d h₀ : Word w) :
    Uniform (fun H : Table2 w w' => nonce' f H d h₀) :=
  table_eval_uniform' (d ^^^ h₀, f d)

/-! ### Related keys: same mask, different secret -/

/-- Same mask, different secrets ⇒ different inputs, **for every `f`**: the masked coordinate
alone separates them. -/
theorem related_inputs_ne (f : Word w → Word w') {d d' : Word w} (hne : d ≠ d') (h : Word w) :
    (d ^^^ h, f d) ≠ (d' ^^^ h, f d') := by
  intro heq
  have h1 : d ^^^ h = d' ^^^ h := congrArg Prod.fst heq
  apply hne
  calc d = d ^^^ h ^^^ h := (xor_cancel_right' d h).symm
    _ = d' ^^^ h ^^^ h := by rw [h1]
    _ = d' := xor_cancel_right' d' h

/-- An additive tweak mod 2^w by `δ ≠ 0` changes the secret. -/
theorem tweak_ne (d : Word w) {δ : Word w} (hδ : δ ≠ 0) : d + δ ≠ d := by
  intro h
  apply hδ
  have h2 : d + δ = d + 0 := by simpa using h
  exact (BitVec.add_right_inj d).mp h2

/-- An additive tweak mod `n` by `0 < δ < n` changes the secret (`d < n`). -/
theorem tweak_mod_ne {n d δ : ℕ} (hd : d < n) (hδ0 : 0 < δ) (hδn : δ < n) :
    (d + δ) % n ≠ d := by
  intro h
  rcases Nat.lt_or_ge (d + δ) n with hlt | hge
  · rw [Nat.mod_eq_of_lt hlt] at h
    omega
  · rw [Nat.mod_eq_sub_mod hge, Nat.mod_eq_of_lt (by omega)] at h
    omega

/-- The even-y normalisation `d ↦ n − d` changes the secret when `n` is odd (secp256k1's `n` is). -/
theorem neg_mod_ne {n d : ℕ} (hn : n % 2 = 1) (hd : d < n) : n - d ≠ d := by
  omega

/-- **Related-key independence in the ROM.** For `d ≠ d'` and the *same* mask `h`, the two
nonces `H(d ⊕ h, f d)` and `H(d' ⊕ h, f d')` are independent (and each uniform by T6'); no
hypothesis on `f`.  This is the property the real compression function must live up to under
the low-weight XOR differences `(d+δ) ⊕ d` of `tweak_difference.py`. -/
theorem related_key_nonce_indep (f : Word w → Word w') {d d' : Word w} (hne : d ≠ d')
    (h : Word w) (y y' : Word w) :
    P (fun H : Table2 w w' => nonce' f H d h = y ∧ nonce' f H d' h = y')
      = P (fun H : Table2 w w' => nonce' f H d h = y)
        * P (fun H : Table2 w w' => nonce' f H d' h = y') := by
  have hx := related_inputs_ne f hne h
  have hu := table_pair_uniform' (w := w) hx (y, y')
  have e1 : P (fun H : Table2 w w' => nonce' f H d h = y ∧ nonce' f H d' h = y')
      = P (fun H : Table2 w w' => (H (d ^^^ h, f d), H (d' ^^^ h, f d')) = (y, y')) :=
    P_congr (fun H => by simp [nonce', Prod.mk.injEq])
  have e2 : P (fun H : Table2 w w' => nonce' f H d h = y)
      = P (fun H : Table2 w w' => H (d ^^^ h, f d) = y) := P_congr (fun H => by simp [nonce'])
  have e2' : P (fun H : Table2 w w' => nonce' f H d' h = y')
      = P (fun H : Table2 w w' => H (d' ^^^ h, f d') = y') := P_congr (fun H => by simp [nonce'])
  rw [e1, hu, e2, e2', table_eval_uniform' _ y, table_eval_uniform' _ y', Fintype.card_prod]
  rw [one_div_mul_one_div]; push_cast; rfl

/-- Additive tweak (mod 2^w) specialisation: nonces under `d` and `d + δ`, same mask, are
independent for `δ ≠ 0`. -/
theorem tweak_nonce_indep (f : Word w → Word w') (d : Word w) {δ : Word w} (hδ : δ ≠ 0)
    (h : Word w) (y y' : Word w) :
    P (fun H : Table2 w w' => nonce' f H d h = y ∧ nonce' f H (d + δ) h = y')
      = P (fun H : Table2 w w' => nonce' f H d h = y)
        * P (fun H : Table2 w w' => nonce' f H (d + δ) h = y') :=
  related_key_nonce_indep f (tweak_ne d hδ).symm h y y'

/-! ### Where injectivity of `f` is consumed -/

/-- With `f` injective, two different secrets give different inputs for **any** two masks. -/
theorem inputs_ne_of_injective {f : Word w → Word w'} (hf : Function.Injective f)
    {d d' : Word w} (hne : d ≠ d') (h h' : Word w) :
    (d ^^^ h, f d) ≠ (d' ^^^ h', f d') :=
  fun heq => hne (hf (congrArg Prod.snd heq))

/-- Without injectivity the statement above is false: if `f d = f d'` with `d ≠ d'`, the mask
`h' = d' ⊕ d ⊕ h` makes the two inputs identical, so the two keys share every nonce value
(cross-key nonce reuse) for every table `H`.  In BIP-340 terms: two secrets with the same x-only
public key — impossible for the real `f` on the normalised domain, which is exactly what
`Function.Injective f` encodes. -/
theorem cross_key_collision_of_not_injective (f : Word w → Word w') {d d' : Word w}
    (hf : f d = f d') (h : Word w) (H : Table2 w w') :
    nonce' f H d h = nonce' f H d' (d' ^^^ (d ^^^ h)) := by
  unfold nonce'
  rw [xor_cancel_left', hf]

/-- Cross-key, independent masks, injective `f`: the two nonces are independent in the ROM. -/
theorem cross_key_nonce_indep {f : Word w → Word w'} (hf : Function.Injective f)
    {d d' : Word w} (hne : d ≠ d') (h h' : Word w) (y y' : Word w) :
    P (fun H : Table2 w w' => nonce' f H d h = y ∧ nonce' f H d' h' = y')
      = P (fun H : Table2 w w' => nonce' f H d h = y)
        * P (fun H : Table2 w w' => nonce' f H d' h' = y') := by
  have hx := inputs_ne_of_injective hf hne h h'
  have hu := table_pair_uniform' (w := w) hx (y, y')
  have e1 : P (fun H : Table2 w w' => nonce' f H d h = y ∧ nonce' f H d' h' = y')
      = P (fun H : Table2 w w' => (H (d ^^^ h, f d), H (d' ^^^ h', f d')) = (y, y')) :=
    P_congr (fun H => by simp [nonce', Prod.mk.injEq])
  have e2 : P (fun H : Table2 w w' => nonce' f H d h = y)
      = P (fun H : Table2 w w' => H (d ^^^ h, f d) = y) := P_congr (fun H => by simp [nonce'])
  have e2' : P (fun H : Table2 w w' => nonce' f H d' h' = y')
      = P (fun H : Table2 w w' => H (d' ^^^ h', f d') = y') := P_congr (fun H => by simp [nonce'])
  rw [e1, hu, e2, e2', table_eval_uniform' _ y, table_eval_uniform' _ y', Fintype.card_prod]
  rw [one_div_mul_one_div]; push_cast; rfl

end Neo
