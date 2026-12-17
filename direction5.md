# Research direction 5: persistence and computational relevance — the exact transfer theory

Date: 2026-12-17. Follows phases 1–6 (`REPORT.md` §§1–37, §38 in preparation). Same working hypothesis
as `desc.md`. Sessions: `gpt-6.3-astra` under the `codex` skill, pure-mathematics briefs framed as
"check or refute these claims", no reductions to be run; coordinator material in
`archive/session-repos/_coordination-phase7/`.

## 0. The two words, made precise

Phases 1–5 measured *structure* of the compression on the oracle observer's data (`rand`, state
words); phase 6 asked which of it is *discoverable through the attacker's observable*. Neither phase
defined the two properties the working hypothesis needs. This direction defines them and proves the
transfer theorems between them.

**Persistence.** A relation class `𝒞` on (input pair, output pair) of the keyed map — XOR-offsets
of fixed weight, constant modular offsets, biased parities, affine relations among several outputs.
For `r` rounds the map is `𝒦_r`. A relation `ρ ∈ 𝒞` is **deterministically r-persistent** if it holds
for every state at `r` rounds, **statistically persistent** with decay law `p_r` if it holds with
probability `p_r` (the random-function value is the baseline). Phase 4–5 found: deterministic
structure through 3 active rounds, measurable to 7, nothing from 8. Claim P1 below turns the first
half into a theorem.

**Computational relevance.** The observer has `N` public transcripts `(R_i, s_i, e_i)` on labeled
edges, `s_i = k_i + e_i·x`, `R_i = k_i·G`, with `k_i = 𝒦(x ⊕ h_i, P, m_i)` deterministic. A persistent
relation is **(N, T)-relevant** if an algorithm using it outputs `x` with constant probability in
time `T ≤ 2¹²⁸` from `N` transcripts. Claims CR1–CR3 compute, for each relation class, the smallest
`N` at which it becomes relevant and the classes for which no relevance route exists.

## 1. Claims

**CR1 (the lens is complete — the handle-collapse theorem).** With `k_i = s_i − e_i·x`, every
public point is `R_i = s_i·G − e_i·P`. Hence every element a straight-line group program can build
from `(G, P, R_1..R_N)` is a known affine combination of `G` and `P` alone: *the group layer of `N`
transcripts is equivalent to the single element `P`*. Every equality test the program makes is
therefore an affine condition `A + B·x ≡ 0` with `A, B` public; a true test with `B ≠ 0` *is* the
candidate `x = −A/B` (one division), and every candidate the programme's lens produces — reuse,
group-difference, structured relations, PR-c — is of this form. Consequences: (a) under the random
model a program with `q` tests and `q_g` explicit guesses succeeds with probability `≤ (q + q_g)/n`;
(b) in the real model success occurs exactly for keys `x` in the union over tested forms `F` of the
"weak-key sets" `W_F = {x : Σ a_i 𝒦_i(x) + b·x + c ≡ 0}`, i.e. *iff a group-visible affine relation
among the nonces and the key holds at the key* — no relation outside the affine forms can be used
generically; (c) any widening of the lens must come from the encoding of group elements (non-generic).
This closes `direction4.md` §6 item 3 (the converse) and makes §1's table exact for `N` signatures.
Lean target: `Neo/GenericLens.lean`.

**CR2 (the carry-sign bridge and the density floors, exact).** A GF(2)-affine relation
`rand' = rand ⊕ δ`, `wt δ = w`, is an integer identity `rand' − rand ≡ Σ_{b∈supp δ} ε_b 2^b` with sign
bits from the bits of `rand`: support exactly `2^w`, all sign patterns equiprobable; the `mod n` fold
adds a factor `≤ 3` at probability `≤ 2φ` (`φ = (2²⁵⁶ − n)/2²⁵⁶ ≈ 2⁻¹²⁷`); the even-`y` normalisation
turns a planted `(α, β)` into one of four sign variants `(±α, ±β)`, so the scan set is closed under
`α ↦ −α, β ↦ −β` and each correct scan sees the family split into two classes — which is why the
planted classes at `N = 1000` give `996` repeats at support 1 (two scans × (500 − 2)). The repeat
law for `M` edges with a relation of support `S` on a fraction `ρ`: expected repeats per scan
`≈ (Mρ/2) − S·(1 − e^{−Mρ/(2S)})`; hence **a weight-`w` GF(2) relation persisting at all rounds is
relevant iff `M ≳ 2^{(w+3)/2}/ρ`** (numbers: `w = 12 → 30`, `w = 16 → 2.5`, `w = 20 → 0.5`, the
measured 33 / 2 / 0). Parseval: a biased parity (Walsh coefficient `ε`) raises the value-repeat
probability by the relative excess `ε²` only, so at `u = 256` no biased-parity structure is visible
through repeats below `M ~ 2¹²⁸/ε` — the battery's statistics and the lens's statistic are
different coordinates of one spectrum (a bent-function half-set doubles the repeat probability with
every parity bias `≤ 2^{−u/2}`). Lean target: `Neo/CarryBridge.lean` (support law), the rest paper.

