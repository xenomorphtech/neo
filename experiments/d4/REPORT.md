# D4 — Additive key tweaks meet an XOR mask

Date: 2026-12-16. Direction D4 of `DIRECTIONS.md`. Deliverables:

| File | Content |
|---|---|
| `experiments/d4/tweak_difference.py` → `results/d4_difference_law.json` | exact law of `wt((d+δ) ⊕ d)` and `wt((n−d) ⊕ d)`; exhaustive w = 16/32; MC w = 256 |
| `experiments/d4/reduced_nonce.py` | numpy-vectorised reduced-round BIP-340 nonce (R rounds in every compression); self-test vs `bip340.py` at R = 64 and vs `sha256_rounds.py` at every R |
| `experiments/d4/reduced_round_study.py` → `results/d4_reduced_round*.json` | pairs `(d, d+δ)`, same `a`, same `m`: XOR / modular / `k'−k` statistics, synthetic-null and planted calibration, R-floor |
| `experiments/d4/d1_combination.py` → `results/d4_d1_combination.json` | exact reach gain of a free tweak on D1's `w(q)` curve; cancellation lemma, exhaustively checked |
| `Neo/D4Tweak.lean` | ROM with `P = f d` in the block; T1'–T6' re-proved; related-key independence; the only place `f` injective is consumed |
| `Neo/D4Reduced.lean` | the real SHA-256 round/schedule/R-round compression on `BitVec 32`; proof that for `R ≤ 7` a difference confined to word 7 gives *identical* nonces (the non-ROM counterpart of `related_key_nonce_indep`); two-signature key-recovery identity |
| `results/d4_reduced_round_sign.json` | trail-guided rung: sign of the modular block-2 input difference fixed (d-known), R = 8–10, N = 2^19 |

Conventions: words are big-endian, `t = t_0 ‖ … ‖ t_7`, `t_7` is the least significant 32-bit word; bit `i`
(LSB = 0) of the integer lies in word `7 − ⌊i/32⌋`. Reduced rounds: *every* compression (inner
`SHA256(tag)`, tag block, `t‖P` block, message/padding blocks) runs the first `R` rounds (same convention as
`study.py` / REPORT §5b).

## 1. The difference law (exact)

Setting. The signer holds `d` and `d' = d + δ mod n` (BIP-32 unhardened child, Taproot output key, MuSig2
tweak) with `δ` public; with the same aux hash `h` (deterministic mode, counter reuse, repeated aux) the two
nonce-hash inputs are `t = d ⊕ h` and `t' = d' ⊕ h`, so `t ⊕ t' = (d + δ) ⊕ d` whenever `d + δ < n`.

**Carry-chain law.** Let `c` be the carry vector of `d + δ` (`c_0 = 0`, `c_{i+1} = maj(d_i, δ_i, c_i)`). Then
`(d + δ) ⊕ d = δ ⊕ c` bitwise, and for uniform `d` the carry is a two-state Markov chain:

    δ_i = 1 :  c_{i+1} = d_i ∨ c_i      (c_i = 1 → 1;  c_i = 0 → coin)
    δ_i = 0 :  c_{i+1} = d_i ∧ c_i      (c_i = 0 → 0;  c_i = 1 → coin)

`add_xor_weight_law(δ, w)` evaluates this chain with exact integer counts for any `δ`, any width. Closed forms:

* `δ = 1`: `wt = 1 + (trailing ones of d)`, `P[wt = k] = 2^-k` for `1 ≤ k < w`; `E[wt] = 2 − 2^{1−w}`.
* `δ = 2^j`: identical law, the difference occupies bits `j … j+k−1` (a carry run starting at bit `j`).
* general `δ`: `wt = wt(δ ⊕ c)`; for `δ < 2^j` the difference is confined to the low `j + r` bits with
  `P[r ≥ s] = 2^-s`.
* Taproot-shaped `δ` (uniform 256-bit): `E[wt] ≈ 128` (118–132 for three samples, sd ≈ 6.5) — **no**
  low-weight difference; moreover `d + δ ≥ n` for ≈ 90 % of keys, and the wrap case
  `(d + δ − n) ⊕ d` has weight ≈ 191–203 (exact for small `δ`, MC for large).
* Wrap term for small `δ`: `P[d + δ ≥ n] = δ/(n−1)`, i.e. `2^-256` for `δ = 1`; conditional weight ≥ 191.
* Even-y negation `d ↦ n − d`: `(n − d) ⊕ d = n ⊕ b` with `b` the borrow vector (`b_{i+1} = maj(¬n_i, d_i, b_i)`).
  Because the top 128 bits of secp256k1's `n` are all 1, the borrow dies geometrically there and those 128
  output bits are all 1: **`E[wt] = 191.47`, sd 4.9, mode 192**; `P[wt ≤ 32] ≈ 2^-156`. The negation is a
  *high*-weight difference, the opposite of the tweak.

Exact values at w = 256 (`results/d4_difference_law.json`, `exact_w256`):

| δ | E[wt] | sd | P[wt ≤ 1] | P[wt ≤ 4] | P[wt ≤ 8] | P[Δ inside word 7] | P[Δ < 2^16] |
|---|---|---|---|---|---|---|---|
| 1 | 2.000 | 1.414 | 1/2 | 15/16 | 0.99609 | 1 − 2^-32 | 1 − 2^-16 |
| 2^5 | 2.000 | 1.414 | 1/2 | 15/16 | 0.99609 | 1 − 2^-27 | 0.99951 |
| 2^31 | 2.000 | 1.414 | 1/2 | 15/16 | 0.99609 | 1/2 | 0 |
| 2^32 (word 6) | 2.000 | 1.414 | 1/2 | 15/16 | 0.99609 | 0 (word 6: 1 − 2^-32) | 0 |
| 12345 (bitlen 14) | 8.021 | 2.067 | 0 | 0 | 0.656 | 1 − 2^-18.4 | 0.812 |
| 0xFFFF | 4.000 | 2.000 | 0 | 0.6875 | 0.965 | 1 − 2^-16 | 2^-16 |
| random < 2^16 (two draws) | 9.85, 7.97 | 1.8, 1.9 | 0 | 0 | 0.22, 0.66 | ≈ 1 | 0.90, 0.96 |
| random 256-bit (three draws) | 127.5, 131.8, 118.1 | 6.5–6.8 | 0 | 0 | 0 | 0 | 0 |
| `n − d` (negation) | 191.47 | 4.91 | 2^-254 | 2^-235 | 2^-217 | 0 | 0 |

For `δ = 2^j` the single-word confinement probability is `1 − 2^{-(32⌈(j+1)/32⌉ − j)}` (the carry run must not
cross the word boundary): 1 − 2^-32 at j = 0, 1/2 at j = 31.

