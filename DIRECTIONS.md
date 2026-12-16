# Research directions: BIP-340 synthetic nonce, phase 2

Date: 2026-12-16. Follows `REPORT.md` (phase 1). Working hypothesis, unchanged from `desc.md`:
**the construction has an undiscovered structural weakness.** Phase 1 found none, and its own
Section 6 explains why it could not have: it studied `rand` as a 256-bit string, under an honest
independent mask, observed directly, with GF(2) statistics and tools that stop at 3 rounds. None of
those four choices matches the attacker's situation. Phase 2 changes all four.

## 0. Operating rules for every session

These exist because phase-1 sessions stopped at the first "consistent with null". A null result is
a *measurement*, not a conclusion, and never the end of a direction.

1. **A direction ends only when its escalation ladder is exhausted** (each direction below has
   one) or when a reduction is *proved*: "exploiting X requires breaking property Y of full
   64-round SHA-256 compression, with resources Z". "No signal at N samples" is rung 1, not an exit.
2. **Every negative result is reported with its power**: the smallest effect it would have caught,
   calibrated on a planted weakness of the same kind, *and* a synthetic-null calibration of the
   statistic (the T3b lesson). A test without both is not a result.
3. **When stuck, change the algebra, not the sample size.** SHA-256 is ARX: structure invisible
   over GF(2) is often plain over Z/2³² or in signed-bit differences. Phase 1 proved this on itself
   (Direction 5): 62 output bits that are *linear* mod 2³² at R = 1 were classified "non-affine".
4. **When the tool stops scaling, replace the tool, not the question.** Naive Z3 bit-blasting at
   R = 3 is not "the honest limit": dedicated differential search reaches 27–38 rounds and cube /
   degree testers reach further. The limit of a direction is the literature's limit, not the first
   script's.
5. **Attacker's eye.** The attacker chooses `m`, often chooses or knows `a`, often knows additive
   key tweaks `δ`, and observes only `(R, s)`. Every experiment must be expressible as something
   this attacker can do and something this attacker can see. If it isn't, it is a model experiment
   and must say so.
6. **Deliverables are files, not prose**: a script in `experiments/`, a JSON in
   `experiments/results/`, a Lean theorem in `Neo/`, or a lemma with proof in the direction's
   `REPORT.md`. A session that produces only an argument has not finished.
7. **Keep the ground-truth generators.** `sha256_rounds.py` and lensC's `planted.py` must be run on
   every new statistic; if the new statistic does not catch a *more* rounds than the old battery
   (R = 3), it is not an improvement and the report must say so.
8. Do not change the hypothesis to make the result fit. If a direction yields a clean reduction to
   a well-known hard property of SHA-256, that *is* a finding: write the reduction down exactly,
   with the resource curve, and move to the next rung. The point of this phase is to replace
   "no weakness found" with "the weakness, if any, must be *here*, of *this* form, costing *this*".

---

## D1. Attacker-controlled aux = chosen related-key differences on the secret block

**Claim to test.** The BIP (line 161) says security does not depend on the quality of `a`; T6
proves it in the ROM. In the real construction, an attacker who *chooses* `a` (host → signing
device, caller-supplied aux, observable counter) knows `Δ = hash_aux(a) ⊕ hash_aux(a')` for every
pair, and obtains two nonce hashes on `t` and `t ⊕ Δ` with **identical** `S1_nonce`, `P`, `m`. That is
a chosen-XOR-key-difference attack on block 1 of SHA-256, observed through
`s − s' = (k − k') + (e − e')·d`. Phase 1's adversary (T7, inspect the whole table) is strictly less
realistic than this one and was the only adversarial setting studied.

**Tasks.**
1. *Difference-weight curve.* For `q` aux evaluations, the attacker has `q²/2` differences; the
   expected minimum Hamming weight is `w(q)` with `|{Δ: wt(Δ) ≤ w}| ≈ 2²⁵⁶/(q²/2)`. Compute the exact
   curve `w(q)` for `q = 2²⁰ … 2⁹⁰`, and the *structured* version: Δ confined to one 32-bit word,
   to the low bits of a word (carry-friendly), to the pattern of a published local collision in
   SHA-256's step function. Report which published related-key / local-collision difference
   patterns are reachable at which `q`. (Script: `experiments/aux_delta_curve.py`, exact
   combinatorics, no sampling.)
