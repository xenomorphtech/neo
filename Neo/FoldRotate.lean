/-
G3.1 — the fold/rotation identity (`direction3.md` §0.2, `REPORT.md` §35).

For a `w`-bit word define `fold x = x.toNat % (2^w - 1)` (the end-around-carry map; it identifies the
double fibre `{0, 2^w - 1}`).  Rotating right by `r` is multiplication by `2^(w-r)` modulo `2^w - 1`:

    fold (x.rotateRight r) ≡ 2^(w-r) * fold x   [MOD 2^w - 1]

This is why the multiplicative characters of Z/(2^w - 1) diagonalise every rotation simultaneously,
and it is exact for every word including the double fibre.  Proof: `rotr x r = X / 2^r + (X % 2^r) * 2^(w-r)`
with `X = x.toNat`, and `2^(w-r) * X - rotr = (2^w - 1) * (X / 2^r)`.
-/
import Mathlib.Data.BitVec
import Mathlib.Tactic.Ring

namespace Neo

/-- **Fold/rotation identity.** For `r < w` (which forces `1 ≤ w`), `rotr` on `BitVec w` is
multiplication by `2^(w-r)` modulo `2^w - 1` after the fold. -/
theorem rotateRight_fold {w r : ℕ} (hr : r < w) (x : BitVec w) :
    (x.rotateRight r).toNat ≡ 2 ^ (w - r) * x.toNat [MOD 2 ^ w - 1] := by
  have hX : x.toNat < 2 ^ w := x.isLt
  have hpow : 2 ^ r * 2 ^ (w - r) = 2 ^ w := by
    rw [← Nat.pow_add]; congr 1; omega
  have hq : 0 < 2 ^ (w - r) := Nat.pow_pos (by decide)
  have hdm : x.toNat = 2 ^ r * (x.toNat / 2 ^ r) + x.toNat % 2 ^ r :=
    (Nat.div_add_mod x.toNat (2 ^ r)).symm
  -- the two pieces
  have hA : x.toNat / 2 ^ r < 2 ^ (w - r) :=
    (Nat.div_lt_iff_lt_mul (Nat.pow_pos (by decide) : 0 < 2 ^ r)).2 (by rw [Nat.mul_comm]; exact hpow ▸ hX)
  have hB : x.toNat % 2 ^ r < 2 ^ r := Nat.mod_lt _ (Nat.pow_pos (by decide))
  have hstep : (x.toNat % 2 ^ r + 1) * 2 ^ (w - r) ≤ 2 ^ w :=
    Nat.le_trans (Nat.mul_le_mul_right _ (Nat.succ_le_of_lt hB)) (le_of_eq hpow)
  have hlt : x.toNat / 2 ^ r + x.toNat % 2 ^ r * 2 ^ (w - r) < 2 ^ w := by
    calc x.toNat / 2 ^ r + x.toNat % 2 ^ r * 2 ^ (w - r)
        < 2 ^ (w - r) + x.toNat % 2 ^ r * 2 ^ (w - r) := Nat.add_lt_add_right hA _
      _ = (x.toNat % 2 ^ r + 1) * 2 ^ (w - r) := by ring
      _ ≤ 2 ^ w := hstep
  have hqp : 2 ^ (w - r) * 2 ^ r = 2 ^ w := by rw [Nat.mul_comm]; exact hpow
  -- X * 2^(w-r) = (X / 2^r) * 2^w + (X % 2^r) * 2^(w-r)
  have hXq : x.toNat * 2 ^ (w - r) = x.toNat / 2 ^ r * 2 ^ w + x.toNat % 2 ^ r * 2 ^ (w - r) := by
    calc x.toNat * 2 ^ (w - r)
        = (2 ^ r * (x.toNat / 2 ^ r) + x.toNat % 2 ^ r) * 2 ^ (w - r) := by conv_lhs => rw [hdm]
      _ = (2 ^ r * 2 ^ (w - r)) * (x.toNat / 2 ^ r) + x.toNat % 2 ^ r * 2 ^ (w - r) := by ring
      _ = x.toNat / 2 ^ r * 2 ^ w + x.toNat % 2 ^ r * 2 ^ (w - r) := by rw [hpow]; ring
  -- the rotation as an integer
  have hrot : (x.rotateRight r).toNat = x.toNat / 2 ^ r + x.toNat % 2 ^ r * 2 ^ (w - r) := by
    have h := BitVec.toNat_rotateRight_eq_add x r
    rw [Nat.mod_eq_of_lt hr] at h
    have expand : x.toNat / 2 ^ r + x.toNat * 2 ^ (w - r)
        = (x.toNat / 2 ^ r + x.toNat % 2 ^ r * 2 ^ (w - r)) + x.toNat / 2 ^ r * 2 ^ w := by
      rw [hXq]; ring
    rw [h, expand, Nat.add_mul_mod_self_right, Nat.mod_eq_of_lt hlt]
  -- the identity
  have key : 2 ^ (w - r) * x.toNat = (x.rotateRight r).toNat + (2 ^ w - 1) * (x.toNat / 2 ^ r) := by
    rw [hrot]
    calc 2 ^ (w - r) * x.toNat
        = 2 ^ (w - r) * (2 ^ r * (x.toNat / 2 ^ r) + x.toNat % 2 ^ r) := by conv_lhs => rw [hdm]
      _ = (2 ^ (w - r) * 2 ^ r) * (x.toNat / 2 ^ r) + 2 ^ (w - r) * (x.toNat % 2 ^ r) := by ring
      _ = 2 ^ w * (x.toNat / 2 ^ r) + 2 ^ (w - r) * (x.toNat % 2 ^ r) := by rw [hqp]
      _ = (x.toNat / 2 ^ r + x.toNat % 2 ^ r * 2 ^ (w - r)) + (2 ^ w - 1) * (x.toNat / 2 ^ r) := by
        have hs : 2 ^ w - 1 + 1 = 2 ^ w := by
          have : 1 ≤ 2 ^ w := Nat.pow_pos (by decide); omega
        conv_lhs => rw [← hs, Nat.add_mul, Nat.one_mul, Nat.mul_comm (2 ^ (w - r)) (x.toNat % 2 ^ r)]
        omega
  -- the identity, as a congruence
  rw [key]
  show (x.rotateRight r).toNat % (2 ^ w - 1)
      = ((x.rotateRight r).toNat + (2 ^ w - 1) * (x.toNat / 2 ^ r)) % (2 ^ w - 1)
  rw [Nat.add_mul_mod_self_left]

end Neo