Validation. Exhaustive enumeration over all `2^16` and all `2^32` values of `d` for seven `δ` each (including
δ = 1, 2, 3, 2^(w/2), 2^(w−1), 12345, random) **matches the chain counts exactly** (`exhaustive_validation`).
For the negation with surrogate odd moduli `n_16 = 65521`, `n_32 = 2^32 − 5` over the real domain
`[1, n−1]`, the mean weight agrees with the chain to `2·10^-3` (w = 16) and `3·10^-8` (w = 32) — the chain
assumes uniform bits on `[0, 2^w)`, the real domain differs by `O(2^-w)` and by `O(2^-128)` at w = 256.
Monte Carlo at w = 256 with the real `mod n` addition, `N = 2^20` per `δ`: means 2.0007 / 2.0009 / 1.9999 /
1.9997 (δ = 1, 2^5, 2^31, 2^32) against the exact 2.0000, χ² on all bins with expectation ≥ 5 consistent
with the law (p-values in the JSON); word confinement exactly as predicted (δ = 2^31: 524251/2^20 ≈ 1/2 in word 7,
rest straddling words 6–7). The closed form `P[wt = k] = 2^-k` is checked bit-exactly for `k < 256 − j` at
δ ∈ {1, 2^5, 2^31, 2^128}.

**Normalisation case split (BIP-340 `d ↦ n − d` when `y(P)` is odd).** The two signers normalise independently.
With `x = d` or `n − d` as appropriate: cases `(+,+)` and `(−,−)` (probability 1/2 in total) give the
low-weight law (`(x − δ) ⊕ x` has the same law as `(y + δ) ⊕ y`, checked exactly); the mixed cases give the
negation-type law (E[wt] ≈ 190). The attacker knows which case applies from the parities of the two public
keys (BIP-32 child keys are full points; Taproot stores the output-key parity in the control block). So:
**for a small public tweak, one pair in two has an XOR difference on the masked secret of weight 1 with
probability 1/2, weight ≤ 4 with probability 15/16, confined to the low bits of word 7.**

## 2. Signature-side effect at reduced rounds

### 2.1 Set-up

`reduced_round_study.py`: 256 real keys (full points; `P' = x(dG + δG)` by one point addition), `N = 2^17`
pairs per setting, fresh random 32-byte `a` and `m` per pair (shared inside the pair), `d + δ < n` enforced.
Variants:

| variant | block 1 of the two hashes | status |
|---|---|---|
| `real` | `(t ‖ P)` vs `(t' ‖ P')`, `P' = x((d+δ)G)` — ΔP pseudo-random in words 8–15 | attacker-realistic |
| `fixedP` | `(t ‖ P)` vs `(t' ‖ P)` — isolates Δt | model |
| `fixedP_1bit` | as `fixedP`, keys filtered so that `(d+δ) ⊕ d = δ` exactly (single-bit Δt; "d known" calibration rung) | model |
| `fixedP_1bit_fixedm` | as above with one attacker-chosen `m = 0^32` for all pairs | model (m choice is realistic) |
| `state1` | raw state after block 1 (not observable), single-bit Δt, fixed P | model |

Statistics on `(rand, rand')` and `(k, k') = (int(rand) mod n, int(rand') mod n)`:
XOR — per-bit bias of `rand ⊕ rand'` (max |z| over 256 bits, Bonferroni p; χ²₂₅₆), `#{rand = rand'}`,
multiplicity of the most frequent 256-bit XOR difference; modular — per word `Δ_i = rand_i − rand'_i mod 2^32`:
max multiplicity, χ² on the low byte, on the high byte, and on the signed bit-length bucket of `Δ_i`;
multiplicity of the most frequent 256-bit modular difference and `#{|rand' − rand| < 2^64}`; `k` —
bit bias of `k' − k mod n`, χ² low/high byte, `#{k = k'}`, `#{|k' − k| < 2^64}` (BSGS-visible from `R' − R`).
Deviation flag: Bonferroni-corrected `p < 10^-9`, or any exact-repeat count above the null's.

Calibration at `N = 2^17` (same statistics on independent uniform pairs, three seeds): XOR max |z| 2.71–3.14,
χ² p 0.02–0.68, modular min p 0.012–0.018 (over 24 tests), per-word max multiplicity 2, 256-bit repeats 1,
`k` max |z| 3.09–3.40 — **no false positive**. Planted power (one bit of `rand'` copied from `rand` with
probability 1/2 + ε): ε = 0.005 → max |z| 4.57, not flagged; **ε = 0.01 → |z| = 8.05, flagged**; 0.02 → 15.3;
0.05 → 37.1. So the battery sees a per-bit XOR-difference bias of 0.01 (`2^-6.6`), a repeated full
output difference of probability ≥ 3/N ≈ `2^-15.4`, and any exact nonce repetition.

### 2.2 Results

Cell legend: **ID** = all `2^17` pairs give `rand = rand'` (identical nonces, hence identical `R`, `k = k'`);
**bold number** = deviation flagged (every flagged cell is flagged by *all three* families XOR / modular / `k`),
the number is the mean weight of `rand ⊕ rand'` (128 = full weight but repeated differences or biased bits);
– = no deviation (all statistics within the synthetic-null calibration). The word in parentheses is the word
of `t` that holds δ; `real` and `fixedP` coincide for R ≤ 8 because `P` (words 8–15) is unread before round 8.

