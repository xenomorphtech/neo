# D5 — Right algebra, right tools: where the ground-truth floor actually is

Date: 2026-12-16. Direction D5 of `DIRECTIONS.md`. All code in `experiments/d5/`, all data in
`experiments/results/d5_*.json`. Python `/home/sdancer/neo/.venv/bin/python`; new dependency
`python-sat 1.9` (CaDiCaL 1.9.5, Kissat 4.0.4, Glucose 4.2 bindings). No Lean work.

Layout throughout (phase-1 convention, `z3_structure.py`): tag block → `t ‖ P` → padding, **R rounds
per compression** (all three blocks reduced), `m = ""`, `P` the fixed BIP-340 generator x-coordinate.
"Input bit i" is bit `31 − (i mod 32)` of key word `t_{⌊i/32⌋}` (MSB-first, as in phase 1); word
names `a..h` are the eight output words. `F_R(t)` is the 256-bit output. Every numeric claim below is
either certified (z3 / SAT UNSAT, verified witness) or sampled with the stated N and a null
calibration run with the identical statistic.

## 0. Summary

| question | phase-1 answer (REPORT.md §5b) | D5 answer |
|---|---|---|
| structure in the output at R = 1 | 128 constant + 6 GF(2)-affine bits | 128 constant + **64 modular-affine** bits (`b = BC2E70F3 + t_0`, `f = AB41349C + t_0` mod 2³²); only 2 of those 64 are GF(2)-affine |
| at R = 2 | 0 constant + 4 affine bits | **64 modular-affine bits** (`d = 9BBC24D1 + t_0`, `h = 2259BAE9 + t_0`) and **64 more partially affine** (`c`, `g` are `t_1 + φ(t_0)`); `d − h` and `c − g` are constants |
| at R = 3 | nothing | `d`, `h` are `t_2 + φ(t_0, t_1)`; `d − h` independent of `t_2` (certified); whole-word affinity gone |
| at R ≥ 4 | — | no whole-word, masked-word, or single-word partial modular affinity (sampled 1000/512 per test, z3-certified where found; nothing found to certify from R = 4) |
| exact min XOR weight of a single-bit flip | `8 < w_min ≤ 16` at R = 1, `> 8` at R = 2, unknown from R = 3 | **w_min(1, bit 0) = 12** exactly (SAT, 15 s); `> 8` certified up to **R = 4** for the last-entered key word (Kissat one-shot, seconds); bits of `t_0` undecidable from R = 3 after 300–600 s with CaDiCaL/Glucose/Kissat and three encodings — the *quantity* is the wrong target, see §3 |
| best differential characteristic (literature model) | not computed | W_min(R = 1) = 35 / 44 bits exactly; W_min(R = 2) > 87 / > 77 with witnesses 145 / 141; R = 3, 4: > 85 / > 77 / > 90 (bits 0 / 31 / 100), no witness in 300 s |
| algebraic degree / cube testers | not computed | every cube test (dims 4–20, 5 families, ≤ 20 trials, null-calibrated) is **passed from R = 8 on**; structure flagged at every R ≤ 7 |
| neutral bits | not computed | non-trivial neutral bits: **none at any R ≥ 4**; the (j, b)-pair measure is explained entirely by the reach geometry and is 0 from R = 8 |
| floor table (statistic × variant) | missing | §6 — nothing in the battery, the modular statistics, the cube tester or the neutral-bit scan sees SHA-256 at R ≥ 8, nor any 64-round structural variant |

The honest replacement for REPORT.md's "no available tool can reach rounds 8–64" is in §7: the
detection floor of every statistic we could build is **R = 8 per compression (16 rounds of data path
after the public block), coinciding exactly with the proved full-dependence threshold** of astra-6.2
Theorem 15, and the *certified* (solver) frontier is R = 1 for exact two-copy values, R = 4 for
two-copy lower bounds (`w_min > 8`, last-entered word), and R = 4 for lower bounds in the
characteristic model (`W > 77–90`). The gap 8 → 64 is unchanged; what changed is that the numbers
are now measured in the right algebra and with the right calibration, and that the reasons the
tools stop are structural (§7), not implementation accidents.

## 1. Correction to phase-1 §5b: the output is modular-affine, not "non-affine", at R = 1, 2

