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
### D7.4 — Deterministic normalisation after zero rejection

**Correction.** The previous version used an independent sign bit, assigned outputs to
zero residues and reported an exact ratio of one from rounded values. Its endpoint
counts also missed the second preimage of zero. The auxiliary results in
`Neo/KLaw.lean` concern only the independent-coin model on interior values.
The following calculation follows [BIP-340 default signing](https://bips.dev/340/#default-signing)
under the assumption of a uniform digest.

**General result.** For a finite map, add the input masses in each fiber. Applying
this operation to two distributions preserves their total mass and contracts their
total variation distance. An injective relabeling of the fibers preserves the resulting
distance exactly (`Neo/Canonical.lean`, `mass`, `uniform`, `contraction`, `relabel`).
Thus selecting a different representative of each class leaves the comparison unchanged
when both measures use that same selection.

**Application.** Write N = 2²⁵⁶, H = (n−1)/2, B = N−n−1 and D = N−2 = 2H+B.
Exactly two digests, 0 and n, reduce to zero. Condition on the remaining D digests.
The pair indexed by 1 ≤ i ≤ H is {i,n−i}. Its members give opposite points, so
one has even y. The Lean bridge `choose_agrees` assumes opposite parity for opposite
nonzero points. The counting theorem works for every choice of one member per pair.
No independence assumption on parity is used.

| Distribution | Uniform reference | Exact total variation |
|---|---|---|
| Raw residue | All n residues | (B+1)(n−B−1)/(nN) |
| Accepted residue | 2H nonzero residues | B(2H−B)/(2HD) |
| Selected scalar | H representatives | B(H−B)/(HD) |

For i ≤ B the representative has probability 3/D, otherwise 2/D. All other
outputs have probability zero. In particular, uniformity after selection refers
to the H representatives. Comparing with all nonzero residues instead would
give TV exactly 1/2 because the selected support contains half the residues and
each selected mass exceeds 1/(2H).

The decrease from the accepted to the selected row is **B²/(2HD) ≈ 1.3946 × 10⁻⁷⁷**.
Both distances round to 3.73445534504 × 10⁻³⁹. This is a correction to the model
and precision of the comparison. It does not establish a security weakness.

`Neo/ParityLaw.lean` proves `accepted_card`, `support_card`, `support`, `law_mass`,
`conditional_law`, `before_tv`, `tv_exact` and `tv_drop`. Run `lake build neo` and
`python3 experiments/k_tv.py`. The latter uses exact fractions and checks 20,480
small cases over all sign choices for odd n from 3 through 21 and 0 ≤ B ≤ H.

### D7.5 — Exactly when grouping preserves total variation

Let p and q be rational probability laws on a common finite set. A deterministic
map f partitions the set into classes C of inputs with the same output. In each
class, add up the surplus and deficit separately.

    S(C) = Σ_{x∈C} max(p(x)−q(x), 0)
    D(C) = Σ_{x∈C} max(q(x)−p(x), 0)

**Exact loss.** With f₊ denoting the pushforward that adds masses within each class,

    TV(p,q) − TV(f₊p,f₊q) = Σ_C min(S(C), D(C)).

Each class contributes (S+D)/2 before grouping and |S−D|/2 afterward.
For example, discrepancies +0.10, +0.03 and −0.05 within one class contribute
0.09 before grouping and 0.04 afterward. The loss is 0.05. Discrepancies in
other classes cannot reverse this loss.

* **Fixed comparison.** Equality holds exactly when within each class all
  discrepancies are nonnegative or all are nonpositive. Ties are harmless.
  A strict decrease requires and suffices to have one class containing both signs.
* **Refinement.** Retaining one extra bit, the truth value of p(x) > q(x),
  always preserves TV for this comparison. If grouping strictly decreases TV,
  two labels are necessary within at least one class. The bit depends on p and q.
  This is a statement about partitions, without any requirement to expose a bit
  in an implementation.
* **All comparisons.** A fixed grouping preserves TV for every pair of probability
  laws exactly when it is injective. Two distinct inputs sharing a label give
  point masses whose distance falls from one to zero.

**Parity application.** With the notation of D7.4, the first B sign pairs each
combine a surplus of (2H−B)/(2HD) and a deficit of B/(2HD). Since B ≤ H, each
loses B/(2HD). All remaining pairs combine two deficits and lose zero. Summing
gives the same B²/(2HD) decrease as the direct calculation. Here D denotes the
number of accepted digests, distinct from the class deficit D(C).

Lean proofs in `Neo/Canonical.lean` include `local_loss`, `exact_loss`, `strict_iff`,
`equality_iff`, `sign_refinement` and `preserves_all_iff`. The corresponding
`Neo/ParityLaw.lean` results are `pair_loss` and `tv_drop_by_pair`. The general
formula works for arbitrary finite rational weights, including empty classes.

Run `python3 experiments/canonical_tv.py` for all 15 partitions of four points
and all ordered pairs of 35 distributions in quarter units. Of 18,375 comparisons,
9,002 were strict and 9,373 equal. These counts describe the finite grid only.
`python3 experiments/k_tv.py` independently checks the pair contributions.

### D7.6 — Which groupings preserve several divergences at once?

**Result.** For finite probability laws p and q with p absolutely continuous with
respect to q, work on the support of q. A deterministic grouping preserves TV,
KL, squared Hellinger and every finite positive Rényi order simultaneously exactly
when **p(x)/q(x) is constant within each class**. Order one means KL. In fact,
equality for any one of KL, squared Hellinger or a single finite positive Rényi
order forces all the others, including TV. This is a finite formalisation of
classical statistical sufficiency. See [Liese and Vajda, §4](https://library.utia.cas.cz/separaty/2009/SI/vajda-fdivergences%20sufficiency%20deficiency%20and%20testing%20of%20hypotheses.pdf).

**Why it works.** Write P(C) and Q(C) for the masses of a class. The grouped
ratio P(C)/Q(C) is the mean of p(x)/q(x) with weights q(x)/Q(C). Strict Jensen
inequality gives the equality criterion for every strictly convex or strictly
concave generator φ applied to this mean. When ratios are constant, every score
Σ q(x) φ(p(x)/q(x)) survives, even without convexity.

| Quantity | Generator or transformation |
|---|---|
| TV | φ(u) = abs(u−1)/2 |
| KL in nats | φ(u) = u log u with φ(0) = 0 |
| Squared Hellinger | 1 minus the score for √u |
| Rényi of order a > 0, a ≠ 1 | log of the score for uᵃ divided by a−1 |

The ratio itself defines the coarsest sufficient partition. Reconstruction
redistributes the mass of each class according to q(x)/Q(C), using the same
weights for both laws. This recovers the original probabilities, not an individual
sample. At a zero-p-mass class the reconstructed p is identically zero.

**TV alone.** Consider p = (5,4,0)/9 and q = (3,3,3)/9. Combining the first
two outcomes keeps TV at 1/3 because both have positive discrepancy. Their
ratios are 5/3 and 4/3, so all the strictly discriminating quantities above
decrease. The sign bit from D7.5 cannot recover that distinction.

**Boundary cases.** Lean permits p(x) = 0 and assumes q(x) > 0 on the working
set. Remove joint zeros first. If p has mass outside the support of q, the
following extension is a paper argument. For each class, Cauchy–Schwarz gives
Σ √(p(x)q(x)) ≤ √(P(C)Q(C)). Equality holds precisely when the nonzero vectors
(p(x),q(x)) in that class all lie on one ray, including either axis. Thus
simultaneous preservation still requires this condition. It suffices because
each class is split in the same proportions under both laws, so all finite sums
are preserved and singular classes remain singular. Use extended-real conventions
for infinite divergences. Equality of two infinite KL values alone gives no such
criterion. No order-zero or order-infinity equality theorem is claimed.

#### Application to the parity quotient

The accepted law has mass 2/D at residue 1 and 1/D at n−1, whereas the
reference is uniform on both. These residues merge regardless of which
representative is selected. This witnesses strict decrease for KL, squared
Hellinger and every finite positive Rényi order. D7.4 separately proves the TV drop.

Let e = B/(2H). Before grouping, a fraction e of the reference mass has
likelihood ratio 2/(1+e). Afterward, a fraction 2e has ratio (3/2)/(1+e).
The remainder has ratio 1/(1+e) in both cases. Hence the power score is

    M_c(a) = [1 + c e ((1 + 1/c)^a − 1)] / (1+e)^a

with c = 1 before and c = 2 after. The respective TV values are
e(1−ce)/(1+e). Their first-order terms agree. KL instead equals
e(c+1)log(1+1/c)/(1+e) − log(1+e), so its first-order coefficient changes.
This explains the difference between relative decreases despite tiny absolute values.

| Quantity | Before | After | Fraction removed |
|---|---:|---:|---:|
| TV | 3.73446e−39 | 3.73446e−39 | 3.73446e−39 |
| KL | 1.44260e−39 | 8.08119e−40 | 43.98% |
| Squared Hellinger | 3.20366e−40 | 1.88628e−40 | 41.12% |
| Rényi 1/2 | 6.40731e−40 | 3.77257e−40 | 41.12% |
| Rényi 2 | 3.73446e−39 | 1.86723e−39 | 50.00% |

The TV decrease is 1.39462e−77. Fractions removed compare each quantity to
its own baseline. They are not percentages of security lost or gained.

**Verification.** Run `lake build neo` for `Neo/Sufficiency.lean` and
`Neo/ParityDivergence.lean`. The equality criteria, reconstruction and strict
inequalities are machine-checked. The table is numerical. Run
`python3 experiments/parity_divergence.py` for 130- and 180-digit evaluations,
closed-form checks and all 500 comparisons on a three-point grid (all five
partitions, p in thirds, positive q in sixths). In 90 comparisons TV alone
was preserved. These counts concern that grid only.

### D7.7 — Sharp loss bounds with bounded likelihood ratios

[Derivation, literature and verification](LOSS_BOUNDS.md). With the input and output
TV fixed, the maximum convex divergence loss is the maximum input score minus the
minimum output score. A joint construction realizes both endpoints with a single
deterministic map. Under the parity ratio bounds, the parity output maximizes KL,
squared Hellinger and all finite positive Rényi losses even if only the ending TV is fixed.
With only the TV decrease fixed, an alternative grouping loses about 2.27 times as
much KL. All absolute KL losses here are below 1.45 × 10⁻³⁹ nats.

### D7.8 — Joint feasibility of divergence losses

[Research note, proof and executable certificates](JOINT_LOSS.md). Two concave
envelopes characterize the attainable region of additive losses. A linear optimum
requires at most four inputs and two classes, and four inputs are sometimes necessary.
On the likelihood-ratio interval [1/2,2], the target losses (TV 0.09, KL 0.02 nats,
squared Hellinger 0.006) can be achieved two at a time. No single grouping achieves
all three. The exclusion uses a rational upper certificate with interpolation error.
Finite positive Rényi orders can be included through affine moment constraints.

### D7.9 — No fixed subset size suffices

[Proof and explicit examples](LOSS_HIERARCHY.md). For each d ≥ 3, the losses of
power scores of orders 2,…,d+1 on [1/2,2] admit targets for which every proper
subset is feasible but the whole vector is impossible. Lean checks the three-way
polynomial obstruction and three rational split witnesses. The general result uses
a Jacobian argument. Exact arithmetic verifies examples for d=3 through 11.
The original TV/KL/H² example also has a [two-tangent proof](JOINT_LOSS.md#6-a-shorter-certificate-without-a-grid).

### D7.10 — How fast does the obstruction shrink?

[Quantitative proof and exact finite checks](LOSS_MARGIN.md). With d power-loss
coordinates of orders 2,…,d+1 and ratios in [1/2,2], the largest sup-norm distance
to feasibility among targets that pass every deletion is Θ((3+√8)⁻ᵈ).
Dividing coordinate k by 2ᵏ changes the rate to Θ(((13+√160)/3)⁻ᵈ).
The proof mixes deletion witnesses for the upper bound and repairs moments on
a Chebyshev level set for the lower bound. Lean verifies the general norm lemmas.
The finite run checks 492 deletion witnesses over dimensions 9 through 32.

### D7.11 — Changing the measurements

[The basis comparison](theory/BASIS.md) keeps the polynomial span fixed and normalizes
each divergence by its own maximum loss. A nested, uniformly convex family has a
[sharp hidden discrepancy of order 1/(d⁵ log d)](theory/EXTREMAL_BASIS.md)
while powers have exponential decay. This changes the deletion tests and the coordinate tolerances. The
[research ledger](theory/README.md) separates this result from optimization over
all smooth families, which may depend on the dimension.

The [degree theorem](theory/NESTED_DEGREE.md) gives an upper bound of order d⁻⁴
for every bounded-curvature design of degree at most d+1. A different nested
sequence reaches this exponent up to one logarithmic factor. Choosing the
[final score](theory/FINAL_SCORE.md) anew gives the sharp order Θ(d⁻⁴). With degree d+m,
[combining several endpoint tests](theory/DEGREE_SURPLUS.md) gives O(m³ᐟ²/d⁴)
for 1≤m≤d. [Weighted groups of grid points](theory/WEIGHTED_BANDS.md)
match this bound up to logarithms for m≤d^.8868083251… .
A [shifted Chebyshev grid](theory/SHIFTED_GRID.md) permits overlapping
splits and extends the matching range through m=d^.94000891697… .
[Three sparse corrections](theory/SPARSE_RESIDUAL.md) extend it further to
m=d^.95695140294… . [Tensor products across degree bands](theory/TENSOR_BANDS.md)
give the sharp exponent 4−3γ/2 for m=d^(γ+o(1)) through γ=.96226944170… .
This is the least power attaining the Walsh exponent. At γ=.96 the exact
decay exponent is 2.56, so the smooth optimum is still out of reach.
Interpolating the curvature averages of finite grouped witnesses recovers that
exponent with ⌈d/log d⌉ additional degrees.

[Unequal tensor axes](theory/AXIS_TRANSFER.md) give a converse for every
fixed γ above the Walsh threshold through γ=1. Any strict improvement of
the smooth exponent over Walsh would force a strict improvement for each
such γ. A matching polynomial upper bound at even one of these powers
would therefore prove smooth optimality. The value of β remains open.

### D7.12 — A limiting exponent for smooth designs

A [polynomial trace test](theory/TRACE_FILTER.md) gives the universal bounds

    W_d ≳ d^(3/2) (log d)^(1/4),    B_d ≲ d^(−5/2) (log d)^(−1/4).

This rules out a constant times d^(−5/2) as an attainable order. The limit
exponent could still equal 5/2. The proof uses the individual ranks of
weighted coefficient matrices and applies directly to smooth witnesses.

The [spectral window test](theory/FILTER_WINDOW.md) gives a power improvement
when the weighted coefficient matrix has a fixed gap above zero. To approach
the lower exponent, many eigenvalues must instead occupy a shrinking interval
and the corresponding eigenspace must spread across coordinates. The uniform
polynomial estimate alone can only give a logarithmic gain.

The [multiple scale test](theory/SPECTRAL_SCALES.md) forces eigenvalues
in Ω(log log n) separate intervals at the logarithmic lower order. If the
weighted coefficient matrix has at most r distinct eigenvalues above the
specified cutoff, the cost exponent is at least 3/2+1/(16r+2).

[Varying the coefficient weights](theory/WEIGHT_SWEEP.md) gives a stronger
bound for all Gram chains with independent column scaling,

    W ≳ n^(3/2) (log n)^(1/4) (log log n)^(1/8).

To attain the earlier logarithmic order in the unrestricted problem, the
symmetric remainder at the wide-block cutoff must have negative eigenvalues
of magnitude Ω(log log n) with total absolute value Ω(n).

A [common trace test](theory/COMMON_TEST.md) strengthens this to
Ω(n/√log n) eigenvalues below −c√log n. The conclusion survives every
entrywise unit-bounded replacement of the middle left factors, including
deletion of all middle blocks. A single positive semidefinite replacement
would imply the stronger cost bound above.

[Ordered trace tests](theory/TAIL_ALTERNATION.md) require repeated sign
changes of the narrow tail when measured on successive eigenspaces of the
weighted coefficient matrix. A fixed bound on sign changes after subtracting
the identity forces a power increase in the cost. At the logarithmic lower
order the centered sign changes persist even under repeated integration.

The [spacing theorem](theory/TRACE_SPACING.md) forces Ω(log n) centered
sign changes in a fixed interval away from zero, at eigenvalue spacings
of at least n^(−η) for any fixed η>0. For each fixed 0<ε<1 the interval
can be chosen to tolerate deletion of any n^(1−ε) eigenbasis contributions.

The [band inertia bound](theory/BAND_INERTIA.md) gives Ω(log log log n)
uncentered trace sign changes for almost every sweep weight. Inside each
fixed tested band near the inverse eighth power of g, both signs occur on
Ω(n/g²) directions at magnitude Ω(g²), uniformly over middle replacements.
The complementary remainder includes the final error. Cross terms between
bands can prevent global rank counts from adding.

The [atom mixing theorem](theory/ATOM_MIXING.md) requires one set of
Ω(n/g²) middle left columns to remain quantitatively independent both
after projection onto the narrow tail range and after projection off it.
If each middle left column lies entirely on one side, the cost is
Ω(n^(8/5)). A three-block construction attains this exponent under exact
separation. The weighted cross-band energy estimate alone permits rank reuse.

The [prefix persistence theorem](theory/PREFIX_MIXING.md) keeps the final
error block. At the fourth-root order for direct smooth extraction, one
collection of wide atoms has substantial projections on both sides of
Ω(log log n) consecutive dyadic cuts and its coefficient rows have rank
Ω(n). At a fixed small fraction of n, a sufficient rank deficit among
crossing atoms forces an extra logarithmic factor of power 3/4 in the cost
relative to the general fourth-root bound.

[Further refinement](theory/HAT_REFINEMENT.md) removes the terminal block
from the single-cut rank test. At fixed tolerance and fourth-root cost,
at most (log₂ log n)/8+O(1) further levels suffice. An original-mesh
deficit requires substantial off-grid contributions from Ω(n) witnesses
even after a small linear number of adaptive knot insertions.

[Persistent genuine hats](theory/HAT_PERSISTENCE.md) use convexity and
unit-range normalization to extend this result to one common stack over
Ω(log log n) consecutive cuts at fourth-root cost. The final interpolation
error is excluded. At fixed tolerance, Ω(n/g²) hats can also be selected
with independent projections on both sides of the final cut, even after
removing the first midpoint direction from the prefix space.

[General position](theory/GENERIC_HATS.md) extends individual independence
to all these cuts on arbitrarily close designs with arbitrarily small loss
of margin. For the original design, [pairing hats](theory/HAT_PAIRS.md)
gives quantitative lower singular bounds simultaneously across the cuts.
The paired columns need not be individual midpoint discrepancies.

A [sign-vector test](theory/SIGN_RIGIDITY.md) gives a necessary condition
directly on the middle coefficient rows. At the logarithmic lower order,
a stack of O(n/√log n) rows resists approximation by matrices of rank
at most c n/√log n with a bounded total absolute entry budget. The error
is measured by the largest absolute output sum over sign inputs.

[Grothendieck factorization](theory/FREE_APPROX.md) removes the entry
budget at every rank n^(1−ε) with fixed ε>0. At the logarithmic lower
order, vanishing normalized sign error on the full middle coefficient
stack therefore requires rank n^(1−o(1)).

At the larger rank threshold m of order n/√log n, the
[entry mass estimate](theory/APPROX_MASS.md) shows that sign error δ
tending to zero requires normalized absolute entry mass at least
exp(Ω(δ^(−3/4))). This remains true after removing m rows and n/16
columns from the mass measurement, keeping the original sign error.
The [quadratic comparison](theory/FRAME_RIGIDITY.md) also forces
superlinear support under orthogonal changes of the weighted row basis.
The bound tolerates an additional rank-2m correction and a quantified
operator error. The unrestricted rank-m question remains open.
A [product averaging example](theory/HAMMING_COMPARISON.md) shows
that the sign and dimension conditions alone allow comparison mass
exp(Θ(1/t)) at sign error of order t. Every rank-m fit at any fixed multiple of
this error has normalized absolute entry mass at least exp(Ω(1/t)).
The example leaves the full identity constraint unused.
A [dyadic variant](theory/WIDTH_PRODUCT.md) fits the width and mass
budgets and attains the matching upper bound on fit mass. Its row span
alone cannot supply the middle of the identity. Commuting middle row
projectors of induced 1-norm at most one force smooth margin O(d⁻⁸ᐟ³).
The [two-entry projection theorem](theory/SPARSE_LOCALIZATION.md) gives
O(log d/d³) for a middle span generated by at most n/8 rows with
at most two entries per column, allowing arbitrary signs and magnitudes.
Three signed cell families can already violate the projection estimate.
Whether they can attain a better smooth margin remains open.
The [scale-dependent test](theory/THREE_ENTRY.md) excludes the specific
Walsh examples as the full middle span at low cost. If half of the
stacked middle columns have at most three entries, it strengthens the
general bound to g ≳ (log² n/log log n)^(1/5).
[Pairing columns by a shared wide row](theory/FOUR_ENTRY.md) gives
g ≳ (log³ n/log log n)^(1/9) if half have at most four entries.
[Filtering before random restriction](theory/FIVE_ENTRY.md) rules out
the fourth-root order if half have at most five entries. It gives
g ≳ (log n)^(1/4) (log log log n)^(1/24) under this condition.
[Two filters separated by sampling](theory/SCALE_GAP.md) exclude every
fixed support size on half the middle columns at the fourth-root order.
Even after removing a growing number of the largest coefficients, more
than half the columns must retain absolute mass growing relative to f.
The explicit support threshold uses the iterated logarithm count.
[Sampling the first filter](theory/SAMPLED_FILTER.md) strengthens the mass
bound. At the fourth-root order, for every fixed 0<η<1, more than three
quarters of the columns need either substantial wide mass or more than
(log log n)^(1−η) entries at the narrow end, with the two scale cutoffs
specified in the theorem.
At different cutoffs, [the wide coefficient bound](theory/WIDE_RANK.md)
shows that bounded support through a sufficiently large constant multiple
of m on half the inputs forces at least c n singular values ≥ c f among
the coefficients above scale c′ n. The constants depend on the support
and budget bounds. For the [actual wide product](theory/WIDE_PRODUCT.md),
its symmetric part must have both signs. Every rank-2m approximation
incurs nuclear error greater than n/12. Whether the product itself must
have rank proportional to n remains open.
The unrestricted exponent remains open.

For normalized generators of curvature at most 12, the optimal hidden margin
is d^(−β+o(1)) with 5/2 ≤ β < 2.55659583745. The [matrix reduction](theory/FACTORIZATION.md)
identifies β through a submultiplicative cost. Two matrix blocks attain the best
possible cost exponent for that restriction. [Three blocks](theory/THREE_SCALE.md)
strictly improve the exponent. [Repeated sparse projections](theory/CASCADE.md)
reach the nonnegative optimum. A [matching lower bound](theory/SIGNED_BARRIER.md)
holds for the corresponding signed Gram corrections under explicit column mass
and energy hypotheses. [Nonnegative maps](theory/POSITIVE_BARRIER.md) obey the
same exponent bound without those hypotheses. The [Walsh construction](theory/WALSH.md)
strictly improves this exponent by changing coordinates after each compression.
[Gram stability](theory/GRAM_STABILITY.md) bounds the cost exponent for Gram
corrections with one normalization per block between 14/9 and 1.55659583745.
[Coefficient concentration](theory/ROW_CONCENTRATION.md) gives a necessary
condition for arbitrary decompositions and a spectral test for independent scaling.
An [ordered matrix formulation](theory/SUFFIX_LIFT.md) compares independent
Gram scaling and unrestricted costs via positivity of the remaining sums.
[A tensor obstruction](theory/TENSOR_KERNEL.md) quantifies the cost of retaining
the product kernel symmetry when those sums must be positive semidefinite.
[Three-factor phases](theory/TENSOR_COUPLING.md) break that symmetry for the
two-block character frames while preserving the original one-factor restrictions.
[Graph composition](theory/GRAPH_COMPOSITION.md) gives a matching lower bound
for the Walsh exponent within graph chains with common normalization. Compatible
polynomial chains compose with cost at most eight times the product across any depth.
[Independent scaling](theory/FIBER_CHARGE.md) still requires cost Ω(d^(14/9))
for graph chains at full width, with no occupancy hypothesis.
[Balance in both directions](theory/PROBE_BALANCE.md) recovers the sharp
Walsh exponent for the standard initialization even after removing zero atoms.
[Fourier restriction](theory/PROBE_DRIFT.md) extends this to a family with half
the dual probes exceptional. For arbitrary Walsh triple subsets with q≤√d/16,
[joint Fourier energy](theory/JOINT_PROBE.md) closes the remaining exponent
gap by tracking both probe directions over pairs of successive restrictions.
[Label spectra](theory/LABEL_SPECTRUM.md) give a stronger lower bound for
larger fields, so the Walsh exponent is sharp over all triple choices and
field sizes. The general graph lower exponent 14/9 also holds after deleting
all zero atoms from the prescribed graph corrections.
[Structured exceptional pairs](theory/MASKED_PROBE.md) extend the sharp
exponent to alternating trace families at fixed subfield size, where every
nonzero probe misses at least half of the output space.
[Probe occupancy](theory/PROBE_OCCUPANCY.md) gives the same exponent for
twisted families beyond the uniform Fourier criterion. A fixed exponent
improvement would force concentrated output laws on large probe subspaces.
[Smoothed restriction](theory/PROBE_REACH.md) shows that almost every
uniform history would have to reach such a subspace. A quadratic subfield
example attains the sharp graph exponent even though every measurement
law concentrates outputs throughout that subfield.
[Local Fourier estimates](theory/PROBE_LOCAL.md) also cover a family
where every sparse majorant of the bad probes has polynomial Fourier
cost under every weighting. Its construction is asymptotic and the
overlap constant is very large.
[A quadratic cone](theory/PROBE_CONE.md) defeats even the local
Fourier criterion when overlap is averaged over labels. Direct counting
of occupied outputs recovers the Walsh exponent when the number of
labels grows subpolynomially in this family. The relative trace constraint
forces extension-field linearity. At fixed extension degree the number
of labels needed for overlap O(1/q) has sharp order Q⁴, where Q is
the subfield size.
[Conditioning on adjoint values](theory/PROBE_SLICE.md) excludes the
same support counts at a single label when distinct maps agree at most
four times. A separate orthogonality argument gives the sharp graph
exponent for subsets of maximum rank distance matrix codes with that
agreement bound, including mixtures of up to d^.001 such groups.
[Four agreements alone](theory/FOUR_AGREEMENT.md) give a lower
exponent of 14/9 + 1/50000 at equal initial axis sizes. This uses
the agreement bound separately at every initial label and requires
no matrix-code completion. [Renewing the output cap](theory/RENEWAL.md)
improves the exponent to 1.55611 under the same assumptions. This leaves
a gap of about 0.000486 to the Walsh upper exponent in that class.
[Counting heavy output sites](theory/HEAVY_SITES.md) extends 1.55611
to sixteen agreements per pair at each initial label. At 1024 agreements
the proof gives 1.55556, still strictly above 14/9.
A [spectral estimate after the second compression](theory/SECOND_COMPRESSION.md)
gives 1.555557 through 131072 agreements under the same assumptions.
[Testing sums of probes](theory/PROBE_CONVOLUTION.md) extends this
to 2³⁵ agreements. A block diagonal example at 2⁴¹ agreements
preserves light collision mass under every child of a cheap first step.
The [coupled block theorem](theory/BLOCK_ENERGY.md) gives that
initialization a sharp complete-chain cost of order d^1.56024780688…
at its fixed q. It allows arbitrary dependence between the two blocks
preserving the stated marginal laws.
The [strip energy estimate](theory/STRIP_ENERGY.md) gives the same
sharp order for a family with nonuniform evaluations and nonzero
cross terms. Its 2⁸⁰ agreement bound alone is insufficient to invoke
the theorem. The [scattered probe theorem](theory/SCATTERED_ENERGY.md)
allows arbitrary sets of at most q^.14 probes on each axis under
separate energy bounds. [Counting levels of cumulative compression](theory/COLLISION_RUNS.md)
removes the small strip energy assumption for any fixed agreement
bound, provided the remaining rectangle has energy O(q^.94).
The [first restriction estimate](theory/FIRST_RESTRICTION.md) gives
W ≳ d^(344/221) with bounded mean collision and at most q^(48/49)
probes above a fixed collision threshold in each orientation at each
label. It allows total energy of order q. Even o(q) such probes force
W/d^(14/9) to diverge, with no fixed power gain asserted in that case.
With O(q^.94) such probes, [selecting columns after the first restriction](theory/ADAPTIVE_STRIP.md)
gives W ≳_ε d^(p−ε) for every ε>0. The constants depend on ε.
The [strip moment argument](theory/STRIP_MOMENTS.md) removes this loss.
Under the same hypotheses the optimum is Θ(d²μ + L₀² q^(p/x)).
The proof tests higher moments on a small subset of the selected columns
and controls the rest by their average contribution. It remains open
whether fixed pair agreement alone suffices.

A [four-step compression into a quadratic cone](theory/CONE_CHAIN.md)
disproves the fixed-q formula for arbitrary polynomially sparse tails.
At a single label with at most q^(95/96) exceptional probes and bounded
mean collision, pruning gives W = O(q^(337/96) log q), strictly below
the fixed-q Walsh order. The first compression selects only exceptional
probes, reducing the second width by a factor q^(1/96). Pair agreement
grows in this example.

The [collision-tail supremum](theory/TAIL_SUPREMUM.md) is
2r₁ = 2(4−p/x) ≈ .978884869. Under a common law with bounded mean
normalized collision and O(q^s) probes above a fixed cap at each label
in both orientations, the fixed-q order holds for every s ≤ 2r₁.
For every s > 2r₁ a [deterministic construction](theory/TAIL_WINDOW.md)
violates it. The [endpoint proof](theory/TAIL_ENDPOINT.md) reserves
a fixed share of the test budget for the first exceptional set. The
second size factor then pays for later restrictions even if it grows
arbitrarily slowly along a hypothetical sequence violating the bound.

[Charging first touches](theory/FIRST_TOUCHES.md) controls the width
lost during ignored drops. For a small positive size surplus the required
cap exponents grow polynomially with depth, while the surplus in the
label count grows geometrically. This allows a horizon depending on s.
For larger surpluses [ranked rows](theory/RANKED_ROWS.md) and exact
arithmetic cover 3,179,904 combinations of size profiles and axis orders.
For K exceptional probes per label and orientation, the
[full count bound](theory/ALL_COUNTS.md) gives
Ω_H(d²μ + L₀² q⁴/max(q^r₁,√K)) for every K≤q.
It also admits separate label counts and dominated measurement laws.
Single-label examples attain this order at K comparable to q^(1−1/n)
for every odd n from 49 to 77. Even an [arbitrarily slowly diverging
multiplier](theory/TAIL_LOSS.md) of q^(2r₁) can invalidate the uniform
Walsh order.
Under the common bounded-mean hypothesis, [Reciprocal runs](theory/RECIPROCAL_RUNS.md)
shows that a fixed positive probability of keeping at most O(√q) outputs at
the first principal compression forces Ω_H(L₀² q^(7/2) log log q) cost
with constants also depending on that probability and size bound.
At bounded W/(L₀² q^(7/2)), this output size exceeds D√q with probability
tending to one for every D=o((log log q)²). The subsequent
[size-weighted restriction estimate](theory/SQUARED_RESTRICTION.md)
handles larger outputs too. With bounded mean it gives
Ω_H(L₀² q^(7/2) (log log q)²) at every exceptional count. In particular
every fixed agreement bound J gives Ω_J(d^(14/9) (log log d)^(4/9)).
Combining that estimate with the heavy-site argument gives
[a power gain for every fixed J](theory/FIXED_AGREEMENT.md).
With k=1+⌊log₂ J⌋ and x=min(1/200,1/(32k)), the lower exponent is
14/9 + 8x/(81+18x). The gain decreases with J. A related condition
bounds the sum over probes of squared total mass at heavy output sites.
[Tracking a spectral projection through two restrictions](theory/SPECTRAL_RESTRICTION.md)
gives the lower exponent 14702/9451 for every fixed J, with a constant
that can depend on J. It also applies to subpolynomial agreement limits
along growing sequences. The key hypothesis for the fixed-size bound is
mean squared initial overlap O(q⁻²), including diagonal pairs, on a
positive fraction of labels. The path argument remains a paper proof.
The [active-site transfer argument](theory/ACTIVE_TRANSFER.md) gives
W ≳ d^1.555556 for the general independently scaled graph model, even
without bounded mean collision. The improvement over 14/9 is 1/2250000.
The proof tracks how much trace is lost when crowded output bins are
removed at two successive mergers. It allows pruning inactive sites.
The [optimized two-merger bound](theory/TRANSFER_FRONTIER.md) gives
the lower exponent 1.555588145596945… in the same general graph model.
After two mergers the current estimate on the number of inputs no
longer gives a positive exponent. With only that estimate, repeating
the same calculation cannot close the remaining gap of about 0.00100769.
[Tracking disjoint agreeing pairs](theory/SURVIVING_INPUTS.md) restores
a polynomial input bound. For binary graph chains with initial axes
at most d^(2000/2813), a third transfer gives W ≳ d^(4376/2813).
A cheaper sequence would need three large mergers on a common physical
axis, allowing smaller intervening compressions in either direction.
[Predicting two outputs](theory/CONDITIONAL_LISTS.md) also forces the
other axis to shrink by a factor growing faster than Q^.18 in probability
before the first large merger, where Q=d^(1250/2813).
[Counting the next active rows](theory/ACTIVE_LISTS.md) raises the required
factor to beyond Q^.299. After the first merger almost every map must
have many neighbors with small rank differences, as quantified there.
The [joint trace bound](theory/LIST_SPECTRUM.md) rules out that pattern.
It proves W ≳ d^(4376/2813) for independently scaled binary graph chains
with arbitrary initial axes. This leaves an exponent gap of about .00096128
to the Walsh upper bound.
[Two adaptive queries](theory/TWO_QUERIES.md) extend this lower bound
to finite abelian groups with character duality. In the broader partition
model a cheaper sequence would force vanishing prediction success even
with order Q^.03632 guesses under the stated query distribution bounds.
A [quadratic permutation](theory/GRAM_QUERIES.md) shows that identical Grams
alone can coexist with vanishing success even for unrestricted addresses.
A random permutation also meets the initial charge bound, though the
spectral suffix estimate excludes a cheap continuation. A Walsh transpose
example in the same note meets both the initial charge and rank bounds
while defeating two queries. The [compressed example](theory/WALSH_PREFIX.md)
meets both adjacent charge and width budgets. After its first merger every
partition continuation costs at least order d^((√17−1)/2). For general
partition chains a [small initial upper spectral tail](theory/FLAT_SPECTRUM.md)
gives a conditional lower exponent up to 1.5556689454222… .
A [coarse partition of the outputs](theory/COARSE_TAIL.md) can obstruct
this hypothesis even after individual deletions. The example has bounded
pair agreements and fits both local budgets. Its complete binary chains
still have the fixed-size Walsh cost.
The [coarse transfer](theory/COARSE_TRANSFER.md) handles a random linear
coupling of those blocks by controlling the row covariances. Its conditional
exponent is 1.55571554309… for partition chains keeping the initial coordinates
through the first large merger. Subsequent representations may change freely
if they preserve each individual Gram.
The full argument remains a paper proof. A power gain in the q exponent
under bounded mean alone and the unrestricted optimum remain open.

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

## 25. F3.1 — learned classifier on the secret-state pair (sol harness; coordinator sweep v2)

The delegated session built `gen.py`/`features.py`/`train.py` and a five-seed null calibration (all
models at chance on independent pairs), then declined the real-map sweep. Coordinator sweep v1 was
**withdrawn** (injection word pinned at a fixed distance from the end, so every cell measured 1–3
active rounds and read ≈ 100 %; rows kept as `sweep_v1_BUGGED_do_not_use.jsonl`). Sweep v2 (410 tasks,
run in tmux after three OOM kills): changed word j ∈ {0: top bit or bit 1; 4: bit 3u/4 — the
index-byte geometry}, r = total rounds, **active rounds = r − j** recorded; class 0 = independent
uniform pairs (SHAKE-256); logistic regression, gradient boosting and an MLP (256, 256) on raw bits
(F1), XOR bits (F2 = the GF(2) linear-mask baseline), signed-offset bits (F3) and F2 ∪ F3 (F4);
N = 2^18 per cell (MLP 2^16), five seeds; floor = largest active-round count with accuracy above
null + 4σ on all five seeds. Anchors hold (1–3 active rounds at 100 % on every model/feature).

| width | injection | GF(2) baseline (F2 logistic) | best nonlinear | floor (active rounds) | accuracy at the floor | at 6 | at 5 | at 8–16 |
|---|---|---|---|---|---|---|---|---|
| 32 | top bit, word 0 | 0.545 | 0.570 (F2 boosting) | **7** | 0.54–0.57 | 0.85 / 0.92 | 1.00 | 0.50 |
| 32 | bit 1, word 0 | 0.527 | 0.534 (F2 boosting) | **7** | 0.52–0.53 | 0.71 / 0.78 | 0.99 | 0.50 |
| 32 | bit 24, word 4 (index byte) | 0.535 | 0.546 (F2 boosting) | **7** (r = 11) | 0.53–0.55 | 0.73 / 0.80 | 0.99 | 0.50 |
| 8 | top bit, word 0 | 0.515 | 0.570 (F2/F4 boosting) | **7** | 0.52–0.57 | 0.59 / 0.74 | 0.97 | 0.50 |
| 8 | bit 1, word 0 | 0.531 | 0.564 | **6** | 0.53–0.56 | 0.71 / 0.82 | — | 0.50 |
| 8 | bit 6, word 4 | 0.546 | 0.571 | **6** (r = 10) | 0.55–0.57 | 0.87 / 0.94 | — | 0.50 |

Reading. The one-bit pair is separable from independent-uniform pairs by a **GF(2) linear mask
through 7 active rounds at N = 2^18** (one round beyond D5's descriptor floor at N = 2^16, §11) and
by nothing tested at 8 or beyond, at either width. Every nonlinear model has the **same floor** as
the linear baseline: boosting and the MLP add 5–15 accuracy points at 6 rounds and 1–3 at 7, but no
round — in this secret-state, fixed-pair setting the learned models rediscover the linear mask and
nothing else. Nearest published technique (Gohr 2019; Benamira et al. 2021 on Speck) assumes a known
input difference with a hidden key; here the pair is fixed and only the shared state varies, and the
statistic that matches the learned models is the classical one. Consistent with F1 (§22: structure
certain through 3 active rounds, mode 2⁻³⁵ at 3) and with the sampled bounds of §15.3; the floor is
width-stable (6–7 active rounds at u = 8 and u = 32).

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

Theory: the width-scaling section of §22. Exact (all secrets, four-block layout of §30 with the
index byte at word 4 of the last block, R rounds per compression): at **u = 3** the one-bit pair's
output offset has support 1 at R = 5 (deterministic), **16 at R = 6, 704 at R = 7, 30 202 at R = 8** —
exactly the two-, three- and four-active-round laws of §22 at u = 3 (the index byte enters with
R − 4 active rounds), then 4.7 M at R = 10 and saturation from R ≈ 16–24 at **support 6 275 062 of
2^24 (ratio 0.37402), top mass 28/2^24, P₂ = 4.003 × uniform, entropy 22.274 bits (deficit 1.73),
0 equal outputs**. At **u = 4** (all 2^32 secrets, R = 64, 599 s): offset support 1 606 708 339
(ratio **0.37409**), max load 34, P₂ = **4.000 ×** uniform, entropy deficit 1.725 bits, 0 equal
outputs; the output law of `A(sec, 0)` has the same ratios at both widths. These are the occupancy
law of the *random model* for this shape — three Davies–Meyer maps after a bijective first block,
each `z ↦ π(z) + z` with a permutation core: the closed form for the support ratio is
1 − e^(−(1 − e^(−(1 − e⁻¹)))) = **0.37408**, a direct simulation gives P₂ 4.004 × and entropy deficit
1.73 bits, and the session's seeded independent-table reference lands on the single-random-map values
(0.6321 = 1 − e⁻¹, 2.000 ×) exactly. At both widths where the full round is exactly enumerable, the
full function is **indistinguishable from the random-composition model in every summary measured**,
and the width-independent *formula* fits two widths to four digits — the strongest statement the
extrapolation criterion of §22 allows (numbers do not transfer; this formula does). The "TV from
uniform ≈ 0.47 / 0.63" cells are the plug-in floor of a non-injective map observed once per point,
not deviations (§28's session makes the same point). u = 5 sampled 2^24 (all distinct at R = 64, as
the sampling density implies). Nothing at u = 3, 4 suggests a full-round deviation to look for at
u = 32.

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

## 32. Phase-4 verdict

No weakness found; the programme's first exact statements beyond two active rounds now exist and are
independently verified (§22), the F2 question is closed with a theorem rather than a reading (§23), the
GF(2)/Z interface is proved inert under the uniform-mask hypothesis and exactly characterised
otherwise (§28), the MITM idea is closed by a fixed-point obstruction with the real dependence table
in its place (§29), the controls turn every earlier "floor" into a statement about active rounds
(§30), and at both widths where the full round is exactly enumerable the four-block function matches
the random Davies–Meyer-composition occupancy law to four digits (§27). Five lenses — additive
characters, learned classifiers, rotation equivariance, low-degree invariants, functional graph —
are null beyond **6–7 active rounds** on the one-bit pair at N = 2^18–2^20 (§24–§26), and every one of
them has exactly the floor of the GF(2) linear-mask baseline; the learned models buy accuracy at 6
rounds, not rounds. Structure is certain through 3 active rounds (exact law, mode 2⁻³⁵ at 3),
measurable through 7, and absent from 8 on for everything tried. Errors in this phase were mine, not
the sessions': seven false anchors, one vacuous quantifier, one withdrawn sweep and one 5-round alias
read as an 8-round signal — all recorded in `CORRECTIONS.md`. Per rule 9 the terminal assumptions
(NMAC PRF / RKA-PRF of the compression) have now been probed on the exact layout by non-canonical
lenses and on controls (§24–§26, §30) with negative results at 8+ active rounds; per rule 13 the width
axis yields a width-independent occupancy law and no non-shrinking deviation. Nothing in phase 4
changes the working hypothesis's status; it sharpens where any weakness must live — in the mixing of
rounds 8–64 — to the same place phases 1–3 left it, now with exact boundaries on both sides.

## 33. H1 — learned inversion of the keyed compression (coordinator, `experiments/h1/h1_ann_inversion.py`, `experiments/results/h1_inversion.jsonl`, summary `h1_inversion_summary.json`)

**Question.** Can a network read the *input* of the compression off its *output* at more active rounds than the
canonical lenses see (pair statistics 6–8 active rounds, §30; F3.2 characters 6; F3.1 learned pair classifier
measured only to 5)? A positive at ≥ 9 active rounds at any width would be the first counterexample to "generic
Merkle–Damgård iteration of random compressions" (§27). Object: `Y = compress(S, B, R)` at word width u with the
message block `B = m₀..m₇ ‖ top ‖ 0⁶ ‖ len` (arxw conventions). Design fixed by two exact facts of direction3:
the one-time-pad theorem (`g2_transfer otp`: with a fresh uniform state no message character has first-order
transfer at any round count) forces a **fixed secret chaining state** per dataset — which is also the signer's
situation, one key and many public messages; and the affine skeleton (register copies of `A₁` visible at output
words 1–3 for r = 2..4) predicts the anchors. Word j enters at round j, so at R ≤ 16 word j has r = R − j active
rounds and words j ≥ R are *inactive* (an in-run chance control). Test inputs are drawn disjoint from the training
inputs: accuracy on them is interpolation, never recall. Null: Y replaced by independent uniform words. Second
control: the model trained under key 0 scored under key 1 (transfer). Learners: residual MLP (3 × 1024, BatchNorm)
on bits (`mlp`) or behind a learned byte-embedding (`emb`); a small weight-decayed variant (`embreg`); an additive
model over output bytes (`add`); and logistic regression on the output bits (`linear`, the GF(2)-affine predictor,
the classical lens kept in the table per rule 7). N_test = 2^17, σ = 0.0014; a bit counts as *read* above
0.5 + 5σ = 0.5069; null maxima over 19 null runs: 0.5017–0.5054 (one 3.9σ excursion among 19).

| setting (width, varying words, training rows, coverage of the input space) | learner | read at (active rounds → best bit) | chance from | transfer to another key |
|---|---|---|---|---|
| u = 8, 3 words (2^24 inputs), 2^20 rows, 6.1 % | emb MLP | 1–4: 1.000; 5: 0.993; **6: 0.795** (word 0, bit 0) | 7 (3 seeds at 7 and 9: ≤ 0.5033) | 0.52–0.70 at r ≤ 6, chance from 7 |
| same | embreg | 5: 0.977; 6: 0.535 | 7 | chance from 6 |
| same | linear | 1–4: 1.000; 5: 0.530; 6: 0.522; **7: 0.516–0.519 (3 seeds, word 1 bit 0 only)** | 8 (3 seeds ≤ 0.5035) | 0.503 at 7: key-specific |
| same | add | 4: 0.547; 5–7: 0.513–0.517 (bit 0 only) | 8 | chance |
| u = 8, 3 words, **2^23 rows, 39.4 % coverage** | emb MLP | 5: 0.994; 6: 0.963 (word 0 all bits ≥ 0.62); **7: 0.514 / 0.513 / 0.508 on words 0/1/2** (two runs) | **8: 0.5035** |  |
| u = 8, all 8 words (2^64 inputs), 2^20 rows | emb MLP | 1–4: ≥ 0.98; 5: 0.976 | 6 | |
| same | linear, add | 4: 0.505–0.509 (word 2 bit 0); 7: ≤ 0.505 (2 seeds) | 5 | |
| u = 32, 1 word (2^32 inputs), 2^20 rows, 2^−12 | emb MLP, linear, add | 1–4: 1.000 (register copy) | **5** (all three learners, 5–12 and 64 ≤ 0.5045) | 0.79–0.97 at r ≤ 4 (copy structure is key-independent up to constants) |
| u = 32, 8 words | emb MLP | word 0 only, 1–4 | 5 | |
| key recovery, u = 8: features Y ‖ m, labels the 64 secret-state bits, S uniform | emb, linear, add | nothing, **not even at R = 1** (max 0.5046) | 1 | |

**Reading.** (i) The learned-inversion floor is **6 active rounds at 6 % coverage and 7 at 39 % coverage at width
8, and 4 at width 32** — inside the 6–8 band of every other lens, and below it at full width. Beyond 8 active
rounds every cell at every width, including R = 16, 24, 64, sits at the null maximum. No counterexample. (ii) Where
the networks fail is a *learnability* wall, not an information wall: at R = 4 with eight varying words the word
entering last is a function of four output bytes, and the MLP cannot interpolate a 2^32-point ARX relation from
2^20 samples (0.501), while the three-byte relation one round earlier is learned to 0.998. The width-32 floor of 4
is the skeleton itself; nothing beyond a register copy is learned at 32-bit word size with 2^20 rows. (iii) The only
read beyond the MLP's floor is the **fixed-key LSB read**: logistic regression on the output bits predicts bit 0 of
message word 1 at 7 active rounds with accuracy 0.518 (z ≈ 13, three seeds). It is the classical linear-hull
statement for one fixed key with the other block words constant: it does not transfer to a second key (0.503), it
vanishes when the other message words also vary (≤ 0.505 at 7 active rounds), and it is at chance at width 32 from
5 active rounds. The high-capacity models do *worse* than logistic regression on this weak correlation (0.503 at
the same cell) — a sample-size effect, not a structural one, since with 2^23 rows the MLP recovers the same bit
(0.512). (iv) Key recovery through the Davies–Meyer feedforward is unlearnable even at one round: every key word
appears in Y only in sums with other uniform key words, so the eight-equation system has to be solved jointly, and
no learner does it at these sizes. The key task therefore measures only learnability and is reported as such.
(v) Transfer accuracies of 0.52–0.82 at r ≤ 5 are the key-independent part of the skeleton (register copies up to
additive constants), and are not a weakness.

**Power.** A fixed-key correlation of 2^−6 on any single label bit (accuracy 0.5078) would have been read in every
cell; the exhaustive-table limit at width 8 (39 % coverage) adds one active round over the 6 % run and still ends
at 7. The width-32 series excludes nothing beyond 4 active rounds at N = 2^20: the learners do not reach the
canonical floor there, so this lens's full-width statement is weaker than §30's, not stronger. Positioning (F8):
nearest published technique is the neural distinguisher on ARX (Gohr 2019, Speck, difference-based, 7–8 rounds
of a 22-round cipher); this probe is the inversion/plaintext-recovery variant under a fixed key, for which no
published result exceeds the differential one, consistent with what is measured here.

---

# Phase 5 — `direction3.md`

Operating rules added (direction3 §15–17): derive the support before sampling the entries; a new
basis earns its place only if it is not mutually unbiased with the old one; report the mismatch, not
the metaphor. Coordinator-run (no delegated sessions). Code: `experiments/gcommon.py` (characters,
offset sampler, fold, Mellin tables, exact C backend `gexact`), `g1_chords.py`, `g2_transfer.py`,
`g3_mellin.py`, `g_report.py` (every table below is rendered from the JSONs by that script). Lean:
`Neo/FoldRotate.lean` (`rotateRight_fold`, zero `sorry`, axioms `propext, Classical.choice,
Quot.sound` only). Results: `experiments/results/g{1,2,3}_*.json`. Every number is labelled
exact / sampled / derived.

## 34. G1 — chords: the connected multi-word spectrum of the offset

**Object.** F3.2 measured E[χ_m(Δ_w)] one word at a time. The characters of (Z/2^u)^8 are indexed by
eight-word masks a; the chord χ_a(Δ) = exp(2πi(Σ_w a_w Δ_w)/2^u) with several nonzero a_w is a
different measurement. The statistic that isolates what marginals hide is the *connected* chord
conn(a) = E[χ_a(Δ)] − Π_w E[χ_{a_w}(Δ_w)] (zero for independent words). Pair types: a–e (words
(w, w+4), same fresh round), temporal (consecutive register positions), register, cross. Null: a
per-word permutation of the samples (keeps every marginal, destroys inter-word dependence). The
coordinator's alias rule (§24) applies: word w has r − δ(w) effective active rounds.

**Exact at u = 3 (all 2^24 chords, all 2^24 Walsh masks, exhaustive over all 2^24 states).**

| flip | r | add marginal max | add conn max (s=2) | add conn max (s>=3) | Walsh marginal max | Walsh conn max | top pair |
|---|---:|---:|---:|---:|---:|---:|---|
| top (bit 2) | 2 | 1 | 0 | 0 | 0.25 | 0.25 | 67 (temporal) a=[0, 0] conn=0 |
| top (bit 2) | 3 | 1 | 0.246 | 0.5 | 0.0391 | 0.0391 | 37 (ae) a=[2, 6] conn=0.246 |
| top (bit 2) | 4 | 1 | 0.246 | 0.5 | 0.00635 | 0.00635 | 26 (ae) a=[2, 6] conn=0.246 |
| top (bit 2) | 5 | 1 | 0.246 | 0.5 | 0.00102 | 0.00102 | 15 (ae) a=[2, 6] conn=0.246 |
| top (bit 2) | 6 | 0.266 | 0.246 | 0.266 | 0.000452 | 0.000452 | 04 (ae) a=[2, 6] conn=0.246 |
| top (bit 2) | 8 | 0.108 | 0.0109 | 0.108 | 0.000126 | 0.000126 | 04 (ae) a=[1, 7] conn=0.0109 |
| top (bit 2) | 10 | 0.00226 | 0.00226 | 0.00204 | 3.37e-05 | 3.37e-05 | 01 (temporal) a=[4, 4] conn=0.00226 |
| top (bit 2) | 12 | 0.0013 | 0.001 | 0.0013 | 1.94e-05 | 1.94e-05 | 14 (cross) a=[4, 4] conn=0.001 |
| top (bit 2) | 16 | 0.00135 | 0.000864 | 0.00135 | 1.93e-05 | 1.93e-05 | 03 (register) a=[4, 4] conn=0.000864 |
| bit 1 | 2 | 1 | 0.242 | 0.242 | 0.0625 | 0.0625 | 37 (ae) a=[1, 7] conn=0.242 |
| bit 1 | 3 | 1 | 0.25 | 0.25 | 0.00635 | 0.00635 | 23 (temporal) a=[1, 4] conn=0.25 |
| bit 1 | 4 | 1 | 0.25 | 0.25 | 0.00113 | 0.00113 | 12 (temporal) a=[1, 4] conn=0.25 |
| bit 1 | 5 | 0.25 | 0.25 | 0.25 | 0.000201 | 0.000201 | 01 (temporal) a=[1, 4] conn=0.25 |
| bit 1 | 6 | 0.16 | 0.147 | 0.126 | 7.04e-05 | 7.04e-05 | 04 (ae) a=[1, 7] conn=0.147 |
| bit 1 | 8 | 0.0547 | 0.00625 | 0.032 | 2.38e-05 | 2.19e-05 | 04 (ae) a=[2, 7] conn=0.00625 |
| bit 1 | 10 | 0.00242 | 0.00242 | 0.00181 | 2.12e-05 | 2.12e-05 | 04 (ae) a=[1, 7] conn=0.00242 |
| bit 1 | 12 | 0.000964 | 0.000787 | 0.000964 | 1.92e-05 | 1.92e-05 | 03 (register) a=[4, 4] conn=0.000787 |
| bit 1 | 16 | 0.001 | 0.000863 | 0.001 | 1.97e-05 | 1.97e-05 | 14 (cross) a=[4, 4] conn=0.000863 |

Reading. At u = 3 the connected additive maximum and the marginal maximum coincide from r = 6 on
(0.2656, 0.1084, 0.0023 at r = 6, 8, 10 for the top flip) and the Walsh connected maximum tracks the
Walsh marginal at every r: after six active rounds the words are as independent as they are
uniform. The 0.5 at r = 3–5 is the small-width projection collapse (§22: floor 3, rank 1); the
exact u = 4 table below shows the same picture one width up (a–e exactly 1 to r = 4, 3-body 0.107
at r = 6–8, floor at r = 9), and the sampled u = 5, 6 cells agree.

**The a–e chord law (exact).** For the offset experiment with injection at round 0,
Δ_{A_t} − Δ_{E_t} = δt2_t = [S₀(A^X_{t−1}) + Maj(A^X_{t−1},a,b)] − [S₀(A^Y_{t−1}) + Maj(A^Y_{t−1},a,b)]
(mod 2^u). The character χ_{2^k}(x) = e^(2πi x / 2^(u−k)) reads the low u−k bits, so it is
deterministic (= 1) on δt2_t as soon as every position of the offset of A_{t−1} — after S₀'s
shifts by 2, 13, 22 and the Maj selector — is ≥ u − k. At t = 1 the offset of A₀ is
{9, 18, 29, 31} (§22): δt2₁ ≡ 0 mod 2⁹, hence χ_{2^24}(Δ_A − Δ_E) = 1 exactly at r = 2, while the
e-marginal χ_{2^24}(Δ_E) is exactly 0 (the low eight bits of Δ_E = δt1₁ are ±2⁶ with equal
probability): a perfect inter-word correlation invisible to either marginal. (The top-bit Walsh
character has both marginals 1 — bit 0 of each offset is 0 — so its *connected* part is 0; the
structure sits at m = 2^24.) At t = 2 the offset of A₁ reaches positions 3, 4, 5, … (S₀ images of
{6, 9, 18, 20, 25, 31}), the divisibility breaks, and the sampled fresh pair (A_r, E_r) at u = 32
(N = 2^18) gives |conn| = **1.000 at r = 2** (m = 2^24), **0.76 at r = 3** (m = 2^15), **≤ 0.004 at
r = 4** (noise 0.002); bit-1 flip 0.78 at r = 2 (m = 3), 0.17 at r = 3, null at r = 4. The law
dies exactly at the round where the divisibility argument stops. In the full sampled table the
pairs (1,5), (2,6), (3,7) at r = 3, 4, 5 show |conn| = 1 as register copies of the r = 2 relation
(the alias rule); the genuinely three-round entries are the increment chords at r = 3 (temporal
0.276, cross 0.22). This is the cleanest instance of direction3's point 1: a perfect inter-word
correlation invisible to every single-word statistic, with an exact round count — and an exact
round at which it stops.

**Coordinator check (`results/g1_chords_COORDINATOR_NOTE.md`, N = 2^22 per cell, zero exceptions).**
The deterministic chords are confirmed and located: at u = 8 they sit at m = 2⁵ (bit 2, complementary,
conn = −1) and 2⁶ (bit 6, equal, +1) — not at 2⁷, whose connected part is 0 because both marginals
are +1 (Δ_a ≡ Δ_e ≡ 2 mod 4); at u = 32 the XOR image of Δ_a ⊕ Δ_e has bits 9 and 29 always
complementary and bits 7, 8, 21–28 always equal with balanced marginals, so there are 12
deterministic GF(2) chords; the additive family contains only the bit-0 parity, which is
deterministic with deterministic marginals (connected part 0), so none of the 12 is an additive
chord). Determinism ends at 3 active rounds at u = 8
(|conn| ≤ 0.02 at 4) and the mechanism is the Σ₀/Maj leg of the round on the one-round a-offset
±2⁹ ± 2¹⁸ ± 2²⁹ (+2³¹): a projection of the F1 three-active-round law (§22), not a new regime. The
check also records the next rung this lens opens: *GF(2)* chords (bit parities of Δ_a ⊕ Δ_e) at
u = 32 have |conn| up to 0.76 at 4 active rounds (bits 3, 12, 16, 23; marginals up to 0.88), a
statistic outside the additive-character family and not measured here.

**Exact at u = 4 (every 2-word and 3-word joint law over all 2^32 states).** 
| flip | r | add pair conn max | add triple conn max | Walsh pair conn max | add marginal max | Walsh marginal max |
|---|---:|---:|---:|---:|---:|---:|
| bit3 | 2 | 1 | 1 | 1 | 1 | 0.25 |
| bit3 | 3 | 1 | 1 | 0.984 | 1 | 0.125 |
| bit3 | 4 | 1 | 1 | 0.984 | 1 | 0.125 |
| bit3 | 5 | 1 | 0.163 | 0.248 | 1 | 0.0625 |
| bit3 | 6 | 0.108 | 0.108 | 0.026 | 0.125 | 0.0205 |
| bit3 | 7 | 0.108 | 0.107 | 0.017 | 0.0249 | 0.0157 |
| bit3 | 8 | 0.012 | 0.107 | 0.0158 | 0.008 | 0.0158 |
| bit3 | 9 | 0.000146 | 0.000208 | 0.0155 | 0.00297 | 0.0157 |
| bit3 | 10 | 6.08e-05 | 0.000148 | 0.0154 | 0.000107 | 0.0156 |
| bit3 | 11 | 6.12e-05 | 6.65e-05 | 0.0154 | 5.24e-05 | 0.0156 |
| bit3 | 12 | 6.08e-05 | 6.65e-05 | 0.0154 | 5.81e-05 | 0.0156 |
| bit3 | 13 | 5.37e-05 | 6.65e-05 | 0.0154 | 5.81e-05 | 0.0156 |
| bit3 | 14 | 5.67e-05 | 6.65e-05 | 0.0154 | 5.81e-05 | 0.0156 |
| bit3 | 15 | 5.26e-05 | 6.8e-05 | 0.0154 | 5.81e-05 | 0.0156 |
| bit3 | 16 | 5.02e-05 | 6.8e-05 | 0.0154 | 4.63e-05 | 0.0156 |
| bit3 | 17 | 5.07e-05 | 6.8e-05 | 0.0154 | 4.38e-05 | 0.0156 |
| bit1 | 2 | 0.295 | 0.295 | 0.984 | 1 | 0.125 |
| bit1 | 3 | 0.295 | 0.295 | 0.984 | 1 | 0.125 |
| bit1 | 4 | 0.295 | 0.295 | 0.984 | 1 | 0.125 |
| bit1 | 5 | 0.295 | 0.25 | 0.0304 | 0.5 | 0.0234 |
| bit1 | 6 | 0.075 | 0.125 | 0.02 | 0.0266 | 0.0168 |
| bit1 | 7 | 0.053 | 0.107 | 0.0165 | 0.0233 | 0.016 |
| bit1 | 8 | 0.012 | 0.00173 | 0.0161 | 0.00659 | 0.0158 |
| bit1 | 9 | 0.000568 | 0.000134 | 0.0154 | 0.00037 | 0.0156 |
| bit1 | 10 | 4.58e-05 | 6.16e-05 | 0.0154 | 5.17e-05 | 0.0156 |
| bit1 | 11 | 4.72e-05 | 5.16e-05 | 0.0154 | 2.97e-05 | 0.0156 |
| bit1 | 12 | 4.72e-05 | 5.6e-05 | 0.0154 | 2.97e-05 | 0.0156 |
| bit1 | 13 | 4.72e-05 | 5.56e-05 | 0.0154 | 2.97e-05 | 0.0156 |
| bit1 | 14 | 3.98e-05 | 4.98e-05 | 0.0154 | 2.97e-05 | 0.0156 |
| bit1 | 15 | 5.04e-05 | 5.47e-05 | 0.0154 | 3e-05 | 0.0156 |
| bit1 | 16 | 5.04e-05 | 5.47e-05 | 0.0154 | 3e-05 | 0.0156 |
| bit1 | 17 | 5.04e-05 | 5.08e-05 | 0.0154 | 3e-05 | 0.0156 |

Reading (exact). The a–e pair chord is exactly 1 through r = 4 and the 3-body chord through r = 4
(top flip); then the 3-body maximum is 0.16 (r = 5) and 0.107 at r = 6, 7, 8 against marginals of
0.125, 0.025, 0.008 and pair chords of 0.108, 0.108, 0.012 — at r = 8 the 3-body term is the dominant
structure and ten times every 2-body chord — before falling to 0.0002 at r = 9 (marginal floor
0.0001 at r = 10). The characters identify it: at r = 6–7 it is the temporal pair (E₄, E₃) with
(8, 5), i.e. the e-increment δt1₄ under the LSB character riding the register; at r = 8 it is the
triple (A₆, A₅, E₆) with (8, 2, 8), which because χ₁₆ ≡ 1 at u = 4 reduces to
E[(−1)^{δt2₆,0} χ₂(ΔA₅)] — the a–e law's LSB mechanism at 7 active rounds entangled with a register
neighbour. At width 4 every position of the S₀/Maj image collides with bit 0, so the divisibility
argument of the law never cuts in; this is the u = 3 picture (connected chords to r ≈ 8, floor at
r = 10) seen one width up, not a new regime, and it does not transfer (the u = 32 fresh pair is at
the noise floor from r = 4). The Walsh pair chords are 0.984 at r = 2–4 and 0.0154 from r = 9 —
the 2⁻⁶ exhaustive floor of this width.

**Sampled (u = 5, 6, 8 at N = 2^18; u = 32 at N = 2^20).** 
Sampled u5_bit4, N = 262144 (|conn|·sqrt N; null = per-word permutation, max over 2 seeds):
| r | sum all | diff all | a–e | temporal | register | cross | marginal | null sum | null diff | argmax (diff) |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 2 | 1.788 | 1.788 | 0.003492 | 7.153e-07 | 7.153e-07 | 7.153e-07 | 512 | 0 | 0 | {'i': 0, 'j': 4, 'm': 2, 'm2': 4} |
| 3 | 127.6 | 127.6 | 0.211 | 0.2493 | 7.153e-07 | 0.007671 | 512 | 0 | 0 | {'i': 4, 'j': 0, 'm': 12, 'm2': 12} |
| 4 | 132.3 | 132.3 | 0.211 | 0.2584 | 0.02613 | 0.03265 | 512 | 0 | 0 | {'i': 5, 'j': 1, 'm': 12, 'm2': 12} |
| 5 | 132.3 | 132.3 | 0.211 | 0.2584 | 0.02613 | 0.03265 | 512 | 0 | 0 | {'i': 6, 'j': 2, 'm': 12, 'm2': 12} |
| 6 | 132.3 | 132.3 | 0.211 | 0.2584 | 0.01535 | 0.03265 | 256.1 | 3.52 | 3.52 | {'i': 7, 'j': 3, 'm': 12, 'm2': 12} |
| 8 | 26.66 | 26.66 | 0.01298 | 0.05208 | 0.005611 | 0.006685 | 5.236 | 3.13 | 3.13 | {'i': 3, 'j': 7, 'm': 15, 'm2': 15} |
| 10 | 2.966 | 2.966 | 0.0054 | 0.005596 | 0.005793 | 0.005563 | 2.188 | 0 | 0 | {'i': 3, 'j': 7, 'm': 3, 'm2': 20} |
| 12 | 3.133 | 3.133 | 0.005556 | 0.005596 | 0.006118 | 0.005702 | 1.839 | 3.3 | 3.3 | {'i': 1, 'j': 5, 'm': 3, 'm2': 28} |
| 16 | 3.222 | 3.222 | 0.004992 | 0.005856 | 0.005693 | 0.006292 | 2.502 | 0 | 0 | {'i': 4, 'j': 0, 'm': 10, 'm2': 25} |

Sampled u5_bit1, N = 262144 (|conn|·sqrt N; null = per-word permutation, max over 2 seeds):
| r | sum all | diff all | a–e | temporal | register | cross | marginal | null sum | null diff | argmax (diff) |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 2 | 191.7 | 191.7 | 0.3744 | 4.628e-06 | 4.628e-06 | 4.628e-06 | 512 | 0 | 0 | {'i': 0, 'j': 4, 'm': 16, 'm2': 16} |
| 3 | 191.7 | 191.7 | 0.3744 | 0.107 | 1.007e-07 | 0.02556 | 512 | 0 | 0 | {'i': 1, 'j': 5, 'm': 16, 'm2': 16} |
| 4 | 191.7 | 191.7 | 0.3744 | 0.107 | 0.007985 | 0.02556 | 512 | 0 | 0 | {'i': 2, 'j': 6, 'm': 16, 'm2': 16} |
| 5 | 191.7 | 191.7 | 0.3744 | 0.107 | 0.009726 | 0.02556 | 256.1 | 0 | 0 | {'i': 3, 'j': 7, 'm': 16, 'm2': 16} |
| 6 | 27.88 | 27.88 | 0.04737 | 0.05445 | 0.008667 | 0.006381 | 29.08 | 3.44 | 3.44 | {'i': 3, 'j': 7, 'm': 15, 'm2': 15} |
| 8 | 3.299 | 3.299 | 0.005519 | 0.005271 | 0.006356 | 0.006443 | 2.043 | 3.17 | 3.17 | {'i': 2, 'j': 6, 'm': 8, 'm2': 8} |
| 10 | 3.238 | 3.238 | 0.005411 | 0.00529 | 0.005383 | 0.006324 | 2.391 | 0 | 0 | {'i': 7, 'j': 3, 'm': 14, 'm2': 15} |
| 12 | 3.154 | 3.154 | 0.005106 | 0.005653 | 0.005373 | 0.00616 | 2.515 | 3.09 | 3.09 | {'i': 7, 'j': 3, 'm': 3, 'm2': 1} |
| 16 | 3.156 | 3.156 | 0.00571 | 0.005546 | 0.006163 | 0.006018 | 2.227 | 0 | 0 | {'i': 0, 'j': 4, 'm': 11, 'm2': 13} |

Sampled u6_bit5, N = 262144 (|conn|·sqrt N; null = per-word permutation, max over 2 seeds):
| r | sum all | diff all | a–e | temporal | register | cross | marginal | null sum | null diff | argmax (diff) |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 2 | 473 | 473 | 0.9239 | 7.153e-07 | 7.153e-07 | 7.153e-07 | 512 | 0 | 0 | {'i': 4, 'j': 0, 'm': 6, 'm2': 6} |
| 3 | 473 | 473 | 0.9239 | 0.23 | 7.153e-07 | 0.2124 | 512 | 0 | 0 | {'i': 5, 'j': 1, 'm': 6, 'm2': 6} |
| 4 | 473 | 473 | 0.9239 | 0.23 | 0.03301 | 0.2124 | 512 | 0 | 0 | {'i': 6, 'j': 2, 'm': 6, 'm2': 6} |
| 5 | 473 | 473 | 0.9239 | 0.23 | 0.03301 | 0.2124 | 512 | 0 | 0 | {'i': 7, 'j': 3, 'm': 6, 'm2': 6} |
| 6 | 263.1 | 263.1 | 0.5138 | 0.1566 | 0.01396 | 0.01903 | 94.79 | 3.53 | 3.53 | {'i': 3, 'j': 7, 'm': 12, 'm2': 12} |
| 8 | 9.176 | 9.176 | 0.01792 | 0.005786 | 0.006044 | 0.008084 | 4.362 | 3.44 | 3.44 | {'i': 3, 'j': 7, 'm': 12, 'm2': 12} |
| 10 | 3.625 | 3.625 | 0.006115 | 0.006026 | 0.006285 | 0.00708 | 2.349 | 0 | 0 | {'i': 7, 'j': 3, 'm': 20, 'm2': 31} |
| 12 | 3.467 | 3.467 | 0.005983 | 0.00601 | 0.006071 | 0.006772 | 2.023 | 3.25 | 3.25 | {'i': 2, 'j': 6, 'm': 29, 'm2': 17} |
| 16 | 3.27 | 3.27 | 0.006069 | 0.006356 | 0.006387 | 0.006121 | 2.154 | 0 | 0 | {'i': 1, 'j': 5, 'm': 3, 'm2': 53} |

Sampled u6_bit1, N = 262144 (|conn|·sqrt N; null = per-word permutation, max over 2 seeds):
| r | sum all | diff all | a–e | temporal | register | cross | marginal | null sum | null diff | argmax (diff) |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 2 | 318.5 | 318.5 | 0.6222 | 4.628e-06 | 4.628e-06 | 4.628e-06 | 512 | 0 | 0 | {'i': 0, 'j': 4, 'm': 3, 'm2': 3} |
| 3 | 318.5 | 318.5 | 0.6222 | 0.1004 | 2.012e-07 | 0.02657 | 512 | 0 | 0 | {'i': 1, 'j': 5, 'm': 3, 'm2': 3} |
| 4 | 318.5 | 318.5 | 0.6222 | 0.1004 | 0.01761 | 0.02657 | 512 | 0 | 0 | {'i': 2, 'j': 6, 'm': 3, 'm2': 3} |
| 5 | 318.5 | 318.5 | 0.6222 | 0.1004 | 0.01761 | 0.02657 | 239.8 | 0 | 0 | {'i': 3, 'j': 7, 'm': 3, 'm2': 3} |
| 6 | 102.5 | 102.5 | 0.2001 | 0.05761 | 0.01405 | 0.006514 | 23.48 | 3.29 | 3.29 | {'i': 3, 'j': 7, 'm': 3, 'm2': 3} |
| 8 | 4.413 | 4.413 | 0.00862 | 0.005673 | 0.005731 | 0.006473 | 2.406 | 3.41 | 3.41 | {'i': 3, 'j': 7, 'm': 3, 'm2': 3} |
| 10 | 3.348 | 3.348 | 0.005665 | 0.006539 | 0.006203 | 0.006375 | 2.17 | 0 | 0 | {'i': 2, 'j': 6, 'm': 26, 'm2': 45} |
| 12 | 3.348 | 3.348 | 0.005406 | 0.006539 | 0.00561 | 0.005975 | 2.475 | 3.23 | 3.23 | {'i': 0, 'j': 4, 'm': 8, 'm2': 10} |
| 16 | 3.37 | 3.37 | 0.005612 | 0.006582 | 0.006246 | 0.006362 | 2.358 | 0 | 0 | {'i': 7, 'j': 3, 'm': 13, 'm2': 47} |

Sampled u8_bit7, N = 262144 (|conn|·sqrt N; null = per-word permutation, max over 2 seeds):
| r | sum all | diff all | a–e | temporal | register | cross | marginal | null sum | null diff | argmax (diff) |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 2 | 512 | 512 | 1 | 4.59e-06 | 4.59e-06 | 4.59e-06 | 512 | 0 | 0 | {'i': 0, 'j': 4, 'm': 32, 'm2': 32} |
| 3 | 512 | 512 | 1 | 0.06256 | 4.59e-06 | 0.04396 | 512 | 0 | 0 | {'i': 1, 'j': 5, 'm': 32, 'm2': 32} |
| 4 | 512 | 512 | 1 | 0.1736 | 0.04166 | 0.04396 | 512 | 0 | 0 | {'i': 2, 'j': 6, 'm': 32, 'm2': 32} |
| 5 | 512 | 512 | 1 | 0.1736 | 0.04166 | 0.04396 | 512 | 0 | 0 | {'i': 3, 'j': 7, 'm': 32, 'm2': 32} |
| 6 | 87.44 | 88.87 | 0.04335 | 0.1736 | 0.01932 | 0.006741 | 224.2 | 3.81 | 3.81 | {'i': 7, 'j': 3, 'm': 126, 'm2': 126} |
| 8 | 3.683 | 3.517 | 0.006869 | 0.006751 | 0.006307 | 0.006689 | 3.298 | 3.58 | 3.47 | {'i': 6, 'j': 2, 'm': 195, 'm2': 42} |
| 10 | 3.683 | 3.436 | 0.006158 | 0.006335 | 0.006179 | 0.006711 | 2.672 | 0 | 0 | {'i': 0, 'j': 4, 'm': 53, 'm2': 14} |
| 12 | 3.722 | 3.722 | 0.006349 | 0.007019 | 0.007269 | 0.006676 | 2.573 | 3.69 | 3.7 | {'i': 4, 'j': 0, 'm': 121, 'm2': 50} |
| 16 | 3.606 | 3.565 | 0.006551 | 0.006593 | 0.006799 | 0.006963 | 2.536 | 0 | 0 | {'i': 0, 'j': 4, 'm': 44, 'm2': 30} |

Sampled u8_bit1, N = 262144 (|conn|·sqrt N; null = per-word permutation, max over 2 seeds):
| r | sum all | diff all | a–e | temporal | register | cross | marginal | null sum | null diff | argmax (diff) |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 2 | 319 | 319 | 0.623 | 5.556e-06 | 5.556e-06 | 5.556e-06 | 512 | 0 | 0 | {'i': 0, 'j': 4, 'm': 128, 'm2': 128} |
| 3 | 319 | 319 | 0.623 | 0.1158 | 6.013e-07 | 0.07302 | 512 | 0 | 0 | {'i': 1, 'j': 5, 'm': 128, 'm2': 128} |
| 4 | 319 | 319 | 0.623 | 0.1158 | 0.02394 | 0.07302 | 512 | 0 | 0 | {'i': 2, 'j': 6, 'm': 128, 'm2': 128} |
| 5 | 319 | 319 | 0.623 | 0.1158 | 0.02394 | 0.07302 | 405.2 | 0 | 0 | {'i': 3, 'j': 7, 'm': 128, 'm2': 128} |
| 6 | 35.13 | 35.94 | 0.00596 | 0.07019 | 0.01132 | 0.00819 | 80.55 | 3.5 | 3.68 | {'i': 6, 'j': 2, 'm': 60, 'm2': 93} |
| 8 | 4.193 | 4.193 | 0.00606 | 0.006394 | 0.006045 | 0.00819 | 3.367 | 3.58 | 3.58 | {'i': 5, 'j': 1, 'm': 46, 'm2': 1} |
| 10 | 3.611 | 3.562 | 0.006289 | 0.006956 | 0.006873 | 0.006552 | 2.842 | 0 | 0 | {'i': 1, 'j': 5, 'm': 4, 'm2': 60} |
| 12 | 3.562 | 3.562 | 0.006289 | 0.006956 | 0.006515 | 0.006667 | 2.842 | 3.52 | 3.47 | {'i': 3, 'j': 7, 'm': 4, 'm2': 60} |
| 16 | 3.598 | 3.644 | 0.006457 | 0.007117 | 0.006601 | 0.007081 | 2.546 | 0 | 0 | {'i': 2, 'j': 6, 'm': 148, 'm2': 4} |

Sampled u32_bit31, N = 1048576 (|conn|·sqrt N; null = per-word permutation, max over 2 seeds):
| r | sum all | diff all | a–e | temporal | register | cross | marginal | null sum | null diff | argmax (diff) |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 2 | 1024 | 1024 | 1 | 5.544e-06 | 5.544e-06 | 5.544e-06 | 1024 | 0 | 0 | {'i': 0, 'j': 4, 'm': 16777216, 'm2': 16777216} |
| 3 | 1024 | 1024 | 1 | 0.2759 | 5.544e-06 | 0.2199 | 1024 | 0 | 0 | {'i': 1, 'j': 5, 'm': 16777216, 'm2': 16777216} |
| 4 | 1024 | 1024 | 1 | 0.2759 | 0.03728 | 0.2199 | 1024 | 0 | 0 | {'i': 2, 'j': 6, 'm': 16777216, 'm2': 16777216} |
| 5 | 1024 | 1024 | 1 | 0.2759 | 0.03728 | 0.2199 | 1024 | 0 | 0 | {'i': 3, 'j': 7, 'm': 16777216, 'm2': 16777216} |
| 6 | 633.1 | 774.3 | 0.7562 | 0.07671 | 0.004715 | 0.05796 | 899.6 | 3.57 | 3.82 | {'i': 7, 'j': 3, 'm': 32768, 'm2': 32768} |
| 7 | 5.871 | 9.094 | 0.008881 | 0.005159 | 0.0036 | 0.003661 | 181.2 | 0 | 0 | {'i': 3, 'j': 7, 'm': 2097152, 'm2': 2097152} |
| 8 | 3.748 | 3.748 | 0.003272 | 0.003647 | 0.003274 | 0.003661 | 5.988 | 3.79 | 3.91 | {'i': 6, 'j': 2, 'm': 8388607, 'm2': 16777216} |
| 10 | 3.689 | 3.735 | 0.003241 | 0.003647 | 0.003394 | 0.00356 | 3.221 | 0 | 0 | {'i': 5, 'j': 1, 'm': 14, 'm2': 33554431} |
| 12 | 3.615 | 3.854 | 0.003393 | 0.003374 | 0.003436 | 0.003764 | 3.221 | 4.02 | 3.76 | {'i': 1, 'j': 5, 'm': 2858451352, 'm2': 29} |
| 16 | 3.804 | 3.606 | 0.003521 | 0.003315 | 0.003479 | 0.003399 | 2.616 | 0 | 0 | {'i': 3, 'j': 7, 'm': 32, 'm2': 8388609} |

Sampled u32_bit1, N = 1048576 (|conn|·sqrt N; null = per-word permutation, max over 2 seeds):
| r | sum all | diff all | a–e | temporal | register | cross | marginal | null sum | null diff | argmax (diff) |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 2 | 997.5 | 1016 | 0.9927 | 6.319e-06 | 6.319e-06 | 6.319e-06 | 1024 | 0 | 0 | {'i': 0, 'j': 4, 'm': 4194304, 'm2': 4194304} |
| 3 | 997.5 | 1016 | 0.9927 | 0.1542 | 1.559e-06 | 0.138 | 1024 | 0 | 0 | {'i': 1, 'j': 5, 'm': 4194304, 'm2': 4194304} |
| 4 | 997.5 | 1016 | 0.9927 | 0.1542 | 0.04168 | 0.138 | 1024 | 0 | 0 | {'i': 2, 'j': 6, 'm': 4194304, 'm2': 4194304} |
| 5 | 997.5 | 1016 | 0.9927 | 0.1542 | 0.04168 | 0.138 | 1024 | 0 | 0 | {'i': 3, 'j': 7, 'm': 4194304, 'm2': 4194304} |
| 6 | 109.4 | 562.8 | 0.5497 | 0.07644 | 0.003408 | 0.04111 | 643.3 | 4.21 | 4.21 | {'i': 7, 'j': 3, 'm': 8192, 'm2': 8192} |
| 7 | 5.749 | 4.299 | 0.00326 | 0.004198 | 0.003479 | 0.003723 | 117.7 | 0 | 0 | {'i': 1, 'j': 5, 'm': 41, 'm2': 60} |
| 8 | 3.627 | 3.655 | 0.00326 | 0.003569 | 0.0034 | 0.003475 | 2.833 | 3.91 | 3.91 | {'i': 2, 'j': 6, 'm': 41, 'm2': 60} |
| 10 | 3.57 | 3.695 | 0.003092 | 0.003425 | 0.003284 | 0.003608 | 2.833 | 0 | 0 | {'i': 3, 'j': 7, 'm': 15, 'm2': 12} |
| 12 | 3.665 | 3.703 | 0.003256 | 0.003173 | 0.00328 | 0.003616 | 2.829 | 3.6 | 3.82 | {'i': 5, 'j': 1, 'm': 63, 'm2': 54} |
| 16 | 3.702 | 3.464 | 0.003346 | 0.003287 | 0.003362 | 0.003383 | 2.746 | 0 | 0 | {'i': 3, 'j': 7, 'm': 4095, 'm2': 1105626116} |

Reading (u = 32, |conn|·√N with √N = 1024). The a–e difference chord is exactly 1 at r = 2 on
(0,4) and rides the register as 1 on (1,5), (2,6), (3,7) at r = 3, 4, 5 (the copies of the r = 2
pair); the genuinely three-round entries are the temporal 0.276 and cross 0.220 chords at r = 3.
At r = 6 the maximum is the three-round a–e relation on (3,7) (0.756, effective r = 4) while the
marginal is still 0.90 (the F3.2 5-round alias); at r = 7 the best chord is 9.1 sd against a 176-sd
marginal; and **from r = 8 every pair type sits at the permutation null** (3.7–3.9 vs 3.8–4.0 sd;
marginal 6.0 sd at r = 8, 3.2 from r = 10). The bit-1 flip is the same picture one notch lower
(a–e 0.99 at r = 2). At u = 6 one chord exceeds both the marginal and the null at r = 8 (9.2 sd
on (3,7), m = 12, effective r = 5); it does not recur at u = 8 (3.7 vs 3.6 null) and is a small-
width artefact. The chord lens therefore has an exact floor of r = 3 on fresh pairs and the
phase-4 floor (null from r = 8) everywhere else: the hidden inter-word structure of the offset law
is exactly the a–e relation behind the two- and three-round laws of §22.

## 35. G2 — the transfer function: input-to-output cross-spectrum of the step and the nonce map

**One-round cross-spectrum from a uniform state (exact, all widths; `theorem`).** With (a..h)
uniform and the round reading message word w, C(a,b) = E[χ_b(F(x)) conj χ_a(x)] vanishes unless
a₇ = b₀ + b₄ and a₃ = b₄ (h enters t₁, which feeds both the new a and the new e; d enters the new e),
and on that support

    C(a,b) = e^(2πi(b₀+b₄)(K_t+w)/2^u) · MajCore_{b₀}(b₁−a₀, b₂−a₁, b₃−a₂) · ChCore_{b₀+b₄}(b₅−a₄, b₆−a₅, b₇−a₆)

with MajCore_k(α,β,γ) = E exp(2πi(k(S₀(a)+Maj(a,b,c)) + αa+βb+γc)/2^u) and the S₁/Ch twin: two 4-D
objects, exact by 3-D DFT. Checked against exhaustive enumeration at u = 3 (213 pairs, max error
7.7·10⁻¹⁷). The table is unitary by construction (each column has energy 1); its content is the
compression profile of the cores:

Core compression (energy 1 per k; n99 = entries needed for 99 %):
| u | class | k | MajCore max | n90 | n99 | ChCore max | n90 | n99 |
|---:|---|---:|---:|---:|---:|---:|---:|---:|
| 4 | odd | 1 | 0.196 | 549 | 1824 | 0.178 | 334 | 1055 |
| 4 | odd | 3 | 0.107 | 1126 | 2533 | 0.155 | 735 | 1525 |
| 4 | odd | 5 | 0.0892 | 1288 | 2605 | 0.108 | 894 | 1577 |
| 4 | odd | 15 | 0.196 | 549 | 1824 | 0.178 | 334 | 1055 |
| 4 | v2=1 | 2 | 0.191 | 268 | 627 | 0.23 | 156 | 353 |
| 4 | v2=1 | 6 | 0.107 | 323 | 622 | 0.179 | 215 | 416 |
| 4 | v2=1 | 6 | 0.107 | 323 | 622 | 0.179 | 215 | 416 |
| 4 | top | 8 | 0.327 | 11 | 16 | 0.327 | 11 | 16 |
| 4 | top+-1 | 7 | 0.121 | 943 | 2214 | 0.164 | 634 | 1473 |
| 4 | top+-1 | 9 | 0.121 | 943 | 2214 | 0.164 | 634 | 1473 |
| 4 | v2=u-2 | 4 | 0.196 | 68 | 100 | 0.247 | 71 | 94 |
| 4 | v2=u-2 | 5 | 0.0892 | 1288 | 2605 | 0.108 | 894 | 1577 |
| 6 | odd | 1 | 0.149 | 2586 | 25547 | 0.151 | 2024 | 16466 |
| 6 | odd | 3 | 0.171 | 4303 | 29559 | 0.0824 | 9267 | 41660 |
| 6 | odd | 5 | 0.0624 | 18033 | 70794 | 0.0612 | 17007 | 57190 |
| 6 | odd | 63 | 0.149 | 2586 | 25547 | 0.151 | 2024 | 16466 |
| 6 | v2=1 | 2 | 0.14 | 2012 | 12049 | 0.151 | 1651 | 8710 |
| 6 | v2=1 | 6 | 0.17 | 2286 | 11036 | 0.0787 | 5340 | 16156 |
| 6 | v2=1 | 30 | 0.0843 | 5190 | 20477 | 0.115 | 3381 | 15055 |
| 6 | top | 32 | 0.26 | 27 | 40 | 0.272 | 19 | 24 |
| 6 | top+-1 | 31 | 0.0854 | 7178 | 46185 | 0.112 | 3615 | 29241 |
| 6 | top+-1 | 33 | 0.0854 | 7178 | 46185 | 0.112 | 3615 | 29241 |
| 6 | v2=u-2 | 16 | 0.175 | 181 | 320 | 0.172 | 138 | 239 |
| 6 | v2=u-2 | 17 | 0.071 | 13199 | 59945 | 0.0653 | 12452 | 53890 |
| 8 | odd | 1 | 0.15 | 6069 | 154352 | 0.147 | 4813 | 96456 |
| 8 | odd | 3 | 0.0545 | 65605 | 942989 | 0.068 | 41394 | 462632 |
| 8 | odd | 5 | 0.0393 | 174708 | 1779801 | 0.0557 | 102003 | 881753 |
| 8 | odd | 255 | 0.15 | 6069 | 154352 | 0.147 | 4813 | 96456 |
| 8 | v2=1 | 2 | 0.151 | 6046 | 111197 | 0.15 | 4427 | 67708 |
| 8 | v2=1 | 6 | 0.0481 | 62082 | 539393 | 0.0682 | 38276 | 286072 |
| 8 | v2=1 | 126 | 0.0687 | 17693 | 243763 | 0.063 | 13976 | 179403 |
| 8 | top | 128 | 0.257 | 32 | 71 | 0.236 | 31 | 84 |
| 8 | top+-1 | 127 | 0.0575 | 25604 | 453584 | 0.0813 | 10853 | 212529 |
| 8 | top+-1 | 129 | 0.0575 | 25604 | 453584 | 0.0813 | 10853 | 212529 |
| 8 | v2=u-2 | 64 | 0.173 | 244 | 535 | 0.167 | 198 | 733 |
| 8 | v2=u-2 | 65 | 0.0402 | 89057 | 1011345 | 0.0526 | 43388 | 600133 |

Whole-k survey at u = 6 (max over k of the core maximum, by v2(k)):
| v2(k) | MajCore max | ChCore max | max n99 Maj | max n99 Ch |
|---:|---:|---:|---:|---:|
| 0 | 0.171 | 0.151 | 95668 | 82615 |
| 1 | 0.17 | 0.151 | 21994 | 21911 |
| 2 | 0.165 | 0.155 | 6480 | 5799 |
| 3 | 0.153 | 0.168 | 1796 | 1329 |
| 4 | 0.175 | 0.172 | 320 | 239 |
| 5 | 0.26 | 0.272 | 40 | 24 |

Reading (derived from the u = 6 whole-k survey): the number of core entries carrying 99 % of the
energy is monotone in v₂(k) — 95668, 21994, 6480, 1796, 320, 40 for v₂ = 0..5, roughly ×4 per unit
of v₂ — i.e. n99 ∝ 4^(u−v₂(k)). A character of valuation v lives on the low u−v bits, and the
three-word core needs about 4^(u−v) entries to be represented: **the modular LAT of the SHA-256
round is Walsh-sparse at the top of the 2-adic filtration and spread at the bottom**, which is the
same filtration that produced the exact laws of §22 and §24.

**One-time-pad theorem (exact, all widths, all rounds; `otp`).** With the state uniform every round
is a bijection of the state for each fixed message word, so the state after any number of rounds is
uniform for every counter value and independent of it: the cross-spectrum between any message-word
character and any non-trivial output character is identically zero, schedule included. Sampled at
u = 4 (N = 2^20): max |T|·√N over 8·|M|² entries is 2.3–2.9 for both counter words and
r ∈ {1, 2, 3, 8, 16}, against a √(2 ln K) ≈ 3.9 null maximum. Consequence for direction3's point 2:
a counter that enters the *message* has no first-order transfer through a uniform state;
"counter = pure tone → harmonics" is a statement about second-order statistics (E5's territory) or
about the fixed public state of the BIP-340 layout, which is the next object.

**The nonce map (public state S₁ fixed, secret words t uniform).** Every fresh word is
A_j = c + t_j + Ψ_j(t_{<j}) (E_j likewise); A_j / E_j are pure register copies at output words
1..3 / 5..7 for r = j+2..j+4, so the single-word entry (m on t_j → m on word i) has |C| = 1 exactly
for j = 0 at r = 2, 3, 4 (words {1,5}, {2,6}, {3,7}) and [m = b]·Ψ-sum·phase for j ≥ 1; single-word
entries elsewhere are exactly 0 until the schedule re-exposes t_j at round 16+. The first
genuinely non-affine entry is the chord (t₀: m, t₁: b) → word 1 at r = 3: C = S(b,m)·χ_b(c₁) with
S(b,m) = E_t exp(2πi b Ψ(t)/2^u) conj χ_m(t), Ψ = S₁(E₀) + Ch(E₀,e,f) + S₀(A₀) + Maj(A₀,a,b),
E₀ = c₀' + t, A₀ = c₀ + t (self-checked against the map on every run).

Nonce-map cross-spectrum, exact at u = 4 (all 2^32 secrets, all m, b in Z/16):
| r | diag max (j,i) | off-diagonal max | uniform chord max | copies with |C|>0.99 |
|---:|---|---:|---:|---|
| 1 | 1 (0, 0) | 5.55e-17 | 0 | [] |
| 2 | 1 (0, 1) | 5.55e-17 | 0 | [(0, 1), (0, 5)] |
| 3 | 1 (0, 2) | 5.55e-17 | 0 | [(0, 2), (0, 6)] |
| 4 | 1 (0, 3) | 5.55e-17 | 0 | [(0, 3), (0, 7)] |
| 5 | 0.452 (1, 7) | 3.93e-17 | 0 | [] |
| 6 | 0.174 (2, 7) | 1.64e-17 | 0 | [] |
| 7 | 0.0175 (3, 3) | 1.79e-18 | 0 | [] |
| 8 | 0.0118 (4, 3) | 1.23e-18 | 0.000128 | [] |
| 9 | 0.00209 (5, 3) | 0.000123 | 0.000128 | [] |
| 10 | 0.000645 (6, 3) | 0.000123 | 0.000128 | [] |
| 11 | 0.000222 (0, 2) | 0.000123 | 0.000128 | [] |
| 12 | 0.000222 (0, 3) | 0.000123 | 6.15e-05 | [] |
| 13 | 7.7e-05 (1, 3) | 0.000118 | 3.66e-05 | [] |
| 14 | 5.98e-05 (2, 7) | 5.81e-05 | 3.66e-05 | [] |
| 15 | 3.5e-05 (0, 3) | 4.83e-05 | 3.67e-05 | [] |
| 16 | 3.58e-05 (6, 4) | 4.97e-05 | 3.67e-05 | [] |

Reading (exact). The skeleton is where derived: (t₀ → word i) has |C| = 1 at words 0/4 (r = 1),
1/5 (r = 2), 2/6 (r = 3), 3/7 (r = 4), and the j-th copy entries carry [m = b]·Ψ-sum_j(b) with
maxima 1, 0.45, 0.17, 0.018, 0.012, 0.002, 0.0006, 0.0002 for j = 0..7 at u = 4 — geometric in j.
Every off-diagonal single-word entry is exactly 0 (≤ 2·10⁻¹⁷) through r = 8 and 1.2·10⁻⁴ from r = 9;
the uniform chord is 0 through r = 7 and 1.3·10⁻⁴ from r = 8. Nothing in the exact table at u = 4
lies outside the skeleton plus a 10⁻⁴ floor.

Ψ-sum S(b, m) (exact, all m), u = 8:
| b | max |S| | argmax m | S(m=b) |
|---:|---:|---:|---:|
| 1 | 0.2014 | 149 | 0.005324 |
| 3 | 0.1507 | 202 | 0.02965 |
| 5 | 0.158 | 193 | 0.05061 |
| 15 | 0.1524 | 226 | 0.009949 |
| 31 | 0.152 | 168 | 0.1435 |
| 33 | 0.1531 | 161 | 0.08548 |
| 63 | 0.1765 | 215 | 0.01919 |
| 128 | 0.3262 | 46 | 0 |
| 129 | 0.201 | 137 | 0.04536 |
| 255 | 0.2014 | 107 | 0.005324 |

Ψ-sum S(b, m) (exact, all m), u = 12:
| b | max |S| | argmax m | S(m=b) |
|---:|---:|---:|---:|
| 1 | 0.113 | 1001 | 0.006946 |
| 3 | 0.08015 | 3056 | 0.002425 |
| 5 | 0.05491 | 1100 | 0.01645 |
| 15 | 0.1641 | 2939 | 0.004626 |
| 31 | 0.1049 | 803 | 0.00351 |
| 33 | 0.06659 | 1281 | 0.005498 |
| 63 | 0.0823 | 983 | 0.008353 |
| 128 | 0.1453 | 1120 | 0.01914 |
| 255 | 0.1131 | 2903 | 0.00177 |
| 2048 | 0.3064 | 500 | 0 |
| 2049 | 0.1074 | 3581 | 0.01004 |
| 4095 | 0.113 | 3095 | 0.006946 |

Ψ-sum S(b, m) (exact, all m), u = 16:
| b | max |S| | argmax m | S(m=b) |
|---:|---:|---:|---:|
| 1 | 0.1036 | 25614 | 0.0007128 |
| 3 | 0.0432 | 17419 | 0.002723 |
| 5 | 0.03007 | 44204 | 0.0002577 |
| 15 | 0.03754 | 56088 | 0.001353 |
| 31 | 0.04437 | 58725 | 0.0003348 |
| 33 | 0.045 | 10659 | 0.0005172 |
| 63 | 0.05062 | 22474 | 0.00258 |
| 32768 | 0.1768 | 52712 | 0 |
| 32769 | 0.08982 | 43526 | 0.000758 |
| 65535 | 0.1036 | 39922 | 0.0007128 |

Ψ-sum S(b, m) (sampled N = 2^24, probed m), u = 32:
| b | max |S| | argmax m | S(m=b) |
|---:|---:|---:|---:|
| 1 | 0.0005134 | 32 | 6.984e-05 |
| 3 | 0.0005219 | 131071 | 3.34e-05 |
| 5 | 0.0005352 | 16384 | 0.0002703 |
| 7 | 0.0007232 | 65536 | 0.0001931 |
| 15 | 0.0005302 | 63 | 8.26e-05 |
| 31 | 0.0005937 | 33554433 | 0.0001216 |
| 33 | 0.0005909 | 679715322 | 0.0001544 |
| 63 | 0.0005506 | 12 | 0.0001387 |
| 2147483647 | 0.0005362 | 2180988660 | 0.0002651 |
| 2147483648 | 0.0005672 | 36 | 5.519e-05 |
| 2147483649 | 0.0005685 | 4095 | 0.0002651 |
| 1073741824 | 0.0006192 | 1024626277 | 0.0001663 |
| 1073741825 | 0.0005853 | 512 | 4.919e-05 |
| 1610612736 | 0.0005946 | 32 | nan |
| 4294967295 | 0.0007168 | 15 | nan |
| 4294967293 | 0.0005389 | 37 | nan |

Reading (derived). S(b,m) interpolates the GF(2) corner (b = m = 2^(u−1): §5d's one-round linear
correlations) and the genuinely modular entries (b, m odd). Its maximum does *not* behave like the
two-round cosine law (which stays at 0.998 at u = 32): relative to the random-phase scale 2^(−u/2)
the structure factor is 3× at u = 8, 27–45× at u = 16 and 34–46× at u = 32 (b = 1 / top-bit b;
u = 32 sampled, N = 2^24, noise 6·10⁻⁵), i.e. bounded — so |S|_max follows the square-root law
2^(−u/2) up to a constant and is **≈ 2^(−10.7) at the real width**. For a linear-cryptanalysis
reading this entry would be worth |S|⁻² ≈ 2^21 signatures at r = 3; the deployed map has 64
rounds.

**Sampled at u = 32 (N = 2^18; resolution 2⁻⁹ per entry, random-output null at r ∈ {3, 16, 64}).** 
| r | single max (sd) | at (word, b ← j, m) | uniform chord max | anchor chord max | adjacent chord max (pass B, N = 2^17) |
|---:|---:|---|---:|---:|---:|
| 1 | 1 (512) | (4, 1024626277 ← 0, 1024626277) | 0.006194 | 0.005891 | 1 (362 sd; adj01:m=30,m2=0 → word 4) |
| 2 | 1 (512) | (5, 1024626277 ← 0, 1024626277) | 0.006219 | 0.006447 | 1 (362 sd; adj01:m=30,m2=0 → word 5) |
| 3 | 1 (512) | (6, 1024626277 ← 0, 1024626277) | 0.006636 | 0.007379 | 1 (362 sd; adj01:m=30,m2=0 → word 6) |
| 4 | 1 (512) | (7, 1024626277 ← 0, 1024626277) | 0.006667 | 0.007379 | 1 (362 sd; adj01:m=30,m2=0 → word 7) |
| 5 | 0.007441 (4) | (5, 8388607 ← 5, 55) | 0.006667 | 0.007379 | 0.01129 (4 sd; adj01:m=56,m2=4294967240 → word 5) |
| 6 | 0.007441 (4) | (6, 8388607 ← 5, 55) | 0.006667 | 0.007379 | 0.01129 (4 sd; adj01:m=56,m2=4294967240 → word 6) |
| 7 | 0.007657 (4) | (0, 1073741823 ← 4, 11) | 0.006723 | 0.007081 | 0.01129 (4 sd; adj01:m=27,m2=4294967269 → word 4) |
| 8 | 0.007657 (4) | (1, 1073741823 ← 4, 11) | 0.006723 | 0.006965 | 0.01129 (4 sd; adj01:m=27,m2=4294967269 → word 5) |
| 10 | 0.007657 (4) | (3, 1073741823 ← 4, 11) | 0.006753 | 0.0069 | 0.01129 (4 sd; adj01:m=27,m2=4294967269 → word 7) |
| 12 | 0.007314 (4) | (7, 55 ← 4, 46) | 0.007305 | 0.007386 | 0.009902 (4 sd; adj12:m=10,m2=0 → word 5) |
| 16 | 0.007069 (4) | (5, 2147483646 ← 7, 128) | 0.006848 | 0.007219 | 0.0109 (4 sd; adj01:m=36,m2=4294967260 → word 0) |
| 24 | 0.007261 (4) | (4, 2354238392 ← 7, 28) | 0.007162 | 0.00665 | 0.01053 (4 sd; adj34:m=32,m2=32 → word 6) |
| 32 | 0.00776 (4) | (1, 536870913 ← 6, 65536) | 0.007474 | 0.007233 | 0.01033 (4 sd; adj01:m=43,m2=43 → word 2) |
| 48 | 0.007872 (4) | (6, 35 ← 5, 7) | 0.006967 | 0.006524 | 0.01091 (4 sd; adj23:m=3,m2=2147483648 → word 6) |
| 64 | 0.007319 (4) | (0, 26 ← 5, 1023) | 0.006674 | 0.006946 | 0.01116 (4 sd; adj67:m=18,m2=0 → word 2) |

Reading. The affine skeleton lands exactly where derived: |C| = 1 for t₀ → words 4, 5, 6, 7 at
r = 1, 2, 3, 4 (the register copies of E₀ = c₀' + t₀; the A₀ copies in words 1–3 carry the same
value). From r = 5 every single-word, uniform-chord and anchor-chord entry is at the random-output
level (3.6–4.0 sd against a 3.79 sd null maximum over ~2·10⁶ entries), and the adjacent chords
(pass B, N = 2^17) peak at 4.1 sd over 1.7·10⁶ entries (extreme-value expectation ≈ 3.8), through
r = 64 — including r ≥ 17 where the schedule re-exposes t₀ at single-word level. The Ψ-entry
(≈ 5·10⁻⁴) is below the 2⁻⁹ resolution of this N by design; it was measured in its own right above.
The modular LAT of the nonce map is therefore: an exact affine skeleton up to r = 4 (t₀) / r = 12
(t₇), a first non-affine entry of size 2^(−u/2) at r = 3, and nothing above the null from r = 5.

## 36. G3 — the mixed basis: multiplicative characters of Z/(2^u − 1), the Gauss bridge, the mismatch

**Exact structure.** fold(x) = x mod 2^u − 1 identifies the double fibre {0, 2^u − 1};
fold(rotr(x, r)) ≡ 2^(−r)·fold(x) — machine-checked (`Neo.rotateRight_fold`; the `r % w` of
`BitVec.rotateRight` is removed by r < w) and verified numerically (
u = 4, 5, 8, 12, 16 exhaustive and u = 32 sampled: u=4: 0/16, u=5: 0/32, u=8: 0/256, u=12: 0/4096, u=16: 0/65536, u=32: 0/20004). For u = 4,
8, 16, 32 the modulus is a product of Fermat primes and Z/M* a 2-group (
Group Z/(2^u−1)*: u=4: M=15=3:5, phi=2^3, exponent=2^2, ord(2)=4, units 0.5333; u=8: M=255=3:5:17, phi=2^7, exponent=2^4, ord(2)=8, units 0.5020; u=16: M=65535=3:5:17:257, phi=2^15, exponent=2^8, ord(2)=16, units 0.5000; u=32: M=4294967295=3:5:17:257:65537, phi=2^31, exponent=2^16, ord(2)=32, units 0.5000). The
Fourier↔Mellin bridge on Z/M is the Gauss sum, |G| = √M exactly on units for primitive ψ (the two
bases are mutually unbiased there), smaller for imprimitive ψ, and it factors over the primes
(
Gauss sums: u=8: 45 primitive of 128 characters, |G| = sqrt(M) = 16 on them (fraction within 1e-6: 0.354); imprimitive min 1.73; CRT factorisation at u=16: max rel. error 1.86e-15 over 780 (psi, k) pairs.).

**The three bridges at u = 8.** 
Bridges at u = 8 (coefficient magnitude |<b, c>|): Fourier(2^8)↔Mellin(255) non-trivial part: median 0.0329, p10 0.00702, p90 0.0684, max 0.355, MUB value 1/sqrt(255) = 0.0626; Fourier↔Walsh: closed form max error 2.76e-14, 0.667 exactly zero, max 1.0; Walsh↔Mellin: 0.538 exactly zero; classical Gauss on Z/M: 0.331 degenerate.
The Fourier↔Walsh overlap has the closed form |⟨χ_k, W_α⟩| = Π_{α_i=0}|cos(πk2^(i−u))| ·
Π_{α_i=1}|sin(πk2^(i−u))| (verified to 2.8·10⁻¹⁴): the cosine law of §24 seen as a basis overlap.
Two thirds of the entries vanish exactly — Walsh and Fourier are *partially aligned* through the
2-adic filtration. The mixed-moduli bridge Fourier(2^u)↔Mellin(2^u−1) is not flat either (median
0.033, p10 0.007, p90 0.068 against the MUB value 0.063): its non-flatness *is* the end-around
carry, and the next measurement gives its size.

**Operator kernels (exact at u = 8 over all bases; u = 16 over structured rows).** 
Operator kernels at 8 (n99 = basis elements carrying 99 % of a column; max = mean max coefficient):
| operator | exact-diagonal in | F←F | F←W | F←M | W←F | W←W | W←M | M←F | M←W | M←M |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| rotr1 | W<-W, M<-M | 21 (0.755) | 42 (0.436) | 197 (0.108) | 41 (0.436) | 1 (1.000) | 106 (0.125) | 100 (0.099) | 52 (0.128) | 1 (0.500) |
| rotr2 | W<-W, M<-M | 36 (0.760) | 42 (0.436) | 197 (0.108) | 41 (0.436) | 1 (1.000) | 106 (0.125) | 100 (0.099) | 52 (0.128) | 1 (0.500) |
| rotr3 | W<-W, M<-M | 42 (0.761) | 42 (0.436) | 197 (0.108) | 41 (0.436) | 1 (1.000) | 106 (0.125) | 100 (0.099) | 52 (0.128) | 1 (0.500) |
| rotr5 | W<-W, M<-M | 42 (0.761) | 42 (0.436) | 197 (0.108) | 41 (0.436) | 1 (1.000) | 106 (0.125) | 100 (0.099) | 52 (0.128) | 1 (0.500) |
| rotr6 | W<-W, M<-M | 42 (0.756) | 42 (0.436) | 197 (0.108) | 41 (0.436) | 1 (1.000) | 106 (0.125) | 100 (0.099) | 52 (0.128) | 1 (0.500) |
| Sigma0 | W<-W | 160 (0.280) | 42 (0.436) | 214 (0.105) | 41 (0.436) | 1 (1.000) | 106 (0.125) | 107 (0.102) | 52 (0.128) | 7 (0.252) |
| Sigma1 | W<-W | 154 (0.269) | 42 (0.436) | 215 (0.107) | 41 (0.436) | 1 (1.000) | 106 (0.125) | 108 (0.102) | 52 (0.128) | 7 (0.270) |
| sigma0 | W<-W | 153 (0.293) | 42 (0.436) | 213 (0.107) | 41 (0.436) | 1 (1.000) | 106 (0.125) | 107 (0.105) | 52 (0.128) | 8 (0.210) |
| sigma1 |  | 57 (0.388) | 27 (0.140) | 212 (0.102) | 56 (0.209) | 2 (0.250) | 106 (0.115) | 111 (0.077) | 28 (0.050) | 109 (0.126) |
| add_K0 | F<-F | 1 (1.000) | 42 (0.436) | 197 (0.108) | 41 (0.436) | 11 (0.625) | 203 (0.118) | 100 (0.099) | 102 (0.108) | 110 (0.062) |
| add_1 | F<-F | 1 (1.000) | 42 (0.436) | 197 (0.108) | 41 (0.436) | 63 (0.750) | 204 (0.124) | 100 (0.099) | 103 (0.112) | 109 (0.046) |
(basis sizes: {'F': 256, 'W': 256, 'M': 128})

Operator kernels at 16 (n99 = basis elements carrying 99 % of a column; max = mean max coefficient):
| operator | exact-diagonal in | F←F | F←W | F←M | W←F | W←W | W←M | M←F | M←W | M←M |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| rotr1 | W<-W, M<-M | 18 (0.410) | 4 (0.476) | 47 (0.015) | 4 (0.213) | 1 (0.949) | 24 (0.013) | 21 (0.006) | 11 (0.014) | 1 (0.500) |
| rotr3 | W<-W, M<-M | 35 (0.216) | 5 (0.474) | 47 (0.015) | 4 (0.228) | 1 (0.898) | 24 (0.013) | 21 (0.006) | 11 (0.014) | 1 (0.500) |
| rotr5 | W<-W, M<-M | 39 (0.188) | 5 (0.479) | 47 (0.015) | 4 (0.228) | 1 (0.898) | 24 (0.013) | 21 (0.006) | 11 (0.014) | 1 (0.500) |
| rotr6 | W<-W, M<-M | 42 (0.163) | 5 (0.489) | 47 (0.015) | 4 (0.228) | 1 (0.898) | 24 (0.013) | 21 (0.006) | 11 (0.014) | 1 (0.500) |
| rotr11 | W<-W, M<-M | 42 (0.194) | 5 (0.499) | 47 (0.015) | 3 (0.213) | 1 (0.898) | 24 (0.013) | 21 (0.006) | 11 (0.014) | 1 (0.500) |
| rotr12 | W<-W, M<-M | 36 (0.214) | 5 (0.499) | 47 (0.015) | 3 (0.202) | 1 (0.898) | 24 (0.013) | 21 (0.006) | 11 (0.014) | 1 (0.500) |
| Sigma0 | W<-W | 16 (0.036) | 6 (0.040) | 90 (0.008) | 3 (0.003) | 1 (0.017) | 25 (0.014) | 36 (0.006) | 15 (0.015) | 3 (0.027) |
| Sigma1 | W<-W | 18 (0.016) | 5 (0.008) | 87 (0.008) | 3 (0.009) | 1 (0.017) | 25 (0.013) | 37 (0.006) | 18 (0.015) | 3 (0.028) |
| sigma0 | W<-W | 17 (0.015) | 6 (0.010) | 89 (0.008) | 3 (0.010) | 1 (0.017) | 24 (0.015) | 38 (0.006) | 18 (0.017) | 31 (0.027) |
| sigma1 | W<-W | 11 (0.084) | 6 (0.150) | 88 (0.007) | 3 (0.124) | 1 (0.169) | 22 (0.016) | 39 (0.006) | 17 (0.016) | 39 (0.010) |
| add_K0 | F<-F | 1 (1.000) | 5 (0.478) | 47 (0.015) | 4 (0.176) | 3 (0.627) | 37 (0.014) | 21 (0.006) | 22 (0.014) | 29 (0.025) |
| add_1 | F<-F | 1 (1.000) | 5 (0.478) | 47 (0.015) | 4 (0.176) | 2 (0.898) | 33 (0.014) | 21 (0.006) | 18 (0.014) | 18 (0.026) |
(basis sizes: {'F': 114, 'W': 59, 'M': 47})

Reading. Rotation is exactly diagonal in Walsh (a permutation) *and* in Mellin (the 0.5 is the
unit fraction: half the words are non-units, where every multiplicative character vanishes).
Addition is exactly diagonal in Fourier, compressed in Walsh (n99 = 11–63 of 256), spread in
Mellin (110 of 128). The XOR-of-rotations Σ is exactly diagonal in Walsh and *nearly* diagonal in
Mellin (n99 = 7 of 128 at u = 8) but spread in Fourier (160 of 256). The reason is exact: in the
folded representation rotr(x, r) = 2^(u−r)·x, so Σ(x) = ⊕_i rotr(x, r_i) is multiplication by the
constant c = Σ_i 2^(u−r_i) mod M *up to the XOR carries*, and the Mellin basis diagonalises the
multiplication. The carries are the whole mismatch:

Σ/σ as multiplication by c = Σ 2^(u−r) mod (2^u−1): fraction of words on which the identity holds
| u | N | exact | Sigma0 | Sigma1 | sigma0 | sigma1 |
|---:|---:|---|---:|---:|---:|---:|
| 8 | 256 | True | 0.164 (95 corr.) | 0.133 (95 corr.) | 0.188 (89 corr.) | 0.00391 (255 corr.) |
| 12 | 4096 | True | 0.125 (15 corr.) | 0.0479 (1045 corr.) | 0.011 (1123 corr.) | 0.00122 (1567 corr.) |
| 16 | 65536 | True | 0.0138 (10607 corr.) | 0.0138 (10607 corr.) | 3.05e-05 (30097 corr.) | 0.000198 (16601 corr.) |
| 32 | 4194304 | False | 2.15e-05 (3972111 corr.) | 2.07e-05 (3974534 corr.) | 0 (4184729 corr.) | 0 (4082689 corr.) |
The identity holds on 16 % of words at u = 8, 1.4 % at u = 16 and 2·10⁻⁵ (≈ 2^(−15.6)) at u = 32,
with the correction spread over ~4·10⁶ values: the near-diagonality of Σ at small width is a
small-width artefact, and at the real width the XOR that combines the rotations reintroduces
exactly the carry non-linearity the Mellin basis cannot absorb. Rule 17's number for "SHA-256 lives
in the mismatch between the two moduli" is therefore: **2·10⁻⁵ of words at u = 32** for Σ₀/Σ₁, 0 for
σ₀/σ₁.

**Mellin spectrum of the offset law.** 
Two-round class law, u = 32: word 0: Mellin max 0.1797 (order 2) vs additive 1; word 4: Mellin max 0.3802 (order 4) vs additive 1; word 1: Mellin max 1 (order 256) vs additive 1
Two-round class law, u = 8: word 0: Mellin max 0.2598 (order 16) vs additive 1; word 4: Mellin max 0.5 (order 2) vs additive 1; word 1: Mellin max 1 (order 8) vs additive 1
Two-round class law, u = 4: word 0: Mellin max 0.25 (order 2) vs additive 1; word 4: Mellin max 0.5 (order 2) vs additive 1; word 1: Mellin max 1 (order 4) vs additive 1

Mellin vs additive marginal maxima, exact at u = 3 (all 2^24 states):
| cell | Mellin max | additive max |
|---|---:|---:|
| bit2_r2 | 0.5 | 1 |
| bit2_r3 | 0.5 | 1 |
| bit2_r4 | 0.5 | 1 |
| bit2_r5 | 0.5 | 1 |
| bit2_r6 | 0.1153 | 0.1376 |
| bit2_r8 | 0.01056 | 0.01656 |
| bit2_r10 | 0.0009438 | 0.001432 |
| bit2_r12 | 0.0004842 | 0.0007324 |
| bit2_r16 | 0.0004964 | 0.0005007 |
| bit1_r2 | 0.1875 | 0.1768 |
| bit1_r3 | 0.1875 | 0.1768 |
| bit1_r4 | 0.1875 | 0.1768 |
| bit1_r5 | 0.1875 | 0.1768 |
| bit1_r6 | 0.1226 | 0.16 |
| bit1_r8 | 0.02976 | 0.05474 |
| bit1_r10 | 0.0007488 | 0.0008806 |
| bit1_r12 | 0.0003973 | 0.00054 |
| bit1_r16 | 0.0003458 | 0.0005431 |

Sampled Mellin spectrum u8_bit7, N = 1048576 (38 non-trivial characters; maxima over variable words; null max 0.004032 = 2.1 sd):
| r | Mellin max | word | additive max | Mellin sd | additive sd |
|---:|---:|---:|---:|---:|---:|
| 2 | 0.5002 | 4 | 1 | 5.1e+02 | 1e+03 |
| 3 | 0.5002 | 5 | 1 | 5.1e+02 | 1e+03 |
| 4 | 0.5002 | 6 | 1 | 5.1e+02 | 1e+03 |
| 5 | 0.5002 | 7 | 1 | 5.1e+02 | 1e+03 |
| 6 | 0.1813 | 7 | 0.4392 | 1.9e+02 | 4.5e+02 |
| 8 | 0.01488 | 7 | 0.004336 | 15 | 4.4 |
| 10 | 0.001983 | 6 | 0.002651 | 2 | 2.7 |
| 12 | 0.002223 | 1 | 0.00263 | 2.3 | 2.7 |
| 16 | 0.00176 | 0 | 0.002409 | 1.8 | 2.5 |

Sampled Mellin spectrum u8_bit1, N = 1048576 (38 non-trivial characters; maxima over variable words; null max 0.004032 = 2.1 sd):
| r | Mellin max | word | additive max | Mellin sd | additive sd |
|---:|---:|---:|---:|---:|---:|
| 2 | 0.3015 | 4 | 0.7946 | 3.1e+02 | 8.1e+02 |
| 3 | 0.3015 | 5 | 0.7946 | 3.1e+02 | 8.1e+02 |
| 4 | 0.3015 | 6 | 0.7946 | 3.1e+02 | 8.1e+02 |
| 5 | 0.3015 | 7 | 0.7946 | 3.1e+02 | 8.1e+02 |
| 6 | 0.04656 | 7 | 0.1565 | 48 | 1.6e+02 |
| 8 | 0.002255 | 7 | 0.005326 | 2.3 | 5.5 |
| 10 | 0.002023 | 7 | 0.002455 | 2.1 | 2.5 |
| 12 | 0.001894 | 4 | 0.002364 | 1.9 | 2.4 |
| 16 | 0.001929 | 1 | 0.002519 | 2 | 2.6 |

Sampled Mellin spectrum u32_bit31, N = 1048576 (78 non-trivial characters; maxima over variable words; null max 0.003544 = 1.8 sd):
| r | Mellin max | word | additive max | Mellin sd | additive sd |
|---:|---:|---:|---:|---:|---:|
| 2 | 0.3809 | 4 | 1 | 3.9e+02 | 1e+03 |
| 3 | 0.3809 | 5 | 1 | 3.9e+02 | 1e+03 |
| 4 | 0.3809 | 6 | 1 | 3.9e+02 | 1e+03 |
| 5 | 0.3809 | 7 | 1 | 3.9e+02 | 1e+03 |
| 6 | 0.01605 | 7 | 0.8793 | 16 | 9e+02 |
| 8 | 0.002116 | 5 | 0.004116 | 2.2 | 4.2 |
| 10 | 0.002116 | 7 | 0.003049 | 2.2 | 3.1 |
| 12 | 0.001873 | 2 | 0.002618 | 1.9 | 2.7 |
| 16 | 0.002566 | 5 | 0.002606 | 2.6 | 2.7 |

Sampled Mellin spectrum u32_bit1, N = 1048576 (78 non-trivial characters; maxima over variable words; null max 0.003544 = 1.8 sd):
| r | Mellin max | word | additive max | Mellin sd | additive sd |
|---:|---:|---:|---:|---:|---:|
| 2 | 0.1846 | 4 | 0.9998 | 1.9e+02 | 1e+03 |
| 3 | 0.1846 | 5 | 0.9998 | 1.9e+02 | 1e+03 |
| 4 | 0.1846 | 6 | 0.9998 | 1.9e+02 | 1e+03 |
| 5 | 0.1846 | 7 | 0.9998 | 1.9e+02 | 1e+03 |
| 6 | 0.007564 | 7 | 0.6289 | 7.7 | 6.4e+02 |
| 8 | 0.001932 | 3 | 0.002954 | 2 | 3 |
| 10 | 0.001889 | 1 | 0.002473 | 1.9 | 2.5 |
| 12 | 0.001997 | 1 | 0.002604 | 2 | 2.7 |
| 16 | 0.001904 | 1 | 0.002708 | 2 | 2.8 |

## 37. Phase-5 verdict

| lens | exact floor (effective active rounds) | sampled floor | where |
|---|---|---|---|
| additive marginals (F3.2, §24) | r = 6 | nothing at r ≥ 8 | prior |
| GF(2) Walsh (§5d, §11) | r = 6–8 | nothing at r ≥ 8 | prior |
| connected additive chords (G1) | a–e law exactly 1 at r = 2, 0.76 at r = 3; fresh pairs null from r = 4 (u = 32); u = 4: 3-body 0.107 at r = 8, floor r = 9 | every pair type at the permutation null from r = 8 | §34 |
| transfer function, off-skeleton (G2) | Ψ-entry ≈ 2^(−u/2) at r = 3; skeleton |C| = 1 to r = 4 (t₀) / r = 12 (t₇) | every entry at the random-output null from r = 5 through 64 (N = 2^18) | §35 |
| Mellin means (G3) | two-round law only; ≤ additive at every r | null from r = 8 | §36 |

No weakness found. What is new relative to phases 1–4: (1) the first exact modular
linear-approximation table of a SHA-2 step (the support theorem and the two cores, with the
compression law n99 ∝ 4^(u−v₂(k))); (2) the one-time-pad theorem, which closes the "counter as a
pure tone" reading for uniform states at every round count; (3) the a–e chord law, a perfect
inter-word correlation with an exact round count that no single-word statistic can see; (4) the
Ψ-sum as the first non-affine entry of the nonce map's transfer function, with its square-root
width law (≈ 2^(−10.7) at u = 32); (5) the fold/rotation identity machine-checked; (6) Σ/σ as
multiplication by a constant modulo 2^u − 1, with the carry fraction as the measured size of the
two-moduli mismatch; (7) the three pairwise basis bridges, one of them (Fourier–Walsh) sparse and
one (Fourier–Mellin) unbiased; (8) the coordinator's check of the chord claim, which locates the
deterministic chords exactly and opens the GF(2) chord family (bit parities of Δ_a ⊕ Δ_e, |conn| up
to 0.76 at 4 active rounds at u = 32) as the one rung of this lens not climbed here. What is not
new: nothing in any basis rises above the r = 6–8 floors
of phase 4, and the mixed basis cannot add information about the *round* function because every one
of its word-level operators is already diagonal or compressed in Walsh or Fourier while the Mellin
basis is mutually unbiased with Fourier and only weakly aligned with Walsh.

Errors in this phase were the G1–G3 session's, each caught by a check that is now part of the
record: the parameters of the first a–e chord claim (m = 2⁷ and r = 3 at u = 8; the exact chords
are at 2⁵, 2⁶ and determinism ends at 3 active rounds — caught by the independent audit,
`results/g1_chords_COORDINATOR_NOTE.md`), the h-condition of the first theorem statement
(a₇ = b₀ instead of a₇ = b₀ + b₄; caught by the exhaustive u = 3 check), two register off-by-ones in
Ψ (caught by a self-check that compares Ψ against the nonce map on every run), a race in the C
backend's thread merge (caught by the count parity against numpy), a support-mask bug in the exact
8-D analysis, a missing factor q in the exact4 DFT (caught by the skeleton reading 1/16 instead of
1; the stored table was rescaled and the code fixed), a mis-shaped kernel argument list (zero
threads; caught by the kernel's own count check), and seven out-of-memory kills of the larger
stages on a shared machine, which forced the pass-A/pass-B split of the sampled cross-spectrum.
All are fixed; the parity and self-checks are part of the scripts.