**CR3 (distributional relevance — parity leakage).** The second channel is the signature equation
itself: a relation on the *bits* of `k_i` becomes a constraint on `x` through `k_i = s_i − e_i·x`.
For parity leakage `⟨m_i, bits(k_i)⟩ = b_i` with frequency `1/2 + ε`: the information bound is
`N ≥ log₂ n / (1 − h₂(1/2+ε)) ≈ 88.7/ε²` for `n ≈ 2²⁵⁶`; deterministic leakage (`ε = 1/2`) determines
`x` uniquely from `N ≥ 256 + λ` equations; the classical lattice route needs *smallness* (known
bits), not parities — a parity constraint is not a norm bound — so for multi-bit masks the
computational problem ("parity-HNP") is open; the single-bit baselines (known MSBs: lattice; MSB
non-uniformity: Bleichenbacher-type amplification) are stated with their sample complexities. The
one proved distributional deviation of the construction — the `mod n` reduction bias, MSB bias
exactly `2⁻¹²⁷` — is plugged into each threshold: relevant only at `N ≥ 2^{c·127}`. Deliverable: the
**relevance map** (deviation type × detection `N` × relevance `N`), the open-problem statement, and
Lean-ready statements of the information bound.

**P1 (certain persistence is bounded by one round — a theorem, not a measurement).**
Component classifications for all-states (probability-1, "certain") offset propagation, XOR picture:
`ΔCh` certain iff `δe = 0 ∧ δf = δg` (value `δf`); `ΔMaj` certain iff `δa = δb = δc` (value `δa`);
`Δ(x ⊞ y) = δx ⊕ δy` for all `x, y` iff every nonzero offset is the top bit, `δx, δy ∈ {0, 2^{u−1}}`
(two top flips cancel — they change the integer by `±2^{u−1}`); `Σ₀, Σ₁` are GF(2)-linear but `Σ₁(2³¹)` is the
three-bit pattern `2²⁵ ⊕ 2²⁰ ⊕ 2⁶`, so the top-bit class is not closed under them. Hence one round carries an
XOR offset with certainty iff `δa = δb = δc = δe = 0`, `δf = δg ∈ {0, T}`, `δd, δh, δw ∈ {0, T}`; the output
is `(δT₁, 0, 0, 0, δd ⊕ δT₁, 0, δf, δf)`, and that output is a certain input for a second round only if it is
zero. In the additive picture (`x' = x + Δx`) addition is always certain but the selectors and rotations are not
additive: certain iff `Δa = Δb = Δc = Δe = Δf = Δg = 0`, output `(ΔT₁, 0, 0, 0, Δd + ΔT₁, 0, 0, 0)`, and again
the only two-round certain pattern is the merge. *The certain-offset dynamics has no non-trivial orbit of length
two: the one-round exit law (words `a` and `e` move by the word offset — the a–e law of `Neo/LastWord.lean`) and
the merge (identical outputs) are the only all-states phenomena; every other offset is state-dependent from its
first round.* (The coordinator's first draft claimed a three-round lifetime on a false addition anchor —
`δx = 0 ∨ δy = 0`; the exhaustive check at `u = 3, 4` refuted it; `CORRECTIONS.md`.) This is the theorem behind
"deterministic structure lives in the first round(s)"; the measured "exact laws through 3 active rounds" (REPORT
§22, §32) are exact *distributions* (sign-bit laws), not state-independent offsets. Lean target: the component
classifications over `BitVec u` in `Neo/DeterministicPaths.lean`.

## 2. Sessions (parallel, one claim each, "check or refute")

| brief | model | claim | deliverables | search |
|---|---|---|---|---|
| `pr-lens` | astra/high | CR1 | `THEORY.md`, `checks.py` (p = 5, 7 exhaustive over forms), `STATEMENT.md` | no |
| `pr-bridge` | astra/high | CR2 | `THEORY.md`, `checks.py` (toy prime, repeat law), `STATEMENT.md` | no |
| `pr-leakage` | astra/high | CR3 | `THEORY.md`, `checks.py` (small-p counts), `OPEN_PROBLEM.md`, `STATEMENT.md` | author names only |
| `pr-persist` | astra/high | P1 | `THEORY.md`, `checks.py` (u = 3, 4 exhaustive per component, sampled round level), `STATEMENT.md` | no |
| `pr-litmap` | astra/medium | positioning | `LITERATURE_MAP.md`, `refs.bib` (verified / unverified labels) | author names only |

Coordinator: `Neo/GenericLens.lean` (CR1), `Neo/DeterministicPaths.lean` (P1), REPORT §38 (phase 6
tables, completed from the finished collision and structural-floor runs) and §39 (this phase),
archive. The empirical half of phase 6 that did not finish before the previous session ended
(the reduced ladder and the real `R = 64` rows of `i1_persistence.py`) is rerun in tmux.

## 3. Counts as a finding

A refutation of any claim (recorded in `CORRECTIONS.md` with the corrected statement); a relation
type outside CR1's affine forms that is verifiable from public data (would widen the lens); a
polynomial-time route for parity leakage with `ε = o(1)` (would make every biased-parity statistic
of phases 1–5 relevant); a certain offset pattern with a two-round non-merged orbit (would contradict P1).

## 4. Escalation ladder

Definitions → CR1 (completeness) → CR2 (support law, repeat law) → CR3 (information bound, lattice
obstruction, open problem) → P1 (deterministic bound) → Lean → the reduction statement: *key
recovery from N transcripts ⇐ a group-visible affine relation of density ≥ ρ with support ≤ N²ρ²/c
(CR1 + CR2), or a bit-level deviation of size ε ≥ √(88.7/N) with a parity-HNP solver (CR3); every
other persistent structure is irrelevant by CR1; all-states-certain structure is bounded by one round
by P1; so relevance at 64 rounds requires a probabilistic path of probability ≥ 2^{−o(…)}, which
phases 2–3 bounded at 2⁻⁹² for the best steered family at R = 8.*
