/- Sanity check of Neo/D4Reduced.lean against experiments/sha256_rounds.py.
   Run: lake env lean experiments/d4/lean_sanity.lean   (from the repo root; ~2 s)
   Expected (Python, compress(H0, pad("abc"), rounds=R)):
     R=7 : 4f0ce9e7 e6a9b87a 40af8ddc 7aa0eba0 ec35f680 0c47c939 63317bf0 80c0d569
     R=16: 1b0409f5 7bcc0e63 15a1de88 2ce11eca 5867604c a6985a98 93de2289 7a384f31
   64 rounds are not evaluated: `schedule` is the unmemoised recurrence (specification only). -/
import Neo.D4Reduced
open Neo.Reduced
def H0 : State := fun i =>
  [0x6A09E667, 0xBB67AE85, 0x3C6EF372, 0xA54FF53A, 0x510E527F, 0x9B05688C, 0x1F83D9AB, 0x5BE0CD19].getD i.val 0
def abcBlock : Block := fun i => if i.val = 0 then 0x61626380 else if i.val = 15 then 0x18 else 0
#eval (compressL H0 abcBlock 7).map BitVec.toHex
#eval (compressL H0 abcBlock 16).map BitVec.toHex
#print axioms compressL_eq
#print axioms tweak_nonce_eq_word7
#print axioms two_sig_recover