2. *Empirical differential behaviour.* Generate real `(a, a')` pairs with low-weight Δ (search
   with `q = 2²⁴–2²⁸`, weight ≈ 110–120 is what you will actually get; also plant Δ directly to
   simulate large `q`), sign the same `(d, P, m)`, and measure: XOR and modular differences of
   `rand`, of `k mod n`, and of `s − s' − (e − e')d` (the attacker-side quantity with `d`
   known, for calibration). Reduced-round ground truth at R = 8, 12, 16, 20, 24: at which R does
   a planted Δ of weight `w` leave a detectable output difference distribution?
3. *Reduction statement.* Write and (if possible) formalise in Lean: in attacker-aux mode, nonce
   secrecy for a fixed `(d, P, m)` is equivalent to the related-key PRF security of
   `t ↦ C(S1_nonce, t ‖ P)` under XOR key differences from the set reachable at cost `q`, with
   the composition loss of lensB Theorem 6. The ROM theorem T6 is the `q = 0` case.
4. *Deterministic mode specialisation.* `a = 0^32`: `t = d ⊕ c` with `c` public. Every hash-level
   structure now acts on `d` through a known constant. Repeat Direction 6's structured-key tests in
   this mode.

**Counts as a finding.** Any of: a reachable-at-`q < 2⁸⁰` Δ pattern that matches a published
related-key or local-collision characteristic for SHA-256 steps; a detectable output-difference
bias at R ≥ 24 (beyond current public collision attacks); the reduction of Task 3 stated with
explicit constants.

**Escalation ladder.** XOR Δ on `rand` → modular Δ on `k` → signed-bit Δ following a published
characteristic → use `d` known (calibration) → proper differential-search tool (D5) seeded with the
reachable Δ set → Lean reduction.

---

## D2. Study the signature, not `rand`

**Claim to test.** The attacker sees `(R, s)`, `k = ±k'` by `has_even_y(R)`,
`e = hash_challenge(R ‖ P ‖ m)`, `s = k + e·d`. Phase 1 never produced a single signature.

**Tasks.**
1. *Signer.* Extend `bip340.py` to full signing + verification against all official vectors; add
   `k`, `R`, `e`, `s` to `study.py`'s sample record.
2. *Attacker-side distributional tests.* On `k mod n` (not bits of `rand`): Bleichenbacher FFT bias
   detection over Z_n; LLL/BKZ on batches of `k` for short integer relations `Σ cᵢ kᵢ ≡ 0 (mod n)`;
   the HNP top-bit statistic. State explicitly the lattice-exploitable threshold (≈ 1 bit of bias or
   relations with ‖c‖ small) versus the 2⁻¹¹ detection floor; this is the sentence phase 1 should
   have contained. Then look for *structure*, not bias: relations between `k` and `k'` when
   `has_even_y` flips, between `k` and `e` (both are SHA-256 of inputs sharing `P ‖ m`).
3. *Shared-suffix known-key analysis.* After block 1 (`t ‖ P` vs `R ‖ P`), nonce and challenge are MD
   iterations of **identical blocks** (`m` + padding) from two different states, i.e. Davies–Meyer
   `E_m(·)` with a public key `m` the attacker chooses. Search for chosen message tails that degrade
   mixing of the state difference: tails whose expanded schedule `W_t` is degenerate (all zero,
   all equal, periodic), tails that make the step function an involution on some subspace, tails
   matching known-key distinguishers for SHACAL-2. Measure dependence of `(rand, e)` on the state
   difference under such tails at reduced rounds; find the R at which chosen tails beat random tails.
4. *Law of the final nonce.* Lean: law of `k` given the even-y negation (`Reduction.sign_pair_fiber`
   exists; no theorem about `k` does). State what the attacker learns from `R`'s parity (nothing
   beyond the public bit, in the ROM) and formalise.

**Counts as a finding.** Chosen message tails measurably weaker than random at R ≥ 24; any
detected relation between `k` and `e` beyond what `R`'s parity explains; the HNP threshold statement
placed in the report.

