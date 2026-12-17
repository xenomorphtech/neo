# Research directions: BIP-340 synthetic nonce, phase 3 (proposal)

Date: 2026-12-16. Follows `REPORT.md` §§1–14, `experiments/d4/REPORT.md`, `experiments/d5/REPORT.md`
and `DIRECTIONS.md` (phase 2). Status: a *proposal* for continuation, written from the phase-2 record;
nothing below has been run. Working hypothesis unchanged from `desc.md`.

## 0. Where phase 2 left the map

Closed (ladder exhausted or reduction stated): D1 (difference-weight curves, exact), D4 (tweak law,
seven-round floor, D3 × D4 steered collision 2⁻⁹² at R = 8, `Neo/D4Tweak.lean`, `Neo/D4Reduced.lean`,
`Neo/D4Cross.lean`), D5 (floor R = 8 for every black-box descriptor; certified frontier R = 3–4), D7.1,
D7.3, D7.4 (Lean), D7.2 (paper proof only), D2 families F1–F6 (null), D3 catalogue (Lemmas 1–13).

Not run or not finished, by DIRECTIONS number:

| item | state | why it matters |
|---|---|---|
| D2.3 shared-suffix / chosen-tail analysis | **never run** | the only place the attacker has *full* block freedom against a *secret* state — see E1 |
| D1.3 / D4 reduction *formalised* | stated in prose only (REPORT §9, D4 §9.5) | the two publishable statements of phase 2 have no machine-checked form — E2 |
| D3.3 end-to-end two-signature recovery at R ≤ 3 | threshold proved (Lemma 11), demo not built | ground truth for E1's exploit shape |
| D3.4 converse (ROM independence ⇒ no relation) | not done | documents exactly what the real scheme loses |
| D5.3 degree bounds by division property | named as next rung, not attempted | the only route to a *certified* statement past R = 4 — E3 |
| D6 within-signer families at *reduced* rounds | absorbed into D2 at R = 64 only | no per-family R-floor exists |
| D7.2 Lean (adaptive bound) | paper proof, exhaustive at w = 2, 3 | last open formal item |
| D8 internal collision | listed in `archive/ARCHIVE.md` as `d8-collision`, **no directory exists** | hypothesis-1 cost curve never produced |
| D2 F4 marker `k₂₂₄`–`e₉₅` (z = 5.31) | screening flag, unreplicated | cheapest open item in the program |

Two structural facts from phase 2 point at where the remaining freedom is:

1. *The key block has no freedom to spend.* Rounds 0–7 of block 1 permute the eight key words (astra
   Lemma 10); the public key fills rounds 8–15; no local-collision characteristic exists because the
   attacker's only free words are consumed by round 7 against a fixed public IV (D5 §3). Every phase-2
   tool stopped at R = 7–8 for this reason.
2. *The message blocks are entirely the attacker's.* Every block after the chaining value
   `S₂ = C(S1_nonce, t ‖ P)` is chosen by the attacker in all 16 words (minus padding), and is processed
   from a state that is **secret and uniform** (Lemma 10 again, for the real 64-round function too:
   rounds 0–7 are identical at every R ≥ 8). Phase 2 measured this geometry only with the message
   fixed (D4) or with message *differences* used to steer a cross-key collision (D3 × D4). It never
   asked the direct question: what does a chosen message difference do to a *single* secret state?

Operating rules of `DIRECTIONS.md` §0 (ladders, power, change the algebra, replace the tool, attacker's
eye, files not prose, ground-truth generators, state reductions exactly) carry over unchanged.

---

## E1. The message block is the attacker's block: secret-IV chosen-message differentials

**Claim to test.** For a fixed signer `(d, a)` the nonce is `k = DM*(S₂, m ‖ pad)` with `S₂` secret
uniform and the whole message block(s) attacker-chosen. Two signatures on `m₁, m₂` give

    s₁ − s₂ = (k₁ − k₂) + (e₁ − e₂)·d ,

