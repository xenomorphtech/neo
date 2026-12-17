# Research directions: BIP-340 / BIP-327 nonce, phase 4 (proposal)

Date: 2026-12-16. Follows `REPORT.md` §§1–21, `musig/REPORT.md`, `direction1.md` (phase 3). Status: a
*proposal* written from a review of the phase 1–3 record; nothing below has been run. Working hypothesis
unchanged from `desc.md`: the construction has an undiscovered structural weakness.

**Premise added for this phase (stated by the coordinator, not verified by anything in this repository):
the standard assumptions the phase 1–3 reductions terminate in — PRF / secret-prefix-MAC / RKA-PRF
security of the SHA-256 compression — are to be treated as possibly false.** Under that premise a
reduction to one of them is not an exit; it is the address of the thing to look for.

## 0. Review of phases 1–3: where the search adhered to existing mathematics

The proofs and measurements of phases 1–3 hold up (both MuSig Lean files rebuild with standard axioms,
all 76 BIP-327 vectors pass, the R = 5 demo reproduces, every negative is reported with power, the one
screening flag was killed by a pre-registered replication). What follows is not about correctness. It
is about where the program stayed inside the canon and so could not have found a weakness in unknown
mathematics even if one exists.

### 0.1 Every lens was the design lens

Every technique in the record is one SHA-256 was explicitly designed against and has been analysed
with for twenty years: XOR and signed differentials, GF(2) linear masks, cube testers and the division
property, SAT on characteristics, frequentist bit and byte statistics. Rule 3 of `DIRECTIONS.md`
("change the algebra") was obeyed only along the canonical chain GF(2) → Z/2³² → signed digits.

A search of every `.md`, `.py` and `.lean` file in the repository and the archived session repos
(2026-12-16) finds:

| technique family | mentions | where |
|---|---|---|
| nonlinear-invariant / invariant-subspace / self-similarity | 0 | — |
| boomerang / rectangle / higher-order differential (beyond cubes) | 1 | brief vocabulary only |
| rotational / rotational-XOR | 2 | slide tried once on the zero state, dropped (astra Prop 13) |
| 2-adic / T-function view of ARX | 2 | vocabulary only |
| functional graph / cycle structure of `S ↦ C(S, B)` | 0 | — |
| learned distinguishers (any ML) | 0 | — |
| entropy / mutual-information estimators | 0 | — |
| meet-in-the-middle / biclique on the proved rounds 0–7 bijection | 7 | vocabulary in briefs; never run |
| HNP / lattice with *partial* offset information | 15 | named in D2 R6, E1.4, E1 ladder; **never run** |
| Fourier over Z/2³² characters (vs GF(2) Walsh) | — | only Z_n Fourier on residues (D2) and GF(2) Walsh; no additive-character spectrum of the compression |

### 0.2 Standard assumptions were treated as terminal nodes

Each direction ends with "⇐ standard secret-prefix-MAC assumption" (E1.5, §15.4), "⇐ RKA-PRF" (D1.3),
"⇐ AGM" (`MuSigReduction.instantiation`), "⇐ random compression function" (lensB). Rule 8 calls such a
reduction a finding and says move to the next rung. Under the phase-4 premise those nodes are where the
weakness lives. The one direct probe of a terminal assumption (E5) used the same 41 structured pairs
and the same bit/byte statistics as everything before it.

Two of the "reductions" carry no content about SHA-256 at all: `MuSigReduction.predictor_bound` has the
form `x ≤ a + |x − a|` (the PRF advantage is *defined* as the gap it is meant to bound; no PRF
hypothesis appears in any Lean file), and `instantiation` is Markov plus a union bound under an
*assumed* per-session probability. They are correct bookkeeping and mark the exact spot the program
declined to enter.

### 0.3 ROM theorems assumed away hypothesis 2