**Escalation ladder.** bit statistics on `k` → mod-n lattice tests → chosen-tail known-key search at
reduced rounds → published SHACAL-2 known-key distinguishers → Lean law of `k`.

---

## D3. Nonce-to-nonce relations that exist in Merkle–Damgård but not in the ROM

**Claim to test.** lensB Lemma 9 (continuation identity) was filed as a modelling caveat. It is a
structural fact about the real scheme: with the same `t` (deterministic mode, counter reuse,
repeated aux) and `m' = m ‖ pad(m) ‖ w`,

    rand(m') = MD-continue(rand(m), w ‖ pad(m'))

so one nonce is a **public deterministic function `f` of another**. In the ROM distinct inputs are
independent; here they are not. With the signature equation, two signatures give two equations in
`(k₁, d)` with `k₂ = f(k₁)`: solvable iff `f` can be related to its input — a *forward* property of
≥ 57 rounds of compression. Phase 1 never stated this.

**Tasks.**
1. *Enumerate the relations.* Catalogue every pair of signer inputs `(a, P, m)`, `(a', P', m')`
   whose nonce computations share internal state in the real MD construction but not in the ROM:
   pad-extension (above); common block prefixes (`t ‖ P` fixed, `m` varying: all nonces for a given
   `(d, a)` share the state after block 1 — the ROM has no such object); related `t` via tweaks (D4);
   inner/outer cross-chain (lensB Lemma 3 shows none for allowed lengths — verify and formalise).
2. *Make each exploitable-or-not precise.* For each relation `k₂ = f_rel(k₁, public)`, write the
   two-signature system and state exactly which property of `f_rel` key recovery needs (inversion,
   a linear approximation of weight `w`, a differential with probability `p`, a known-key
   distinguisher). Attach the public cryptanalytic status of that property.
3. *Reduced-round realisation.* For R where the property *does* hold (e.g. R ≤ 16 for a usable
   linear approximation of `f_rel`), implement the key recovery end to end from two real reduced-
   round signatures. This is the ground truth: it demonstrates the attack shape, and the R at which
   it dies is the number phase 2 must report.
4. *Lean.* Model MD with an abstract compression `C : State → Block → State`, prove the continuation
   identity, prove the two-signature system has a unique solution `(k₁, d)` given an oracle for
   `f_rel`, and state the reduction "key recovery ⇐ `f_rel`-oracle" as a theorem. Then the *converse
   direction* (ROM independence ⇒ no such relation) to document exactly what the real scheme loses.

**Counts as a finding.** The catalogue plus a working reduced-round two-signature key recovery; the
Lean reduction. Either is a statement that does not exist in the BIP's own security argument.

**Escalation ladder.** pad-extension only → full catalogue → reduced-round exploit → push R up with
D5 tooling → Lean.

---

## D4. Additive key tweaks meet an XOR mask

**Claim to test.** BIP-32 unhardened derivation, Taproot and MuSig2 sign under `d + δ` with public
`δ`. The BIP defends the *verification equation* against this (key prefixing, line 64); nobody has
examined the *nonce derivation*. With fixed `a`, `t' = (d + δ) ⊕ h` and `t = d ⊕ h` differ by the XOR
image of an additive difference: low weight with carry-governed probability. The even-y
normalisation `d ↦ n − d` is the same phenomenon. So the attacker gets related-key differences on
the secret block **without controlling aux** (compare D1).

**Tasks.**
1. *Difference law.* Exact distribution of `wt((d + δ) ⊕ d)` for structured `δ` (small, single
   power of two, Taproot-tweak-shaped); probability that it stays inside one 32-bit word; the same
   for `(n − d) ⊕ d`. Exhaustive at w = 16/32, exact formula generally (carry-chain combinatorics).
2. *Signature-side effect.* Two signatures under `d` and `d + δ` on the same `m` with the same `a`:
   `s' − s = (k' − k) + e'(d + δ) − e·d`. Measure `k' − k` structure at reduced rounds as in D1.2.