| variant | δ (word) | R=1 | R=2 | R=3 | R=4 | R=6 | R=7 | R=8 | R=9 | R=10 | R=11 | R=12 | R=14 | R=16 | R=20 | R=24 | R=64 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| real | 1 (7) | **ID** | **ID** | **ID** | **ID** | **ID** | **ID** | – | – | – | – | – | – | – | – | – | – |
| real | 2^5 (7) | **ID** | **ID** | **ID** | **ID** | **ID** | **ID** | – | – | – | – | – | – | – | – | – | – |
| real | 2^16 (7) | **ID** | **ID** | **ID** | **ID** | **ID** | **ID** | – | – | – | – | – | – | – | – | – | – |
| real | 2^31 (7) | **ID** | **ID** | **ID** | **ID** | **ID** | **62** | – | – | – | – | – | – | – | – | – | – |
| real | 2^32 (6) | **ID** | **ID** | **ID** | **ID** | **ID** | – | – | – | – | – | – | – | – | – | – | – |
| real | 2^64 (5) | **ID** | **ID** | **ID** | **ID** | **128** | – | – | – | – | – | – | – | – | – | – | – |
| real | 2^128 (3) | **ID** | **ID** | **ID** | **118** | – | – | – | – | – | – | – | – | – | – | – | – |
| real | 2^224 (0) | **30** | **91** | **127** | – | – | – | – | – | – | – | – | – | – | – | – | – |
| real | 2^255 (0) | **18** | **80** | **125** | – | – | – | – | – | – | – | – | – | – | – | – | – |
| fixedP | 1 (7) | **ID** | **ID** | **ID** | **ID** | **ID** | **ID** | – | – | – | – | – | – | – | – | – | – |
| fixedP | 2^5 (7) | **ID** | **ID** | **ID** | **ID** | **ID** | **ID** | – | – | – | – | – | – | – | – | – | – |
| fixedP | 2^16 (7) | **ID** | **ID** | **ID** | **ID** | **ID** | **ID** | – | – | – | – | – | – | – | – | – | – |
| fixedP | 2^31 (7) | **ID** | **ID** | **ID** | **ID** | **ID** | **62** | – | – | – | – | – | – | – | – | – | – |
| fixedP | 2^32 (6) | **ID** | **ID** | **ID** | **ID** | **ID** | – | – | – | – | – | – | – | – | – | – | – |
| fixedP | 2^64 (5) | **ID** | **ID** | **ID** | **ID** | **128** | – | – | – | – | – | – | – | – | – | – | – |
| fixedP | 2^128 (3) | **ID** | **ID** | **ID** | **118** | – | – | – | – | – | – | – | – | – | – | – | – |
| fixedP | 2^224 (0) | **30** | **91** | **127** | – | – | – | – | – | – | – | – | – | – | – | – | – |
| fixedP | 2^255 (0) | **18** | **80** | **125** | – | – | – | – | – | – | – | – | – | – | – | – | – |
| fixedP_1bit | 1 (7) | **ID** | **ID** | **ID** | **ID** | **ID** | **ID** | – | – | – | – | – | – | – | – | – | – |
| fixedP_1bit | 2^5 (7) | **ID** | **ID** | **ID** | **ID** | **ID** | **ID** | – | – | – | – | – | – | – | – | – | – |
| fixedP_1bit | 2^16 (7) | **ID** | **ID** | **ID** | **ID** | **ID** | **ID** | – | – | – | – | – | – | – | – | – | – |
| fixedP_1bit | 2^31 (7) | **ID** | **ID** | **ID** | **ID** | **ID** | **ID** | – | – | – | – | – | – | – | – | – | – |
| fixedP_1bit | 2^32 (6) | **ID** | **ID** | **ID** | **ID** | **ID** | – | – | – | – | – | – | – | – | – | – | – |
| fixedP_1bit | 2^64 (5) | **ID** | **ID** | **ID** | **ID** | **128** | – | – | – | – | – | – | – | – | – | – | – |
| fixedP_1bit | 2^128 (3) | **ID** | **ID** | **ID** | **116** | – | – | – | – | – | – | – | – | – | – | – | – |
| fixedP_1bit | 2^224 (0) | **27** | **86** | **126** | – | – | – | – | – | – | – | – | – | – | – | – | – |
| fixedP_1bit | 2^255 (0) | **18** | **80** | **125** | – | – | – | – | – | – | – | – | – | – | – | – | – |
| state1 | 1 (7) | **ID** | **ID** | **ID** | **ID** | **ID** | **ID** | **4** | **25** | **56** | **88** | **116** | **128** | – | – | – | – |
| state1 | 2^5 (7) | **ID** | **ID** | **ID** | **ID** | **ID** | **ID** | **4** | **25** | **55** | **87** | **115** | **128** | – | – | – | – |
| state1 | 2^16 (7) | **ID** | **ID** | **ID** | **ID** | **ID** | **ID** | **4** | **25** | **56** | **88** | **116** | **128** | – | – | – | – |
| state1 | 2^31 (7) | **ID** | **ID** | **ID** | **ID** | **ID** | **ID** | **2** | **19** | **48** | **80** | **110** | **128** | – | – | – | – |
| state1 | 2^32 (6) | **ID** | **ID** | **ID** | **ID** | **ID** | **4** | **25** | **56** | **88** | **116** | **127** | – | – | – | – | – |
| state1 | 2^64 (5) | **ID** | **ID** | **ID** | **ID** | **4** | **25** | **56** | **88** | **116** | **127** | **128** | – | – | – | – | – |
| state1 | 2^128 (3) | **ID** | **ID** | **ID** | **4** | **56** | **88** | **116** | **127** | **128** | – | – | – | – | – | – | – |
| state1 | 2^224 (0) | **4** | **24** | **52** | **92** | **128** | **128** | – | – | – | – | – | – | – | – | – | – |
| state1 | 2^255 (0) | **2** | **19** | **48** | **81** | **125** | **128** | – | – | – | – | – | – | – | – | – | – |

Additional rungs (same statistics):