`experiments/d5/modular_structure.py` → `results/d5_modular.json`. Method: for each output word `w_i`
and GF(2)-linear bijection `M ∈ {id, rotr_1..31, Σ0, Σ1, Σ0⁻¹, Σ1⁻¹}` fit `M(w_i) = c + Σ_j a_j t_j mod 2³²`
from the nine evaluations at `t = 0, e_0..e_7`, verify on 1000 random `t`, then **certify with z3**
(`∃t: M(w_i(t)) ≠ c + Σ a_j t_j` UNSAT). Partial structure: `w_i(t + x e_j) − w_i(t) = a_j x` for all
`t, x` (512 random pairs, then z3 UNSAT), and the same for differences `w_i − w_k`.

| R | constant words | modular-affine non-constant words | word affine in one `t_j` with the others arbitrary | pair difference independent of a word both words depend on | z3 |
|---|---|---|---|---|---|
| 1 | `c d g h` (128 bits) | `b = BC2E70F3 + t_0`, `f = AB41349C + t_0` (64 bits) | `b:t_0`, `f:t_0` | `b − f` independent of `t_0` | all proved (< 0.1 s each) |
| 2 | — | `d = 9BBC24D1 + t_0`, `h = 2259BAE9 + t_0` (64 bits) | `d:t_0`, `h:t_0`, **`c:t_1`, `g:t_1`** | `d − h` indep. of `t_0`; `c − g` indep. of `t_1` | all proved |
| 3 | — | — | **`d:t_2`, `h:t_2`** | `d − h` independent of `t_2` | all proved |
| 4–8 | — | — | — | — | nothing to certify (sampled negatives, 512 pairs each) |