3. *Faithful model.* The Lean model fixes `P`; in reality `P = x(d·G)`, so the block is
   `(d ⊕ h) ‖ f(d)`: the key enters the same compression twice, once XOR-masked, once through a
   one-way map. Rewrite `Neo/Nonce.lean` with `P = f d` for an injective `f` and re-prove T1–T6;
   record which theorems needed `f` injective and which did not.
4. *Combined with D1.* Attacker choosing `a` *and* knowing `δ` can cancel or align differences
   between the two sources; compute the extra reach in the `w(q)` curve.

**Counts as a finding.** A tweak family yielding low-weight single-word differences with
non-negligible probability, feeding D1/D5; any T1–T6 theorem that silently depended on `P`
being independent of `d`.

**Follow-up, D4 × D3 (2026-12-16, `experiments/d4/REPORT.md` §9; `Neo/D4Cross.lean`).** The rung
"hand-over to D5's SAT search seeded with the tweak difference" (Task 2 / §7 of the D4 report) is
exhausted, and the combination with D3 that neither direction had run — the two related keys on
*different* messages, i.e. D3's message freedom applied to D4's tweak difference in block 2 — is
answered: exact (`R = 8` law, identical-nonce regime ends at exactly `R = 8`, no block pair gives
agreement for `R ≤ 7`, same-message agreement impossible for `R ≤ 8`) and quantitative (proved optima
of the difference model: steered cross-key collision at 2⁻¹⁰¹ / 2⁻⁹² for `R = 8`, 2⁻¹⁴⁸ for `R = 9`;
from `R = 9` the family of input differences to block 2 has support 2⁶⁴). Reduction: *cross-key nonce
collision with message freedom ⇐ a difference path of weight ≤ 92 for the 8-round compression with
prescribed sparse input difference*. Key-recovery floor for the tweak stays at `R = 7`.

---

## D5. Right algebra, right tools: raise the ground-truth floor from R = 3 to the literature's limit

**Claim to test.** The phase-1 statement "no available tool reaches rounds 8–64" is false. It is
true of *naive Z3 bit-blasting*. The honest floor is roughly R ≈ 25–38 (differential search) and
R ≈ 15–20 (algebraic degree), and the gap between 3 and that is where structure, if any, lives.

**Tasks.**
1. *Modular algebra.* Redo `z3_structure.py`'s classification over Z/2³²: for each output word and
   R, is it `const + Σ cⱼ tⱼ mod 2³²` (modular-affine)? At R = 1 words `b`, `f` are, which phase 1
   missed. Then signed-bit differences (De Cannière–Rechberger generalised conditions) for the
   min-weight study: `z3_minweight.py` measured XOR weight; redo with modular and signed weights.
2. *Proper differential search.* Replace Z3 with (a) CryptoMiniSat/Kissat with native XOR and a
   round-by-round characteristic encoding, or (b) a port/use of a published SHA-2 characteristic
   search tool. Target: certified `w_min(R, i)` lower bounds for R up to the mid-20s on the exact
   layout `(S1_nonce, t ‖ P)`, and the best characteristics for the D1-reachable Δ set.
3. *Cube testers and degree.* Dinur–Shamir cube testers on `t ↦ rand` for R = 4 … 32: balance,
   constantness, linearity-in-cube, low-degree detection. Report the first R at which every test
   passes, with the cube dimensions tried. Division-property degree bounds if feasible.
4. *Neutral bits / boomerang.* Probabilistic neutral bits of `t` with respect to output bits at
   reduced R; boomerang/zero-sum structures on the DM compression.
5. *Honest ground truth.* Add generators with **published attacks**: SHA-256 reduced to 24, 27, 28,
   31 rounds (semi-free-start / collision literature), linearised Ch/Maj, no message expansion.
   Every statistic from D1–D4 and phase 1 runs against them. A statistic that cannot see a variant
   with a published practical attack is documented as such; the battery's R-floor is the max R
   caught by anything.

**Counts as a finding.** Any certified structure at R ≥ 24 on the real layout; the floor table
(statistic × variant × R) which is the deliverable phase 1 should have ended with.

**Escalation ladder.** Z/2³² affinity → signed differences → SAT characteristic search → cube /
degree → neutral bits → published-attack variants.