| run | result |
|---|---|
| `fixedP_1bit_fixedm`, δ ∈ {1, 2^31, 2^255}, R ∈ {8, 9, 10, 12, 16, 64}, N = 2^17, one attacker-chosen `m` | no deviation (max XOR \|z\| 2.4–4.0; modular min p ≥ 7·10^-3; no repeats) |
| `fixedP_1bit` and `fixedP_1bit_fixedm`, δ = 1, R ∈ {8, 9}, **N = 2^20** (planted ε = 0.005 → \|z\| = 10.4, caught) | no deviation (max XOR \|z\| 2.7–3.7, modular min p ≥ 2·10^-3, repeats 1–2 = null) |
| **trail-guided** `fixedP_1bit_sign[_fixedm]`, δ ∈ {1, 2^31}, R ∈ {8, 9, 10}, N = 2^19 (≈ 2^18 pass the sign filter; planted ε = 0.005 → \|z\| = 7.0, caught): pairs restricted to `bit_b(t_7) = 0` so that the block-2 input difference is the *fixed signed* value `(+2^b, 0, 0, 0, +2^b, 0, 0, 0)` for every pair (the trail's first step is known exactly) | no deviation (max XOR \|z\| 2.4–3.9, modular min p ≥ 3·10^-3, no repeats, `k` max \|z\| ≤ 4.05 over 256 bits) |
| `state1` details, δ = 1 (`results/d4_reduced_round_model.json`) | R = 8: mean weight 4.0, 254/256 bits with \|z\| > 5, the 256-bit modular difference takes one of two values `±(1, 0, 0, 0, 1, 0, 0, 0)` (65683 + 65389 of 131072), the XOR difference repeats 32993 times; R = 9: weight 25, modular repeats 104; R = 10: weight 56, no exact repeats but per-word multiplicity 131072 (a whole word still equal); R = 12: weight 116, 95 biased bits; R = 14: weight 127.9, 9 bits with \|z\| > 5 (max 23.9); R = 16: null |

**R-floor (final nonce, attacker-visible), two lines.**
Identical nonces for every pair: `R ≤ 7` (δ in word 7: 1, 2^5, 2^16; 2^31 only when the carry stays in word 7), `R ≤ 6` (word 6), `R ≤ 4` (word 5, R = 5 untested), `R ≤ 3` (word 3), never (word 0).
Any deviation: `R ≤ 7` (word 7), `R ≤ 6` (words 6, 5), `R ≤ 4` (word 3), `R ≤ 3` (word 0); null from `R = 8` (word 7), `7`, `7`, `6`, `4` respectively, at N = 2^17 (and N = 2^20 for word 7, R = 8–9), for `real`, `fixedP`, `fixedP_1bit` alike.

### 2.3 Reading

The table is explained exactly by the schedule geometry of REPORT §5c. Word `i` of `t` is first read at
round `i` of block 1, so for `R ≤ i` the two block-1 inputs are processed identically and **every**
downstream quantity — `rand`, `k`, `R = kG`, `s − e·d` — is equal for the two keys. At `R = i + 1` the word enters
through `T1` at the last round: the block-1 output states differ by `(ΔT1, 0, 0, 0, ΔT1, 0, 0, 0)` with
`ΔT1 = t'_i − t_i mod 2^32`, which for a single-bit XOR difference at bit `b` is `±2^b` — a *signed modular*
difference of weight one, exactly as the `state1` rows show (mean XOR weight 4 = two words × the two-bit
XOR image of `±1` on average, two modular values, half the pairs each).

Counting diffusion rounds after the entry round, `D = (R − i − 1)` in block 1 plus `R` in block 2 for the final
nonce (`D = R − i − 1` alone for `state1`), the whole table collapses to one rule: **a deviation is detected
iff `D ≤ 6`, and nothing is detected from `D = 7` on** (final nonce: word 7 at R = 8 has D = 8, word 6 at R = 7
has D = 7, word 5 at R = 6 has D = 6 ✓ flagged, word 3 at R = 4 has D = 4 ✓ and at R = 6 D = 8, word 0 at R = 3 has
D = 5 ✓ and at R = 4 D = 7; `state1`: words 7/6/5/3/0 are last flagged at R = 14/12/12/10/7, i.e. D = 6/5/6/6/6,
and null at the next grid point D = 8/7/8/7/7). So the paired (related-key) statistics see **six rounds of
SHA-256 compression after a single-bit key-word difference, and lose it at seven**, with the same count whether
the rounds are in block 1 or block 2, and at both N = 2^17 and N = 2^20. For comparison, phase 1's marginal
battery on `t → rand` saw R ≤ 3–4 of the whole pipeline; measured on the same scale (rounds after the word is
read) the paired statistics reach almost twice as far, which is the expected gain from a chosen-difference
over a marginal test — and it is still nowhere near the 57 rounds that follow `t_7` in the real function.

Two attacker-side remarks. (i) For `R ≤ 7` the attack is complete: the two signatures share `R`, so
`s' − s = (e' − e)·d + e'·δ` and `d = (s' − s − e'·δ)/(e' − e) mod n` — key recovery from two signatures,
detectable from the repeated `R`. (ii) The real construction's `P = f(d)` enters at rounds 8–15 as a
pseudo-random difference of weight ≈ 128 in words 8–15, so for `R ≥ 9` the `real` variant is dominated by ΔP
and any residual Δt structure would have to survive ΔP as well; the `fixedP` rows show that even without ΔP
nothing survives, so the inclusion of `P` is not what saves the construction at these round counts — the
seven-round diffusion is.

Power of the negative cells: per-bit XOR-difference bias ≥ 0.01 (`2^-6.6`) at N = 2^17 and ≥ 0.005 at N = 2^20
(planted, caught at \|z\| = 8.1 / 10.4); any output difference (XOR or modular, 256-bit or per word) occurring
with probability ≥ 3/N (`2^-15.4`, `2^-18.4`); any `k = k'` or `|k' − k| < 2^64`; byte-level non-uniformity of
`Δ_i` with χ² p < 10^-9 (≈ 3 % relative deviation of a 256-cell histogram at N = 2^17).

## 3. Faithful Lean model: `P = f d` (`Neo/D4Tweak.lean`)

Oracle `H : Word w × Word w' → Word w` (a table on pairs), `nonce' f H d h := H (d ⊕ h, f d)`, `f` arbitrary.
`lake build Neo.D4Tweak`: 0 `sorry`, every theorem depends on `[propext, Classical.choice, Quot.sound]` only
(`tweak_ne` on `propext` alone).

| # | theorem | statement | hypotheses consumed | `f` injective needed? |
|---|---|---|---|---|
| T1' | `mask_uniform'` | `d ⊕ h` uniform for every fixed `d` | `h` uniform | no (f not involved) |
| T2' | `table_eval_uniform'` | `H x` uniform at a fixed pair `x` (general finite domain) | `H` uniform table | no |
| T3' | `nonce_uniform'` | `H(d ⊕ h, f d)` uniform for fixed `d` | `h, H` uniform, independent | **no** — for fixed `d`, `f d` is a constant coordinate |
| T4' | `table_pair_uniform'` | `(H x, H x')` independent uniform for `x ≠ x'` | `H` uniform | no |
| T5' | `nonce_indep_secret'` | `Indep (nonceVar' f) secretVar'` | `d, h, H` jointly uniform, independent | **no** — `keyPerm2 f : (d,(a,H)) ↦ (d,(d ⊕ a, H(·, · ⊕ f d)))` is a bijection for every `f` |
| T6' | `fixed_mask_uniform'` | constant mask → uniform nonce | `H` uniform | no |
| RK1 | `related_inputs_ne` | `d ≠ d'`, same `h` ⇒ `(d⊕h, f d) ≠ (d'⊕h, f d')` | — | no (masked coordinate separates) |
| RK2 | `tweak_ne`, `tweak_mod_ne`, `neg_mod_ne` | `d + δ ≠ d` (mod `2^w`, `δ ≠ 0`; mod `n`, `0 < δ < n`); `n − d ≠ d` (`n` odd) | arithmetic | — |
| RK3 | `related_key_nonce_indep`, `tweak_nonce_indep` | nonces under `d` and `d' = d + δ` with the same mask are independent (joint law factorises) | `H` uniform | **no** |
| INJ | `inputs_ne_of_injective`, `cross_key_nonce_indep` | different secrets, *different* masks ⇒ distinct inputs, independent nonces | `H` uniform, `Function.Injective f` | **yes** |
| INJ⁻ | `cross_key_collision_of_not_injective` | if `f d = f d'`, the mask `h' = d' ⊕ d ⊕ h` makes the two nonces equal for every table | — | shows INJ's hypothesis is necessary |

Record: **no theorem of T1–T6 silently depended on `P` being independent of `d`.** The public key enters as a
second coordinate of the oracle input; for a fixed secret it is a constant, and for a random secret the
table-shift `H ↦ H(·, · ⊕ f d)` is a bijection on tables whatever `f` is, so Rom.lean's proof structure
(`keyPerm`) carries over verbatim. Injectivity of `f` is consumed exactly once: when two *different* secrets
use *different* masks, the masked coordinates can coincide and only `f d ≠ f d'` keeps the inputs apart. For
the real construction `f d = x(d·G)` on even-y-normalised secrets is injective (`x(dG) = x(d'G)` ⇒
`d' = ±d`, and normalisation fixes the sign), so the hypothesis holds; the counterexample `INJ⁻` is the
model shadow of "two keys with the same x-only public key share a nonce".

### 3.1 The non-ROM counterpart (`Neo/D4Reduced.lean`)

`sha256Round`, `schedule`, `rounds`, `compressR` are the *real* SHA-256 round function, message schedule and
R-round Davies–Meyer compression on `BitVec 32`. Evaluation: `State` is a function type and the compiler
eta-expands function-typed definitions, so `#eval` of `compressR` grows ≈ 8× per round (measured: 0.04 s
at R = 3, 12 s at R = 6, 98 s at R = 7 — hence ≈ 10^10 s at R = 16; see `experiments/d4/task_bxu6o776a.md`
for the diagnosis); the module therefore also provides a list-state form
`compressL` with the theorem `compressL_eq : toFun (compressL s B R) = compressR s B R`, and
`experiments/d4/lean_sanity.lean` evaluates it on the "abc" block: R = 7 → `4f0ce9e7 e6a9b87a … 80c0d569`,
R = 16 → `1b0409f5 7bcc0e63 … 7a384f31`, both identical to `sha256_rounds.compress(rounds=R)`. (The schedule
is the plain four-term recurrence — a specification, not a memoised implementation — so 64 rounds are not
evaluated; the theorems concern R ≤ 16, where the schedule is the identity on the block words.)
`nonceR S1 t P M R := compressR (compressR S1 (t ‖ P) R) M R` is the two-block nonce hash with the public tag
state `S1`.

| theorem | statement | hypotheses |
|---|---|---|
| `rounds_congr_prefix`, `compressR_congr_prefix` | for `R ≤ 16`, blocks agreeing on words `0 … R−1` give equal R-round outputs | — (the schedule is the identity below 16) |
| `nonceR_eq_of_prefix` | `R ≤ 8`, masked secrets agreeing on words `< R` ⇒ identical nonces, for every `S1`, `P`, `M` | — |
| `nonceR_eq_of_prefix_anyP` | the same with *different* public keys `P ≠ P'` (words 8–15 unread) | — |
| `tweak_nonce_eq_word7` | `R ≤ 7`, `t_i ⊕ t'_i = 0` for `i < 7` (difference confined to word 7) ⇒ identical nonces | — |
| `two_sig_recover` | `s = k + e·d`, `s' = k + e'·(d+δ)`, `e ≠ e'` ⇒ `(s' − s − e'·δ)/(e' − e) = d` | any field (ℤ/nℤ, `n` prime) |
| `toFun_ofFn`, `roundsL_eq`, `compressL_eq` | the list-state evaluable form equals `rounds`/`compressR` | — |

All theorems of the module depend on `[propext, Classical.choice, Quot.sound]` only (checked with `#print axioms`).

Read together with §3: in the ROM (`related_key_nonce_indep`) the two nonces are independent for *every*
`f`; in the real construction reduced to `R ≤ 7` rounds they are *equal* for every `f` and every message, and
`two_sig_recover` turns two signatures into the secret. The gap between the two theorems is exactly rounds
8–64 of block 1 plus the message blocks, and §2 measures where (as far as these statistics see) the real
function crosses from the second theorem's regime to the first's: at seven rounds of diffusion.

The related-key statement RK3 is what the real SHA-256 must live up to: in the table model the inputs
`(d ⊕ h, f d)` and `((d+δ) ⊕ h, f(d+δ))` are merely *distinct*, hence their images independent; in the real
compression they differ by the low-weight pattern of §1 in word 7 of block 1 (plus a pseudo-random ΔP in
words 8–15), and §2 measures how many rounds it takes for "distinct" to become "independent".

## 4. Combination with D1 (`d1_combination.py`)

The D1 attacker chooses `(a, a')` and knows `Δh = hash_aux(a) ⊕ hash_aux(a')`; with a free public tweak the
block-1 difference is `Δh ⊕ T`, `T = (d + δ) ⊕ d`. Can `δ` be used to cancel bits of `Δh`?

**Cancellation lemma (exact; exhaustive over all `(δ, L)` at w = 8, 10, 12).** For every pattern `L ≠ 0`
below the top bit, `max_δ P_d[(d + δ) ⊕ d = L] = 2^-wt(L)`, attained by `δ = L` (the no-carry event
`d ∧ L = 0`). Proof: the XOR-difference bit is 1 exactly at the "free" positions `δ_i ≠ c_i`, where the carry-out
`c_{i+1} = d_i` is a fresh coin; elsewhere the carry is preserved and the difference bit is 0 — one coin per
set bit of `L`, nothing else. (Mod `2^w` the top bit is free since its carry-out is discarded — exact count
`2^{w − wt(L) + L_{w−1}}`, also verified; mod `n` there is no free bit, only the `2^-256·δ` wrap term.)
Consequences: (i) cancelling `b` bits of `Δh` costs probability `2^-b` — one factor 2 per bit; (ii) the success
is **not observable** (it depends on secret low bits of `d`), so the attacker pays `2^b` repetitions of the
*downstream* attack, not `2^b` hashes; (iii) the tweak can only touch the low window of word 7.

**Reach curves.** `w(q)` = expected minimum weight over `q²/2` uniform differences; `w_T(q, b, j)` = the same
when the attacker may additionally cancel up to `b` set bits inside the low `j`-bit window at luck budget `2^-b`;
fair baseline = `w` at `2^b` more pairs.

| log₂ q | w(q) | w_T, j=32: b=1 | b=4 | b=8 | b=16 | b=32 | baseline with 2^b more pairs: b=8 | b=16 | b=32 |
|---|---|---|---|---|---|---|---|---|---|
| 20 | 72.67 | 71.67 | 68.68 | 64.92 | 60.82 | 60.37 | 67.10 | 62.07 | 53.20 |
| 30 | 59.72 | 58.72 | 55.74 | 52.23 | 48.75 | 48.38 | 55.29 | 51.18 | 43.76 |
| 40 | 49.24 | 48.24 | 45.30 | 42.07 | 39.06 | 38.73 | 45.52 | 42.04 | 35.63 |
| 50 | 40.37 | 39.37 | 36.50 | 33.55 | 30.92 | 30.63 | 37.18 | 34.15 | 28.55 |
| 60 | 32.69 | 31.69 | 28.93 | 26.27 | 23.93 | 23.68 | 29.89 | 27.25 | 22.31 |
| 70 | 25.94 | 24.96 | 22.35 | 19.91 | 17.86 | 17.66 | 23.50 | 21.13 | 16.76 |
| 80 | 19.98 | 19.01 | 16.58 | 14.45 | 12.64 | 12.45 | 17.80 | 15.74 | 11.86 |
| 90 | 14.74 | 13.78 | 11.56 | 9.67 | 8.01 | 7.87 | 12.80 | 10.94 | 7.67 |

Gain: exactly `≈ b` bits of weight for `b ≤ 8`, saturating at ≈ 12 bits (the window holds only ~16 set bits of
a random `Δh`, fewer for a minimum-weight one; j = 16 saturates at ≈ 6). Against the fair baseline the tweak
is ahead by at most 2–3 bits (b = 8–16) and behind for b = 32, before accounting for (ii). The marginal cost
of one bit of weight via more aux pairs is `F(w)/F(w−1) ≈ (257 − w)/w`: 1.1 at w = 128, 1.6 at 100, **2.0 at
w = 85.7**, 3.0 at 64, 7.1 at 32, 15 at 16 — so the tweak's 2-per-bit is cheaper only below weight 86, where
it adds at most the dozen bits of the window. **The combination adds no qualitatively new reach to D1.**

**The tweak alone is the finding.** With deterministic aux (`Δh = 0`) and `δ = 1`, the attacker gets a
weight-1 difference in bit 0 of `t_7` with probability 1/2 (≤ 4 w.p. 15/16, ≤ 16 w.p. 1 − 2^-16), while the
D1 aux attacker needs `q ≈ 2^125.5` hashes for an expected minimum weight 1 (`2^115.6` for 4, `2^87.4` for 16).
This is "a tweak family yielding low-weight single-word differences with non-negligible probability", to be
fed to D5's differential search as the input difference `(0^224 ‖ 0…01)` in block 1 with ΔP pseudo-random.
It requires a *small* public tweak; the tweaks in deployed protocols (BIP-32: HMAC output; Taproot:
`H(P ‖ root)`) are full 256-bit values with E[wt] ≈ 128 (and wrap ≈ 90 % of the time), which gives the D1
attacker nothing.

## 5. Interpretation

**What the ROM guarantees.** `Neo/D4Tweak.lean`: for *any* public-key map `f`, two nonces under `d` and
`d' ≠ d` with the same mask `h` are independent uniform (`related_key_nonce_indep`, `tweak_nonce_indep`); the
only requirement is that the two oracle inputs differ, and the masked coordinate alone makes them differ.
Additive tweaks, the `mod n` wrap and the even-y negation are all covered (`tweak_ne`, `tweak_mod_ne`,
`neg_mod_ne`). In the ROM, related keys are harmless, and this needs nothing about `f` — not even injectivity,
which is consumed only in the cross-key / different-mask statement. Rewriting the model with `P = f d` changed
no theorem's hypothesis list: **no T1–T6 statement silently relied on `P` being independent of `d`.**

**What the real construction must satisfy.** The ROM's "distinct inputs ⇒ independent outputs" must be
delivered by the compression function on inputs that differ by the pattern of §1: with probability 1/2 over the
secret, a *single-bit* XOR difference at bit 0 of word 7 of block 1 (δ = 1; bit `j` for δ = 2^j; weight ≤ 4 with
probability 15/16), together with a pseudo-random difference in the eight `P` words — a related-key setting
for `C(S1_nonce, ·)` with the lowest-weight key difference possible, obtained *without* any control of aux
(D1 needs `q ≈ 2^125` aux hashes for the same expected minimum weight). The property required is that this
difference, read at round 7 and mixed for 57 more rounds of block 1 and all rounds of the message blocks,
leaves no detectable or exploitable structure in `(rand, rand')` — i.e. related-key indistinguishability of
the Davies–Meyer compression under weight-1 differences in the last key word. The measured floor for the
statistics of §2 is seven rounds of diffusion after the word is read: `R = 7` for the final nonce (total key
recovery, two signatures), null from `R = 8` at N = 2^20; the raw block-1 state keeps visible structure to
`R = 14`. The gap between 7 and 64 rounds is the same gap phase 1 reported for marginal statistics, measured
here on a strictly stronger (differential) battery and a strictly weaker (lower-weight, uncontrolled-aux)
attacker assumption.

**Honest scope.** (1) Small public tweaks are an *assumption* of this direction: the tweaks of deployed
protocols (BIP-32 unhardened children: an HMAC-SHA512 output; Taproot: `hash_TapTweak(P ‖ root)`) are
full 256-bit values, for which the XOR difference has weight ≈ 128 (and `d + δ ≥ n` for most keys), so no
low-weight related-key difference arises in practice; a "key + small counter" derivation would create one.
(2) The low-weight case also needs the two normalisations to agree (probability 1/2, publicly known) and the
same aux (deterministic mode or repeated aux); with fresh random aux per signature Δh is uniform and the
tweak difference is irrelevant. (3) The even-y negation `d ↦ n − d` gives a *high*-weight difference
(E ≈ 191), not a low-weight one; DIRECTIONS' phrase "the same phenomenon" is true of the mechanism, false of
the weight. (4) Combining a free small δ with D1's chosen aux cancels at most ≈ 12 bits of the minimum-weight
difference at a cost of `2^b` *unobservable* repetitions for `b` bits — no new reach.

**Finding (per DIRECTIONS D4 "counts as a finding").** The tweak family `δ ∈ {1, 2^j}` with deterministic aux
yields single-bit, single-word XOR differences on the secret block with probability 1/2, confined to word 7
for `δ < 2^31` with probability ≥ 1 − 2^-(32−j); this is the input difference D5's differential search should
be seeded with (block 1: `(0^{224} ‖ 2^j)`, plus the pseudo-random ΔP in words 8–15 — or ΔP = 0 for the
fixed-P lower bound). No theorem T1–T6 depended on `P` independent of `d`. Reduced-round ground truth:
identical nonces and two-signature key recovery for `R ≤ 7`; no deviation of the measured kinds for `R ≥ 8`.

**Next step (status).** (a) Lean: the `R ≤ 7` statement for the real schedule geometry is proved in
`Neo/D4Reduced.lean` (§3.1). (b) Trail-guided statistic: the first step of any trail — the signed modular
difference entering block 2 — was fixed by conditioning (`fixedP_1bit_sign`), and the battery is still null at
R = 8–10 (§2.2); the next trail-guided step needs the characteristic itself. (c) Hand-over to D5's SAT
search: §7 gives the exact seed. The statistical ladder of D4 is exhausted at seven rounds of diffusion;
the remaining rung is the differential-search tool.

## 6. Surprises, and what was not expected

1. **One rule explains the whole table.** Deviation iff ≤ 6 rounds of diffusion after the differing word is
   read, null at 7 — identical in block 1 and block 2, at N = 2^17, 2^19 (sign-conditioned) and 2^20, with
   or without ΔP, with random or fixed `m`, with or without the sign of the modular difference known.
   Compared with phase 1's marginal battery (R ≤ 3–4 on the whole pipeline) the paired battery reaches almost
   twice as many rounds *after the word is read*, the expected gain of a chosen-difference test; it does not
   change the picture at 64 rounds.
2. **Including `P` in the hash is not what kills the related-key structure.** `fixedP` is as null as `real`
   from the first R where anything is read; the construction's "key enters twice" (XOR-masked and through
   `f`) buys nothing against *this* attacker at these round counts — seven rounds of diffusion do the work.
