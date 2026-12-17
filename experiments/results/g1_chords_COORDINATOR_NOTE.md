# Coordinator check of the "a–e chord" claim (g1_chords, 2026-12-17)

Claim under review: "at u = 8 the a–e chord with the top-bit character (m = 2^7 on words 0 and 4) has
|conn| = 0.99999 at r = 2 and r = 3 while both marginals are 0."

Verdict: the effect is real but the parameters in the claim are wrong. Checked with `gcommon.sampled_offsets`
(post-injection uniform state, Y = X + 2^bit in words 0 and 4, gcommon block words), N = 2^22 per cell,
zero exceptions in every deterministic row. Script: `_coordination-phase4/chord_check.py`.

## What is actually there (top-bit flip, 3 active rounds = r 2 after injection)

| u | Δa ⊕ De always-set | always-clear | free | marginals balanced on | connected chords |
|---|---|---|---|---|---|
| 8 | 0x04 (bit 2) | 0x43 (bits 0, 1, 6) | 0xb8 | bits 2, 6 | **2**: bit 2 complementary (conn −1), bit 6 equal (conn +1) |
| 32 | 0x20000200 (bits 9, 29) | 0x1fe001ff (bits 0–8, 21–28) | 0xc01ffc00 | bits 7, 8, 9, 21–29 | **12**: bits 7, 8, 21–28 equal (+1); bits 9, 29 complementary (−1) |

At the fixed bits with *deterministic* marginals (u = 8: bits 0, 1; u = 32: bits 0–6) the chord equals
the product of marginals, so conn = 0 — these are not connected chords.

## Where the claim is wrong
1. **m = 2^7 (bit 0) is the one bit at u = 8 where there is no chord**: both marginals are +1
   (Δa ≡ De ≡ 2 mod 4 for every state) and conn = 0.00000. The perfect chords are at **m = 2^5
   (bit 2) and m = 2^6 (bit 6)** — which is exactly what the g1 pipeline itself reports as its argmax
   (`'ae': {'i': 0, 'j': 4, 'm': 32, 'm2': 32}`; `sum_all·√N = 512.00`, `marg·√N = 512.00`).
2. **r = 3 (4 active rounds) has no deterministic chord at u = 8**: every bit has P(bit_a = bit_b)
   ≈ 0.50 and |conn| ≤ 0.02. The determinism holds for r ≤ 2 only (≤ 3 active rounds).
3. The derivation in the message ("bit 0 of Δ_A − Δ_E is the XOR of Σ₀/Maj bits at positions
   {0, 2, 13, 22} … r ≤ 3") is at the wrong bit and one round too long. The correct object is
   Δ_A − Δ_E = Δ_t2 (the e-leg cancels: Δ_E = Δ_d + Δ_t1 with Δ_d = 0 and Δ_A = Δ_t1 + Δ_t2), i.e.
   the Σ₀/Maj leg of the third round on an a-offset Δ_a(1) = ±2^9 ± 2^18 ± 2^29 (+2^31): its XOR
   image through a is what fixes the bits above. That is a projection of the F1 three-active-round
   law (REPORT §22), not a new regime.

## Their own exhaustive u = 3 data (results/g1_chords.json, exact3)
Top-bit flip: additive max_conn = **0** at r = 2 (everything deterministic there, conn ≡ 0), **0.5**
at r = 3, 4, 5, 0.27 at r = 6, 0.11 at r = 8, then at the 2^12 exhaustive floor from r = 10. So at
u = 3 connected chords (with deterministic marginals on one word) run to ~9 active rounds; at u = 8
to 3; at u = 32 the deterministic ones to 3 with large non-deterministic chords at 4 (|conn| up to
0.76 at bits 3, 12, 16, 23, marginals up to 0.88). Width does not transfer (REPORT §22).

## Positioning
The chord lens is the right name for an exact fact the single-word battery cannot see (balanced
marginals, fixed cross-word parity). It is genuinely new as a *statistic*, and the 4-active-round
chords at width 32 are the interesting next rung; but every deterministic chord found so far lives
inside the regime F1 already covers exactly, and nothing here reaches 8 active rounds.
