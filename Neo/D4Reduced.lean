/-
D4 — the non-ROM counterpart of `related_key_nonce_indep` (Neo/D4Tweak.lean).

In the random-oracle model two nonces with the same mask and different secrets are independent
(`Neo.related_key_nonce_indep`, for every public-key map `f`).  In the real construction the second
hash is Merkle–Damgård over the SHA-256 compression, and the compression reads the sixteen block
words one per round: word `i` of the block is first used at round `i`.  Hence a reduced-round
compression with `R ≤ i` rounds does not depend on block word `i` at all, and two secrets whose
masked values agree on words `0 … R−1` produce *identical* nonces — the exact opposite of
independence.  `experiments/d4/reduced_round_study.py` measures this (identical nonces for every
pair for R ≤ 7 when the tweak difference lives in word 7); this file proves it for the concrete
SHA-256 round function and draws the signature-side consequence.

Contents
  * `sha256Round`, `schedule`, `compressR`   the real SHA-256 step, message schedule and an R-round
                                             compression on `BitVec 32` words (computable; the
                                             64-round version is the standard compression)
  * `compressR_congr_prefix`                 R ≤ 16 and blocks agreeing on words < R ⇒ equal outputs
  * `nonceR_eq_of_prefix`                    the two-block nonce hash (tag state fixed, block 1 =
                                             t ‖ P, block 2 = padded message) is equal for two
                                             masked secrets agreeing on words < R (R ≤ 16)
  * `tweak_nonce_eq_word7`                   corollary: difference confined to word 7, R ≤ 7, same
                                             public key ⇒ identical nonces
  * `two_sig_recover`                        with k = k' the two signature equations give
                                             d = (s' − s − e'·δ)/(e' − e) in any field (e ≠ e')

Nothing here is probabilistic; the statements are exact identities of the reduced-round function.
-/
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Ring
import Mathlib.Tactic.NormNum
import Mathlib.Data.Fin.VecNotation

namespace Neo
namespace Reduced

/-- 32-bit word. -/
abbrev W32 := BitVec 32
/-- Compression state (a, b, c, d, e, f, g, h). -/
abbrev State := Fin 8 → W32
/-- A 512-bit block as sixteen words. -/
abbrev Block := Fin 16 → W32

/-- SHA-256 round constants K₀ … K₆₃. -/
def K : Fin 64 → W32 := fun t => ([
  0x428A2F98, 0x71374491, 0xB5C0FBCF, 0xE9B5DBA5, 0x3956C25B, 0x59F111F1, 0x923F82A4, 0xAB1C5ED5,
  0xD807AA98, 0x12835B01, 0x243185BE, 0x550C7DC3, 0x72BE5D74, 0x80DEB1FE, 0x9BDC06A7, 0xC19BF174,
  0xE49B69C1, 0xEFBE4786, 0x0FC19DC6, 0x240CA1CC, 0x2DE92C6F, 0x4A7484AA, 0x5CB0A9DC, 0x76F988DA,
  0x983E5152, 0xA831C66D, 0xB00327C8, 0xBF597FC7, 0xC6E00BF3, 0xD5A79147, 0x06CA6351, 0x14292967,
  0x27B70A85, 0x2E1B2138, 0x4D2C6DFC, 0x53380D13, 0x650A7354, 0x766A0ABB, 0x81C2C92E, 0x92722C85,
  0xA2BFE8A1, 0xA81A664B, 0xC24B8B70, 0xC76C51A3, 0xD192E819, 0xD6990624, 0xF40E3585, 0x106AA070,
  0x19A4C116, 0x1E376C08, 0x2748774C, 0x34B0BCB5, 0x391C0CB3, 0x4ED8AA4A, 0x5B9CCA4F, 0x682E6FF3,
  0x748F82EE, 0x78A5636F, 0x84C87814, 0x8CC70208, 0x90BEFFFA, 0xA4506CEB, 0xBEF9A3F7, 0xC67178F2] :
  List W32).getD t.val 0

def Ch (e f g : W32) : W32 := (e &&& f) ^^^ (~~~e &&& g)
def Maj (a b c : W32) : W32 := (a &&& b) ^^^ (a &&& c) ^^^ (b &&& c)
def bigSigma0 (a : W32) : W32 := a.rotateRight 2 ^^^ a.rotateRight 13 ^^^ a.rotateRight 22
def bigSigma1 (e : W32) : W32 := e.rotateRight 6 ^^^ e.rotateRight 11 ^^^ e.rotateRight 25
def σ0 (x : W32) : W32 := x.rotateRight 7 ^^^ x.rotateRight 18 ^^^ (x >>> 3)
def σ1 (x : W32) : W32 := x.rotateRight 17 ^^^ x.rotateRight 19 ^^^ (x >>> 10)