3. **The even-y negation is a high-weight difference** (E[wt] = 191.5), because the top 128 bits of
   secp256k1's `n` are all ones; DIRECTIONS' "the same phenomenon" is true of the mechanism, false of the
   weight.
4. **The free-tweak cancellation lemma has a boundary term.** Mod `2^w` the top bit is free (carry-out
   discarded), so the first exhaustive check failed; the exact count is `2^{w − wt(L) + L_{w−1}}`. Mod `n`
   there is no free bit, only the `δ/(n−1)` wrap term with conditional weight ≥ 191.
5. **Full-size tweaks wrap.** For a Taproot-shaped δ, `d + δ ≥ n` for ≈ 90 % of keys, and conditioning on
   no-wrap makes `d` non-uniform (MC mean 129.1 vs chain 127.5) — a bookkeeping trap, not a law failure;
   both values are ≈ 128, which is the only thing that matters for such δ.
6. **Nothing in T1–T6 depended on `P ⟂ d`.** The expected "silent dependence" does not exist; injectivity of
   `f` is needed exactly for the cross-key/different-mask case and nowhere else.

## 7. Hand-over to D5 (differential search seed)

The exact related-key setting to search, in the real layout `(S1_nonce, t ‖ P)`:

* input difference, block 1: `ΔW_7 = 2^b` (`b = 0` for δ = 1; `b = j mod 32` for δ = 2^j), all other `ΔW_i = 0`
  for `i < 8`; `ΔW_8 … ΔW_15 = ΔP` pseudo-random (real) or `0` (fixed-P lower bound);
