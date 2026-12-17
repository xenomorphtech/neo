# Coordinator note (post-session review): how to read the floor tables

The measurements stand; the *reading* of several cells does not.

1. **The q99.9 cutoff of eight seeds is essentially the null maximum.** A fresh null draw exceeds
   the maximum of eight with probability 1/9 ≈ 11 %, so roughly one cell in nine crosses by chance.
   The "floors" of **48 and 64** (full-round SHA-256 layout A for `s1.bit_bias`, HMAC layout B for
   `s3.and_balance`/`s4.and_balance`, etc.) are this noise. With 256 bits × 2 outputs × 14 rounds × 4
   constructions the expected maximum |z| is ≈ 4.5; the observed 3.6–4.1 crossings are inside it.
   The family-wise maximum does not help because the null has no round parameter (same eight values
   reused for every R).

2. **Several "transfers" are trivial identities, not structure.**
   - *B (HMAC form):* the index byte lands at byte 48 of the second inner block = **word 12**, which
     is not read before round 12. `out(0) = out(1)` identically for R ≤ 12 — B's floor of 12 is that
     identity.
   - *S4 (fixed secret, counter in the first 8 bytes of P):* in A the counter occupies words 8–9 of
     the block carrying the secret; in C, words 8–9 of block 0. Both are first read at round index
     8, so consecutive outputs are identical for R ≤ 8 (R ≤ 9 under a 1-indexed round count). The
     S4 floors of 8 for A and C are that identity.
   - *A and C, `s3.xor_modal` floor 6:* the index word (word 4) is read at round 4; at R = 5 the
     offset is the deterministic `2^24` in words a and e (coordinator_check.py); at R = 6 it is the
     two-active-round carry-chain law with top-1 ≈ 2^−9. This is the F1 regime, exactly known.

3. **The genuine one-bit floor is between 6 and 8 active rounds**, matching F1: in A the index word
   enters at round 4, so the S3 bias floors of R = 10 (A, B, C) are **6 active rounds**; nothing
   survives at 8 active rounds (R = 12) at N = 2^18. D (Keccak) fires only at own R ≤ 3 (common 8):
   the sponge absorbs the single bit within 4 permutation rounds on this sample size.

4. **Transfer classification, corrected:** the SHA-256-based constructions A, B, C share their
   floors because they share the compression *and* because their index bytes sit at comparable
   depths (word 4 / word 12 / word 4 of their last blocks); the classification "transfers" is a
   statement about the compression at equal *active* rounds, which is the only comparable unit.
   Recompute the table in active rounds before citing it.
