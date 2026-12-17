# Research direction 4: from persistence to discovery — the attacker's labeled edges and the group observable

Date: 2026-12-17. Follows phases 1–5 (`REPORT.md`). Same working hypothesis as `desc.md`.
The Lean foundation is `geometry/` (Existence, Retention, Identifiability, Discoverability) and
`information-and-geometry.md`. What those files establish, stated carefully:

- they concern finite maps on synthetic models (the cube, the twist `G(a,b,c) = (a, b, c ⊕ (a∧b))`);
- the exact statements are about *counting and recovery*: a feature is recoverable from an
  observation exactly when it is constant on each fiber of the observation map; an observer of
  independent unlabeled outputs cannot decide whether the map preserves edges; a single *labeled
  edge* can; detecting a stretched edge among N configurable squares takes N inspections;
- the entropy reading is explanatory, not a theorem about SHA-256, and **nothing in them says that
  preserved information is accessible or efficiently findable**.

They therefore do not assert that BIP-340 has a hidden exploitable structure. What they give is a
criterion for where to look: *retention without a labeled edge is invisible; a labeled edge is
the observer's only extra power.* Phase 5 measured pair statistics on the compression function
itself (uniform secret state, reduced rounds) and found the labeled-edge structure dead at 6–8
active rounds. This direction asks the question in the attacker's own model, on the full 64-round
construction, at the scale the attacker actually has (10³ signatures), with the observable the
attacker actually has.

## 0. The attacker's model, stated exactly

One signer, secret `d`, public `P = x(d·G)`. The attacker obtains signatures on chosen messages
`m_i` with known aux `a_i` (so `h_i = hash_aux(a_i)` is known; the deployed deterministic mode
`a = 0^32` gives the public constant `h = c`). Per signature the attacker sees

    R_i = x(k_i·G) (32 bytes, even-y normalised),  s_i,
    and computes e_i = int(hash_challenge(R_i ‖ P ‖ m_i)) mod n.

Unknowns: `d` and every `k_i`. Equations: `s_i = k_i + e_i·d (mod n)`, `R_i = k_i·G`. The nonce
is a deterministic function `k_i = K(d ⊕ h_i, P, m_i)` (sign-normalised). Any candidate `d̂` is
**verified in one group operation**: `(s_i − e_i·d̂)·G = R_i`. Key recovery is therefore a search
problem with a free oracle, not a statistical estimation problem — statistics matter only as a way
of producing candidates.

**What the attacker never sees.** `rand`, `k`, `t`, any internal state. The whole phase-1..5
battery (bit bias, byte χ², linear masks, additive characters, chords, transfer function, Mellin
means, cube testers) is computed on `rand`/`k`/state words — an *oracle observer's* data. For the
real attacker the only nonlinear channel from `k` to public data is the scalar multiplication.

## 1. Which retained structure can be discovered? (the lens)

Apply the retention criterion to the two layers.