with `e₁, e₂` public. If a message difference `Δm` yields a *predictable* modular output difference
`k₁ − k₂ = Δ` with probability `p`, then `d = (s₁ − s₂ − Δ)/(e₁ − e₂)` from one successful pair, and
**the success is observable** without `d`: `R₁ − R₂ = Δ·G` on the public nonce points. So the attacker
filters `1/p` signature pairs by a point subtraction and recovers the key from the survivor. This is a
differential on the SHA-256 compression with a *secret* chaining value and a *chosen* message
difference — the setting of secret-prefix MACs, not of collision attacks — with no message
modification possible (the state is unknown) and therefore only probabilistic characteristics.
Nothing in phase 2 measured it. The same geometry appears, without any attacker choice, in a deployed
sibling:

* **MuSig2 (BIP-327) `NonceGen` — verified against the BIP text and vectors (2026-12-16,
  `experiments/e1/layouts.py`).** `rand = sk ⊕ hash_MuSig/aux(rand')` with `rand'` fresh per session, then
  `k_i = int(hash_MuSig/nonce(rand ‖ b1(len pk) ‖ pk ‖ b1(len aggpk) ‖ aggpk ‖ m_prefixed ‖ b4(len extra_in) ‖
  extra_in ‖ b1(i−1))) mod n`, `i = 1, 2`. The two secret nonces of *one* signer in *one* session are the
  same tagged hash on inputs differing in **one bit** (`0x00`/`0x01`, the last data byte). For the
  standard call (33-byte `pk`, 32-byte `aggpk`, 32-byte `m`, empty `extra_in`) the hash is 4 blocks, the
  difference is bit 24 of `W₄` of the last block (XOR weight 1, modular `+2²⁴`); `extra_in` moves it to any
  offset 0…55 (`W₁₂` in vector 1). Block 1 carries `rand`, so the chaining value into the last block is
  **secret and fresh per session**; every other word of every block is public and the 15 other words of
  the last block are attacker-influenceable through `m`, `extra_in` and (as co-signer) `aggpk`. Both
  points `k₁G, k₂G` are published in `pubnonce`; the partial signature is `s = k₁ + b·k₂ + e·a·d` with
  `b = hash_MuSig/noncecoef(aggnonce ‖ Q ‖ m)`. The BIP's rationale says nothing about why `i` is appended
  or about the two nonces being derived from one hash; the two-point nonce is justified by the AGM proof,
  which models the two as independent. FROST (BIP-445, draft) has the identical structure
  (`rand' = secshare ⊕ hash_BIP0445/aux(rand)`, index byte `b1(i−1)`; `W₅` bit 16 for the standard call,
  layout from spec text only).
  *Why a relation would matter here even without key recovery:* if `k₂ − k₁ = Δ` were predictable (and
  the attacker can **see** it hold, `R₂ − R₁ = Δ·G`), then `s = (1+b)k₁ + bΔ + e·a·d`, i.e. the signer
  has one effective nonce committed before the co-signer's choices fix `b` and `e` — the single-nonce
  setting that the second nonce exists to prevent, open to the Wagner/ROS concurrent-session attacks
  on a `p`-fraction of sessions.  (Check the MuSig2 paper's own threat description before citing it.)

  *Follow-up (2026-12-16, `musig/REPORT.md`; `Neo/MuSigDelta.lean`, `Neo/MuSigReduction.lean`).* The
  paper's threat description was checked (eprint 2020/1261 §2.1: the defence is that the honest signer's
  effective nonce `R₁ + b·R₂` moves with `b`; Drijvers/Wagner ≈ 2³⁹ at 128 sessions, Benhamouda et al.
  polynomial beyond log₂p sessions). **Under a seen offset `k₂ = k₁ + Δ` the share collapses**:
  `(σs − bΔ)/(1+b) = k₁ + (σe/(1+b))·a·d`, a one-nonce share whose nonce point `R₁` is `b`-independent
  (`collapse`, proved) — the concurrent construction applies verbatim. Demonstrated end to end on genuine
  BIP-327 shares (all 76 vectors pass) at reduced rounds: forgery verifies at R = 5 (deterministic Δ) and
  R = 6 (p ≈ 2⁻⁹). **Not key recovery** (`fiber`: consistent with every d); a single secnonce reuse becomes
  key-determining (`reuse_unique`). Only *exact, identified* offsets count (`partial_offset_no_collapse`),
  so the complete measure is top-q mass / Rényi-2 (`musig/floors.py`): top-1 < 2⁻²² from R = 7 (2²²
  states), white-box path model ≥ 2⁻²⁰ from R = 6 and ≥ 2⁻¹²⁸ from R = 8 (heuristic, ≈ 23 bits low at
  R = 6). Formal reduction with loss `n·q·(2⁻²⁵⁶+ε)/ℓ` (`instantiation`). Same structure in FROST/BIP-445
  (`z = d + ρe + cs`, `collapse_frost`; index byte W₅, floor one round later; the FROST paper samples
  `(d,e)` independently — Figure 2, 1.a) and in DeterministicSign (index byte W₁₀ bit 8: deterministic to
  **R = 11**); CounterNonceGen is NonceGen's layout. Design margin (`idx1`, `tags` variants) in
  `musig/results/floors.json`.

