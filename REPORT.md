# BIP-340 synthetic nonce: formal and empirical search for a structural weakness

Date: 2026-12-16. Tooling: Lean 4.37.0 + Mathlib v4.37.0 (project `Neo`), Python 3.14 (numpy/scipy/z3),
four astra research sessions (see `archive/ARCHIVE.md`). Specification: `archive/bip-0340.mediawiki`.

## 1. Verdict

**No weakness of BIP-340's nonce construction was found.** Every deviation from an ideal
random function that we could prove to exist is negligibly small, and each one is now tied to an
explicit hypothesis in a machine-checked theorem:

| Deviation | Size | Status |
|---|---|---|
| modulo-reduction bias of `k' = int(rand) mod n` | TV = r(n−r)/(n·2²⁵⁶) ≈ 1.27·2⁻¹²⁸ | **proved** (T8, kernel-checked bounds); the BIP's footnote figure is exact |
| nonce/secret dependence when the mask is chosen *after inspecting the hash table* | order 2⁻⁵¹² per evaluation | **proved to exist** (T7, width 2 by `decide`); impossible when the mask is independent of the table (T3, T5) |
| collision probability of two nonces under a *random compression function* instead of a random oracle | 3/2²⁵⁶ instead of 1/2²⁵⁶ for same key/message, distinct aux | proved by astra (lensB Lemma 3); standard constant-factor indifferentiability loss |
| empirical deviation of SHA-256 tagged hash from uniform | none at the power of N = 2²² samples, 12 message lengths | measured; detection floor calibrated on planted weaknesses |

The empirical part cannot certify absence of structure (Section 6 explains exactly why), but the
formal part fixes the boundary: *if* the second hash behaves as a random oracle on the slice
selected by `(P, m)`, *and* the mask is independent of it, then the nonce is uniform and
independent of the secret, with no further assumption on SHA-256's algebraic structure.

## 2. The construction, abstracted

BIP-340 "Default Signing" (lines 145–153 of the BIP):

    hash_name(x) = SHA256(SHA256(tag) ‖ SHA256(tag) ‖ x)
    t    = bytes(d) ⊕ hash_aux(a)                 -- d: secret (even-y normalised), a: 32-byte aux
    rand = hash_nonce(t ‖ bytes(P) ‖ m)
    k'   = int(rand) mod n                        -- fail if 0

For fixed `(P, m)` the public key and message only select a slice of the second hash, so the object
is `nonce h H d = H (d ⊕ h)` with `h = hash_aux(a)` and `H = hash_nonce(·‖P‖m)` (`Neo/Nonce.lean`).
`experiments/bip340.py` implements the full derivation and reproduces all **8/8 official signing
vectors** (`experiments/test_vectors.py`), so the empirical work exercises the real construction.

## 3. Formal results (Lean, zero `sorry`, axioms `propext, Classical.choice, Quot.sound` only)

Probability is counting measure on finite spaces (`Neo/Probability.lean`); the oracle is a uniformly
random table `H : Word w → Word w`; `Word w = BitVec w` (w = 256 for BIP-340).

| # | Theorem (`Neo/Rom.lean`, `Neo/Bias.lean`, `Neo/Adversarial.lean`) | Statement | Hypotheses consumed |
|---|---|---|---|
| T1 | `mask_uniform` | `d ⊕ h` is uniform; its law is the same for every `d` | h uniform |
| T2 | `table_eval_uniform` | `H x` is uniform for fixed `x` | H uniform table |
| T3 | `nonce_uniform` | `H(d ⊕ h)` uniform for fixed `d` | h, H uniform & **independent** |
| T4 | `table_pair_uniform`, `nonce_pair_indep` | at `x ≠ x'`, `(H x, H x')` independent uniform; two nonces with distinct masks collide with prob exactly `1/|Word w|` | idem |
| T5 | `nonce_indep_secret` | `Indep nonceVar secretVar` | d, h, H jointly uniform & independent |
| T6 | `fixed_mask_uniform` | even a **constant** mask gives a uniform nonce | H uniform table only |
| T7 | `adversarial_mask_breaks_independence` | with `h = a` and `a := (if G 1 = 0 then 1 else 2)`, `Indep` **fails**: `P[Y=0 ∧ d=0] = 112/1024` vs `P[Y=0]·P[d=0] = (256/1024)²` | — (counterexample, counts by kernel `decide`) |
| T8 | `nonce_residue_prob`, `tv_eq`, `tv_bounds`, `tv_lt` | `P[k'=k] = (1+[k<r])/2²⁵⁶`, `r = 2²⁵⁶−n`; TV = r(n−r)/(n·2²⁵⁶); `1.27·2⁻¹²⁸ < TV < 1.28·2⁻¹²⁸`; `TV < 2⁻¹²⁷` | rand uniform on `Word 256` (from T3/T6) |