* the signed modular difference is known exactly to a d-known attacker and to half the pairs otherwise:
  `t'_7 − t_7 = +2^b` iff bit `b` of `t_7` is 0;
* the state difference after block 1 at `R = 8` is `(±2^b, 0, 0, 0, ±2^b, 0, 0, 0)` (modular), weight-1 signed in
  two words — the starting point for the block-2 characteristic over the message block `m ‖ pad` with an
  attacker-chosen `m`;
* the generators: `reduced_nonce.nonce_vec` / `nonce_vec_state1` and `reduced_round_study.make_pairs(…,
  single_bit=True, sign=True)` produce the pair stream for any R; the statistics in `pair_stats` are the
  battery that a found characteristic must beat (per-bit bias 0.005 at N = 2^20, repeat probability 2^-18.4).
* probability that the secret realises the single-bit case: 1/2 (δ = 2^j); ≤ 4 bits with probability 15/16
  (then the input difference is a run `2^b … 2^{b+3}`).

What D5 should return: a certified or heuristic lower bound on `−log₂ p` for any characteristic from this
input difference through `8 + R` rounds (block 1 from round 7, then block 2), as a function of R, and the first
R at which the best characteristic's probability falls below `2^-18.4` — that number, not the statistical floor
of §2, is the honest "how far from 64" for the tweak family.