**Tasks.**
0. *Layouts.* Done for MuSig2/FROST (`experiments/e1/layouts.py`, vector-checked for BIP-327; BIP-445
   from spec text). Remaining: BIP-340 with |m| = 32 (one block after `t ‖ P`, words 0–7 free, words 8–15
   padding+length fixed) and |m| = 64 + ε (two blocks, first fully free).
0b. *Schedule freedom with a secret state.* In the MuSig2 last block the 16 words are public, so the
   expanded schedule `W₁₆…W₆₃` and its *actual* (value-dependent, modular and signed) difference are
   computable by the attacker per session and shapeable by the choice of `extra_in` content and length.
   Minimise the signed weight of the expanded difference over the attacker's public words, for each
   admissible position of the index byte. Exact; no secret involved. This is the first number E1 must
   produce for MuSig2 and it has no analogue in the BIP-340 key block.
1. *Expanded-schedule difference.* For the linear part of the schedule, the XOR difference
   `ΔW₀..ΔW₆₃` induced by `Δm` is exact and cheap. Compute, for each layout: the minimum weight of the
   expanded difference over all `Δm` with the padding words fixed to zero difference (a linear code
   problem; exact for low weights, ISD-style search otherwise); the weight for the MuSig2 one-bit
   difference. This is the Chabaud–Joux / Gilbert–Handschuh local-collision count for *this* layout,
   and the first number the direction must produce. → `results/e1_schedule_weight.json`.
2. *Characteristic search, secret IV.* Reuse `experiments/d5/charsearch.py` (Lipmaa–Moriai difference
   model) with the state difference **zero** at the block input, the message difference free (resp.
   fixed to the MuSig2 bit), and *no conditions on state bits allowed to be satisfied by choice*
   (every condition is paid probabilistically). Minimise `W = −log₂ p` of the modular output
   difference for R = 8 … 24 per block; report the best `Δm`, its `Δ`, and whether the padding words
   are respected. Compare against the same search with the D3 × D4 encoder
   (`archive/session-repos/d34-steer-search/encode.py`), which is already exact CNF.
3. *Reduced-round realisation (the D3.3 demo, generalised).* Implement the full attack end to end on
   reduced-round signatures: generate `(m₁, m₂)` pairs from the best characteristic, sign with
   `gen_sigs.py` at R rounds, filter by `R₁ − R₂ = Δ·G`, recover `d`, verify. Report the largest R at
   which it works and the signature count used. Then run with the MuSig2 layout (two nonces per
   session, `k₁ + b·k₂`). Ground truth as in DIRECTIONS §0.7: it must beat D4's R = 7.