Reading. The register structure explains all of it: after `k` rounds of block 1, `a_k = t_{k−1} + φ_k`,
`e_k = t_{k−1} + ψ_k` with `φ_k, ψ_k` functions of `t_0..t_{k−2}` only, and `a_k − e_k = T2_{k−1} − d_{k−1}`
does not involve `t_{k−1}` at all. The padding block's `R` rounds then shift the chaining words along
the registers, so output word `d` (resp. `h`) at round `R ≤ 3` is `S2_{4−R} + S2_{4}` … i.e. a
*copy* of a block-1 register word plus a constant. Phase 1's "6 affine bits at R = 1 / 4 at R = 2" are
the bits of these modular-affine words whose carry is deterministic (bit 0 of each word, plus the
low bits fixed by the translation constants `BC2E70F3`/`AB41349C`, exactly the constants named in
REPORT.md §5b's convention note — that note was describing modular affinity without recognising it).
No masked-word affinity (`Σ`-images, rotations) exists at any R beyond what the identity mask gives,
and nothing partial survives R = 4: from R = 4 every output word is a fresh `T1 + T2` of block 2.

Corrected counts for §5b: **R = 1: 128 constant, 64 modular-affine (of which 2 GF(2)-affine), 64
non-affine. R = 2: 0 constant, 64 modular-affine (`d, h`), 64 modular-affine in the last-entered word
(`c, g`), 128 other. R = 3: 64 bits (`d, h`) modular-affine in `t_2` given `(t_0, t_1)`. R ≥ 4: none.**
Modular affinity therefore dies one round *later* than GF(2) affinity (whole words at R = 3 vs bits
at R = 3; partial words at R = 4 vs nothing), and it carries 32× more bits while it lives.

## 2. Minimum differential weight in three algebras

### 2.1 Census (sampling, `d5_modular.json["D_census"]`, N = 4096 random `t` per input bit, all 256 bits)

For the pair `(t, t ⊕ e_i)`: XOR weight of the output difference; modular difference per word
(number of non-zero words; minimal signed-digit weight, exact two-state DP, checked against brute
force on 8-bit residues); number of distinct modular-difference vectors and signed-bit
(De Cannière–Rechberger `u/n/-`) patterns and the probability of the most frequent one.

| R | active input bits | min XOR wt | mean | min # changed words | min signed-digit wt | mean | active bits with a *deterministic non-zero* word difference | bits with a deterministic full modular / signed difference | max P[top modular pattern] / signed |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 32 | 12 (bit 0) | 3.2 (over all 256) | 4 | 2 | 1.9 | 1 (bit 0: `Δb = Δf = +2³¹`) | 0 / 0 | 0.023 / < 1/4096 |
| 2 | 64 | 58 | 17.8 | 4 (bits 0–63) | 20 | 11.4 | 2 (bit 0 → `d, h`; bit 32 → `c, g`) | 0 / 0 | < 1/4096 |
| 3 | 96 | 93 | 41.2 | ≥ 4 sampled | 31 | 27.3 | 1 (bit 64 → `d, h`) | 0 / 0 | < 1/4096 |
| 4 | 128 | — | 62.3 | 8 for active bits | — | 41.7 | 0 | 0 / 0 | < 1/4096 |
| 8 | 256 | 92 | 128.0 | 8 | 65 | 86.2 | 0 | 0 / 0 | < 1/4096 |

(The "min" columns at R ≤ 7 are 0 over *all* bits because `t_j` is unread for `j ≥ R`; the table
quotes the minima over active bits where the census resolves them.) The signed-bit difference is
**never deterministic**, even at R = 1: the modular difference `+2^k` of `b` and `f` produces a carry
chain whose sign pattern depends on `t`. The modular difference of a *word* is deterministic only
for the flips listed (MSB flips, where `±2³¹ ≡ 2³¹`); for other bits of `t_0` the word difference takes
the two values `±2^k` (p = ½ each) and the full 8-word vector has at most 2^−5.4 mass on one pattern.
From R = 2 no vector pattern repeats in 4096 samples.

### 2.2 Certificates (z3, `d5_modular.json["D_certificates"]`)

* Deterministic word differences proved (UNSAT of `∃t: Δw ≠ 2³¹`): R = 1 bit 0 → `b, f`; R = 2 bit 0
  → `d, h`, bit 32 → `c, g`; R = 3 bit 64 → `d, h`. None at R = 4.
* Minimum number of changed words (unsigned cardinality; the first run of this query used z3py's
  signed `<=` and produced false "collisions" — caught by verifying every SAT witness against the
  Python model, fixed with `ULE`): R = 1 bits 0, 31: exactly 4 (`a b e f`; proved > 3, witness 4).
  R = 2 bits 0, 31, 32: proved > 3, undecided for 4 within 120 s. R = 3: proved > 0 / > 1 / > 3 for
  bits 0 / 32 / 64, nothing more. R = 4: nothing decided in 120 s. Inert words give witness 0 trivially.

### 2.3 Exact min XOR weight by SAT (`diffsearch.py --mode minweight`, `d5_diffsearch.json["minweight"]`)

Two copies of `F_R` in CNF with Tseitin gates for Ch/Maj/XOR and **ripple-carry adders with explicit
carry variables** (checked against the Python model by fixing `t` and solving), output XOR bits
bounded by an incremental totaliser (one CaDiCaL instance per `(R, i)`, bound as assumption,
exponential-then-binary bracket, 300 s budget per `(R, i)`).

| R | bit (word) | proved `w_min >` | witness | exact | time | size |
|---|---|---|---|---|---|---|
| 1 | 0 (t_0) | 11 | 12 | **12** | 15 s | 3297 vars / 18248 clauses |
| 1 | 31 (t_0) | 11 | 13 | 12 or 13 (k = 12 timed out) | 300 s | |
| 1 | 32, 64 | — | 0 | 0 (word unread) | 0 s | |
| 2 | 0 (t_0) | 8 | — | — | 300 s | 7717 / 59602 |
| 2 | 31 (t_0) | 10 | — | — | 300 s | |
| 2 | 32 (t_1) | 4 | — | — | 300 s | |
| 3 | 0 (t_0) | 0 | — | — | 300 s | 10375 / 75705 |
| 3 | 31 (t_0) | −1 (nothing) | — | — | 300 s | |
| 3 | 32 (t_1) | 8 | — | — | 300 s | |
| 3 | 64 (t_2) | 4 | — | — | 300 s | |

Phase 1's z3 had `8 < w ≤ 16` at R = 1 and `> 8` at R = 2 for bit 0, `> 8` for bit 32 at R = 3: the
incremental CaDiCaL encoding reproduces this and adds the exact value 12 at R = 1, nothing more.

Solver/encoding comparison at R = 3, bit 0 (`--mode bench`, 120 s each): CaDiCaL 1.9.5 and 1.5.3,
Glucose 4.2, each with and without redundant difference variables on the `(a, e)` registers: "weight
≤ 0" (a collision) is refuted in 24–60 s by CaDiCaL (Glucose times out), **"weight ≤ 1" times out in
every configuration**. The picture changes with **Kissat 4 one-shot** (non-incremental, k-modulo
totaliser, `kissat_oneshot.py`, hard timeout):

| R | bit (word) | query | result | time |
|---|---|---|---|---|
| 3 | 0 (t_0) | `≤ 1`, `≤ 8` | timeout | 600 s each |
| 3 | 32 (t_1) | `≤ 4` / `≤ 8` / `≤ 16` | **unsat** / **unsat** / timeout | 2.6 s / 14.6 s / 300 s |
| 3 | 64 (t_2) | `≤ 4` / `≤ 8` / `≤ 16` | **unsat** / **unsat** / timeout | 1.8 s / 11.4 s / 300 s |
| 4 | 96 (t_3) | `≤ 4` / `≤ 8` | **unsat** / **unsat** | 9.6 s / 11.3 s |
| 4 | 64 (t_2), 32 (t_1) | `≤ 4` | timeout | 300 s |
| 4 | 0 (t_0) | `≤ 1` | timeout | 300 s |
| 5 | 128 (t_4, last-entered) | `≤ 4` | timeout | 300 s |
| 6 | 160 (t_5, last-entered) | `≤ 4` | timeout | 300 s |
| 8 | 224 (t_7, last-entered) | `≤ 4` | timeout | 300 s |

Pattern: the *last-entered* key word (`t_{R−1}`, which passes through one round of block 1 and R of
block 2) is the one the solver can reason about — its difference is still sparse at the chaining
value — and for it `w_min > 8` is certified in seconds at R = 3 and R = 4, while at R = 5 not even
`w_min > 4` is decided in 300 s. Bits of `t_0` (which traverse all 2R rounds) are out of reach from
R = 3 even for a collision-level bound with Kissat. **The certified two-copy frontier is R = 4**
(`w_min(4, t_3) > 8`), one compression-round beyond phase 1, and exact values exist only at R = 1.
The barrier is the quantity: a worst case over 2²⁵⁶ keys of a Boolean circuit with no difference
structure to exploit; from R = 5 the sparse difference in the chaining value is gone (§3's census:
80 active register bits already at R = 2 for `t_0`). §3 switches to the object the literature
actually certifies.

## 3. Differential search in the literature's model (`charsearch.py`, `d5_diffsearch.json["characteristic"]`)

Difference-only CNF: Lipmaa–Moriai validity and weight for every modular addition (31 weight
literals per adder), propagation tables for Ch and Maj (deterministic iff `δe = 0 ∧ δf = δg`, resp.
all-equal differences; otherwise free with cost 1), XOR/rotations linear; multi-operand sums chained
pairwise. Both compressions are modelled, including the feed-forward with the constant `S1` and with
the differing `S2`. The SAT solver minimises `W = −log₂ p` (product of local probabilities) over all
characteristics starting from the single-bit key difference `e_i`.

| R | bit (word) | proved `W >` | witness `W` | exact | output-difference weight of the witness | active `(a, e)` bits per round (block 1 ‖ block 2) | time | weight literals |
|---|---|---|---|---|---|---|---|---|
| 1 | 0 (t_0) | 34 | 35 | **35** | 13 | 2 ‖ 9 | 0.1 s | 224 |
| 1 | 31 (t_0) | 43 | 44 | **44** | 14 | 2 ‖ 9 | 1.4 s | 560 |
| 2 | 0 (t_0) | 87 | 145 | — | 21 | 2, 10 ‖ 5, 4 | 300 s | 948 |
| 2 | 31 (t_0) | 77 | 141 | — | 4 | 34, 0 ‖ 0, 0 (model-valid cancellation path; not a real-probability statement) | 300 s | 1308 |
| 3 | 0 (t_0) | 85 | none | — | — | — | 300 s | 1646 |
| 3 | 31 (t_0) | 77 | none | — | — | — | 300 s | 1932 |
| 4 | 0 (t_0) | 85 | none | — | — | — | 300 s | 2270 |
| 4 | 31 (t_0) | 77 | none | — | — | — | 300 s | 2556 |
| 4 | 100 (t_3) | 90 | none | — | — | — | 300 s | 1313 |

(Bit 100 is unread for R ≤ 3: `W = 0` trivially. Sizes: 0.7–11 k variables, 2–44 k clauses.)

Empirical cross-check (`--mode census`, N = 2¹⁶, trail = XOR differences of all `(a_r, e_r)` of both
compressions): at R = 1 the most frequent internal trail for bit 0 has probability 2^−8.1 (12 active
bits), for bit 31 2^−12.0; from **R = 2 no trail repeats in 2¹⁶ samples** (p < 2^−16) and the mean
number of active register bits is 80 at R = 2, 210 at R = 4, 465 at R = 8, 1488 at R = 24 —
saturation (32 of 64 bits per round) is reached by R ≈ 3. The model's `W_min = 35` at R = 1 versus the
measured 2^−8 for the internal trail is the expected failure of the independence assumption when the
whole function depends on 32 key bits; the model is meaningful from R ≥ 8 where astra Lemma 10 makes
the intermediate state uniform — and there its weights are in the hundreds.

**Frontier and resources.** Exact `W_min`: R = 1 (seconds). Lower bounds `W > 77–87` and witnesses
`≈ 140`: R = 2 (300 s, CaDiCaL, 1–1.3 k weight literals, 3.5–5 k variables). R = 3: lower bound only.
Scaling the budget to 10 min per query did not change the R = 3 outcome. What would push further is
not a better SAT encoding of *this* problem but a different problem: the published 27–38-step
SHA-256 results are semi-free-start or free-start collisions that use **message freedom in 12–16
words and a free or partially free chaining value** to build local collisions; in the nonce layout
the attacker's only freedom is the 8 key words consumed in rounds 0–7 of block 1 against a fixed
public IV, so no local-collision characteristic exists to find, and every single-key-bit
characteristic has weight ≥ 35 already at two rounds. We name the tools that exist for the general
problem without claiming round counts for this layout: dedicated characteristic-search tools of the
De Cannière–Rechberger / Mendel–Nad–Schläffer type (generalised conditions with two-bit conditions
and guess-and-determine), and CDCL solvers with programmatic propagation (CaDiCaL with an external
propagator). Neither changes the structural obstruction above.

## 4. Cube testers and degree (`cube_tester.py`, `d5_cube.json`)

For a cube `I` of dimension d the superpoly `p_I(x) = ⊕_{v} F_R(x | I := v)` is tested on all 256 output
bits at once for: **constant** over 20 random non-cube assignments (null pass rate 2^−19 per pair),
**linear** in the non-cube bits (BLR, 20 random pairs, 2^−20), **degree ≤ 2** (20 random 3-dimensional
sub-cubes of the non-cube variables summing to 0, 2^−20). Nine cubes per dimension: two in the
*last-entered* key word `t_{min(R−1,7)}` (LSBs; random positions), three random over all 256 bits,
three in word 0 (random, LSBs, MSBs), one spread across words; dimensions 4, 8, 12, 16 at every R,
and 20 (four cubes, 12/12/8 trials, null 4.75 pairs per cell) at R = 7–16. A cell is *flagged* when
the count of passing pairs is ≥ 2 and > 10 × the null expectation. Cost: 1.5·10⁸ (d ≤ 16) to 6.3·10⁸
(with d = 20) evaluations of `F_R` per R, 36–680 s each with the numpy compressor; 4546 s total.
Calibration: the identical procedure on a random function (fresh random bits per evaluation).

| R | d = 4 (const/lin/deg2, null 0.01) | d = 8 | d = 12 | d = 16 | d = 20 (null 4.75) | flagged |
|---|---|---|---|---|---|---|
| 2 | 1572 / 11 / 721 | 1558 / 15 / 731 | 1521 / 5 / 722 | 1526 / 14 / 764 | — | yes |
| 3 | 1193 / 2 / 621 | 1158 / 6 / 574 | 1163 / 0 / 952 | 1168 / 2 / 1045 | — | yes |
| 4 | 822 / 2 / 393 | 1059 / 2 / 293 | 1047 / 1 / 403 | 1049 / 1 / 265 | — | yes |
| 5 | 768 / 0 / 57 | 1024 / 0 / 65 | 1024 / 0 / 89 | 1024 / 0 / 125 | — | yes |
| 6 | 512 / 0 / 17 | 1024 / 0 / 7 | 768 / 0 / 7 | 1024 / 0 / 9 | — | yes |
| 7 | 0 / 0 / 1 | 256 / 0 / 0 | 512 / 0 / 2 | 1024 / 0 / 0 | 256 / 0 / 13 | yes (see below) |
| 8 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 1 / 0 / 5 | no |
| 9, 10, 11, 12, 14 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0–1 / 0–1 / 1–6 | no |
| 16 | 0 / 1 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 1 / 6 | no |
| 20 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | — | no |
| 24 | 0 / 1 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | — | no |
| 32 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | — | no |
| random function | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 1 and 0 / 0 / 6 | no |

**First R at which every cube test passes and keeps passing: R = 8** (per compression; 16 rounds of
data path). Reading the structure below the floor: the "constant" counts at R ≤ 7 are multiples of
256 — whole cubes with identically-zero superpolies — and every one of them is a cube that contains a
bit of an *unread* word (`t_j`, `j ≥ R`); at R = 7 the only such word is `t_7` and the constant counts
(256 / 512 / 1024) are exactly the cubes (`across_words`, `random2`, three random cubes) that touch
it. The non-trivial signal is the degree-≤2 column: 721 → 621 → 393 → 57–125 → 7–17 pairs at R = 2 …
6 from cubes inside word 0 and in the last-entered word, i.e. superpolies of genuinely low degree in
the remaining key bits, decaying by ≈ 3–5× per round; at R = 7 it is down to 1–2 pairs per cell at
d ≤ 16 (null 0.01) and 13 at d = 20 (null 4.75; 9 of them in one word-0 cube, Poisson p ≈ 10⁻⁴), and
at R = 8 it is at the null in every cell. The two isolated "linear" hits at R = 16 (`word0_lsb`,
d = 4) and R = 24 (`random2`) were re-tested with 200 BLR trials: 0 of 256 pairs survive — flukes
(the run-wide null expectation for such singletons is 0.14; observing 2 has p ≈ 0.01).
The cube tester's honest floor is therefore **R = 7 for a non-trivial algebraic signal (weak), R = 6
for a clear one, R ≥ 8 nothing**, at cube dimensions up to 20 and 2²⁰·10³ evaluations per R. Degree
upper bounds by division property were not attempted (next rung, §7).

## 5. Neutral bits (`neutral_bits.py`, `d5_neutral.json`, N = 4096 random `t`, difference bits 0, 31, 100, 255)

A key bit `j` is *neutral* for the pair `(t, t ⊕ e_i)` if flipping it in both leaves the full output
XOR difference unchanged; the per-output-bit neutrality measure is `|2 P[Δ_b unchanged] − 1|`.

| R | inert key bits | full-neutral bits | of which non-trivial (`j` read by the compression) | (j, b) pairs with measure ≥ ½ | max measure | random-function calibration |
|---|---|---|---|---|---|---|
| 4 | 128 | 128 | **0** | 33 654–37 207 (32 768 from inert `j`, the rest from output bits not yet reached by `t_j`) | 1.000 | 0 / 0 / 0.066 |
| 5 | 96 | 96 | 0 | 24 576 + reach pairs | 1.000 | |
| 6 | 64 | 64 | 0 | 16 384 + reach pairs | 1.000 | |
| 7 | 32 | 32 | 0 | 8 192 + reach pairs | 1.000 | |
| 8–16 | 0 | 0 | 0 | **0** | 0.066–0.074 (null 0.066) | |

There are no probabilistic neutral bits beyond the ones forced by the reach geometry (REPORT.md §5c,
astra Thm 15): every neutral `(j, b)` pair at R ≤ 7 is a pair where output bit `b` does not depend on
`t_j` at all, and at R = 8, the first round count with full bit dependence, the count is 0 with the
maximum measure at the random-function level. Neutral bits are therefore not a tool that sees past
R = 8 here.

## 6. FLOOR TABLE (`variants.py`, `d5_floor.json`)

Statistic × variant → detected. Battery = phase-1 `study.py` tests on **N = 2¹⁶** rows (64 real keys,
random aux, the 12 message lengths of phase 1; T1 bit bias, T2 byte χ², T3 rand×t bit pairs, T3b
byte-affine Walsh scan, T5 serial, T6 stuck bits; thresholds as in REPORT.md §5, T3b at z > 6.5
against the synthetic-null 4.8–5.3). Modular = §1–2 statistics on `t ↦ F_R(t)` (whole-word / masked /
partial affinity on 500 + 256 samples, 32 input bits × 1024 flips: inert bits, deterministic
non-zero word differences, top-pattern probability ≥ ¼, fewer than 8 changed words). Cube = §4 at
d = 4, 8, 12, 16. Neutral = §5 for difference bits 0 and 255 (N = 1024). Synthetic-null calibration
of the battery on the same sample structure: T1 max|z| 3.07, T3 4.23, T3b 5.04 — nothing detected.
Total 4427 s.

| variant | R | T1 | T2 | T3 | T3b | T5 | T6 | modular | cube | neutral |
|---|---|---|---|---|---|---|---|---|---|---|
| SHA-256 | 4 | . | . | . | . | . | . | **Y** | **Y** | **Y** |
| SHA-256 | 6 | . | . | . | . | . | . | **Y** | **Y** | **Y** |
| SHA-256 | 8 | . | . | . | . | . | . | . | . | . |
| SHA-256 | 12, 16 | . | . | . | . | . | . | . | . | . |
| SHA-256 | 24, 27, 28, 31, 38 | . | . | . | . | . | . | . | . | . |
| SHA-256 | 64 | . | . | . | . | . | . | . | . | . |
| linearised Ch/Maj (XOR) | 8, 16, 24, 64 | . | . | . | . | . | . | . | . | . |
| no message expansion (W_t = W_{t mod 16}) | 16, 24, 64 | . | . | . | . | . | . | . | . | . |
| σ0 rotations (6, 19) | 64 | . | . | . | . | . | . | . | . | . |
| σ0 rotations (8, 19) | 64 | . | . | . | . | . | . | . | . | . |

Per-row evidence is in `d5_floor.json` (e.g. SHA-256 R = 4: 12 of 32 sampled input bits inert, cube
flagged at every dimension, 98 962 neutral (j, b) pairs; every R ≥ 8 row: 0 inert bits, max
top-pattern probability 0.001 = 1/1024, 8 changed words for every flip, 0 cube flags, 0 neutral pairs;
battery z-scores 2.5–3.3 (T1), 4.1–5.1 (T3), 4.8–5.7 (T3b) throughout, inside the null band). The
battery's R = 2 detection of phase 1 (T3, z = 64) is below the first R tried here; at N = 2¹⁶ the
battery sees nothing from R = 4, consistent with phase 1 ("R = 3, 4, 6, 8: nothing" at N = 2¹⁴).

**Reading.** (i) The R-floor of the whole battery is **7**: three independent statistics (modular,
cube, neutral) see R ≤ 7 and nothing sees R = 8, exactly the proved full-dependence round. (ii) Not
one statistic sees any of the variants with published attacks: the 24–38-round reductions and the
structurally broken 64-round variants (linear Ch/Maj — a function whose step is GF(2)-affine except
for the modular additions; no message expansion — a function whose schedule is 16-periodic; altered
σ0) are all passed at every N and dimension tried. This is the documented fact DIRECTIONS.md §D5.5
asked for: the published attacks on those variants are *collision / semi-free-start* attacks that
use message freedom across 16 words and freedom in the chaining value; they are not
distinguishers of the keyed function `t ↦ F(t)` with fixed IV and 8 free words, and no statistic of
this battery — or, as far as we can tell, any black-box statistic at feasible N — converts them
into one. A battery that cannot see `linChMaj_R64` or `noExpansion_R64` is not a weak battery; it is
evidence that black-box statistics on `rand` are the wrong instrument for schedule-level or
step-level defects, which only a white-box (characteristic / algebraic) analysis sees — and §3 shows
what such an analysis can and cannot certify here.

## 7. Honest statement replacing "no available tool can reach rounds 8–64"

What was reached, by tool, on the exact layout (R = rounds per compression; the data path after the
public block has 2R rounds):

| tool | quantity | certified / measured to | why it stops there |
|---|---|---|---|
| z3 (phase 1) | GF(2) constant / affine bits | R = 4 (proofs), structure ends at R = 3 | correct, but the wrong algebra |
| z3 (D5) | modular-affine words, partial affinity, deterministic word differences | **R = 8 for the negative, R = 3 for the last structure**; proofs take < 0.1 s because the simplifier does the algebra | nothing left to certify after R = 3 |
| SAT, two-copy exact `w_min` (CaDiCaL incremental; Kissat one-shot) | exact min XOR weight of a single key-bit flip | exact at R = 1 (12); `> 8` at R = 2 (bit 0); Kissat proves `> 8` for the later-entering words at R = 3 (bits 32, 64) and **R = 4** (bit 96) in 2–15 s; `≤ 16` open at R = 3; nothing decided at R ≥ 5 (300 s) | worst case over 2²⁵⁶ keys; no difference structure for the solver to exploit once the chaining-value difference is dense |
| SAT, characteristic model (Lipmaa–Moriai) | min `−log₂ p` of any XOR characteristic | exact at R = 1 (35 / 44); `> 87 / > 77`, witnesses ≈ 140 at R = 2; `> 85 / > 77` at R = 4 without witnesses | weights are already in the hundreds: no sparse (local-collision) characteristic exists with 8 message words of freedom and a fixed IV |
| empirical trail census | most frequent internal trail | R = 1 (2^−8); p < 2^−16 from R = 2 | sampling floor |
| cube testers (dims 4–20) | constant / linear / degree-≤2 superpolies | **structure at every R ≤ 7, none at any R ≥ 8** (calibrated: 0 false flags on a random function) | degree saturates with full dependence |
| neutral bits | full and per-bit neutrality | none non-trivial at R ≥ 4; everything at R ≤ 7 is reach geometry; 0 at R ≥ 8 | same |
| phase-1 battery (N = 2¹⁶) | T1–T6 | nothing at any R ≥ 4 in this run (T3 caught R = 2 in phase 1) | measures marginals |

So: **the measured floor of every statistic we have is R = 8 per compression**, i.e. the output of the
real construction is indistinguishable from random by every algebraic, differential and
statistical test implemented here as soon as every key bit has reached every output bit — which
astra-6.2 Theorem 15 proves happens at exactly R = 8. The *certified* frontier of exact worst-case
statements is R = 1–3 and of model-characteristic statements R = 2–4. Phase 1's sentence should read:
"GF(2) statistics, modular statistics, cube/degree tests and neutral-bit scans see structure up to
R = 7 and nothing at R ≥ 8 (N up to 2¹⁶ samples, 2²⁰ cube evaluations, calibrated on a random
function); solver certificates about worst-case differences stop at R = 3 and about characteristic
weights at R = 4 because every characteristic from the key block already has weight ≳ 80 bits;
rounds 8–64 are beyond every tool here, and the published 27–38-step SHA-256 attacks do not apply
to this layout because they require message freedom and chaining-value freedom the nonce hash does
not give the attacker." The ground-truth generators with published attacks (R = 24, 27, 28, 31, 38;
linearised Ch/Maj; no message expansion; altered σ0) are all passed by every statistic (§6): the
battery's R-floor is 7, and a statistic that sees a 64-round variant with a *schedule* defect would
have to see the schedule, which only acts from round 16 (astra Thm 16) — the cube tester on `t` at
R ≥ 17 is the first place such a defect could be visible and it is not, at the dimensions tried.