## 8. Reproduction

    cd experiments/d4
    ../../.venv/bin/python -W ignore reduced_nonce.py                       # self-test (R=64 == bip340.py)
    ../../.venv/bin/python -W ignore tweak_difference.py                    # ~5 min (exhaustive 2^32)
    ../../.venv/bin/python -W ignore d1_combination.py                      # 1 s
    ../../.venv/bin/python -W ignore reduced_round_study.py --logn 17 --keys 256 --variants real,fixedP
    ../../.venv/bin/python -W ignore reduced_round_study.py --logn 17 --keys 256 --variants fixedP_1bit,state1 --tag d4_reduced_round_model
    ../../.venv/bin/python -W ignore reduced_round_study.py --logn 17 --keys 256 --deltas 1,2^31,2^255 --rounds 8,9,10,12,16,64 --variants fixedP_1bit_fixedm --tag d4_reduced_round_fixedm
    ../../.venv/bin/python -W ignore reduced_round_study.py --logn 20 --keys 256 --deltas 1 --rounds 8,9 --variants fixedP_1bit_fixedm,fixedP_1bit --tag d4_reduced_round_n20
    ../../.venv/bin/python -W ignore reduced_round_study.py --logn 19 --keys 256 --deltas 1,2^31 --rounds 8,9,10 --variants fixedP_1bit_sign,fixedP_1bit_sign_fixedm --tag d4_reduced_round_sign
    cd ../.. && export PATH="$HOME/.elan/bin:$PATH" && lake build Neo.D4Tweak Neo.D4Reduced Neo.D4Cross
    lake env lean experiments/d4/lean_sanity.lean      # R=7/16 values + axioms, ~2 s

## 9. Follow-up (D3 × D4): related keys across *different* messages

Session of 2026-12-16 (Hermes; codex astra-6.3 for theory, sol-6.1 for measurement, briefs and logs in
`archive/session-repos/d34-*`). Question: D4 above pairs the two related keys on the *same* message, and
D5 §3 rules out local-collision characteristics because the nonce layout leaves "no message freedom".
But D3 (REPORT §10, R1/R2) notes that the adversary may sign *different* messages under the two keys, and
every message block after the chaining value `S₂` is attacker-chosen in all 16 words. So D3 × D4 is a
**related-state, free-message-difference** setting in block 2: input state difference fixed by the tweak,
`Δm` free, target `rand = rand'` (equal nonces across keys on different messages, hence `d` by
`two_sig_recover`, which does not need the messages to agree). This is the one place the two directions
could combine, and it had not been run.

### 9.1 What is exact (Lean: `Neo/D4Cross.lean`, builds, 0 `sorry`, all 15 theorems on `propext,
Classical.choice, Quot.sound` only; numerics N = 2¹⁶ agree)

* `rounds_tweakBlock_eight`: after block 1 with `+α` in word 7, the two chaining values differ by **exactly**
  `(α, 0, 0, 0, α, 0, 0, 0)` at `R = 8` (signed modular, for every base state and block; words 8–15 unread).
* `rounds_tweakBlock_shift`: for `R = 9, 10, 11` words `(R−8, R−4)` differ by exactly `α`; from `R = 12` no
  word is determined (astra Lemma 4, finite witnesses for `R = 12…64`).
* `tweakBlock_entry_ne`: the identical-nonce regime of `tweak_nonce_eq_word7` ends at **exactly `R = 8`**;
  `tweak_coincide`: for `R ≤ 7` both keys process *every* message list from the same state (`mdR_append` is
  the abstract continuation identity, D3 R1).
* Same message: agreement **impossible for `R ≤ 8`** (astra Lemmas 1–3: the six shifted output words of the
  last step force `Δa, Δb, Δc, Δe, Δf, Δg` to vanish at its input, which back-propagates to `Δa[0] = α ≠ 0`;
  also **unsat** in the difference model, cell `R8_b31_V1_same_block`). For `R ≥ 9` it is a fixed-block
  collision with a prescribed difference — no freedom, ≈ `2^-256` (0 in 2²⁰ samples) — not a theorem.
* **No block pair works for `R = 1…7`**, even with unrestricted round words (astra Lemma 2): `P_R = 0`.
* `two_meas_fiber`: two measurements linked by a public relation `k' = f k` are compatible with exactly the
  fibre of `k ↦ f k − a·k` (D3 Lemma 7 with the tweak term); `f = id` gives the unique pair (`two_meas_fiber_id`).