/-- One SHA-256 round with round constant `k` and message word `w`. -/
def sha256Round (s : State) (k w : W32) : State :=
  let a := s 0
  let b := s 1
  let c := s 2
  let d := s 3
  let e := s 4
  let f := s 5
  let g := s 6
  let h := s 7
  let T1 := h + bigSigma1 e + Ch e f g + k + w
  let T2 := bigSigma0 a + Maj a b c
  ![T1 + T2, a, b, c, d + T1, e, f, g]

/-- Expanded message schedule `W_t`, `t < 64`: the block words for `t < 16`, the σ-recurrence after. -/
def schedule (B : Block) : ℕ → W32
  | t => if h : t < 16 then B ⟨t, h⟩
         else if t < 64 then
           σ1 (schedule B (t - 2)) + schedule B (t - 7) + σ0 (schedule B (t - 15)) + schedule B (t - 16)
         else 0

/-- The first `R` rounds applied to a state (no feed-forward). -/
def rounds (s : State) (B : Block) (R : ℕ) : State :=
  (List.range R).foldl (fun st t => sha256Round st (K ⟨t % 64, Nat.mod_lt _ (by norm_num)⟩) (schedule B t)) s

/-- R-round Davies–Meyer compression: rounds then feed-forward. `compressR s B 64` is SHA-256's. -/
def compressR (s : State) (B : Block) (R : ℕ) : State :=
  fun i => rounds s B R i + s i

/-- Schedule words below 16 are the block words. -/
theorem schedule_lt (B : Block) {t : ℕ} (ht : t < 16) : schedule B t = B ⟨t, ht⟩ := by
  rw [schedule]; simp [ht]