4. *Known-key side.* `e = DM*(S₂', m ‖ pad)` from a *public* state. The same `Δm` acts on `e` with known
   state, so the attacker can precompute, for each candidate `Δm`, the exact `Δe` and choose pairs
   where `e₁ − e₂` has useful form (e.g. small, or a power of two) — this trades nothing in the key
   recovery but matters for the lattice variant: with `p` too small for one-pair recovery, many pairs
   with partial information become an HNP instance. State the threshold (D2 R6 has the formula).
5. *Reduction.* "Nonce secrecy for a fixed signer under chosen messages ⇐ the Davies–Meyer compression
   with a uniform secret chaining value is a PRF under message-difference queries" — i.e. the standard
   secret-prefix-MAC assumption — plus the composition loss of lensB. Write it with the exact
   quantity (`k₁ − k₂ mod n`, not `rand₁ ⊕ rand₂`) and the observability remark. Lean in E2.

**Counts as a finding.** A characteristic of probability above `2⁻¹²⁸` on the full-round message block
in either layout (this would be the first attacker-observable structure in the whole program); the
MuSig2 one-bit pair measurably non-independent at any R ≥ 8 (strictly stronger than the D4 floor,
and in a deployed scheme); the honest R-floor of the end-to-end recovery; the reduction statement.

**Escalation ladder.** schedule-weight count (exact) → difference-model search with secret IV →
end-to-end reduced-round recovery → MuSig2 layout → HNP/lattice with partial `Δ` → published
secret-prefix / HMAC-SHA-2 differential results (consult, do not rely) → Lean reduction (E2).

**Why first.** It is the one setting where the attacker has 16 free words per block *and* an
observable success filter, the one setting phase 2 planned (D2.3) and did not run, and it covers a
deployed construction (MuSig2) in which the low-weight difference is not an assumption but a fact of
the specification.

---

## E2. Make the two phase-2 statements machine-checked, with constants

**Claim to test.** Phase 2 produced two statements that are not in the BIP's security argument:
(i) small additive tweaks + repeated aux ⇒ a weight-1 XOR difference on the secret block with
probability 1/2 (D4); (ii) pad-extension ⇒ one nonce is a public function of another (D3 R1). Both
end in a reduction stated in prose. Rule §0.8 says a reduction *is* the finding; it is not finished
until it is a theorem with its constants.

**Tasks.**
1. *RKA reduction (D1.3 + D4).* Finite model: compression `C : State → Block → State` a uniformly
   random table *except* that the adversary may query `C(S1, (t ⊕ Δ) ‖ P)` for `Δ` in a family `Φ`
   (the tweak family of D4 §1 or the D1 reachable set). Theorem: nonce distinguishing advantage under
   `Φ` ≤ RKA-PRF advantage of `C` under `Φ` + lensB's `(C(K+1,2) + C(r,2))/N`. Then the exact law of
   `Φ_T` from `Neo/D4Tweak.lean`'s arithmetic. Compare the hypothesis side by side with HMAC-SHA-256's
   standing assumption (the ipad/opad related-key pair — same type, weight 8 per byte there, weight 1
   here); write that comparison down as a lemma about the two difference families, not as prose.
2. *Continuation reduction (D3.4).* `Neo/D4Cross.lean` already has `mdR_append` (continuation
   identity) and `two_meas_fiber` (D3 Lemma 7). Add: the two-signature system under R1 has exactly
   `|g_a⁻¹(b)|` solutions; for `f` a uniformly random function the expected number is 1 + (n−1)/n and
   the solver reduction of D3 Lemma 9–10 (`Θ(n)` forward queries); and the **converse**: in the ROM,
   for distinct inputs no deterministic relation `k₂ = f(k₁)` holds with probability above `1/N`. The
   gap between the two theorems is the exact statement of what MD costs here.