### 9.2 What the free message difference buys (difference model, Lipmaa–Moriai-type addition rule verified
exhaustively to width 7, `lmrule.py`; Ch/Maj exact identities; weight W = −log₂ p under independence)

`P_R := sup over block pairs of Pr[agreement over uniform S₂]`. Minimum weight of a steered path from
`(α,0,0,0,α,0,0,0)` to equal outputs, exact CNF (`d34-steer-search/cells`):

| R | b | layout | optimum W | status |
|---|---|---|---|---|
| 8 | 0 | same length / different lengths | **101** | proved optimal (both) |
| 8 | 31 | same length / different lengths | **92** | proved optimal (both) |
| 9 | 31 | same length | **148** | proved optimal |
| 9, 10 | 0 | — | ≥ 65 | lower bound (session killed at write-up) |
| 8 | 0, 31 | "difference rides the shift register, re-injected at round 7 only" | **impossible** | unsat — parity: the forced pre-final difference is `H = α`, so `Δw₇ = −2α`, not a one-bit XOR (astra Lemma 3) |
| 8 | 31 | same block | **unsat** | = §9.1 |

Monte-Carlo at R = 8 with the optimal witness pattern: 0 agreements in 2²² states (95% bound `p ≤ 8.8·10^-7`;
the model value 2⁻¹⁰¹ is far below any sampling floor, as expected). Greedy pattern search on 2¹⁸ states per
cell: no gradient (all candidates score 0). Rig: 0/2¹⁸ agreements for every strategy at `R = 8..12`.

**Reading.** The D3 freedom is real and quantifiable: it lowers the cross-key nonce-collision cost from
≈ 2⁻²⁵⁶ (same block) to 2⁻⁹²…2⁻¹⁰¹ at `R = 8` and ≥ 2⁻¹⁴⁸ at `R = 9` — and that is all it does. It is not
an attack (D4's key-recovery floor stays at `R = 7`); it is the honest statement of *how far* message freedom
reaches: **155–164 bits of help at `R = 8`, fewer at every further round**, with the per-round cost rising
fast (astra Lemma 7: `P_R ≤ 1/3 + (2/3)·4^-(32−b)` for `R ∈ {8, 9}`).

### 9.3 Why nothing survives `R = 9` in the real layout: the known-difference horizon

At `R = 9` block-1 word 8 is read, and its copy-1 value carries the public `ΔP₀ = ω`. The exact family of
the block-1 output difference is `V = (Q+P, α, 0, 0, Q, α, 0, 0)` with `P, Q` given bit-level by carry runs,
rotated signs and the Ch/Maj selectors (`d34-rig` REPORT; `d34-family-law` Lemma 1; checked on 98,304 rows).
Its support is **exactly 2⁶⁴ at `b = 0`** (constructive: `A = E = all-ones` lets both heads range freely) and
≥ 2⁵⁸ at `b = 31`; first-hand, 64,787 distinct vectors in 2¹⁶ samples, top mass 2⁻¹⁴. So from `R = 9` on the
adversary who knows only public data cannot list the possible input differences to block 2 at any useful
resolution: the "relation family" has no horizon beyond `D = 0` (family-law: last successful depth 0 for both
`b`). Selecting among `q` public related keys helps only through `ω`: mean waiting time `2^32/G` for
weight-`≤ w` `ω` (2³² for `w = 0`, 2¹⁷ for `w = 4`).

### 9.4 Corrections made along the way

The briefs asserted "same block ⇒ impossible because the round chain is a bijection". That is false as a
theorem (`compress` is not injective: at `R = 1` word `b` of the output is `2·b`); astra found the error
independently and *proved* the statement for `R ≤ 8` by other means; a `CORRECTION.md` was committed into all
four session repos mid-run. Two brief expectations were also wrong and reported as such by the sessions: the
linearised-Ch/Maj control does **not** produce frequent agreements (the modular additions remain), and summed
local weights are a model score, not a probability (astra Lemma 8: the round reuses `t1`, so independence
fails). The steer-search session was killed by the provider's content filter at the write-up stage, after all
experiments; its cells are archived and the numbers above are read from them.

### 9.5 Status against DIRECTIONS

D4's escalation ladder is now exhausted: the statistical rung ended at seven diffusion rounds (§2), the
differential-search rung seeded with the tweak difference is answered for the only layout where it could
matter (`R = 8`: 2⁻⁹²; `R = 9`: ≥ 2⁻¹⁴⁸) and is structurally closed beyond by the 2⁶⁴ family. The reduction
to write down is: *cross-key nonce collision with message freedom ⇐ a difference path of weight ≤ 92 for
the 8-round Davies–Meyer compression with prescribed sparse input difference* — a property of the real
SHA-256 compression, not of the construction.

Files: `Neo/D4Cross.lean`; `archive/session-repos/d34-{steer-theory,steer-search,rig,family-law}/`
(REPORT.md, RESULTS.md, code, cells, run.log each); `_coordination-d34/` (brief correction, addition-rule
verifier, F1/F2 sanity, axioms check).

## 10. Taproot-shaped tweak at reduced rounds (measured, 2026-12-16; `taproot_row.py`, `results/d4_taproot_row*.json`)

§1 and §5 inferred from the weight law that a full-width tweak gives the adversary nothing; this section
measures it. Pair = the two signing scalars of **one internal key** under BIP-341: `seckey` (even-y
normalised `d`) and `d_sign` = BIP-340 normalisation of `(seckey + t) mod n`, `t = int(hash_TapTweak(P ‖ h))`
with `h` 32 random bytes (resampled if `t ≥ n`), wrap included (141/256 keys wrap; 138/256 need no
BIP-340 flip of `Q`). Same aux and same message for both (the repeated-aux precondition); blocks
`(seckey ⊕ h_aux) ‖ x(P)` and `(d_sign ⊕ h_aux) ‖ x(Q)`, i.e. the real `ΔP` too. 256 keys, N = 2¹⁷ pairs per R,
the §2 statistics, three-seed synthetic null (no false positive) and planted calibration (ε = 0.01 caught at
|z| = 8.05, ε = 0.005 not).

| R | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 12 | 16 | 64 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| flagged | **xor/mod/k** (max\|z\| 362, mean XOR wt 64) | **xor/mod/k** (max\|z\| 50.3, `k` 10.6, per-word repeats 6) | – (3.55) | – | – | – | – | – | – | – | – | – | – (3.38) |

Input XOR weight `seckey ⊕ d_sign`: mean 128.7 (min 105, max 149), as the §1 law predicts for a
full-width `δ`. **Floor: R = 2** — the difference touches every key word from round 0, so the paired
statistics lose it at three rounds, versus seven for the single-bit word-7 tweak of §2. This is the same
floor as phase 1's marginal battery on the whole pipeline and strictly below every other row of this
direction. The Taproot row is therefore closed by measurement, not inference: with the real tweak, the
real public keys and even the repeated-aux precondition granted, nothing is visible from R = 3.