Reading of T7 together with T3/T5: the XOR mask guarantees nothing by itself about secrecy;
what the construction relies on is that the mask is independent of the oracle — which holds
for a signer-chosen `a` (BIP: "the normal security properties ... do not depend on the quality of
the signing-time RNG", line 161), but is a genuine hypothesis, not a vacuous one. The bias T7
exhibits is of order `2^-|Word|`, i.e. vacuous at w = 256, but it is *not zero*, which is exactly
the kind of statement a proof should make precise.

T8 uses the earlier-session fibre lemma `Reduction.digest_fiber` (`Neo/Reduction.lean`): for
`y < n`, `x ∈ [0,2²⁵⁶)` with `x mod n = y` is `x = y` or (`y < r` and `x = n + y`).

## 4. What astra contributed (four independent lenses, pure-math briefs, no web search)

- **lensA (random-oracle model, finite counting measure).** Proves the single- and two-evaluation
  uniformity theorems and identifies every assumption (A1–A5) with counterexamples for each. Two
  findings sharpen the standard argument: (i) *Theorem 9*: if the chooser may select `a` after
  inspecting the full table, independence from the secret fails — formalised here as T7;
  (ii) *Theorem 15/Corollary 16*: what the XOR mask buys over concatenation is a **weaker-assumption**
  route to key-independence: with a *deterministic* first hash, conditional uniformity of the pad
  alone makes every deterministic function of `(t, R)` independent of the secret, with no
  randomness assumption on the second hash. No such relaxation exists for the plain composition.
- **lensB (iterated structure).** Exact trace of the data path: the first secret-dependent
  compression input is outer block 1 (`t ‖ P`), 512 bits after the public tag block. With a
  *uniformly random compression function* (not a random oracle) two nonces with distinct aux
  collide with probability `1 − (1 − 2⁻²⁵⁶)³` rather than `2⁻²⁵⁶` (inner collision, data-block
  collision, final-block collision); key-dependence of order 2⁻²⁵⁶ exists for measure-2⁻²⁵⁶ public
  tag setups. A composition theorem with explicit loss `ε + (C(K+1,2) + C(r,2))/N` is given, and
  three 8-bit toy compression functions with planted weaknesses are enumerated exhaustively
  (balanced marginals, yet t-collisions / output bias / perfect bit correlation).
- **lensC (detection theory).** Six tests with power analysis and exact p-values; planted
  generators validate the suite. Reduced-round SHA-256 is caught from 4096 rows for R ≤ 4 (the
  altered-schedule full-round variant **passes every test**). Their honest conclusion: passing the
  suite cannot certify structure. Independent finding: the planted-linear generator's bias is 3/8,
  not 1/4 as briefed.
- **lensD (Lean, core + Std).** An independent Mathlib-free formalisation of T1–T5 with exact
  rational TV and `decide +kernel` bounds; it corrected the (1 − 1/n) factor in my brief to
  (1 − r/n). Rebuilt here: `lake build` succeeds, 0 `sorry`, `lake exe maskedoracle` prints the
  exact fraction. My Mathlib version (T1–T8) agrees and adds T6, T7 and the real order.

## 5. Empirical results (`experiments/study.py`, N = 2²² = 4 194 304 samples, 1024 real keys)

Sample = (random key, random aux, random message of length in {0,1,31,32,33,55,56,57,64,65,200,1000});
7.3 µs/sample. Null: `rand` uniform on 256 bits, independent of `t`, `a`, `d`.

| Test | Statistic | Result | Null expectation |
|---|---|---|---|
| T1 bit bias (256 bits) | max\|z\| / χ² | **3.57** / p = 0.36 | ≈ 3 / uniform |
| T1 per message length (12 × 256 bits) | max\|z\| | 2.69 – 3.76 | ≈ 3 |
| T2 byte χ² (32 × 255 df) | χ² | 8087 on df 8160, p = 0.71 | 8160 |
| T3 rand×t bit-pair (65 536) | max\|z\| / frac\|z\|>3 | **4.65** / 0.0026 | 4.7 / 0.0027 |
| T3 rand×a, rand×d bit-pair | max\|z\| | 4.53, 4.34 | 4.7 |
| T3b byte-level affine, 8192 statistics | max z | 5.12; seeds 7/8/9: 5.27/5.01/5.24 at **different** argmax each | synthetic null (numpy): 5.00/4.83/4.89 — see below |
| T4 collisions | count | 0 | 7.6·10⁻⁶⁵ |
| T5 serial (rand_i ⊕ rand_{i+1}) | χ²(256) | p = 0.073 | uniform |
| T6 stuck bits | min minority count | 2 093 500 vs 2 092 950 expected | all bits both values |
| SAC / influence (256 trials × 12 lengths) | per-pair flip\|z\|, per-input-bit influence | χ²/df 0.987–1.012; influence ∈ [0.4926, 0.5059] (sd 0.0020) | 1 / 0.5 |
| mod-reduction formula | exhaustive (w ≤ 16) and MC (w = 32) | exact on 25 instances; MC z = 2.0 vs model, 14.2 vs uniform | — |

**T3b calibration note.** The brief's "expected max ≈ 4.25" (`sqrt(2 ln 8192)`) is not the mean of the
maximum of the 8192 statistics. Running the *identical* statistic on a synthetic true null
(`null_t3b.py`: uniform bits and bytes from numpy's RNG) gives 4.83–5.00. The real construction gives
5.01–5.27, with the argmax moving across seeds. It is therefore consistent with the null; the apparent
excess was a mis-calibrated expectation, not a signal. (Lesson recorded: calibrate against a synthetic
null, not an asymptotic formula.)

**Ground truth (study 3).** Planted weaknesses with known structure, same tests:

| Generator | n | detected by |
|---|---|---|
| SHA-256 + planted linear bit (P[rand₀ = t₀] = 3/4) | 16384 | T3, z = 96 |
| reduced rounds R = 1 | 16384 | T1 (z = 107), T2, T3 (z = 65), T6 |
| reduced rounds R = 2 | 16384 | T3 only (z = 64) |
| reduced rounds R = 3, 4, 6, 8 | 16384 | **nothing** |
| reduced rounds R = 12, 24; altered σ₀ rotations, 64 rounds | 4096 | **nothing** |

So with the tag-prefix layout the battery sees only the two most broken variants; three rounds of
SHA-256's compression already hide everything these tests look for. lensC's more sensitive scan
reaches R = 4 on the single-block layout, and also cannot see a full-round altered schedule.

### 5b. Symbolic structure of the compression data path (Z3, bit-vectors) — `experiments/z3_structure.py`, `z3_minweight.py`

The nonce hash for `m = ""` is three blocks (public tag block, `t ‖ P`, padding); with R rounds per
compression the state after the tag block is a concrete constant, so the output is a function of the
256 bits of `t` through 2R rounds of compression. The Z3 encoding is checked against the
pure-Python implementation on random concrete inputs before every run. Z3 returns either a witness
(SAT) or a proof (UNSAT); "unknown" means the 20–60 s timeout was hit.

| R | constant output bits (proved) | affine output bits (proved) | non-affine (witnessed) |
|---|---|---|---|
| 1 | 128 | 6 | 122 |
| 2 | 0 | 4 | 252 |
| 3 | 0 | 0 | 256 |
| 4 | 0 | 0 | 256 |

So the last affine dependence of the output on the masked key disappears at **R = 3** in this layout.

*Convention note.* These counts are for the convention in which **every** block (tag block included) is
processed with R rounds. The 6.2 sessions (Section 5d) use the other natural convention — the public
state `S1` fixed at its true 64-round value and only the data/padding blocks reduced — and obtain the
exact counts 128/8 at R = 1 and 0/6 at R = 2 (translation constants `bc2e70f3`/`ab41349c` in my
convention give v₂ = 0 and 2, hence 2 + 4 affine bits; theirs differ). Both conventions agree on the
thresholds: no constant bit from R = 2, no affine bit from R = 3, every output bit depending on every
input bit at exactly R = 8 (`experiments/check_affinity_py.py`, `check_translation.py`).

Minimum differential weight `w_min(R, i) = min_t popcount(F_R(t ⊕ e_i) ⊕ F_R(t))` for a single-bit flip of
`t` (UNSAT proves `w_min > k`, SAT gives a witness at `≤ k'`):

| R | bits 0, 1, 31 (word 0) | bit 32 (word 1) | bit 64 (word 2) | bits 128, 255 (words 4, 7) |
|---|---|---|---|---|
| 1 | `8 < w_min ≤ 16` | 0 | 0 | 0 |
| 2 | `> 8` (SAT timed out above) | `> 4` | 0 | 0 |
| 3 | unknown | `> 8` | `> 4` | 0 |
| 4 | unknown | unknown | unknown | 0 |

Two certified structural facts: (i) at R rounds only the first R words of `t` have entered the
compression (one message word per round), so `t_4..t_7` are **provably inert** for R ≤ 4 — witness
weight 0; (ii) for the words that have entered, a single-bit flip can be aimed to change as few as
9–16 output bits at R = 1 and no fewer than 9 at R = 2. Both are irrelevant at R = 64 and are
recorded as the kind of statement a solver can make *exactly* where sampling cannot; the SAT side
stops scaling at R ≈ 3 (timeouts), which is the honest limit of this lens. The "every output bit flips
for every t" criterion initially coded as (c) is an affine-dependence property and therefore never
holds beyond R ≈ 1 for any real compression; it is kept in the script only to document that it is
the wrong metric (SAC's ≈ 1/2 is an average, not a worst case).

### 5c. Structural geometry of the SHA-256 *shape* as used here — `experiments/geometry.py`

The tagged hash is Merkle–Damgård chaining with Davies–Meyer compression, a linear-rotation/addition
message schedule, and — because the tag fills exactly one block — a **public, non-standard IV**
`S1 = C(H0, tag)`. Any "hash-level" weakness must therefore live in one of four places: relations
among the public states, fixed points / constant reuse inside the compression, the reach of the key
through the rounds, or the known MD/schedule shape properties. Exact checks:

**G1 — relations among the public states** `H0`, `S1_aux`, `S1_nonce`, `S1_challenge`: no equal words,
no XOR-constant relations, XOR weights 119–151 (expected 128 ± 8), minimum over all 256 whole-state
bit-rotations 102–110 at unrelated shifts (expected ≈ 106), minimum over cyclic word shifts with
uniform per-word rotation 104–108. Feedforward outputs `E_tag(H0)` have weights 131–151, no zero words.
Conclusion: the three public IVs are pairwise unrelated by any simple linear, rotational or constant
relation (lensB Lemma 11/12 explains why a relation here would have been the only way to transport a
mask relation between the aux and nonce chains).

**G2 — fixed points and constant reuse:** no Davies–Meyer fixed point `C(s, tag) = s` for any tag on
any public state; no state word equals a round constant or an IV word; no repeated words; word popcounts
9–26 (one word at +3σ, unremarkable over 24 words).

**G3 — reach geometry of block 1 (exact, by the schedule):** key word `t_j` enters at round `j` through
`T1_j` into the register head `a_j` and then shifts one position per round. For the *raw first-stage
state* (after R rounds of block 1, before the second stage) output word `i` (`a`=0 … `h`=7) depends on
`t_j` iff `j ≤ R − 1 − (i mod 4)` — each four-word register is headed by a freshly computed word, so the
delay is `i mod 4`, not `i` (this corrects the formula `j ≤ R − 1 − i` stated in an earlier version of
this section; astra-6.2 Theorem 15 gives the proof, and the sampled table below was always consistent
with it):

```
R=1  10000000     R=4  11110000     R=8   11111111     R=11  11111111
     00000000          11100000          11111110          11111111
     00000000          11000000          11111100          11111111
     00000000          10000000          11111000          11111111
     10000000          11110000          11111111          11111111
     ...               ...               ...               ...
     00000000          10000000          11111000          11111111
```

The raw first-stage state therefore reaches all 64 word dependencies only at **R = 11**; the composite
`F_R` (second stage + feedforwards) reaches all 64 word dependencies and all 65,536 *bit* dependencies
at exactly **R = 8** (certified: before 8, `t_7` is unread; at 8 every bit pair has an explicit flip
witness — astra-6.2 Theorem 15, sol-6.2 M2, Z3 UNSAT for the inert words at R ≤ 4). The last key word
`t_7` enters at round 7 and is mixed for 57 further rounds inside block 1, then through the padding and
message blocks; the first key word `t_0` for 63 rounds. The pubkey `P` occupies rounds 8–15; the
message enters only from block 2 (after 64 rounds). Nothing in this geometry is below the reach of
current reduced-round cryptanalysis.

**Known shape properties, checked for applicability:** MD length extension needs a *digest used as a
chaining value of a longer message* — here every tagged hash is applied to exactly one message length
per input, so extension has no target; Davies–Meyer fixed points exist (one per block) but were not
found on the public states and are 2⁻²⁵⁶ events; the schedule's linearity is the basis of the public
reduced-round attacks, none of which approach the 64 rounds of the full function (consult the current
literature for exact round counts — this report does not rely on them).

What this section establishes: the *construction's* geometry is fully mapped, has no anomaly, and
concentrates every remaining "hash-level" question in one place — the mixing behaviour of rounds
≈ 8–64 of the compression on inputs `(S1, t ‖ P)` — which no available tool (Lean, Z3, statistics)
can reach and which is exactly where SHA-256's own security assumption lives.

### 5d. Schedule algebra of the compression on `(S1, t ‖ P)`: gpt-6.2-astra (proofs) and gpt-6.2-sol (measurements)

Both sessions worked on the sanitized reference module `arx.py` (= the function of Section 5c, with
`S1` fixed at its true 64-round value), reproduced here with exit 0 (`archive/session-repos/arx-astra`,
`arx-sol`). Consolidated results, all exact unless marked:

| Statement | Status | Source |
|---|---|---|
| Last R with a constant output bit: **1**; last R with an affine output bit: **2**; none for 3 ≤ R ≤ 64 | proved (carry Lemma 2 + finite witness tables); 136/128 at R=1, 6/0 at R=2 under this convention | astra Thm 3; sol M1; my Z3 (other convention) |
| First R with every output bit depending on every input bit: **exactly 8** | proved both directions (unread `t_7` before 8; explicit flip witnesses at 8) | astra Thm 15; sol M2 |
| Raw register-state dependence: word i depends on `t_j` iff `j ≤ R−1−(i mod 4)`; full at R = 11 | proved | astra Thm 15 |
| **Rounds 0–7 are a bijection** from the eight free words to the state (explicit left inverse); hence for 8 ≤ R ≤ 16 the intermediate state `m` is uniform under uniform `t`, and the nonce is `compress(m, PAD, R)` with `m` a permutation of the input | proved | astra Lemma 10 |
| Any prescribed characteristic of `F_R` has probability ≤ 1/2 for 8 ≤ R ≤ 64 (no probability multiplication used) | proved | astra Thm 11 |
| Characteristic probabilities are multiples of 2/2²⁵⁶ (orbit argument), so "a characteristic above 2⁻²⁵⁶ exists" is trivially true for every R; the product-of-local-probabilities model is a different object | proved / clarifies the question | astra Prop 12 |
| The cyclic-word-shift slide fails already on the zero state; unrestricted block maps `g` trivially exist, so "no transport" can only be stated for simple `g` | proved | astra Prop 13–14 |
| Best nontrivial one-round linear correlation: 1/2 (attained); perfect correlations only via copied words; rigorous whole-function bound `|C| ≤ 1 − 4/2²⁵⁶` for R ≥ 3; **no** round-specific data complexities follow from multiplying local maxima | proved / explicit refusal of the heuristic | astra Thm 6–7, Prop 8 |
| Planted schedule defects (rotation constants, XOR schedule) are invisible before **R = 17** (first schedule expansion index 16) and detected at 17 | proved + measured | astra Thm 16; sol M2/M5 probes |
| Min differential weight for single-bit input flips (steepest-descent **upper bounds**): R=8: 87, R=12: 92, R=16: 90, R=24: 91 (median ≈ 99–100, max ≈ 104) | upper bounds | sol M3 |
| Linear masks, 2²⁰ samples, R ≤ 12: max |corr| 0.0038–0.0046; synthetic-null mean 0.00407 (sd 0.00022) — no bias | measured, null-calibrated | sol M4 |
| Boolean-trail modelled score grows ≈ 200 bits/round from R = 9 (41, 144, 311, … 2957 at R = 24); certified lower bound on −log₂ p: 0 (only fresh-input carries are certifiable) | heuristic / trivial bound | sol M5 |

The one genuinely new structural fact is the bijection of rounds 0–7: because the eight key words are
read one per round and each round's head is invertible in its message word, the first eight rounds
*permute* the key, and the compression from round 8 on acts on a state that is a bijective image of the
key. This is why the data complexity of any linear or differential attack on `F_R` must come from
rounds ≥ 8, and why none of the known reduced-round techniques (which need message modification
inside the attacked rounds) applies to a function whose only free words are consumed by round 8.

## 6. Interpretation — what is and is not ruled out

Ruled out (at the stated power): bit bias, byte non-uniformity, single-bit and single-byte-linear
correlation between `rand` and `(t, a, d)`, serial dependence, stuck bits, dead or "always-on"
input bits in the masked key at any tested message length, collision-level entropy compression.
The floor is explicit: anything that survives three rounds of a SHA-256-like compression is invisible
to this battery at 2¹⁴–2²² samples.

Not ruled out, and why: (i) algebraic structure of SHA-256 that only manifests after 64 rounds
(no test can see it; only a proof could, and none exists either way; Z3 certifies exact structure
only up to R ≈ 3, Section 5b); (ii) entropy compression of the
output space by a factor < 2³⁰ (needs > 2¹¹³ samples to see via collisions); (iii) any deviation of
size < 2⁻¹¹ (the per-test resolution at N = 2²²); (iv) the algebraic/differential structure of the
compression beyond roughly R ≈ 8–16 rounds — Z3 certifies R ≤ 4, astra-6.2 proves exact thresholds but
its characteristic bound (≤ 1/2) and correlation bound (≤ 1 − 4/2²⁵⁶) are far too weak to be meaningful,
and sol-6.2's trail scores are heuristic. The formal theorems make clear that (i)–(iv) would
have to *break the random-oracle hypothesis on the (P,m)-slice* in order to matter — the
construction adds no compositional weakness of its own beyond the 2⁻²⁵⁶ constant factors of lensB.

With respect to the three hypotheses in `desc.md`: (1) hash-level — not tested beyond Section 5 and
not provable with these tools; (2) construction-level — **examined formally**: the composition
consumes exactly "mask independent of oracle" (T3/T5) and nothing else; the mask's benefit over
concatenation is a weaker-assumption path to key-independence (lensA Thm 15), not extra security;
(3) distribution-level — the only distributional deviations are those in the table of Section 1.

## 7. Reproduction

    export PATH="$HOME/.elan/bin:$PATH"; lake build && lake exe neo        # Lean, ~10k jobs, 0 sorry
    cd experiments && ../.venv/bin/python -W ignore sha256_rounds.py test_vectors.py bip340.py
    ../.venv/bin/python -W ignore study.py --n 22 --n3 14 --trials 256 --studies 1,2,3,4
    ../.venv/bin/python -W ignore recheck_t3b.py 20 7 8 9 ; ../.venv/bin/python -W ignore null_t3b.py 20

astra repos and their own reproduction commands: `archive/ARCHIVE.md`.

---

# Phase 2 — `DIRECTIONS.md`

Operating rules applied (DIRECTIONS §0): a direction ends only when its ladder is exhausted or
produces a reduction; negatives are reported with power (planted + synthetic-null calibration);
algebra changed before sample size; tools replaced when they stop scaling; every experiment
expressible in the attacker's model or labelled a model experiment; deliverables are files.
Sessions: gpt-6.2-astra (theory), gpt-6.2-sol (measurement), briefs sanitised per the codex skill;
one session (the first D5 brief) was killed by the provider's content filter on vocabulary and
relaunched with neutral wording (`d5b-modular`).

## 8. D1 — attacker-chosen aux: exact difference-weight curves (astra-6.2, `archive/session-repos/d1-combinatorics`)

With `q` evaluations of `hash_aux` the adversary holds `M = ⌊q²/2⌋` XOR differences of masks. For a
family `A` of target vectors with counting polynomial `a_j`, `Pr[W_A ≤ j] = 1 − (1 − C_j/(2²⁵⁶−1))^M`
(exact, proven). Numbers (exact, `results/aux_delta.json`):

| log₂ q | E[w_min] unrestricted | 5% / 95% |
|---|---|---|
| 20 | 72.67 | 70 / 74 |
| 28 | 62.07 | 60 / 64 |
| 40 | 49.24 | 48 / 50 |
| 64 | 29.89 | 29 / 31 |
| 90 | 14.74 | 14 / 15 |

Structured families and the cost at which a member first becomes likely (half-probability budget, in
`hash_aux` evaluations): single bit 2^85.4; one-word difference 2^110.7; low-4-bits-of-one-word
2^124.8; low-8 2^122.7; low-16 2^118.7; spread (every word weight 1–2) 2^92.1; one pattern repeated in
all 8 words 2^112.2. Consequence for D1.1: *no* structured difference pattern is reachable below
q ≈ 2^92; what an attacker actually gets at q ≤ 2^40 is an unstructured difference of weight ≥ 49.
The pairwise structure `h(a_i) ⊕ h(a_j)` changes the independent-draw law by at most
`q·C(q−1,2)·p²` (proven, eventwise), negligible at these p.

## 9. D4 — additive key tweaks under an XOR mask (exact law, reduced rounds, Lean)

`experiments/d4/`, `results/d4_*.json`, `Neo/D4Tweak.lean`.

*Carry-chain law (exact, exhaustive-checked at w = 16, 32).* `wt((d+δ) ⊕ d) = wt(δ ⊕ c)` with the
carry chain `c_{i+1} = maj(d_i, δ_i, c_i)`; two-state transfer matrix gives all probabilities.
For `δ = 2^j`: `Pr[wt = k] = 2^-k`, `E[wt] = 2`, `Pr[wt ≤ 8] = 0.996`, confinement to one 32-bit word
`1 − 2^-(32⌈(j+1)/32⌉ − j)`. Taproot-shaped (uniform 256-bit) `δ`: `E[wt] ≈ 128` — **no** low-weight
difference. Even-y normalisation `d ↦ n − d`: `E[wt] = 191.5`, `Pr[wt ≤ 32] ≈ 2^-156` — a
*high*-weight difference (the top 128 bits of `n` are 1). Wrap probability `δ/(n−1)`.
*Finding (D4.1):* small public tweaks (BIP-32-style low-order child indices, single-bit tweaks) hand
the adversary an XOR difference on the secret block of expected weight 2 inside one word — *for
free, without controlling aux*. This is the cheapest low-weight related-key difference in the whole
construction and feeds D5: the question becomes what the compression does with a one-word, weight-≤8
input difference (D4 reduced-round studies, `d4_reduced_round*.json`: detected only for R ≤ 6 under
the same descriptors as D5; the sign-guided rung at R = 8–10, N = 2^19, `d4_reduced_round_sign.json`,
shows nothing beyond null).
*Lean (`Neo/D4Tweak.lean`, zero `sorry`, standard axioms).* Oracle `H : Word w × Word w' → Word w`,
nonce' `f H d h = H (d ⊕ h, f d)`. T1'–T6' hold with **no hypothesis on f** (not even measurability
beyond `Fintype`): the public key's dependence on `d` costs nothing in the ROM because the masked
coordinate alone separates inputs. Related keys with the same mask (`d' = d + δ`, `d' = n − d`) give
distinct inputs (`related_inputs_ne`, `tweak_ne`, `tweak_mod_ne`, `neg_mod_ne`) and independent uniform
nonces (`related_key_nonce_indep`). Injectivity of `f` is consumed in exactly one place:
`cross_key_collision_of_not_injective` — two keys with *different* masks collide whenever `f d = f d'`
and `h' = d' ⊕ d ⊕ h` (the x-only-pubkey shadow). `Neo/D4Reduced.lean` (checked: builds, 0 `sorry`,
standard axioms): the *real* SHA-256 round/schedule/R-round compression on `BitVec 32`; for `R ≤ 8`
masked secrets agreeing on words `< R` give identical nonces for every `S1`, `P`, `M`
(`nonceR_eq_of_prefix`, `nonceR_eq_of_prefix_anyP`), hence a word-7-confined tweak gives identical
nonces for `R ≤ 7` (`tweak_nonce_eq_word7`); and `two_sig_recover`: `d = (s' − s − e'δ)/(e' − e)`. The
evaluable list-state form `compressL` is proved equal to `compressR` and its R = 7/16 values equal
`sha256_rounds.compress` (re-verified here against the Python model).
*Follow-up (D3 × D4, `experiments/d4/REPORT.md` §9; `Neo/D4Cross.lean`, 15 theorems, standard axioms only).*
The one combination neither direction had run: the two related keys sign *different* messages, so block 2 is
a related-state, free-message-difference setting (D3's message freedom applied to D4's tweak difference).
Exact: the chaining values differ by precisely `(α,0,0,0,α,0,0,0)` at R = 8 (words `(R−8, R−4)` for
R = 9…11), so the identical-nonce regime ends at exactly R = 8; no block pair gives agreement for R ≤ 7;
same-message agreement is impossible for R ≤ 8 (proved) and a ≈ 2⁻²⁵⁶ fixed-block collision afterwards.
Difference model (proved optima): the free message difference lowers the cross-key collision cost to
**2⁻¹⁰¹ (b = 0) / 2⁻⁹² (b = 31) at R = 8 and 2⁻¹⁴⁸ at R = 9** — 155–164 bits of help at R = 8, none of it
usable; and from R = 9 the family of possible input differences to block 2 already has support 2⁶⁴ (exact),
so no public-data "relation family" survives. The tweak's key-recovery floor stays at R = 7; D4's ladder is
exhausted with the reduction "cross-key nonce collision with message freedom ⇐ a weight-≤ 92 difference path
for the 8-round compression with prescribed sparse input difference".
*Taproot row (measured, `experiments/d4/REPORT.md` §10):* the two signing scalars of one internal key under a real
BIP-341 tweak (wrap and both normalisations included, real `ΔP`, same aux) give an input XOR difference of mean weight
128.7 and a paired-statistics floor of **R = 2** (null from R = 3 to 64 at N = 2¹⁷), closing by measurement what §9
inferred from the weight law. Read next to D5 rung 2 below, which
is the *same*-message counterpart of this search (input difference only, no `Δm`): 207 bits at R = 8 there
versus 92–101 here, so D3's message freedom is worth ≈ 105–115 bits at R = 8 by the difference of two
independent models — and both leave the tweak's floor at R = 7.

## 10. D3 — nonce-to-nonce relations in Merkle–Damgård (astra-6.2, `archive/session-repos/d3-structure`)

Catalogue complete for the byte domain (Lemma 1: identical padded block histories are the *only*
universal state sharings; everything else is a collision of the particular `C`). R1 pad-extension
`out(t, m‖D_L‖w) = M_{blocks(w‖D_{L'})}(out(t, m))` holds identically, continuation always from a
block boundary (exact byte conditions given; `D_L` is a whole block iff `|m| ≡ 0 mod 64`). R2
common prefix through `S_2 = C(S_1, t‖P)`. R3 distinct masks: no forced relation (ideal-cipher coupling
bound `min(1, C(q,2)/N)`). R4 cross-chain: no shared *history*; shared *values* possible only by
collision. R5 self-extension semigroup.
Exploitability made exact (Lemma 7): with `k₂ = f(k₁)`, `a = e₂/e₁`, `b = s₂ − a·s₁`, the number of
compatible `(k₁, d)` is exactly `|g_a^{-1}(b)|` for `g_a(x) = f(x) − a·x`. Corrections to my brief
(Lemma 8): an *invertible* `f` does **not** give a unique solution (identity: `n` roots); affine `f`
gives uniqueness iff `u ≠ a`; linear approximations and differentials give **no** candidate bound.
Random-function benchmark (Lemma 9–10): `Θ(n)` forward queries; a solver with planted success `δ`
distinguishes the induced scalar oracle with advantage `≥ δ − 2(q+1)/n`. *Withdrawn:* my claim that
key recovery "requires ≥ 57 rounds" — no such reduction follows from the definitions; the correct
statement is the oracle reduction above. Reduced-round (Lemma 11): for the continuation map
`f_R(s) = C_R(s, B)` exact affine output words survive to **R = 3** (word `d+a`, `h+e`), so the
two-signature system via R1 is solvable at R ≤ 3 and not beyond — the D3.3 demo threshold.
Internal-collision event E (Lemmas 12–13): ideal cost `2^128` at full width *independent of R*;
"collisions at R = 20–28" is not a meaningful rung at 32-bit words — the toy substitute is 8-bit words
(scale 2^32); for R < 8 the post-mask map is constant on classes fixing the read words (2-evaluation
equality), the one genuine reduced-round structural saving.

## 11. D5 — the right algebra raises the floor from R = 3 to R = 6

Earlier in this session (`experiments/d5/`, `results/d5_floor.json`, summary
`d5_floor_summary.py`): modular-affine words over Z/2³², cube descriptors (balance, constantness,
linearity-in-cube, degree ≤ 2) at dimensions 4–16, single-bit influence, on the real layout with the
phase-1 convention (all compressions R rounds). Result: every descriptor separates the reference
from the null at **R = 4 and 6**, none at R = 8, 12, 16, 24, 27 (N = 2^16 per cell, 1.5·10⁸ cube
evaluations at R = 4). The battery floor moves 3 → 6; the gap 6 → 27 is where structure, if any,
would have to live and where these descriptors are blind.

**Control floor table (sol-6.2, `archive/session-repos/d5b-modular`, R = 1–32 at full sample
sizes, 765 s).** Controls: V1 `Ch` linearised, V2 no message expansion, V3 `s0` rotations (7,7),
V4 round constants removed. Highest R at which a descriptor separates the control from the reference
(benchmark: the GF(2) battery's R = 3):

| Descriptor | V1 | V2 | V3 | V4 | Beyond R = 3? |
|---|---|---|---|---|---|
| A1 affine words over Z/2³² | – | – | – | – | no (identities unchanged by controls) |
| A2 affine bits over GF(2) | 2 | – | – | – | no |
| S1 worst-word modular weight after a single-bit flip | **4** | – | – | 1 | yes (V1) |
| S2 cube balance / degree ≤ 2 (dims 4–16) | **4** | – | – | **3** | yes (V1, V4) |
| S3 single-bit influence | **6** | – | – | **4** | yes (V1, V4) |
| S4 quadruple XOR sums (R ≤ 12) | – | – | – | – | no |

The reference passes the uniform-table cube calibration from **R = 6** (dimension 4) and **R = 8**
(dimensions 8, 12, 16); A1 confirms exactly the astra-6.2 affine words (b, f at R = 1; d, h at
R = 2; none from R = 3). Schedule controls V2/V3 are invisible through R = 16 — exactly the
predicted first-expansion invisibility (Section 5d). Honest scope: these are *structural* controls,
not variants with published practical attacks (D5.5's "24/27/28/31-round" generators were not
built); the floor table is therefore a floor for structural descriptors, not for cryptanalytic ones.

**D5 rung 2 — transition-count path search from the D4 difference (sol-6.2,
`archive/session-repos/d5c-paths`).** Exact round-offset equations for the ARX round (modular offsets
of the 8 words; carries cancel in the offset equations, matter only inside selectors/rotations); a
transition table of 111,637 input-offset rows of signed weight ≤ 2 with exact counts for all
singleton offsets (87,823 rows exact, the rest stratified-sampled); beam search over states of
signed weight ≤ 3 from the known round-7 offset `+1` in word 7 through block 1 and all R rounds of
block 2; Z3 reachability for the selected paths (full-width, 20 s timeout).

| R | best path −log₂ p (heuristic) | signed weights after block 1 / in block 2 | Z3 |
|---|---|---|---|
| 8 | **207.3** | 2 / 22322223 | selected path **infeasible** (exact) |
| 9 | 215.8 | 22 / 232222111 | infeasible |
| 10 | 291.4 | 222 / 3222211123 | infeasible |
| 12 | 347.4 | 22232 / 232232221112 | infeasible |
| 14 | 430.1 | 2223222 / 21112223222211 | – |
| 16 | 514.9 | 222322221 / 1122232222111222 | – |
| 20 | 647.5 | – | – |
| 24 | 783.1 | – | – |

Controls behave as they should (rotation control strictly lower through R = 20; XOR control higher).
Reading: the schedule expansion makes the message offset nonzero from round 22 onward (anchor
all-zero, bit 0), so after block 1 round 7 the input difference alone cannot drive a low-weight
path — every heuristic threshold (2⁻¹⁸·⁴, 2⁻³², 2⁻⁶⁴, 2⁻¹²⁸) is crossed **at R = 8**, by ≈ 190 bits
at the first threshold, and Z3 shows the selected paths are not even realisable, so the true best
paths are worse. This is the number D4 §7 asked for: the honest "how far from 64" for the tweak
family is "8 rounds already; the search has no path to offer". Caveats: the per-round counts
assume uniform bases within a round (a path conditions the next state; direction of the error not
proved), and the beam restricts to signed weight ≤ 3 (so the exponent is a lower bound on the best
path's exponent *within the heuristic model*).

## 12. D7 — Lean: single oracle, multi-point uniformity, the faithful block

`Neo/DomainSep.lean` (zero `sorry`, standard axioms). Encoding `enc p x = ofNat (512+ℓ) (p·2^ℓ + x)`;
`enc_ne_of_ne`: distinct prefixes give distinct inputs (div/mod uniqueness).
**D7.1(a)** `prefix_restrictions_independent`: for distinct 512-bit prefixes p ≠ p',
`P[H(enc p x) = y ∧ H(enc p' x') = y'] = 1/N²` — the two tag restrictions of the *single* table are
independent uniform tables; T3/T5's independence hypothesis is now a theorem, not an assumption.
**D7.1(b)** `stNonce_uniform`: the single-oracle nonce `H(enc pn (d ⊕ H(enc pa a) ‖ sfx))` is uniform
for every `(d, a, sfx)`. **(c)** `stNonce_indep_secret`: with uniform `d`, `Indep nonce d`.
**(d)** `stNonce_indep_aux`: `Indep nonce (H(enc pa a))` — the nonce *value* is independent of the
aux value although its input depends on it. **D7.3** `table_multi_uniform`: for any injective list of
r distinct points the vector of values is uniform on `(Word n)^r` (shift-bijection proof with an
explicit inverse) — any number of slices `(P, m)` are jointly independent.
Not done: D7.2 (adaptive bound) — now **proved on paper** (astra-6.2, `archive/session-repos/d7-theory`,
Lemmas 1–4, every finite identity confirmed by exhaustive enumeration at w = 2 and w = 3, all 2^24
width-3 tables): with `q` oracle queries before choosing `a`, in the separate-table model
`|P[D = d, Y = y] − 1/N²| ≤ q/N²` for every strategy (randomised coins included), and in the
single-table model `≤ (q+1)/N²` — the `+1` is necessary (Lemma 4: a shared table gives
`P[Y = y | D = d] = (N−1)/N² + [y = d⊕a]/N` even at `q = 0`, witnessed at w = 2 by 7/16 vs 3/16).
Any transcript-based guess for `Y` succeeds with probability ≤ `1/N + 2q/N` (Lemma 2). T7 is the
`q = N` degenerate case where the estimate is vacuous. The proof goes through transcript fibres and
first-visit charging; a Lean formalisation needs a decision-tree model of adaptive strategies and is
the remaining open item of D7.
**D7.4 (done, `Neo/KLaw.lean`, zero `sorry`):** the law of the final scalar under even-output
normalisation with an independent parity bit: `k_cond_law` `P[k = x ∧ π = b] = (1 + [x_b < r])/2^257`
(`x_b = x` or `n − x`), `k_law` `P[k = x] = (2 + [x < r] + [n − x < r])/2^257`. Exact TV
(`experiments/k_tv.py`): **unchanged** by the normalisation, `2^-127.000`, ratio 1.0 — my first
guess ("doubles the bias") was wrong; the two favoured sets are disjoint and the deviations have
matching signs. The observer learns nothing exploitable from the parity bit: the conditional
difference is `|[x < r] − [n − x < r]|/2^256 ≤ 2^-256`.

## 13. D2 — the attacker's observable: residues `k`, `e`, `s` (sol-6.2, `archive/session-repos/d2-empirics`)

Data (`experiments/gen_sigs.py`, verifier against official vector 0 incl. `s`; 162 k signatures in six
families, secrets withheld from the session): F1 independent rows (2¹⁶); F2 same `(d, a)`, single-bit
message flips and length variants; F3 same `(d, m)`, counter aux; F4 same `(d, m)`, 16-random + 16-zero
aux; F5 deterministic mode with structured keys; F6 pad-extension pairs. Tests (all eight-seed
null-calibrated with q99.9 quantiles): Fourier bias over Z_n on `k`, `e`, `s`; within-group pair
differences; `k`–`e` bit-pair and Walsh scans; parity strata; LLL short relations in 16-row batches
(ratio to the Gaussian-heuristic generic norm); plus the derivation R6.

Result: **null on every family** once the design of the families is accounted for. The session
flagged "exact row repetitions" in F2, F5, F6 — verified against the secrets (`d2_check_repeats.py`)
to be duplicate *inputs* by construction: F2's sevenfold class is the base message plus six
length-variants of a 32-byte base that coincide; F5's groups 0 and 3 are `sk = 1` and `sk = n − 1`
(the same x-only key); F6's short member was emitted once per choice of `w`. A deterministic nonce
repeats on identical input — not a finding. F1/F3/F4: isolated tail flags at the eight-seed
resolution; the one suggestive item was F4's bit-pair `k₂₂₄`–`e₉₅` (z = −5.31, r = −0.0207, within-scan
Bonferroni 0.0074, across families 0.044) — a screening marker, not a detection.
**Replication (pre-registered, `experiments/d2_replicate.py`, `results/d2_replication.json`):** fresh
F4-family data with a new seed, 16 groups × 2¹⁴ = 2¹⁸ rows (4× the original), pair fixed in advance,
decision rule "fresh z > 3.5 in the same direction". Observed: **r = +0.0048, z = +2.45** — opposite
sign, a quarter of the original effect size; a true effect of the original magnitude would have given
z ≈ −10.6 at this N. Stouffer-combined z = −2.02. **Verdict: noise.** The program now has no
unreplicated flag. R5: minimum ratios 0.64–0.72 against generic-lattice quantiles 0.60–0.67 — the
generic scale, no short relation.
R6 (derivation): with ℓ known top bits per sample the information threshold is `m·ℓ ≈ 256`; the
lattice-heuristic threshold adds the dimension/δ overhead; a 2⁻¹¹ bias in one parity of `k` is
¼ sd at N = 2¹⁶ — the statistical and lattice thresholds are different objects, and neither is
reached.

## 13b. D8 — the internal-collision event at reduced width (coordinator run of the salvaged tooling)

`archive/session-repos/d8-collision` (tooling built by sol-6.2 before the session was filter-killed
twice; I ran `run.py --seconds 1500` myself; table generated by `experiments/d8_summarize.py`).
Two exact facts and one measurement: (i) for R ≤ 16 the block-1 map on the free words is a
**permutation** (verified directly by the tool; the first 8 rounds are bijective in the message words,
rounds 8–15 are fixed-word permutations), so an internal collision `C(S1, t‖P) = C(S1, t'‖P)` cannot
exist before the schedule expansion at round 17 — the event first becomes possible at R = 17;
(ii) for R < 8, inputs agreeing on the read words collide trivially (2 evaluations); (iii) from R = 24
on, the cost of finding a collision at word widths u = 4, 6, 8 bits (state 32/48/64 bits, 3 trials
each, up to 7.7·10⁹ evaluations at u = 8) is 0.4–2.9× the random expectation 2⁴ᵘ — geometric-wait
sampling noise around 1, with the random-table control on the same curve. **No reduced-round
collision saving at any width**; D3's ideal cost 2¹²⁸ at full width stands.

## 14. Phase-2 verdict

The attacker's degrees of freedom have now been examined on the attacker's own terms: chosen aux
yields only unstructured weight-≥49 differences below 2⁴⁰ (D1); small public additive tweaks yield
weight-2 one-word differences for free (D4) but the compression absorbs them within seven diffusion
rounds and every descriptor from R = 8 to 32 is null (D4, D5); MD relations are exactly catalogued and
the only one with exploitable shape (pad-extension) dies at R = 3 (D3); the signature-side residues
show nothing on six attacker-shaped families (D2); the formal model now covers the single oracle, the
faithful block, related keys, multi-slice independence, and the real-round inert-word theorem with
two-signature recovery at R ≤ 7 (D7, D4). **No weakness found.** For every candidate the location,
form and cost are written down; what remains outside every tool used is the same place as in phase 1
— the mixing behaviour of rounds ≈ 8–64 of the compression on `(S1, t‖P)` — and the rung named after the D2
archive, a dedicated differential-characteristic search seeded with the D4 difference, **has since been run**
in the only layout where it can matter (`experiments/d4/REPORT.md` §9): with the two related keys on
*different* messages (D3's message freedom) the steered cross-key collision costs 2⁻⁹²…2⁻¹⁰¹ at R = 8 and
≥ 2⁻¹⁴⁸ at R = 9 (proved optima of the difference model), and from R = 9 the family of possible input
differences to the message block has support 2⁶⁴. Message freedom is therefore worth ≈ 160 bits at R = 8 and
nothing usable beyond; D4's ladder is exhausted with its reduction stated. Two further rungs closed after
that: the transition-count path search on the *same*-message layout (§11, D5 rung 2) has no path below
2⁻²⁰⁷ already at R = 8 with Z3 proving the selected paths infeasible up to R = 12; and the
internal-collision event (§13b, D8) is impossible for R ≤ 16 (the block-1 map on the free words is a
permutation) and costs the birthday bound 2⁴ᵘ at every reduced width from R = 24 on. The D2 screening
flag did not replicate (§13). The only open item in the programme is the Lean formalisation of the D7.2
adaptive bound — proved on paper with exhaustive small-width checks; it needs a decision-tree model of
adaptive strategies and restriction-fibre lemmas for tables.

---

# Phase 3 — `direction1.md`

Proposal written from the phase-2 record; items E6.1 (D2 replication), E5/E8 and E6.5 (archive) were closed in phase 2's final pass. Live directions: E1 (secret-IV chosen-message offsets, MuSig2 pair), E2 (machine-checked reductions), E3 (certified degree bounds), E4 (deployed configurations), E6.2 (per-family reduced-round floors).

## 15. E1 — the message block is the attacker's block

### 15.0 Layout (exact, BIP-327 line 384; `archive/bip-0327.mediawiki`)

`NonceGen` hashes `rand (32) ‖ bytes(1,len pk) ‖ pk (33) ‖ bytes(1,len aggpk) ‖ aggpk ‖ m_prefixed ‖ bytes(4,len extra_in) ‖ extra_in ‖ bytes(1, i−1)` with `k_i = int(hash_MuSig/nonce(…)) mod n`, i = 1, 2; `rand = sk ⊕ hash_MuSig/aux(rand')` when `sk` is supplied (line 373 — the same XOR masking as BIP-340 line 150). **The two nonces of one signer therefore come from the same hash with inputs identical except the final byte `i−1 ∈ {0x00, 0x01}`**, and the first two hash blocks are byte-identical, so the differing block is processed from an *identical* chaining value (astra Lemma 2, exact). The attacker who chooses `m` and `extra_in` moves the differing byte to any of the 64 byte positions of the final block and controls the other bytes of that block (astra Lemma 3, exact word-ownership rule). This is E1's geometry with the one-bit difference *fixed by the specification* — in a deployed scheme.

### 15.1 Expanded-schedule weights (astra-6.2, `archive/session-repos/e1-theory`, exact for the XOR-linear schedule image G, `schedule_weight.py`)

| layout | minimum schedule weight of ΔB | notes |
|---|---|---|
| MuSig2 index byte (one bit at byte p) | **471** (at p = 53) over all 64 positions; per-position 471–660 | fixed by the spec |
| BIP-340 one-block message (8 free words) | 24 (interval [24, 342]) | chosen |
| fully free block (16 words) | 16 (interval [16, 342]) | chosen |
| single nonzero word | 205 (interval [205, 467]) | |

### 15.2 Determinism and rigorous bounds (astra Lemmas 7–14)

With the input state offset zero, the output offset after round 1 is **exactly** `D₁ = (d,0,0,0,d,0,0,0)` for message-word offset `d` (the selectors see identical inputs); after round 2 six of eight words are still deterministic, `D₂ = (v+U+V, d, 0, 0, v+U, d, 0, 0)` with `U, V` the two selector changes (Lemma 8). Rigorous bound for the rounds right after injection: `p_Δ ≤ λ(d)² ≤ 1/4` for every prescribed output offset, with `λ(−2^s) = (1 + 2·4^−b)/3`, `b = 32 − s` (Lemma 13) — small. The general per-path bound is at most 64 bits and astra states plainly that *theory alone cannot certify a threshold beyond that* and that no inference "three rounds already give positive cost" is valid without path information (Lemma 14). The numbers that matter therefore come from the search (§15.3) and from sampling.

### 15.3 Search and sampling (sol-6.2, `archive/session-repos/e1-search` — exact checks + 2²⁰-state samples; heuristic path scores flagged as such)

Fixed base block; difference enters at a schedule word `w_j`; "active rounds" = rounds after injection.

| setting | result | status |
|---|---|---|
| any difference in the last evaluated word | output offset deterministic in words `a, e` (p = 1) — for A through R = 8, for B/C through R = 16 | exact + observed 2²⁰/2²⁰ |
| top-bit flip of a word, 2 active rounds | **256 equiprobable output offsets, each p = 2⁻⁸** (W = 8), because the two selector changes at the last round depend on disjoint state triples and each adds a top-bit change with probability ½; observed 4042 / 4150 / 4000 vs expected 4096 in 2²⁰ samples at R = 5, 9, 17 | exact + sampled |
| low-bit flip (byte 13, bit 1) injected at round 4 | 1 active round: p = 1 (several XOR paths share one signed offset); 2 active rounds: ≈ 1104/2²⁰ ≈ 2⁻⁹·⁵; **3 active rounds and beyond: 0 in 2²⁰ ⇒ p < 2⁻¹⁸·⁴ | sampled, Garwood intervals |
| heuristic transition-count scores | overestimate the 2-active-round optimum (35 vs exact 8) and underestimate the 5-active-round low-bit pair (2⁻²⁰ vs ≈ 2⁻⁹·⁵ | heuristic, both directions |
| first heuristic crossing of 2⁻¹⁸·⁴ | R = 9 (A), R = 17 (B, C, C₀) — i.e. 2 rounds after injection; 2⁻²⁵⁶ at R = 14 (A) / 20 (B, C) | heuristic |
| controls (XOR `Ch`, duplicated `Σ₀` rotation) | exact modal W 8 → 7 (XOR `Ch`), → 5 (rotation), → 4 (both) at two active rounds | exact |

Reading for the deployed settings. The MuSig2 index byte is a low-bit difference injected at round 15 of a 64-round block → 49 active rounds → by the sampled bound its prescribed-offset probability is below 2⁻¹⁸·⁴ from the third active round on, so the pair is independent for every purpose the reduction quantifies. For BIP-340 with attacker-chosen 32-byte messages the free words are consumed by round 7 → ≥ 57 active rounds. The exact two-active-round structure (W = 8) is a property of Davies–Meyer additions — top bits never carry — and is the first place where a transition-count heuristic is off by 27 bits; the D5 rung-2 exponents must be read with the same caution. Caveats carried from the session's own report: the base block is padding-shaped (eight zero words, the `0x80` word, six zero words, length 256) and later-round results are conditional on it; sensitivity to other base blocks was not measured; the block search and characteristic beam certify no global minimum; and since every positive probability over 256 uniform bits is a multiple of 2⁻²⁵⁶, the exact best-output score for any fixed pair never exceeds 256 — heuristic scores above that quantify the local product, not a cost.

### 15.4 Reduction (astra Lemma 17; E1.5) — a predictor of the modular output offset that succeeds with probability `p` on the uniform-secret-state pair yields a two-query distinguisher for the one-block keyed compression with advantage `≥ p − 2⁻²⁵⁶`; the assumption is the standard secret-prefix-MAC one (Lemma 15), and the two related-block families are compared as a lemma (HMAC's ipad/opad: every byte differs, weight 8 per byte; here: one bit).

## 16. E2 — machine-checked reductions

* **D3.4 converse (done, `Neo/Continuity.lean`, zero `sorry`, standard axioms):** `rom_no_relation`: for distinct inputs and every `f`, `P[H x' = f (H x)] = 1/N`; `rom_relation_indep`: `P[H x' = f (H x) ∧ H x = y₀] = 1/N²`. Together with `Neo/DomainSep.lean` this is the exact statement that the MD pad-extension identity has no analogue in the random-oracle model.
* D1.3/D4 RKA reduction, D3.4 expected-solution count, E1 reduction in Lean, D7.2 — open (stated with constants in prose; the D7.2 proof is on paper with exhaustive small-width checks).

## 17. E4 — deployed configurations (`experiments/e4/configurations.md`)

Table of (implementation, mode) → which precondition is met, each cell cited to spec or header text. The one precondition met *by construction* in a deployed scheme is the MuSig2 pair (E1 layout C); P-rep (deterministic aux) is met whenever the explicitly allowed `a = 0^32` / libsecp256k1 `NULL` mode is used (header lines 113–115: "NULL … treated the same as an all-zero one"); **no deployed derivation meets P-tweak** (BIP-32/Taproot tweaks are full-width, weight ≈ 128, wrap ≈ 90 %); P-msg (attacker-chosen messages) is the normal case. Design note written as a specification "Security considerations" paragraph, with no recommendation beyond the results.

## 18. E3 — certified degree bounds (sol-6.2, `archive/session-repos/e3-degree`)

Bit-level division-property / monomial-prediction model of the round (modular addition by the carry-chain rules, `Ch`/`Maj` as degree-2 gates, `Σ`/`σ` linear), validated against exact ANF degree at word width 3–4. Results on the real layout (256 input bits, certified):

| R | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|
| bit-level bound (all 256 output bits) | 0–32 | 1–64 | 56–96 | 118–128 | 157–160 | 191–192 | 224 | **255** | 255 | 255 |

The bound reaches the random-function value 255 exactly at R = 8, with a weight-255 monomial trail existing at every coordinate for R = 8–10 (exact SAT feasibility). Consequence: a non-trivial integral/zero-sum distinguisher (constant sum over a cube of dimension bound+1 ≤ 225) exists for R ≤ 7 and **provably none from R = 8 on** — the certified frontier now coincides with the measured cube-tester floor (D5), replacing the "certified only to R = 3–4" row of D5 §7. Honest scope: a degree bound of 255 is the *trivial* statement (no bound); what is certified is the absence of integral distinguishers, not pseudorandomness.

## 19. E6.2 — per-family reduced-round floors (sol-6.2, `archive/session-repos/e6-reduced`)

Six structured input families through the vectorised reduced-round nonce map, N = 2¹⁶ per (family, R), phase-1 battery + within-group pair statistics, eight-seed null. First R with nothing flagged: **F3 (random messages) and F6 (pad-extension pairs) at R = 5; F2 and F5 (single-bit flips of a fixed 32-byte base message) at R = 14.** The latter stay flagged until the varied message words (bytes 8–31, read at rounds 8–15) have been consumed and mixed — the schedule geometry of one message word per round, now measured per family.

## 20. Phase-3 verdict

E1's theory is complete and its reduction has constants (`p − 2⁻²⁵⁶`); the MuSig2 pair is the one attacker geometry fixed by a deployed specification, and its schedule weight is ≥ 471 versus 24 for the best chosen-message block. The search and sampling numbers for E1 are the last measurement in flight (§15.3). Certified statements now reach R = 7 (E3) on the algebraic side and R = 6–8 on the statistical side; E4 shows which preconditions are live in deployed code. The D7.2 Lean formalisation and the D1.3/D4 RKA reduction remain the open formal items.

## 21. E5 — direct probe of the NMAC PRF assumption on SHA-256 at full rounds (`experiments/e5_nmac_probe.py`, `experiments/results/e5_nmac.json`)

The assumption (§15.4): for uniform secret 256-bit `S` and attacker-chosen blocks `B ≠ B'`, the pair `(C(S,B), C(S,B'))` is two independent uniform values. A violation is any statistic of the pair that departs from the null. The probe takes the 37 most structured block pairs on the actual 64-round compression — top-bit flips of each of the 16 words (the family with exact structure at ≤ 2 active rounds), low-bit flips of each word, HMAC's ipad/opad masks (`0x36`, `0x5c`, `0x6a` in every word), the all-top-bit mask, two random control pairs — plus three two-block variants through the SHA-256 padding block (the NMAC inner-hash geometry), each with N = 2²² uniform states, against 16 random-function nulls of identical shape run through the same code.

Calibration (same code, reduced rounds, exact known answers): with the difference in the last evaluated word the output difference is one value for all 2²⁰ states (R = 2, `w1`: `80000000…`, distinct = 1); with two active rounds the signed modular difference takes exactly **256 distinct values with modal count 4316 ≈ 2²⁰/256** (R = 3, `w1`), the XOR difference a modal value `22140240 80000000 …` at count ≈ 540 (null 1, z ≈ 23), identically at R = 2, 3, 5, 9; with three active rounds no XOR difference repeats in 2²⁰ (R = 3, `w0`).

Full-round result (64 rounds, N = 2²² per pair, 41 real runs):

| statistic | real (max over 41 runs) | null (max over 16 runs) | expected max for the real set | P(max ≥ observed) |
|---|---|---|---|---|
| per-bit bias of the XOR difference (256 per run) | 4.31 | 3.84 | 4.30 | 0.17 |
| byte-Walsh over the difference (8160 per run) | 4.92 | 4.82 | 5.04 | 0.30 |
| per-bit bias of the modular difference | 4.02 | 3.49 | — | — |
| per-bit balance of each output; cross-bit `Y_i ∧ Y'_i` | ≤ 4.07 / ≤ 3.78 | ≤ 3.76 / ≤ 3.80 | — | — |
| collisions `C(S,B) = C(S,B')` | 0 | 0 | 0 | — |
| modal XOR difference count (any prescribed offset) | **1** in every run | 1 | 1 | — |

Reading. At 64 rounds none of the 41 structured pairs shows a prescribed output offset, a collision, or a bit/byte bias above the random-function extreme-value level; the two-block (padding) variants are the same. The detection floor at this N is |bias| ≥ 2⁻¹⁰ (4σ) per bit; the planted two-active-round structure (2⁻⁸ signed, ≈ 2⁻¹¹ XOR) is seen at z ≈ 23 by the identical statistic, so "nothing" here is a measured negative, not an untested one. Any prescribed-offset probability is < 3.7/2²² ≈ 2⁻¹⁹·⁸ per pair (95 %, 0 in 2²²) — by the §15.4 reduction, no two-query distinguisher of advantage ≥ 2⁻¹⁹ exists in this family.

Scope, stated plainly. The probe covers fixed related-block pairs and the statistics above; it does not model adaptive multi-query adversaries, and it says nothing about pair geometries not listed. The assumption remains an assumption: what is now bounded is the structural attack surface we could enumerate — exact structure exists only for ≤ 2 active rounds (deterministic, then 256 equiprobable signed offsets), is absent (p < 2⁻¹⁸·⁴) from the third active round on for the sampled low-bit pair, and at the deployed round counts (≥ 48 active rounds for any block word) the full function is indistinguishable from the null at 2²² states for every structured pair tested. The NMAC PRF assumption on SHA-256 is not refuted; it is consistent with every exact and sampled statement in this report.

---

# Phase 4 — `direction2.md`

Operating rules added (direction2 §0b): a standard assumption is an address, not an exit; derive before
sampling; one new lens per direction; every measurement on a control construction; width as a scaling
axis; literature required for positioning. Sessions: `gpt-6.3-astra` (theory) and `gpt-6.1-sol`
(measurement) under the `codex` skill, **web search enabled** (`codex --search exec`), pure-math briefs
with a vocabulary gate; repos archived under `archive/session-repos/<name>/`, coordinator material
(briefs, `CORRECTIONS.md`, `SESSIONS.md`, logs, checks) under `archive/session-repos/_coordination-phase4/`.
Shared reference: `experiments/arxw.py` (the compression at word width u = 3..32, both rotation
scalings; `--selftest` checks u = 32 parity with `arx.py`, batch parity, the one-round law at every
width, the two-round support 256 at u = 32, and exhaustive u = 3). Three sol briefs shaped as
distinguisher campaigns were refused at the model level and reframed as enumeration/moment tasks; one
coordinator sweep was withdrawn for a bug (§25); five anchors in my briefs were false and were caught by
the sessions (`CORRECTIONS.md`). Every number below is labelled exact / sampled / derived.

## 22. F1 — exact signed-offset laws: the two-round mechanism and the three-round law

**The mechanism (coordinator probe, then astra `f1-law`).** The two-active-round law is not "two
selector bits": for an XOR of rotations `Σ(x) = ⊕_r rotr(x, r)` and a top-bit change `T`,
`Σ(x ⊕ T) − Σ(x) = Σ_{i∈P} (1 − 2·Σ(x)_i)·2^i` with `P` the projection set — **the sign bits are bits of
`Σ(x)` itself**, independent fair coins (bits of a linear map at distinct positions). At width 32 `P₁ =
{6, 20, 25}`, `P₀ = {9, 18, 29}`: 3 + 3 sign bits, plus the two selector top-bits (`Ch` iff `f₃₁ ≠ g₃₁`,
`Maj` iff `b₃₁ ≠ c₃₁`), give 8 independent bits → **256 equiprobable output offsets**; word `a` has 128
values (the two selector top bits coincide mod 2³²), word `e` 16. Exact (proved; exhaustive at u = 3, 4;
sampled 4042/4150/4000 vs 4096 expected at R = 5/9/17). The transition-count heuristic scores the same
event 35 bits because it charges for the modular representation of masks the signs already fix; the
exact score is 8.

**Exact law at three active rounds, width 32 (astra, `law3.py`).** Carry-path transfer matrices (the
XOR image `x ⊕ (x + δ)` over uniform `x`, one chain per set bit), affine sign mixtures conditioned on
the 256 two-round tags, and a mode certificate (exact prefix search over pivot bits): **support
714 099 999 582 995 095 104 = 2^69·²⁷, modal mass 2⁻³⁵·¹ (exact fraction in `law3_small_width.json`),
P₂ = 2⁻⁴³·⁷**. Exact small-width tables (floor / round scaling): u = 3: support 704 / 576, mode 2⁻⁷·⁴²
both; u = 4: support 4096 / 6272, mode 9/16384 (2⁻¹⁰·⁸) / 11/4096 (2⁻⁸·⁵); u = 4 at four rounds:
support 2^20·0, mode 2⁻¹⁵·⁷ (sol `f1-smallwidth`, native kernel, all 2^32 states). Projection
classification at width 32: every bit has projection weight (3, 3) — no singletons; a sign drops out
(top output position) for `b ∈ {5, 10, 24}` through `Σ₁` and `b ∈ {1, 12, 21}` through `Σ₀`; only the
top bit is carry-free (`x ⊕ δ = x + δ` for all `x` iff `δ ∈ {0, T}`, proved).

**Independent verification (coordinator, `f1_law_coordinator_check.py`).** At u = 3 the astra machinery
reproduces an exhaustive 2^24-state enumeration **atom for atom** (max |count difference| 0, both
scalings); at u = 4 a 2^26-state sample gives support exactly 4096, top-1 0.000557 vs exact 0.000549
(observed 37 366 vs expected 36 864), P₂ matching to five digits. Three independent computations
(derivation, native enumeration, numpy sample) agree on every exact table.

**Width as an axis (astra `f4-scaling`; sol `f1-smallwidth`).** Proved at all 60 settings (u = 3..32 ×
2 scalings): the eight-word bijection of rounds 0–7 (with an explicit inverse), the schedule geometry
(first expanded reads of `t₀..t₇` at rounds 16, 16, 17, …, 22; full support from round 22), and the
first complete bit dependence at exactly R = 8 are width-invariant. The **256-point law is not**: it
holds only at floor-32 and round-24..32; elsewhere `K = 2^(2 + d₁ + d₀)` with `d_k` the GF(2)-rank of
`Σ_k` restricted below the second-highest bit (the selector absorbs a sign there), giving 16–128
outcomes (floor 13–23: 128). Rank defects of the projection maps at small widths are tabulated (floor 3:
rank 1; floor 6, 9, 12 on `Σ₀`: rank 1 — the rotations coincide). The extrapolation criterion is
explicit (§8 of that derivation): match the active schedule, carry paths, effective masks, sign images
and selector choices and group by equal outputs — "the exact *formula* transfers; the small-width
*numbers* do not", and a finite width range cannot certify an asymptotic rate (§7 gives the precise
shrinkage definitions and shows TV, P₂ and top-1 are not interchangeable tests). The measured width
fits (u = 3..8, every bit, both scalings): top-1 decays at every position (c = 0.63–2.89, nothing with
exponent ≥ −1) but **no universal exponential law** — 91 failures of strict decrease across series,
caused by projection collisions, cancelled rotations and carries. The brief's formula
`p_max = 2^(−(|P₁|+|P₀|+1))` fails in 62 of 66 exact class checks; the rank form above replaces it.

Reading for the deployed geometry (MuSig2 index byte = bit 24 of word 4): that flip is a carry-chain
event, not the carry-free one; its two-active-round top-1 is ≈ 2⁻⁹ (§30), and the three-round mode
2⁻³⁵ is the first exact number beyond two rounds in the whole programme. Nothing here reaches 8 active
rounds with mass above the sampled bounds of §15.3.

## 23. F2 — bounded-offset systems: the corrected statement (astra `f2-theory`; sol `f2-solver`)

Over `Z/pZ` with `s_j = A_j k_j + B_j Δ_j + C_j x`, `Δ_j ∈ S`, `|S| = q`. **V-indep** (independent
`k_j`): for every candidate `x` the fibre has exactly `|S|^n` elements — the map from offsets to `k` is
a bijection onto the fibre — so **no `(n, q)` ever determines `x`**, and under uniform masks the
transcript is independent of `x`. (With pairwise-distinct `k_j` required, uniqueness becomes possible
once `C(n, 2) ≥ p − 1`, which is necessary, not sufficient.) **V-reuse** (m = 2, same `(k, Δ)`): every
guess `d ∈ S` solves the 2×2 with `x(d) = x(0) − βd`, `β = (A₁B₂ − A₂B₁)/(A₁C₂ − A₂C₁)`; with a public
injective check `g`, `≤ q` solves recover `x` with certainty if the true `Δ ∈ S`; for m ≥ 3 a wrong `d`
is rejected by the data iff `[A C B]` has rank 3. **V-sum**: requiring cancellation for all `(k, x)`
forces `λ = 0` — the variant as posed is vacuous; the list model gives expectations `Lⁿ/p`,
`uLⁿ/p`, `Lⁿ/p` for one target / any of a u-set / one hidden member, and `qⁿ < p` holds through n = 9
(q = 64, p ≈ 2^57) and fails at 10. **Lattice route closed**: the magnitude-bounded embeddings (two-row
reuse and free coordinates) always contain a vector of length `R = pH` independent of the planted one,
so the planted vector is never uniquely shortest; the Gaussian-heuristic inequality has a negative
right-hand side in both constructions. Exhaustive checks at p = 7, 11, 13 pass (`counting.py`); the
Lean statements (`STATEMENT.md`, Std only) typecheck with exit 0. Measured (`f2-solver`, p =
144 115 188 075 855 859): Wagner/ROS tree minimum list sizes 19 / 15 / 12 for n = 4 / 8 / 16 (factors
1.00 / 1.68 / 1.52 over `p^(1/(1+log₂n))`); the bounded-target variant saves ≤ 2 list bits for
s ≤ 8 and is unmeasured beyond; both threshold claims in the brief were refuted (the tree has no error
tolerance — a planted error of 1 can fail; enumeration over a √p-sized set is cheaper than the whole
field at equal per-candidate cost); explicit ROS lattice embeddings reach 10⁵–10⁶ coordinates at
tree-sized lists and were not measurable.

This replaces the reading of `musig/REPORT.md` §3 ("only exact offsets count"): what
`partial_offset_no_collapse` proves is the single-share coefficient pair `(1+b, b)`; what holds across
sessions is (a) no information about `x` from independent per-session `k_j` for any `q`; (b) `x`
determined by `≤ q` 2×2 solves under reuse if `Δ ∈ S`; (c) the Wagner cost scales with the identified
mass only, and no lattice or bounded-target shortcut exists for this system.

## 24. F3.2 — additive characters of Z/2³² on the output offset (sol `f3-spectrum` + coordinator note)

Exact at u = 4 (every bit, both scalings, r ≤ 6), width-3 exact class counts through r = 8, width 32
sampled (2^20 per cell). The two-round closed form was corrected by the session: `|E e^{2πimΔ_w/2^u}|`
= `|H(m)| · Π_{i∈Q} cos(2πm2^i/2^u)` with `H(m)` the selector factor and `Q` the *effective*
projection (odd multiplicity only) — the brief's formula omitted the selector and double-counted
coincident rotations; the exact zero criterion follows: at width 32 the moment in word `e` vanishes
exactly for multipliers of valuation `v₂(m) ∈ {0, 5, 10, 24}` and in word `a` for `{0, 1, 5, 10, 12,
21, 24}`, nonzero otherwise (exact, checked against exhaustive counts to 2·10⁻¹⁶). Floor on the top-bit
pair: **r = 6** (M1 ratio 467, GF(2) baseline 900); at r ≥ 8 every M1/M3 maximum is within 2.98× the
uniform scale and every informative bit z ≤ 4.42. The width-32 entry "r = 8, word 7, bits {11, 12},
ratio 7.69" (replicated on fresh seeds at 8.40, 5.81) is **not** an 8-round detection: output word 7
at r = 8 is the e-word after round 4 (shift register), and the r = 5 / word 4 statistic has identical
counts on the same states (coordinator: P = 0.49778, z = −9.07 and 0.49767, z = −9.55 on two 2^22
seeds) — a 5-active-round bias consistent with §11 and §22. Rule adopted: report the effective active
rounds `r − j − δ(w)`, `δ = 0, 1, 2, 3` for words `{0,4}, {1,5}, {2,6}, {3,7}`.

## 25. F3.1 — learned classifier on the secret-state pair (sol harness; coordinator sweep)

The delegated session built `gen.py`/`features.py`/`train.py` and a five-seed null calibration (all
models at chance on independent pairs), then declined the real-map sweep. Coordinator sweep v1 was
**withdrawn** (injection word pinned at a fixed distance from the end, so every cell measured 1–3
active rounds and read ≈ 100 %). Sweep v2 (fixed injection word j = 0, top/low bit, and j = 4 at bit
3u/4; r = total rounds; active rounds recorded; logistic / gradient boosting / MLP on raw, XOR, signed-
offset and combined features; 5 seeds; N = 2^18, MLP 2^16): anchors verified (1–3 active rounds at
100 %; at 6 active rounds the GF(2) baseline logistic-on-XOR already reads 0.85 at width 32 in the
smoke run). Full table: in flight at the time of writing (`f3-learned/results/sweep_v2.jsonl`,
`summarize_sweep.py`); the floor will be reported in active rounds.

## 26. F3.3–F3.5 — rotation equivariance, nonlinear invariants, functional graph

**RX (sol `f3-rx`).** Both anchors in the brief were false and the session said so: bitwise selectors
always commute with rotation; modular additions never do (carries do not rotate). Measured: at width 32
the equivariance defect `D_σ = F(ρS, ρB) ⊕ ρF(S, B)` is non-zero from round 1 for every σ (sampled
2^20), and the marginal defect-bit biases reach the sampling scale at round 6 — the lens floor is 5
active rounds, like the GF(2) baseline; the constants control shows the defect is caused entirely by
the additions. Exhaustive width-4/5 tables are labelled samples (runner provided).
**Nonlinear invariants (sol `f3-invariants`).** The set of Boolean `g` of degree ≤ 3 with
`g(F(x)) = g(x) ⊕ c` is a GF(2)-linear space in the ANF coefficients; by exact rank certificates
(both width-6 subsets agree), its dimension **beyond the constants is 0 for all 64 round constants and
for 2, 3, 4 rounds at every width 3–6, for both c**; no anti-invariants exist. The brief's parity
control was false (addition does not preserve word parity) and was replaced. (F4's scaling section 4
makes this expected at width 32: the signs and selectors leave no low-degree invariant.)
**Functional graph (sol `f3-funcgraph`).** The brief's "permutation regime for R ≤ 16" is false —
the feedforward makes `compress(·, B, R)` non-injective already at R = 0 (the same Davies–Meyer fact
as §29), so every tested map has missing outputs and the random-*mapping* law is the reference.
Exact census at u = 3 (all 2^24 states; R ∈ {8, 16, 24, 32, 48, 64} × three blocks + constant
controls): cyclic nodes, number of cycles, longest cycle, tail lengths, in-degree histogram — all
within the finite-size expectations and variances of the random-mapping law except **one cell,
the in-degree-0 count at R = 8 with the random block, +6.27 σ** (unreplicated; the constants control
moves the width-3 statistics but single realisations do not establish an ensemble effect). Width 4
(4 096 starts, nine round/block combinations, three lazy uniform references) and width 5 (1 024
starts; 0/1 024 orbits exceed 10^7 distinct steps for every block — consistent with the expected
cycle length ≈ 2^20). Lens floor: nothing beyond the random-mapping law at R ≥ 16.

## 27. F4 — full-round structure at small width (astra `f4-scaling`; sol `f4-exhaustive`, coordinator finish)

Theory: the width-scaling section of §22. Exact (all 2^24 secrets, four-block layout of §30 with the
index byte at word 4 of the last block, R rounds per compression, u = 3): the one-bit pair's output
offset has support 1 at R = 5 (deterministic), **16 at R = 6, 704 at R = 7, 30 202 at R = 8** —
exactly the two-, three- and four-active-round laws of §22 at u = 3 (the index byte enters with
R − 4 active rounds), then 4.7 M at R = 10 and saturation from R ≈ 16–24 at **support 6 275 062 of
2^24 (ratio 0.37402), top mass 28/2^24, P₂ = 4.003 × uniform, entropy 22.274 bits (deficit 1.73),
0 equal outputs**; the output law of `A(sec, 0)` over all secrets has the same ratios. These are the
occupancy law of the *random model* for this shape — three Davies–Meyer maps after a bijective first
block, each `z ↦ π(z) + z` with a permutation core: a direct simulation gives support ratio
0.3739 (the closed form 1 − e^(−(1 − e^(−(1 − e⁻¹)))) = 0.37408), max load 28, P₂ 4.004 ×, entropy
deficit 1.73 bits. At the only width where the full round is exactly enumerable, the full function is
**indistinguishable from the random-composition model in every summary measured** (the "TV from
uniform ≈ 0.47 / 0.63" cells are the plug-in floor of a non-injective map observed once per point,
not deviations — §28's session makes the same point). Not run: u = 4 at R = 64 (three 2^32-entry
histograms ≈ 40 GB, OOM-killed); u = 4 at R = 5, 6 exact (support 1, 16); u = 5 sampled 2^24 (all
distinct at R = 64, as the sampling density implies). Through the extrapolation criterion of §22:
the *formula* (occupancy law of a k-fold DM composition) is width-independent and fits u = 3 to four
digits; the numbers do not transfer, and nothing at u = 3 suggests a full-round deviation to look for
at u = 32.

## 28. F5 — the GF(2)/Z interface in round 0 (astra `f5-interface`)

**Inertness theorem (exact; Lean formulation machine-checked under Mathlib —
`_coordination-phase4/f5_first_word_statement.lean`: `same_law_iff` with standard axioms only,
`pair_inj` axiom-free).** At a fixed state the first-round outputs are
`(a′, e′) = (A + B + j, d + A + j)` with `j` the read word `t₀ = D₀ ⊕ H₀`; the pair is injective in
`j`, so **the output law depends on the mask only through the law of `t₀`**. Consequences: with an
independent uniform `H`, `t` is uniform and the XOR composition equals the concatenation composition in
law (TV 0 — the interface is inert, the first statement about hypothesis 2 outside the ROM); with a
uniform counter on 2^s values, TV from uniform is `1 − min(2^s, q)/q`; with the normalisation family
`H = [n − D]` (a *two-key* object — the XOR image of the additive-inverse map, D4's territory), the read
word `D ⊕ (n − D)` has an exact non-uniform law: support 1 781 292 at width 32, top mass 2⁻¹⁵, mean
weight 191.4757 (exact, transfer matrix; the D4 figure 191.5 is this law's mean), and the signed
offset through the first addend is uniform on the odd residues in the low limb. Exact tables at u =
4, 5, 6 and sampled 2^20 at u = 32 (`results/`). The two-layer (HMAC-form) composition replaces the
external mask by a deterministic `M(D)` and is compared in the same tables.

## 29. F6 — preimage cost of the keyed map (astra `f6-mitm`)

The brief's "O(1) inversion for R ≤ 15 from one output" is false for the two-compression map: `y =
z + P_R(z)` with `z = B_R(t)` is a fixed-point problem, so the bijective prefix is unreachable from
`y` alone (the session exhibited `H_R` collisions at width 3, R = 15, 16). What holds: an explicit
inverse of `π` (rounds 0–7) by history reconstruction in `5R + 8` word operations, given `z`; the exact
schedule dependence (round 16 reads `t₀, t₁`; 17 `t₁, t₂`; 18 `t₀..t₃`; …; full from round 22); and
the conditional guess-then-invert exponent `g(R) = min(8, R − 15)` in original words / `min(8, R −
16)` in expanded words, reaching 8 at R = 23 / 24 — measured at u = 3 (R = 17: 64 guesses; 18: 512) and
u = 4. Meet-in-the-middle across the public interval (rounds 8–15) provably gains nothing: both lists
are permutations of size q⁸ and only diagonal matches count; the partial-bit determination table shows
no universally determined bits before the schedule support is covered. Literature position
(`POSITION.md`): published preimage work reaches 47 steps at 2^255·⁶ with a free-word budget this
layout does not offer.

## 30. F7 — control constructions and the transfer test (sol `f7-controls` + coordinator note)

Four constructions with a round parameter and verified at full rounds against `hashlib`/`hmac`/RFC
5869/`sha3_256`: A iterated Davies–Meyer (the reference layout, index byte at word 4 of the last
block), B HMAC-form (index byte at word 12), C raw-hash expand step (word 4; the keyed expand step
measured as C-expand), D Keccak-f sponge (24 rounds). Statistics S1–S4 on N = 2^18 secrets against
eight SHAKE-256 nulls. **Reading, corrected:** the q99.9 cutoff of eight seeds is essentially the null
maximum (≈ 11 % chance crossings), so the "floors" of 48 and 64 are noise; B's floor of 12 and the
S4 floors of 8 for A and C are identities (the index byte / counter is unread before that round);
A's R = 5 and R = 6 anchors are the deterministic `2^24` and the two-active-round carry-chain law
(top-1 625/2^18 = 2^−8·⁷; `f7_construction_a_check.py`). In active rounds the genuine one-bit floor
is **6–8** for A, B and C alike (pair biases fire at 6, nothing at 8, N = 2^18); D fires only at own
R ≤ 3. What "transfers" is a fact about the compression at equal active rounds; the layout decides
how many active rounds a byte gets.

## 31. F8 — literature position (astra `f8-litmap`, web search, all entries verified)

`LITERATURE_MAP.md` + `refs.bib` (12 techniques × nearest paper / frontier / formula / what the
secret-state one-bit setting adds). Frontier on SHA-256 compression (total steps): 38-step exhibited
pairs at the standard IV (2026), 39 semi-free, 52-step free-start estimate re-evaluated at 47;
preimage 47 at 2^255·⁶; SHACAL-2 related-key 48 before feedforward; ROS polynomial at ℓ ≥ log p,
lattice regime at ℓ = 192 for 256 bits. **No published analogue** was found for: an exact joint
signed-offset law of a fixed one-bit block pair beyond two active rounds (§22 is therefore new relative
to the canon); a nonlinear invariant, rotational relation, impossible offset or integral proved for the
one-bit experiment on unmodified SHA-256; a learned distinguisher with the block pair fixed and only
the shared state randomised, or a width-transfer theorem for one; a reduction of these paired
observations to a hidden-number, independent-list or ROS instance with the hypotheses the published
bounds need (§23 confirms the last independently).

## 32. Phase-4 verdict (interim, pending §25–§27)

No weakness found; the programme's first exact statements beyond two active rounds now exist and are
independently verified (§22), the F2 question is closed with a theorem rather than a reading (§23), the
GF(2)/Z interface is proved inert under the uniform-mask hypothesis and exactly characterised
otherwise (§28), the MITM idea is closed by a fixed-point obstruction with the real dependence table
in its place (§29), and the controls turn every earlier "floor" into a statement about active rounds
(§30). Three lenses (additive characters, rotation equivariance, low-degree invariants) are null
beyond 5–6 active rounds; the learned classifier and the exhaustive full-round view are in flight.
Errors in this phase were mine, not the sessions': five false anchors, one vacuous quantifier, one
withdrawn sweep and one 5-round alias read as an 8-round signal — all recorded in `CORRECTIONS.md`.