3. *E1's reduction* once E1 fixes its quantity (`k₁ − k₂ mod n`, observable via `R₁ − R₂`).
4. *D7.2 in Lean.* Decision-tree model of an adaptive `q`-query strategy; `|P[D = d, Y = y] − 1/N²| ≤
   q/N²` (separate tables) and `(q+1)/N²` (single table), with the width-2 witness for the `+1`.
   This closes D7.
5. Hypothesis table (DIRECTIONS D7.5) extended with E2's theorems: which statement needs RKA-PRF,
   which needs the MD continuation assumption, which needs neither.

**Counts as a finding.** Each theorem, with `#print axioms` standard and the constants explicit; the
HMAC comparison lemma; the D3 converse.

**Escalation ladder.** paper statement with constants → Lean finite model → Lean with the real
`compressR` where the statement is about R ≤ 16 (as `D4Reduced` does) → hypothesis table.

---

## E3. A certified algebraic statement past R = 4: degree bounds for the layout

**Claim to test.** D5's certified frontier is R = 3 (exact worst-case differences) and R = 4
(characteristic-model lower bounds). Cube testers *measure* full degree from R = 8 but certify
nothing. Division-property / monomial-prediction models give *provable* degree upper bounds per
round for ARX designs; nobody has built one for `t ↦ F_R(t)` on `(S1, t ‖ P)`.

**Tasks.**
1. Bit-vector division property model of one SHA-256 round (modular addition via the known
   carry-chain propagation rules; `Ch`, `Maj`, `Σ`, `σ` as bitwise/linear), MILP or SAT, validated
   against exhaustive degree at word width 4–8 on `arx.py`'s sanitised reference (lensB-style toy).
2. Degree upper bound of each output bit of `F_R` in the 256 key bits, R = 1 … as far as the solver
   goes; the first R at which the bound reaches 255 (the random-function value). Compare with the
   cube tester's R = 8 *measured* floor: a certified bound still below 255 at R = 8 would be a
   statement no black-box test can make.
3. Integral/zero-sum distinguishers derived from the bound (cube of dimension = bound + 1), verified
   empirically at the R where they are predicted and *not* beyond.
4. Same for the message-block map of E1 (state fixed, degree in the message bits).

**Counts as a finding.** A certified degree < 255 at any R ≥ 8 on the real layout; otherwise the
certified-frontier table (tool × R) with division property added, replacing D5 §7's last row.

**Escalation ladder.** toy-width validation → word-level (coarse) division property → bit-level →
monomial prediction with exact degree → E1 layout.

---

## E4. Deployed configurations: which reduction applies where

**Claim to test.** Every phase-2 reduction has a precondition on how the signer is *used*: repeated or
deterministic aux (D4, D3), small additive tweaks (D4), signing a message and its pad-extension (D3),
two nonces from one hash call (E1/MuSig2). Whether any of them is met in practice has not been
checked; the reports say "deployed tweaks are full 256-bit values" from the specifications alone.

**Tasks.**
1. *Table of configurations.* For BIP-340 default signing, BIP-327 MuSig2, the FROST draft, BIP-32 /
   BIP-86 / Taproot tweaks, and the common signer libraries (libsecp256k1 `schnorrsig_sign32` and
   its `aux_rand32` contract, the Python/Rust/Go reference implementations, hardware-signer firmware
   that is open): what `a` is actually passed (fresh RNG, counter, zero, caller-supplied), whether
   deterministic mode is the default, what tweak families reach the signing key, and whether the
   same key signs attacker-chosen messages. → `experiments/e4/configurations.md`, one row per
   (implementation, mode), each cell a citation to code or spec line.
2. *Map reductions onto the table.* For each row: which of D3 R1, D4 small-tweak, E1 chosen-message,
   E1 MuSig2-pair is live, and the cost the corresponding phase-2/3 result assigns to it.