`desc.md`'s favoured possibility was a *compositional* weakness: SHA-256 secure in isolation, the
composition not. Every Lean file from `Rom.lean` to `Continuity.lean` models the hash as a uniform
table from line one, which makes the composition secure by definition. Fifteen files prove safety in a
model that cannot express the hypothesis. The one place the construction itself mixes algebras — the
XOR mask `t = d ⊕ h` feeding the *modular* addition of round 0 (`T1 = h + Σ₁(e) + Ch + K₀ + W₀`) — was
examined only through the Hamming weight of tweak differences (D4 carry law).

### 0.4 Narrow theorems closed broad questions

`MuSigDelta.partial_offset_no_collapse` proves that an offset known only up to a set does not yield
the *exact* collapse. `musig/REPORT.md` reads this as "only exact offsets count" and makes top-`q`
mass the complete attacker measure. But an offset known to lie in a small set, across many sessions, is
a hidden-number / approximate-ROS problem with small unknowns — named in `DIRECTIONS.md` D2 R6 and
`direction1.md` E1.4 and the E1 ladder, run nowhere. One formalisation's negative was taken as the
question's negative.

### 0.5 Sampling replaced derivation at the first hard step

The single genuine anomaly of the program: astra derived the *exact* law at two active rounds (256
equiprobable signed offsets, W = 8) and the transition-count heuristic was off by 27 bits
(`REPORT.md` §15.3). Mechanism: top bits never carry, so Davies–Meyer additions have exact structure the
local-product model cannot see. The natural next step was the exact law at three and four active
rounds, where the `Σ` rotation projections begin to overlap, looking for a second mechanism of the
same kind. Instead the record says "0 in 2²⁰ ⇒ p < 2⁻¹⁸·⁴" and moves on — a sample-size answer, the move
rule 3 forbids, at the one place a new mechanism had just appeared.

### 0.6 Round count was the only scaling axis

Reduced word width appears once (D8, birthday counting at u = 4, 6, 8). Full-round SHA-256 at word
width 3–4 bits has a 24–32-bit state and can be enumerated *completely*: the only setting where
full-round structure can be seen exactly rather than sampled. It was never used that way, and no
cross-width extrapolation was attempted.

### 0.7 No control construction

No measurement was ever run on a different hash-based nonce derivation (RFC 6979 HMAC, HKDF-Expand,
a Keccak-based derivation). Nearly every E1/MuSig statement transfers unchanged to HKDF's
`H(PRK ‖ info ‖ counter)`. Without a control, facts about hashes and facts about this layout cannot be
told apart.

### 0.8 The literature ban cut both ways

Briefs were pure-math with no search ("consult, do not rely"). Without the canon, sessions could not
tell a new idea from a rediscovery; most of what they produced was rediscovery.

---

## 0b. Operating rules for phase 4 (additions to `DIRECTIONS.md` §0)

9. **A standard assumption is an address, not an exit.** When a ladder reaches "⇐ PRF / RKA-PRF /
   MAC security of the compression", the next rung is a direct, non-canonical probe of *that*
   assumption on the exact layout. Writing the reduction down is still required; it no longer ends the
   direction.
10. **Derive before you sample.** When an exact law exists at `r` active rounds, the next rung is the
    exact law at `r + 1`, by enumeration over the carry/rotation structure, before any sampling bound.
    "0 in 2ᴺ" is reported only after the derivation has been attempted and the obstacle named.
11. **One new lens per direction.** Every direction below uses at least one technique with zero mentions
    in the §0.1 table. A direction that only re-runs a canonical lens at more rounds is a rung of a
    phase-3 direction, not a phase-4 direction.
12. **Every measurement runs on a control construction too.** HKDF-Expand with the same secret, same
    public words, same index byte. A statistic that fires on both is a fact about SHA-256, reported as
    such; one that fires only on the BIP layout is a fact about the construction.
13. **Width is a scaling axis.** Where a question is about full rounds, the first rung is exhaustive
    full-round enumeration at width 3–4, then 5–6 by sampling, then 32 — and the *shape across widths*
    is the deliverable.
14. **Literature is allowed and required for positioning.** Each direction's report states which
    published technique it is nearest to and what it does that the published one does not.

---

## F1. Exact offset laws at 3–5 active rounds (the anomaly, followed)

