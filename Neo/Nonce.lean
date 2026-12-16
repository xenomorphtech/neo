/-
The BIP-340 nonce construction, abstracted to the random-oracle analysis.

    hash_name(x) = SHA256(SHA256(tag) || SHA256(tag) || x)
    t    = bytes(d) XOR hash_aux(a)                 -- d: secret, a: auxiliary randomness
    rand = hash_nonce(t || bytes(P) || m)
    k'   = int(rand) mod n                          -- signer fails if k' = 0

Everything that is fixed for one signing (the public key P and the message m) only
selects the *slice* of the second hash that is evaluated.  So the object to analyse is

    nonce h H d := H (d ⊕ h),      h = hash_aux(a),  H = hash_nonce(· || P || m),

with `h` a word (the mask produced by the first hash) and `H` a table (the second hash,
restricted to one slice).  We model words as `BitVec w` (w = 256 for BIP-340) and the
random oracle as a uniformly random table `W → W`.
-/
import Neo.Probability
import Neo.Reduction

namespace Neo

variable {w : ℕ}

abbrev Word (w : ℕ) := BitVec w
abbrev Table (w : ℕ) := Word w → Word w
/-- Sample space for (aux-derived mask, random oracle). -/
abbrev MaskSpace (w : ℕ) := Word w × Table w
/-- Sample space for (secret, mask, random oracle): the secret is the first component. -/
abbrev KeySpace (w : ℕ) := Word w × MaskSpace w

/-- One-time pad: the masked word. -/
def mask {w : ℕ} (d h : Word w) : Word w := d ^^^ h

/-- The nonce hash output `rand` for secret `d`, mask `h`, oracle `H`. -/
def nonce {w : ℕ} (H : Table w) (d h : Word w) : Word w := H (mask d h)

/-- The nonce `rand` as a random variable on `MaskSpace` for a fixed secret `d`
(`h` = hash_aux(a) uniform and independent of the oracle). -/
def maskVar {w : ℕ} (d : Word w) : MaskSpace w → Word w := fun p => nonce p.2 d p.1

/-- The nonce as a random variable on `KeySpace` (secret also random). -/
def nonceVar {w : ℕ} : KeySpace w → Word w := fun p => nonce p.2.2 p.1 p.2.1

/-- The secret as a random variable on `KeySpace`. -/
def secretVar {w : ℕ} : KeySpace w → Word w := fun p => p.1

/-- Group order n of secp256k1 (BIP-340 "Definitions"); same constant as `Reduction.order`. -/
abbrev order : ℕ := Reduction.order

/-- The scalar `k' = int(rand) mod n`. -/
def scalar {w : ℕ} (H : Table w) (d h : Word w) : ℕ := (nonce H d h).toNat % order

end Neo