---

## D6. Conditioned empirical design

**Claim to test.** Every phase-1 sample randomised `(d, a, m)` jointly, so correlations *within a
signer* were never measured. Cheap additions to `study.py`:

1. Fixed `(d, a)`, structured message families: single-bit flips, length ±1 across block boundaries
   (55/56/57, 63/64/65), pad-extensions (D3), repeated blocks. Statistics on `k_i − k_j mod n` and on
   XOR/modular `rand` differences.
2. Fixed `(d, m)`, structured aux: counter mode `a = 0…i`, 16 random + 16 zero bytes (allowed by the
   BIP), `a = 0^32`; attacker-chosen pairs from D1.
3. Structured secret keys in deterministic mode: low weight, `d < 2¹²⁸`, `d = n − small`, all-
   zero words — in this mode `t = d ⊕ c` so key structure reaches the compression directly.
4. All statistics also over Z/2³² per output word (D5.1), and all with synthetic-null calibration
   and the D5.5 ground truth.

**Counts as a finding.** Any within-signer dependence detectable at R ≥ 4 (the current floor) — a
strictly stronger battery — or a documented floor per family.

---

## D7. Formal gaps to close in Lean

1. **Single oracle with domain separation.** Phase 1 models two independent tables. Reality is one
   oracle with distinct 64-byte prefixes. Theorem: a uniformly random table on `Word (512 + ℓ)`
   restricted to two distinct fixed prefixes yields two independent uniform tables. This is what
   makes T3/T5's independence hypothesis *true* rather than assumed.
2. **Adaptive game bound.** All positive theorems are non-adaptive; T7 is the counterexample. Prove:
   an adversary making `q` oracle queries before choosing `a` changes `P[nonce = y ∧ d = x]` by at
   most `q / 2²⁵⁶` from the independent value. T7 is `q = 1` at w = 2; the general bound is the
   missing positive statement.
3. **Multi-slice joint uniformity.** T4 is two evaluations in one `(P, m)` slice. State and prove
   joint uniformity/independence across `r` distinct `(P, m)` (multi-signature, multi-user), with
   the birthday term.
4. **MD model.** Abstract compression, continuation identity, D3's reduction, and the law of the
   final `k` (D2.4). Also `P = f d` (D4.3).
5. Each theorem's hypothesis list goes into a table like REPORT §3, so the gap between the model
   and the real construction is explicit per statement.

---

## D8. Name the hash-level event that matters

"Entropy compression" is unfalsifiable. The concrete event is an internal collision
`C(S1_nonce, t ‖ P) = C(S1_nonce, t' ‖ P)` for one key and two aux values: identical nonces for every
message thereafter, i.e. nonce reuse and key recovery, and **detectable by the attacker** from a
repeated `R`. It is a fixed-IV collision on a 512-bit block with the first 256 bits free and a
non-standard public IV.

1. State it, with its cost in the ideal-cipher model (lensB) and the best public reduced-round
   collision results on the corresponding setting (fixed IV, partial message freedom).
2. Reduced-round realisation: find such collisions at R = 20–28 on the real layout, report cost
   curve vs R; this is the honest "how far from 64" number for hypothesis 1.
3. Companion event for D1: a *related-key* internal collision with Δ from the reachable set.

---

## Priority and allocation

| Order | Direction | Why first | Suggested lens |
|---|---|---|---|
| 1 | D1 | realistic adversary, absent from the BIP's argument, feeds D5/D8 | structure + empirics |
| 2 | D3 | first concrete hypothesis-2 statement; formalisable; reduced-round exploit is a demo | structure + Lean |
| 3 | D5 | without it every null result stays "R ≤ 3", which is not a result | cryptanalysis tooling |
| 4 | D2 | puts the attacker's observable in the loop; cheap once the signer exists | empirics + Lean |
| 5 | D4, D6 | cheap extensions once D1/D2 code exists | empirics + Lean |
| 6 | D7, D8 | consolidate | Lean / structure |

A session is done when its direction's deliverables exist and its ladder is either exhausted or has
produced a reduction with explicit constants. "Consistent with the null" ends a *rung*. It does not
end a session.