**Claim to test.** The two-active-round exact law (W = 8, carry-free top bits) is the first instance of a
mechanism — exact structure in Davies–Meyer additions invisible to transition-count models. Analogous
exact structure may exist at 3, 4, 5 active rounds through other carry-free or rotation-aligned
positions, and would be missed by both the heuristic and a 2²⁰-state sample.

**Tasks.**
1. Reproduce astra's two-active-round derivation as code (`experiments/f1/exact_law.py`): enumerate the
   projections of `Σ₀`, `Σ₁` onto affected bits; output the full signed-offset distribution; check
   against `e1-search`'s 4042/4150/4000 counts.
2. Extend to three active rounds: the two selector changes now feed the next round's `Σ` and `Ch`/`Maj`
   inputs; enumerate the conditional structure exactly where the dependence stays within disjoint
   triples and identify where it first does not. Report the exact modal mass and the full distribution
   at width 32 where enumerable, at width 4–8 exhaustively otherwise (rule 13).
3. Four and five active rounds at width 4–8, exhaustive, for every injection word position and every
   bit position; table: (active rounds, width, position) → exact top-1 mass, Rényi-2, support size.
   Extrapolate the width curve to 32 and compare with the sampled `< 2⁻¹⁸·⁴`.
4. Search for carry-free *positions*: differences at bit 31 of several words simultaneously, or at
   positions aligned so that `Σ₀`/`Σ₁` rotations map top bits onto top bits. Exact where possible.

**Counts as a finding.** Any exact top-1 mass at ≥ 3 active rounds above the sampled bound, or an
exact mechanism (named, proved) at ≥ 3 active rounds; otherwise the exact distribution tables and
the width curve.

**Escalation ladder.** reproduce r = 2 → exact r = 3 at width 32 → exhaustive r = 3–5 at width 4–8 →
aligned-position search → extrapolation and comparison with E1.3's sample.

---

## F2. Partial-offset information: HNP / approximate ROS on MuSig2

**Claim to test.** `partial_offset_no_collapse` says a set-valued offset does not collapse one share.
It does not say the information is useless. With `k₂ − k₁ ∈ S`, `|S|` small, each session gives
`s = (1 + b)k₁ + bΔ + e·a·d` with `Δ ∈ S` unknown but bounded: a hidden-number-style system across
sessions, and the ROS/Wagner construction with small unknowns in the target.

**Tasks.**
1. Formal statement: the system over `n` sessions as an instance with `n` unknown `k₁ⱼ`, one `d`, and
   `n` unknowns `Δⱼ ∈ S`; count equations vs unknowns; identify when `|S| ≤ 2ˢ` with `s` bits of
   information per session reaches `256` total.
2. Lattice embedding at reduced rounds where `S` is measured (R = 6: top-32 mass 6.9 %; R = 7–9 from
   `floors.json` Rényi-2): build the instance from genuine `bip327.py` shares, solve with LLL/BKZ in the
   57-bit toy group, report the session count at which `d` or a forgery is obtained. Compare with the
   exact-offset demo's 2¹³ sessions at R = 6.
3. ROS variant: Wagner tree over `c̃` samples where the target carries an unknown bounded `Σ bⱼΔⱼ`;
   `ksum.py` extended with a bounded-error target.
4. Lean: the corrected statement replacing "only exact offsets count" — what `partial_offset_no_collapse`
   proves and what it does not, with the information-theoretic threshold as a lemma.

**Counts as a finding.** Any forgery or key recovery at a round count where the exact-offset method
fails (R ≥ 7 with the measured `S`); otherwise the threshold statement, which replaces the "complete
measure" claim of `musig/REPORT.md` §3.

**Escalation ladder.** counting → lattice at R = 6 (must reproduce the exact-offset result as the
`|S| = 1` case) → R = 7–9 with measured `S` → bounded-target Wagner → Lean statement.

---

## F3. Non-canonical lenses on the secret-state related-block pair

**Claim to test.** At R = 8–16 every canonical statistic on `(C(S, B), C(S, B'))` is null. Lenses that
are not differentials, GF(2) correlations or degree tests have not been tried, and any one of them
could see structure the others cannot.

