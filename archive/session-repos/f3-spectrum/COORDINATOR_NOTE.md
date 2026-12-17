# Coordinator note (post-session review): the r = 8 "signal" is a 5-round statistic

**Do not cite the width-32, bit-31-flip, r = 8 entry (word 7, α = 6144 = bits {11, 12}, ratio 7.689,
Hoeffding bound 2·10⁻⁸) as an 8-active-round detection.** It is the e-word parity after round 4
carried unchanged through the shift register.

**Why.** With injection word 0 (round 0), the register shifts `f ← e, g ← f, h ← g` every round,
so after r = 8 rounds output word 7 (h) = e after round index 4 — a word that has experienced exactly
5 active rounds (rounds 0–4). The REPORT.md itself states the shift identity ("shifting this marginal
into word h gives the exact six-round curve…") but did not apply it to its own r = 8 maximum.

**Check (coordinator, 2^22 uniform states per seed, `arxw.compress_batch`).** The r = 8 / word 7 and
r = 5 / word 4 counts with α = 0x1800 are *identical* on the same states:

| seed | r = 5, word 4 | r = 8, word 7 |
|---|---|---|
| 11 | P(parity = 1) = 0.497785, z = −9.07 | 0.497785, z = −9.07 |
| 12 | 0.497668, z = −9.55 | 0.497668, z = −9.55 |

The session's 7.69 and the auditor's fresh-seed replications (8.40, 5.81; null at r = 10) are the same
5-round bias of ≈ −2.2·10⁻³ in the parity of bits {11,12} of the round-4 e-word.

**Reading.** A genuine 5-active-round GF(2) bias, consistent with the known floors (descriptors separate
at ≤ 6 rounds; the exact signed-offset law is known through 3) and with F1's sign-bit mechanism — not
a detection beyond them. Additive-character moments (M1, M3) at r ≥ 8 are within their uniform-reference
scales (max ratio 2.98); the informative M2 z-scores at r ≥ 8 are ≤ 4.42. The additive-character floor
on this pair is therefore **r = 6** (where M1 ratio 467 and the GF(2) baseline 900 both fire) and
**nothing at r ≥ 8** once the shift-register aliases are removed.

**Rule for all F3 tables.** Before reporting a (word w, r) statistic, map it back through the shift
register. With the injection at round j (0-indexed) and r evaluated rounds, the output word w has
been touched by the injection for exactly `r − j − δ(w)` rounds, with δ = 0 for w ∈ {0, 4} (fresh
a, e), δ = 1 for {1, 5}, δ = 2 for {2, 6}, δ = 3 for {3, 7} (e.g. word 7 at r = 8, j = 0: 5 rounds).
Report the effective active rounds `r − j − δ(w)`, not r.