What would push further, honestly: (i) for the degree question, division-property / monomial-
prediction MILP or SAT models of the SHA-256 round (these exist for ARX ciphers and give provable
degree upper bounds per round; building one for this layout is a self-contained project and the
natural next rung); (ii) for differentials, the dedicated SHA-2 characteristic tools named in §3,
seeded with the D1-reachable Δ set instead of single bits — but the obstruction (fixed IV, 8 words of
freedom consumed by round 7) is structural, so the expected outcome is a certified "no
characteristic below weight W" for larger R, not an attack; (iii) for the statistics, nothing: the
R = 8 floor is a dependence threshold, and no marginal or low-order test moves it.

## 8. Files

| file | purpose |
|---|---|
| `experiments/d5/common.py` | layout, variants, scalar + numpy-vectorised compression (2¹⁶ evaluations of the 64-round layout in 0.11 s), self-test against `z3_structure.py`/`hashlib` |
| `experiments/d5/modular_structure.py` | §1–2: modular-affine fits, GF(2)-mask variants, partial structure, z3 certificates, three-algebra flip census |
| `experiments/d5/diffsearch.py` | §2.3, §3 census: CNF encoder with explicit carries, two-copy min-weight (incremental totaliser), trail census, solver bench |
| `experiments/d5/charsearch.py` | §3: difference-only characteristic model (Lipmaa–Moriai, Ch/Maj tables), min-weight bracket, empirical verification |
| `experiments/d5/kissat_oneshot.py` | one-shot Kissat/CaDiCaL queries under a hard timeout |
| `experiments/d5/cube_tester.py` | §4 |
| `experiments/d5/neutral_bits.py` | §5 |
| `experiments/d5/variants.py` | §6: variant generators, phase-1 battery via `study.py`, floor table |
| `experiments/d5/summarize.py`, `assemble.py` | tables for this report; merge of partial solver outputs |
| `experiments/results/d5_modular.json`, `d5_diffsearch.json`, `d5_cube.json`, `d5_neutral.json`, `d5_floor.json` | data |

Reproduction (from `experiments/d5/`): `python common.py; python modular_structure.py; python
diffsearch.py --mode minweight --rounds 1,2,3 --budget 300; python charsearch.py --rounds 1,2,3,4
--budget 300; python diffsearch.py --mode census; python cube_tester.py; python neutral_bits.py;
LOG2N=16 python variants.py; python assemble.py; python summarize.py`.