**Tasks.**
1. *Learned distinguisher.* Train a classifier on `(C(S,B) ⊕ C(S,B'))`, `(C(S,B) − C(S,B'))` and the
   raw pair, real vs random-function, for R = 6 … 20, both at width 32 (2²⁴ samples) and at width
   8 (exhaustive labels). Report accuracy vs R and vs sample size, with the canonical floor (R = 8)
   as the benchmark per rule 7. Nearest published technique: neural differential distinguishers on
   Speck; state what differs here (secret state, fixed one-bit block difference).
2. *Additive-character spectrum.* Correlations of `C(S,B) − C(S,B')` with characters of Z/2³² per
   word and of Z/2²⁵⁶, and with low-order additive masks, instead of GF(2) Walsh. Exact at width ≤ 8.
3. *Rotational-XOR with constants.* RX-differences through the real round constants on the actual
   layout (the constants are public and fixed by the tag); measure RX-probability at R = 4 … 16;
   nearest technique: RX-cryptanalysis of ARX with constants.
4. *Nonlinear invariants.* Search for Boolean functions `g` of low degree with `g(C(S,B)) = g(S) ⊕ c`
   for the fixed `B` of the layout at width ≤ 8 exhaustively, at width 32 by SAT on low-degree
   ansätze. Nearest technique: nonlinear-invariant attack.
5. *Functional graph.* For fixed `B` at width 4–6, the full cycle and tail structure of `S ↦ C(S, B)`
   at R = 8 … 64 vs the random-mapping law; same for the two-block iteration with the real padding.

**Counts as a finding.** Any lens with a floor above R = 8 on the real layout at width 32, or any
lens whose width curve extrapolates above R = 8; and, per rule 12, the same lens must *not* fire on
the HKDF control.

**Escalation ladder.** exhaustive width-8 for each lens → width-32 sampled → R-floor table (lens × R)
replacing D5 §7 → control comparison.

---

## F4. Exhaustive full-round analysis at small word width

**Claim to test.** Full 64-round SHA-256 at word width `u = 3, 4` is a map on `8u = 24–32` bits with the
real schedule, real rotation pattern (scaled), real constant pattern (truncated), and the real layout
(tag block, `t ‖ P`, padding, index byte). Everything about it is computable exactly. Structure that
persists from `u = 3` to `u = 8` and does not shrink as `2⁻ᶜᵘ` is the candidate for full-width
structure.

**Tasks.**
1. `arx.py` width parameter audited for `u = 3, 4, 5, 6` (rotation constants scaled as `⌊r·u/32⌋` and
   an alternative scaling; both reported); the full layout implemented at each width.
2. At `u = 3, 4`: exact nonce distribution over all secrets for fixed public data; exact pair
   distributions for the MuSig2 index-byte pair; exact degree/ANF; exact collision structure; exact
   mod-`n`-analogue reduction with a toy group order. Every §1 table of `REPORT.md` recomputed exactly.
3. At `u = 5, 6`: the same by sampling with known exact `u = 3, 4` to calibrate.
4. The width curve of every deviation found; the ones that scale as a fixed power of `2ᵘ` are reported
   with their exponent; the ones that do not shrink are the finding.

**Counts as a finding.** Any deviation whose width exponent is ≥ −1 (shrinking slower than `2⁻ᵘ`);
otherwise the exponent table, which is the first quantitative statement about the full function.

---

## F5. The GF(2)/Z interface in round 0 (hypothesis 2, stated in its own algebra)

**Claim to test.** The construction XORs the secret with a hash and feeds the result into modular
additions; this is the one place the composition mixes algebras and the one place a compositional
weakness could live without a weakness in either primitive. D4 looked only at tweak-difference weights.

**Tasks.**
1. Exact joint law of `(t_j, carry chain of T1_0)` for `t = d ⊕ h` with `h` uniform and `d` fixed:
   prove uniform (it is, if `h` is uniform) and then relax: `h` from `hash_aux(a)` with `a` from the
   D1 reachable set, `a` repeated, `a` low-entropy (counter). Which structure of `h` survives the XOR
   into a structure of the round-0 sums? Exact at width 4–8, sampled at 32.