/-- **Prefix dependence.** For `R ≤ 16`, the first `R` rounds read only block words `0 … R−1`. -/
theorem rounds_congr_prefix (s : State) {B B' : Block} {R : ℕ} (hR : R ≤ 16)
    (hBB : ∀ i : Fin 16, i.val < R → B i = B' i) : rounds s B R = rounds s B' R := by
  unfold rounds
  induction R with
  | zero => rfl
  | succ n ih =>
    rw [List.range_succ, List.foldl_append, List.foldl_append]
    have hn : n ≤ 16 := Nat.le_of_succ_le hR
    have hBB' : ∀ i : Fin 16, i.val < n → B i = B' i := fun i hi => hBB i (Nat.lt_succ_of_lt hi)
    rw [ih hn hBB']
    simp only [List.foldl_cons, List.foldl_nil]
    have hlt : n < 16 := hR
    rw [schedule_lt B hlt, schedule_lt B' hlt, hBB ⟨n, hlt⟩ (Nat.lt_succ_self n)]

theorem compressR_congr_prefix (s : State) {B B' : Block} {R : ℕ} (hR : R ≤ 16)
    (hBB : ∀ i : Fin 16, i.val < R → B i = B' i) : compressR s B R = compressR s B' R := by
  unfold compressR; rw [rounds_congr_prefix s hR hBB]

/-- The masked secret and the public key as eight words each. -/
abbrev Words8 := Fin 8 → W32

/-- Block 1 of the nonce hash: `t ‖ P`. -/
def block1 (t P : Words8) : Block := fun i =>
  if h : i.val < 8 then t ⟨i.val, h⟩ else P ⟨i.val - 8, by omega⟩

/-- The R-round nonce hash restricted to `|m| = 32` bytes: tag state `S1` (public constant), block 1
`t ‖ P`, block 2 the padded message `M` (a full block). -/
def nonceR (S1 : State) (t P : Words8) (M : Block) (R : ℕ) : State :=
  compressR (compressR S1 (block1 t P) R) M R

/-- **Real-construction counterpart of `related_key_nonce_indep`.** If two masked secrets agree on
words `0 … R−1` (`R ≤ 8`), the R-round nonces are identical for every tag state, public key and message. -/
theorem nonceR_eq_of_prefix (S1 : State) {t t' : Words8} (P : Words8) (M : Block) {R : ℕ}
    (hR : R ≤ 8) (ht : ∀ i : Fin 8, i.val < R → t i = t' i) :
    nonceR S1 t P M R = nonceR S1 t' P M R := by
  unfold nonceR
  have hB : ∀ i : Fin 16, i.val < R → block1 t P i = block1 t' P i := by
    intro i hi
    have h8 : i.val < 8 := lt_of_lt_of_le hi hR
    simp only [block1, dif_pos h8]
    exact ht ⟨i.val, h8⟩ hi
  rw [compressR_congr_prefix S1 (le_trans hR (by norm_num)) hB]

/-- The tweak corollary: if the XOR difference of the two masked secrets is confined to word 7
(the least significant word, big-endian), then for `R ≤ 7` the nonces coincide. -/
theorem tweak_nonce_eq_word7 (S1 : State) {t t' : Words8} (P : Words8) (M : Block) {R : ℕ}
    (hR : R ≤ 7) (hdiff : ∀ i : Fin 8, i.val < 7 → t i ^^^ t' i = 0#32) :
    nonceR S1 t P M R = nonceR S1 t' P M R := by
  refine nonceR_eq_of_prefix S1 P M (le_trans hR (by norm_num)) (fun i hi => ?_)
  exact BitVec.xor_eq_zero_iff.mp (hdiff i (lt_of_lt_of_le hi hR))

/-- The public key changing with the secret does not matter for `R ≤ 8`: block words `8 … 15`
are unread, so even `P ≠ P'` gives identical nonces. -/
theorem nonceR_eq_of_prefix_anyP (S1 : State) {t t' P P' : Words8} (M : Block) {R : ℕ}
    (hR : R ≤ 8) (ht : ∀ i : Fin 8, i.val < R → t i = t' i) :
    nonceR S1 t P M R = nonceR S1 t' P' M R := by
  unfold nonceR
  have hB : ∀ i : Fin 16, i.val < R → block1 t P i = block1 t' P' i := by
    intro i hi
    have h8 : i.val < 8 := lt_of_lt_of_le hi hR
    simp only [block1, dif_pos h8]
    exact ht ⟨i.val, h8⟩ hi
  rw [compressR_congr_prefix S1 (le_trans hR (by norm_num)) hB]

/-- **Signature-side consequence.** Two Schnorr signatures `s = k + e·d`, `s' = k + e'·(d + δ)` with
the *same* nonce scalar `k` and `e ≠ e'` reveal the secret: `d = (s' − s − e'·δ) / (e' − e)`.
Stated over any field (ℤ/nℤ for prime `n` in BIP-340). -/
theorem two_sig_recover {F : Type*} [Field F] (k d δ e e' : F) (he : e ≠ e') :
    ((k + e' * (d + δ)) - (k + e * d) - e' * δ) / (e' - e) = d := by
  have hne : e' - e ≠ 0 := sub_ne_zero.mpr (Ne.symm he)
  field_simp
  ring

/-! ### Evaluable form

`State` is a function type, and the Lean compiler eta-expands every definition of function type to full
arity.  Consequently `#eval (rounds s B R) i` recomputes the `let`-bound round values on every index lookup
and every lookup into the previous state does the same: the cost grows ≈ 8× per additional round (measured:
0.04 s at R = 3, 12 s at R = 6, 98 s at R = 7 — hence ≈ 10^10 s at R = 16), and `R = 16` does not finish.
The theorems above are unaffected (they never evaluate), but to *check* that the definitions are SHA-256
we need a version whose state is data.  `roundsL` keeps the state as a `List W32`; `compressL_eq` proves it
equals `compressR`, so evaluating `compressL` evaluates the module's compression.  Checked against
`experiments/sha256_rounds.py` on the "abc" block at R = 7 and R = 16 (`experiments/d4/lean_sanity.lean`). -/

/-- A list of eight words read as a state. -/
def toFun (l : List W32) : State := fun i => l.getD i.val 0

/-- One round with the resulting state materialised. -/
def stepL (l : List W32) (k w : W32) : List W32 := List.ofFn (sha256Round (toFun l) k w)

/-- `rounds` with a list-valued state (evaluable in linear time). -/
def roundsL (l : List W32) (B : Block) (R : ℕ) : List W32 :=
  (List.range R).foldl (fun l t => stepL l (K ⟨t % 64, Nat.mod_lt _ (by norm_num)⟩) (schedule B t)) l

/-- `compressR` with a list-valued result. -/
def compressL (s : State) (B : Block) (R : ℕ) : List W32 :=
  List.ofFn fun i => toFun (roundsL (List.ofFn s) B R) i + s i

theorem toFun_ofFn (f : State) : toFun (List.ofFn f) = f := by
  funext i
  simp only [toFun, List.getD_eq_getElem?_getD, List.getElem?_ofFn, dif_pos i.isLt, Option.getD_some]

theorem roundsL_eq (s : State) (B : Block) (R : ℕ) :
    toFun (roundsL (List.ofFn s) B R) = rounds s B R := by
  unfold roundsL rounds
  induction R with
  | zero => simp only [List.range_zero, List.foldl_nil]; exact toFun_ofFn s
  | succ n ih =>
    rw [List.range_succ, List.foldl_append, List.foldl_append]
    simp only [List.foldl_cons, List.foldl_nil]
    rw [← ih, stepL, toFun_ofFn]

/-- The evaluable form is the module's compression. -/
theorem compressL_eq (s : State) (B : Block) (R : ℕ) :
    toFun (compressL s B R) = compressR s B R := by
  funext i; simp only [compressL, compressR, toFun_ofFn, roundsL_eq]

end Reduced
end Neo
