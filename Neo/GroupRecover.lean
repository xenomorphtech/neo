/-
# Group-visible nonce relations and key recovery (`direction4.md` §1)
-/
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Ring
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.LinearCombination
import Mathlib.Algebra.Module.LinearMap.Basic

/-!
Two Schnorr signatures under one key `d` (BIP-340: `s = k + e·d` over `ℤ/nℤ`, `n` the secp256k1
group order).  The attacker sees `R = k·G`, `s`, `e`; never `k`.  The scalar multiplication is
injective on `ℤ/nℤ`, so a relation among the nonces is *publicly checkable* exactly when it is an
identity of the group images.  Each of the three group-visible relations below then determines `d`
by linear algebra.  Conversely the transcript alone never pins `d` down: a relation is necessary.

Everything is stated over an arbitrary field `F` (take `F = ZMod n` for prime `n`).
-/

namespace Neo
namespace GroupRecover

/-- **Transcript alone never pins the key.**  For *every* candidate `d'` there are nonces that make
the two-equation transcript true.  A candidate can only be singled out by an extra equation, i.e. by
a relation between the two nonces. -/
theorem transcript_alone_never_pins {F : Type*} [Field F] (ei ej si sj d' : F) :
    ∃ k'i k'j, si = k'i + ei * d' ∧ sj = k'j + ej * d' :=
  ⟨si - ei * d', sj - ej * d', by ring, by ring⟩

/-- **(i) Reuse.**  Same nonce, distinct challenges. -/
theorem reuse_recover {F : Type*} [Field F] {k d ei ej si sj : F}
    (hsi : si = k + ei * d) (hsj : sj = k + ej * d) (h : ei ≠ ej) :
    (sj - si) / (ej - ei) = d := by
  have hne : ej - ei ≠ 0 := sub_ne_zero.mpr (Ne.symm h)
  field_simp
  linear_combination hsj - hsi

/-- **(iii) Affine.**  `k_j = α·k_i + β` (e.g. `R_j = α·R_i + β·G` observed), `α·e_i ≠ e_j`. -/
theorem affine_recover {F : Type*} [Field F] {ki kj d ei ej si sj α β : F}
    (hsi : si = ki + ei * d) (hsj : sj = kj + ej * d) (hrel : kj = α * ki + β)
    (h : α * ei - ej ≠ 0) :
    (α * si - sj + β) / (α * ei - ej) = d := by
  have hne : α * ei - ej ≠ 0 := h
  field_simp
  linear_combination α • hsi - hsj - hrel

/-- **(ii) Constant difference on two pairs.**  `k_j − k_i = c` with the *same unknown* `c` on two
pairs.  Eliminating `c` gives `d`; the hypothesis is that the two difference-challenges differ. -/
theorem const_diff_recover {F : Type*} [Field F]
    {ki1 kj1 ki2 kj2 c d ei1 ej1 ei2 ej2 si1 sj1 si2 sj2 : F}
    (h1i : si1 = ki1 + ei1 * d) (h1j : sj1 = kj1 + ej1 * d) (hc1 : kj1 - ki1 = c)
    (h2i : si2 = ki2 + ei2 * d) (h2j : sj2 = kj2 + ej2 * d) (hc2 : kj2 - ki2 = c)
    (h : (ej1 - ei1) - (ej2 - ei2) ≠ 0) :
    ((sj1 - si1) - (sj2 - si2)) / ((ej1 - ei1) - (ej2 - ei2)) = d := by
  have hne : (ej1 - ei1) - (ej2 - ei2) ≠ 0 := h
  field_simp
  linear_combination h1j - h1i - h2j + h2i + hc1 - hc2

/-- The two-pair constant-difference system pins *both* unknowns: if `(c, d)` and `(c', d')` explain
the same two signed differences, they coincide. -/
theorem const_diff_unique {F : Type*} [Field F] {A1 A2 D1 D2 c c' d d' : F}
    (h1 : A1 = c + D1 * d) (h2 : A2 = c + D2 * d) (h1' : A1 = c' + D1 * d') (h2' : A2 = c' + D2 * d')
    (h : D1 ≠ D2) : c = c' ∧ d = d' := by
  have hne : D1 - D2 ≠ 0 := sub_ne_zero.mpr h
  have hd : D1 * d - D1 * d' = D2 * d - D2 * d' := by linear_combination h2 - h1 + h1' - h2'
  have hsub : (D1 - D2) * (d - d') = 0 := by linear_combination hd
  rcases mul_eq_zero.mp hsub with h0 | h0
  · exact absurd h0 hne
  have hd' : d = d' := sub_eq_zero.mp h0
  refine ⟨?_, hd'⟩
  rw [← hd'] at h1'
  linear_combination h1' - h1

/-- **Group visibility.**  For an injective `F`-linear map `φ` (the scalar-multiplication map
`k ↦ k·G` of a prime-order cyclic group, which is `F = ZMod n`-linear), an affine relation of the
images is *equivalent* to the affine relation of the scalars: the attacker can check (iii) without
knowing any nonce. -/
theorem group_visible_iff {F M : Type*} [Field F] [AddCommGroup M] [Module F M]
    (φ : F →ₗ[F] M) (hφ : Function.Injective φ) (ki kj α β : F) :
    φ kj = α • φ ki + φ β ↔ kj = α * ki + β := by
  have hmap : φ (α * ki + β) = α • φ ki + φ β := by
    show φ (α • ki + β) = _
    rw [map_add, map_smul]
  rw [← hmap, hφ.eq_iff, eq_comm]

end GroupRecover
end Neo