3. *Design note.* The two sentences the BIP's security section does not contain (related-key under
   small tweaks with repeated aux; MD continuation under pad-extension) written as they would appear
   in a specification "Security considerations" paragraph, with the exact preconditions. No
   recommendation stronger than the results support.

**Counts as a finding.** Any deployed row where a precondition is met in practice (that converts a
model statement into an applicable one, whatever the cost); the design note.

---

## E5. D8, finally: the internal-collision event and its cost curve

**Claim to test.** The concrete hash-level event is `C(S1_nonce, t ‖ P) = C(S1_nonce, t' ‖ P)` for one
key and two aux values: identical nonces for every later message, nonce reuse, key recovery, and
attacker-detectable from a repeated `R`. DIRECTIONS D8 was never executed; D3 Lemmas 12–13 give the
ideal cost (`2¹²⁸`, independent of R) and say the reduced-round rung is meaningful only at toy width.

**Tasks.**
1. State the event with its ideal-cipher cost (lensB) and the best public fixed-IV collision results
   on SHA-256 (31 steps with 16 free words — verify the current figure; here there are 8 free words
   and a non-standard IV: state why the published technique needs the other 8).
2. Toy-width realisation: 8-bit-word SHA-256 shape (`arx.py` width parameter) with the exact layout,
   generic birthday cost vs best structural method at R = 8 … 64; the curve's shape, not its
   absolute value, is the deliverable.
3. The related-key companion with Δ from the D1 reachable set at `q ≤ 2⁴⁰` (weight ≥ 49): show it is
   no cheaper than generic at toy width.

**Counts as a finding.** A toy-width curve that departs from the generic birthday curve at any R; or
the documented statement that it does not, which is the honest "how far from 64" for hypothesis 1.

---

## E6. Loose ends (each ≤ one session)

1. **D2 F4 replication.** Fresh counter-aux dataset, N = 2¹⁷, the pair `(k₂₂₄, e₉₅)` and the five
   next-ranked pairs from `d2-empirics/RESULTS.md` fixed in advance, eight-seed null. Either closes
   the only unreplicated flag in the program or promotes it. → `results/e6_f4_replication.json`.
2. **D6 at reduced rounds.** The six D2 families through `reduced_nonce.py` at R = 4 … 16: the first
   per-family R-floor table (statistic × family × R). Cheap; the code exists.
3. **D3.3 demo** (if not subsumed by E1.3): two reduced-round signatures under R1 pad-extension,
   `f_R` affine words at R ≤ 3, key recovered end to end; dies at R = 4 as Lemma 11 predicts.
4. **D5.5 honesty line.** The 24/27/28/31/38-step generators exist (`variants.py`) but no statistic
   can see them; record once more, in `REPORT.md` §11, that this is expected and why (white-box only).
5. **Archive hygiene.** `archive/ARCHIVE.md` lists `d8-collision/` which does not exist; either
   restore it from `~/.hermes/cache/scratch/` or remove the line.

---

## Priority and allocation

| Order | Direction | Why | Lens |
|---|---|---|---|
| 1 | E1 | the only unexamined attacker geometry (16 free words, secret state, observable success); covers MuSig2's structural one-bit nonce pair | differential search + empirics |
| 2 | E2 | phase 2's two real statements are prose; a reduction is a finding only when it is a theorem | Lean |
| 3 | E6.1, E6.2 | cheapest closures; E6.1 is the one open flag | empirics |
| 4 | E3 | the only route to a *certified* statement beyond R = 4 | algebraic tooling |
| 5 | E4 | decides whether any model statement is live in deployed code | survey + spec |
| 6 | E5 | hypothesis-1 cost curve, never produced | structure |

Session exit criterion unchanged: a direction ends when its ladder is exhausted or its reduction is
a theorem with constants. "Consistent with the null" ends a rung.