* Hash layer `t ↦ rand`: rounds 0–7 are a bijection of the key words, the block-1 map is a
  permutation through R = 16, the feedforward makes the compression non-injective (REPORT §5d,
  §13b, §26). Information about `t` is retained (up to the feedforward's fibers); every measured
  *linear* feature of it dies at 6–8 active rounds.
* Group layer `k ↦ R`: injective on `[0, n)` — **perfect retention, zero accessibility** (the
  discrete log). A GF(2)-linear relation among `rand_i` bits (a linear mask, a Walsh coefficient,
  a bit bias — everything the battery looks for) is a *non-function* of `k mod n` and an arbitrary
  function of `x(k·G)`: it is destroyed, not hidden. What survives the group layer is exactly the
  set of relations that the scalar multiplication maps to public identities:

| relation among nonces | public check (no secret needed) | recovery |
|---|---|---|
| (i) `k_j = k_i` | `R_j = R_i` | `d = (s_j − s_i)/(e_j − e_i)` |
| (ii) `k_j − k_i = c` on two pairs | `R_j − R_i` is the same point on both pairs | `d = [(s_j1 − s_i1) − (s_j2 − s_i2)] / [(e_j1 − e_i1) − (e_j2 − e_i2)]` |
| (iii) `k_j = α·k_i + β` | `R_j = α·R_i + β·G` | `d = (α·s_i − s_j + β)/(α·e_i − e_j)` |
| (iv) `k_i ∈ S`, `|S|` small | enumerate `S`, verify `(s_i − e_i d̂)G = R_i` | direct |

`Neo/GroupRecover.lean` proves (i)–(iii) over `ℤ/nℤ`. Conversely, every *verifiable* candidate the
attacker can produce from two signatures is a solution of a system of two equations in
`(k_i, k_j, d)`; it pins `d` down only if it adds a third independent equation, i.e. a relation
between `k_i` and `k_j`. So at the two-signature level the exploitable hash-level deviations are
exactly (i)–(iii); at N signatures they are (i)–(iv) applied to any pair, plus any structure that
shrinks the search for a single `k_i` (iv). **This is the lens: the attacker's discovery power is
the density of group-visible relations among the nonces on labeled input pairs.**

The labeled edges the attacker can build (the "known pattern" of the inputs):

| edge | what is known | hash-level object |
|---|---|---|
| E-aux | `h_i ⊕ h_j` exactly (chosen aux; counter aux) | chosen XOR difference on the secret block (D1) |
| E-msg | same secret chaining value `S₂ = C(S1, t‖P)`; chosen `Δm` | related-state, free-difference pair (E1, F2 §23) |
| E-pad | `k_j = f_w(k_i)` with public `f_w = MD-continue(·, w‖pad′)` | continuation identity (D3 R1) |
| E-key | `d` and `d + δ` sign (two signers) | XOR image of an additive difference (D4) — out of scope for one key |

## 2. Why this is a new angle relative to phases 1–5

1. The observable is new: no earlier phase used the group structure of `R` as a test instrument.
   D2 ran lattices and Fourier tests on `k` *with the secrets known* (calibration), H1 tried to
   learn the state-input map, E5 measured compression-output pairs with uniform states. The
   real-attacker statistic — relations among the `R_i` — was never formed.
2. The question is the one the Lean foundation poses: not "is there structure?" (phases 1–5: yes,
   through 3 active rounds exactly, measurable to 7, nothing from 8) but "is any retained structure
   *discoverable through the observer's labeled edges and observable*?" A structure that is not
   group-visible is, for key recovery, *equivalent to none*: it cannot produce a candidate.
3. It converts the measurement programme into a reduction: a positive at full rounds *is* key
   recovery (no further step); a negative is a statement about the only channel that matters.
4. The scale is the attacker's: N = 1000 per family, with the power floor computed exactly for
   each statistic at that N (Section 4), then N = 2¹⁴ for the pair statistics.

## 3. Experiment I1 (`experiments/i1_persistence.py`)

Families (all attacker-expressible, real BIP-340 algebra, real secp256k1, R rounds per compression):

| id | family | labeled edges | N |
|---|---|---|---|
| F1 | deterministic aux (`a = 0^32`), random 32-byte messages | all pairs / sampled | 1000, 2¹⁴ |
| F2 | fixed message, counter aux `a = i‖0²⁴` | adjacent `(i, i+1)` | 1000, 2¹⁴ |
| F3 | pad-extension pairs `(m, m‖pad(m)‖w)`, random aux, `w ∈ {ε, 3 B, 64 B}` | the pair | 500–1000 |
| F4 | fixed aux, 32-byte base message, all 256 single-bit flips | base ↔ flip (word `j`, bit `b`) | 4–48 bases |
| F5 | fixed message, random aux | adjacent | 1000 |

Public-only statistics:

* **S-0 reuse:** duplicate `R` (relation (i)).
* **S-GD group-difference collisions:** for α ∈ A = {±1, ±2, ±2⁻¹, ±3, ±3⁻¹, ±2¹⁶}, the points
  `R_j − α·R_i` over pairs; a repeated point is a relation `k_j = α k_i + c` with the *same* `c` on
  two pairs — (ii)/(iii) with unknown `c`, found without scanning.
* **S-GR structured relations:** `R_j − α·R_i ∈ {β·G : β ∈ C}`, `C = {0} ∪ {±2^j} ∪ {±small}` —
  (iii) with the known-pattern constants.
* **S-PR recovery:** every S-GD/S-GR hit is turned into `d̂` by the table above and verified
  against `P`; independently, the constant-difference system (ii) is solved on 8 reference pairs ×
  all pairs and every `d̂` is verified. A hit is key recovery.
* **S-XR x-pair geometry:** bit biases and Walsh coefficients of `x(R_j) ⊕ x(R_i)` on labeled
  pairs (the GF(2) baseline, on what the attacker sees); exact-collision count of `x(R_j) − x(R_i)`.
* **S-XM input→output:** bit-pair z between the 256 bits of `x(R_i)` and the 512 known-pattern bits
  `h_i ‖ m_i`.

Oracle-observer contrast (not available to the attacker, reported to show *what the group layer
hides*): the same bit statistics on `rand`, and the exact support of `k_j − k_i`.

Calibrations (rule 2 of `DIRECTIONS.md`):

* **Null:** ROM generator (uniform independent `k_i`, real `e`, `s`), 8 seeds at N = 1000.
* **Planted:** `k_j = α k_i + β` (in and out of `C`), and `k_j − k_i ∈ S` for
  `S ∈ {1, 4, 16, 256, 2¹², 2¹⁶, 2³²}` — every planted class must be caught at N = 1000; the
  S-PR pipeline must return the true `d`.
* **Reduced-round ground truth:** F2, F3, F4 at R ∈ {1..8, 10, 12, 16, 24, 64} — the first R at
  which each statistic stops firing is this lens' floor, to be compared with the 6–8 of phases 4–5.

## 4. Power at N = 1000 (exact)

* S-0, S-GD: under the null every `R_j − αR_i` is uniform; expected collisions ≈ N²/2·2⁻²⁵⁶. A
  difference with support `S` gives ≈ N(N−1)/(2S) collisions: ≥ 50 for `S ≤ 10⁴`, ~0 for
  `S ≥ 2²⁰`. **The constant/low-support difference detector at N = 1000 covers support ≤ 2¹³ and
  nothing above 2¹⁷** (measured on the planted support classes, REPORT §38: 996 collisions at S = 1,
  33 at S = 2¹², 2 at S = 2¹⁶, 0 at S = 2²⁰).
* Two refinements forced by BIP-340's normalisations (both measured, REPORT §38):
  * the even-y normalisation turns a planted `(α, β)` into one of the four sign variants `(±α, ±β)`
    on the *normalised* scalars — the scan set must be closed under `α ↦ −α`, and `β` under negation;
  * a planted XOR relation `k_j = k_i ⊕ Δ` is an integer identity `k_j = k_i + Σ_{b∈Δ} ε_b 2^b`
    with signs `ε_b` from the bits of `k_i`: its modular-difference support is `2^{wt(Δ)}`, so it is
    group-visible at N = 1000 iff `wt(Δ) ≲ 16` — the GF(2) structure the earlier phases measured on
    `rand` reaches the attacker only through this carry-sign support.
* S-GR: detects a planted `(α, β)` in the table with certainty from one pair; blind to `β ∉ C`
  unless α ∈ A (then S-GD catches it).
* S-PR (ii): the *random-reference* form fires only if a reference pair carries the relation; the
  deterministic form **PR-c** runs the 2×2 solve on every S-GD collision pair (two "virtual
  signatures" `S = s_j − αs_i`, `E = e_j − αe_i` with the same virtual nonce `K = k_j − αk_i`,
  `const_diff_recover` applied verbatim) and therefore fires whenever S-GD does.
* S-XR, S-XM: per-statistic σ = 1/(2√1000) = 0.0158; 4σ = 0.063; the maximum over 256–131 072
  statistics is read off the 8 null seeds (T3b lesson: synthetic null, not an asymptotic formula).

## 4b. The structural floor (exact, `Neo/LastWord.lean`; measured, `experiments/i1_lastword.py`)

`last_word_offset`: for `1 ≤ R ≤ 16`, blocks agreeing on words `< R−1` with `B'_{R−1} = B_{R−1} + δ`
compress from the same state to outputs differing by `δ` in words `a` and `e` only (the one-round
a–e law at the last round; `nonceR_last_word_offset` transfers it to the nonce hash). In the nonce
this is `int(rand') − int(rand) ≡ δ(2²²⁴ + 2⁹⁶)`, hence — no carry in words a, e, no mod-n fold,
same even-y sign — a *constant modular nonce difference* `±δ(2²²⁴+2⁹⁶)`; with opposite signs a
constant *sum*. Every such edge is group-visible with a known constant (S-GR), and PR-c recovers
`d`. The law survives only when the differing word is in the **last** block (padding in the same
block, `L_last ≤ 55`): words 0–12 are free, word 13 has 24 free bits, words 14–15 are `0x80`-pad and
the length, which are never attacker-differentiable with words 0–13 held equal. Therefore:

| R | attacker-triggerable relation on the nonce hash |
|---|---|
| ≤ 13 | flips in unread words: identical nonces **and** identical challenges ⇒ identical signatures (no information); flips in the last-read word: the law (key recovery) |
| 14 | the law via the 24 free bits of word 13 (key recovery) |
| ≥ 15 | none: last-read words are constants; two or more active rounds for every free word |

**The floor of this lens on the nonce hash is R = 14, structural, not statistical** (for 32-byte
messages R = 8). This is the first reduced-round *key recovery* in the programme that goes through
the attacker's actual observable (`R`, `s`) rather than `rand`.

## 5. Escalation ladder

S-0 → S-GD/S-GR on labeled pairs → all pairs → S-PR recovery → S-XR/S-XM → reduced-round ladder →
Lean reductions (`Neo/GroupRecover.lean`) → **the reduction statement**: *key recovery from N
BIP-340 signatures with chosen messages/aux ⇐ a group-visible relation of type (i)–(iv) among the
nonces on the corresponding labeled pairs, at density ≥ the floor of Section 4.*

## 6. Counts as a finding

Any S-PR hit on the real construction; any S-GD/S-GR collision above the null at R = 64; a
reduced-round floor for the *attacker-observable* statistics that is higher than the oracle floor
(it is expected to be lower — the group layer can only destroy); a proof that some relation type
outside (i)–(iv) is verifiable from public data (would widen the lens).
