# Corrections to the phase-4 briefs (post-session review)

The briefs are kept as issued (for the record). These are the statements in them that were **wrong**,
what the sessions found, and how the results must be read. Several were caught by the sessions
themselves (flagged as "specification conflicts" rather than silently patched); the rest by the
coordinator's review.

## Anchors that are false
| brief | brief said | why false | corrected statement |
|---|---|---|---|
| f3-rx (a) | constants 0 + XOR selectors ⟹ `D_σ = 0` for every S at every R, σ | modular addition does not commute with rotation (carries do not rotate) | rotational property of `x+y` holds only with probability ≈ (1+2^−t)(1+2^{t−n})/4 for rotation by t; the linear+rotation part alone is equivariant, the additions are not |
| f3-rx (b) | constants 0 + real selectors ⟹ per-bit defect at R=1 equals P(selector bit changes under rotation) | bitwise selectors (`Ch`, `Maj`) always commute with rotation — rotating all inputs rotates the output exactly | the R=1 defect comes from the additions only; selectors contribute nothing to the equivariance defect |
| f3-invariants (control) | constants 0, `Ch/Maj → XOR`, `Σ → identity` ⟹ word parity is invariant | modular addition does not preserve word parity (carries move bits between positions) | only the low bit is preserved by addition; the parity control must use XOR instead of addition in the toy round |
| f6 | O(1) inversion of the map for R ≤ 15 from one output | the two-compression map is `y = z + P_R(z)` — a fixed-point problem; the bijective prefix is unreachable from y alone | O(1) inversion holds for the **first compression given its output z**; from y alone the best procedure is guess-then-invert with exponent g(R)=min(8,R−16) (original words) / min(8,R−16)…(expanded), reaching 8 at R = 23/24 |
| f7 (anchors) | input 145 B / 3 blocks; index byte offset 144; equality for R ≤ 5; support 256 at R = 6 | the 64-byte tag block is part of the hashed input; word 4 is read at round index 4; a bit-24 flip is a carry-chain event, not the top-bit law | input 209 B / 4 blocks, index at offset 208 = block 3, byte 16 = word 4, bit 24; `out(0)=out(1)` for R ≤ 4; R=5 deterministic `2^24` in words a, e; R=6 two-active-round law with top-1 ≈ 2^−9 (`f7_construction_a_check.py`) |
| f7 (construction C) | "C at R=64 equals `hmac.new(PRK, P‖byte(i)‖0x01)`" while the formula was the raw hash `H_R(PRK‖P‖byte(i))` | the formula and the self-test describe two different functions | C = raw hash (as measured); the keyed expand step `HMAC(PRK, info‖counter)` is HKDF-Expand and was measured separately as C-expand |
| f3-funcgraph (task 5) | "for R ≤ 16 the map `compress(·, B, R)` is a permutation of the state" | the Davies–Meyer feedforward `rounds(s) + s` is non-injective already at R = 0 (exhaustively verified collision at width 3) | the random-*mapping* law is the reference at every R; the session did so |
| f4-exhaustive (task 2a) | "the output distribution over all secrets should be exactly uniform (the iterated map is a bijection of the secret through rounds 0–7 and a bijection of the state afterwards)" | rounds 0–7 are a bijection of the free words, but each later `compress(·, B)` is a Davies–Meyer map, not a bijection | the output law is the occupancy law of a k-fold random DM composition (support ratio 1 − e^(−(1 − e^(−(1 − e⁻¹)))) = 0.374 for three maps at u = 3; exact data match to four digits — `f4-exhaustive/COORDINATOR_NOTE.md`) |

## Framing that produced the wrong object
- **"Penultimate word / two positions before the end" (f1-smallwidth, f3-spectrum, f3-learned
  briefs).** A changed word at a fixed distance from the *end* has a constant number of active
  rounds whatever r is. The sessions (f3-spectrum explicitly, f1-smallwidth by its "uniform state
  after injection" convention) used injection word 0 with r = total rounds, which is the correct
  active-round reading. The coordinator's first classifier sweep (`sweep_v1_bugged.py`) had exactly
  this bug — every cell measured 1–3 active rounds and read ≈100 %; its rows are withdrawn
  (`results/sweep_v1_BUGGED_do_not_use.jsonl`). `sweep.py` v2 fixes the injection word (j = 0 or 4).
- **f2 V-sum "universal cancellation".** Requiring `Σλ_j A_j k_j = 0` and `Σλ_j C_j x = 0` for ALL
  `(k, x)` forces λ = 0: the variant as posed is vacuous (astra proved it). The bounded-target
  claims in the f2-solver brief ("plain trees absorb E when 2^s is below the tree resolution";
  "enumeration over E is no cheaper than brute force for 2^s ≥ √p") were both refuted by measurement:
  the tree has no error tolerance (a planted error of 1 can fail), and enumeration over a √p-sized
  set is cheaper than the whole field at equal cost per candidate.
- **f5 "normalisation family" `H = [n − D]`.** This is the XOR image of the additive-inverse map — a
  *two-key* (related-key) object, not the single-key even-y normalisation (which keeps an independent
  uniform mask and is inert by the session's theorem). The session's exact law of `D ⊕ (n − D)`
  (support 1 781 292 at width 32) belongs with D4.

## Result-reading corrections
- **f3-spectrum, width 32, bit-31 flip, r = 8, word 7, α = 6144 (z ≈ 7.7; replicated 8.4, 5.8):** not an
  8-round detection. Output word 7 at r = 8 is the e-word after round 4 (shift register), so this is
  the **5-active-round** e-word parity bias, identical count-for-count to the r = 5 / word 4 statistic
  (`COORDINATOR_NOTE.md` in the repo). Additive-character floor on this pair: r = 6; nothing at r ≥ 8
  after removing shift-register aliases. Effective active rounds of output word w: `r − j − δ(w)`,
  δ = 0,1,2,3 for w ∈ {0,4},{1,5},{2,6},{3,7}.
- **f7 floor tables:** with eight null seeds the q99.9 cutoff ≈ the null maximum (≈ 11 % of cells cross
  by chance); the "floors" of 48 and 64 are noise. B's floor 12 is the identity "HMAC index byte is
  word 12, unread before round 12"; the S4 floors of 8 (A, C) are "counter in words 8–9, first read at
  round 8". The genuine one-bit floor is **6–8 active rounds**, matching F1.