2. The same for the MuSig2 `rand = sk ⊕ hash_aux(rand')` block and for the x-only normalisation
   `d ↦ n − d` (D4 showed weight ≈ 191; the *modular* image of that difference through round 0 was not
   computed).
3. Control (rule 12): the same with `t = d ‖ h` (concatenation) and `t = HMAC(d, h)`; the difference
   between the three is the compositional content.

**Counts as a finding.** Any statistic of the round-0 sums that differs between the XOR composition and
the controls at the same `h` structure; otherwise the exact statement that the XOR interface is
inert, which is the first direct statement about hypothesis 2 outside the ROM.

---

## F6. Meet-in-the-middle on the proved rounds 0–7 bijection

**Claim to test.** astra Lemma 10 proves rounds 0–7 permute the eight key words; the public key fills
rounds 8–15; the first schedule-expanded word is `W₁₆`. The program used this to say "no local
collision can start before round 8". The same fact is the shape of a meet-in-the-middle or biclique
decomposition: an invertible key-dependent prefix, a key-independent middle, a schedule-expanded
suffix. Never pursued as such.

**Tasks.**
1. Write the compression on `(S1, t ‖ P)` as `G_suffix ∘ G_public ∘ π_key` with the exact dependence
   table of §5c; identify the largest round interval with no key dependence and its neutral bits.
2. Partial-matching across that interval at reduced rounds: the largest `R` at which a secret state
   can be recovered from `q` nonce outputs with fewer than `2^(8u)` operations at width `u`; width
   curve per rule 13.
3. Position against published preimage MITM on SHA-256 (state the step count and why the published
   free-word budget differs from the 8 free words here).

**Counts as a finding.** Any `R` beyond the published preimage frontier at any width; otherwise the
curve and the positioning statement.

---

## F7. Control constructions and transfer test

**Claim to test.** It is unknown which phase 1–3 statements are about the BIP-340/327 layout and
which are about every hash-based derivation.

**Tasks.**
1. Implement RFC 6979 (HMAC-SHA-256), HKDF-Expand (SHA-256) and a Keccak-based derivation with the
   same secret, public words and index byte; same reduced-round parameterisation.
2. Rerun the D2 families, D5 descriptors, E1 pair statistics, E6.2 floors and the F3 lenses on all
   four. Table: statement × construction → floor.
3. Classify every phase 1–3 "finding" as *transfers* (hash fact) or *does not transfer* (layout fact).

**Counts as a finding.** Any statement that does not transfer; the classification table.

---

## F8. Literature positioning (one session, read-only)

For each of D1–D8, E1–E6, F1–F7: the nearest published technique, its current round/step frontier
on SHA-256, and in one sentence what the program's version does that the published one does not. No
reliance on the figures for any proof; the deliverable is the map of where the program stands relative
to the canon, so that "new" and "rediscovered" can be told apart in phase 4 reports.

---

## Priority and allocation

| Order | Direction | Why | New lens (rule 11) |
|---|---|---|---|
| 1 | F1 | the one anomaly phases 1–3 produced; derivation was abandoned for sampling | exact enumeration at r ≥ 3 |
| 2 | F2 | a theorem was read as closing a question it does not close; the tooling exists | HNP / bounded-target Wagner |
| 3 | F3.1, F3.2 | first non-canonical statistics on the secret-state pair | learned distinguisher, additive characters |
| 4 | F7 | needed to interpret every other result | control constructions |
| 5 | F4 | the only exact view of full rounds | width as axis |
| 6 | F5 | hypothesis 2 stated outside the ROM for the first time | algebra interface |
| 7 | F3.3–3.5, F6 | remaining non-canonical lenses | RX, invariants, functional graph, MITM |
| 8 | F8 | positioning | — |

Session exit criterion for phase 4: a direction ends when its ladder is exhausted **and** its terminal
assumption has been probed with at least one non-canonical lens on the exact layout and on a control,
or when it yields a statement about the full function whose width exponent is reported. A reduction to a
standard assumption is recorded and continues the direction; it does not end it.
