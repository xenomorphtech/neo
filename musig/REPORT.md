# MuSig2 under a known offset between its two nonces (E1, MuSig2 rung)

Date: 2026-12-16. Direction E1 of `direction1.md` (MuSig2 bullet, Task 0). Code in `musig/`, data in
`musig/results/`, Lean in `Neo/MuSigDelta.lean`, `Neo/MuSigReduction.lean`. Python
`/home/sdancer/neo/.venv/bin/python`. Codex sessions archived under `archive/session-repos/e1-musig-*`.

## 0. Summary

| question | answer |
|---|---|
| does a predictable modular offset `k₂ − k₁ = Δ` between the two nonces of one BIP-327 NonceGen break MuSig2? | **yes, conditionally**: on a session where the adversary *sees* `R₂ − R₁ = Δ·G`, the share `(σ·s − bΔ)/(1+b) = k₁ + (σe/(1+b))·a·d` is a one-nonce Schnorr share whose nonce point `R₁` does not depend on `b` — the concurrent-session construction that the second nonce exists to defeat applies verbatim (`Neo/MuSigDelta.collapse`) |
| demonstrated? | **forgery end to end** on genuine BIP-327 shares at reduced rounds: R = 5 (Δ deterministic, 16/16 sessions linked) and R = 6 (p ≈ 2⁻⁹, 6824 sessions → 16 linked); the forged signature verifies under the aggregate key (`musig/attack.py`) |
| key recovery? | **no**: the linked-session data is consistent with every `d` (one `k₁` per session for each candidate); the construction yields unauthorised signatures, not the key (`fiber`). A single *secnonce reuse* becomes key-determining under Δ (`reuse_unique`) |
| is Δ predictable at full rounds? | **not found**: deterministic regime ends at R = 5; top-1 offset mass ≈ 2⁻⁹ at R = 6, < 2⁻²² at R ≥ 7 (2²² states); Rényi-2 > 57 bits at R = 7 (2³⁰ states, zero colliding pairs), > 53 at R = 8, 9 (2²⁸); the white-box path model crosses 2⁻²⁰ at R = 6 and 2⁻¹²⁸ at R = 8 (heuristic, off by ≈ 23 bits at R = 6) |
| only exact offsets? | **proved**: an offset known only up to a set does not remove the `b`-dependence of the unknown part (`partial_offset_no_collapse`); the adversary is confined to offsets it can identify by a point comparison, so the top-`q` mass over `q` tested candidates is the complete measure (`musig/floors.py`) |
| formal reduction | `Neo/MuSigReduction.instantiation`: `Pr[forgery] ≤ ε_AGM + n·q·(2⁻²⁵⁶ + ε)/ℓ` from the two-query related-block PRF assumption (explicit loss), AGM bound taken as hypothesis |
| FROST / other BIP-327 modes | same structure: FROST (BIP-445) `z = d + ρe + cs` collapses identically (`collapse_frost`); its floor sits one round later (index byte in W₅). DeterministicSign keeps the one-bit pair at W₁₀: deterministic regime to **R = 11** (measured p = 1), p ≈ 2⁻⁸ at R = 12. CounterNonceGen is NonceGen's layout unchanged |

## 1. Layout (Task 0, exact)

`experiments/e1/layouts.py` (both official NonceGen vectors match). `musig/bip327.py` reimplements every
BIP-327 algorithm with one hash substitution point and passes **all 76 official test-vector cases** at
SHA-256 (`musig/vectors.py`: key_sort, key_agg, nonce_gen, nonce_agg, sign_verify, tweak, sig_agg with
BIP-340 verify, det_sign).

| derivation | hash input after the tag | index byte | enters at round | deterministic-offset regime |
|---|---|---|---|---|
| NonceGen, standard call (pk33, aggpk32, m32, no extra_in) | 145 B | block 3, byte 16 → **W₄ bit 24** | 4 | R ≤ 5 |
| FROST (BIP-445), sid‖pubshare33‖tpk32‖m32 | — | block 3, byte 21 → **W₅ bit 16** (spec text only, no vector check) | 5 | R ≤ 6 |
| DeterministicSign (sk'‖aggothernonce66‖aggpk32‖len‖m32) | 171 B | block 3, byte 42 → **W₁₀ bit 8** (exact, `det_collapse.py`) | 10 | R ≤ 11 |
| CounterNonceGen | NonceGen's | W₄ bit 24 | 4 | R ≤ 5 |

Block 1 carries the 32-byte secret (`rand` or `sk'`), so the chaining value entering the last block is a
bijection image of a uniform secret; by the same argument the *public* words (message, `extra_in`,
`aggothernonce`, `aggpk`) do not change the offset distribution over uniform secrets — measured below as
agreement between the uniform-state single-compression model and the genuine three-block iteration.

Scalar candidates. A word-wise modular offset δ ∈ (Z/2³²)⁸ does not fix the integer difference of the two
256-bit outputs: each non-zero word either wrapped or not, so up to 2⁸ integer differences (and scalar
offsets mod n) are consistent with δ; the adversary tests them all (`delta_pair.scalar_candidates`). The
first draft allowed only a whole-integer wrap — corrected by the theory session
(`archive/session-repos/e1-musig-theory`, Lemma 10).

## 2. The collapse and its limits (`Neo/MuSigDelta.lean`, builds; standard axioms only)

BIP-327 `Sign`: `s = k₁' + b·k₂' + e·a·d`, `(k₁', k₂') = σ(k₁, k₂)`, `σ` the public parity of the final
nonce, `d = g·gacc·x`.

* `collapse`: `k₂ = k₁ + Δ`, `b ≠ −1` ⇒ `(σ·s − bΔ)/(1+b) = k₁ + (σe/(1+b))·a·d`. The unknown scalar
  carries only `1 + b`; the point `R₁` of the unknown is `b`-independent. Only the challenge `c̃ = σe/(1+b)`
  varies with `b`, and the adversary samples it by choosing its own nonce — exactly InsecureMuSig.
* `direction_indep`: without the relation, the unknown part of every cross-session combination is
  `Σ αⱼ(k₁ⱼ + bⱼk₂ⱼ)`; `(1, b)`, `(1, b')` are independent for `b ≠ b'`, so no `b`-independent target
  exists — the published defence (MuSig2 paper §2.1, checked against the paper text).
* `partial_offset_no_collapse`: an offset known only up to a set leaves the unknown part
  `(1+b)k₁ + bδ` with coefficient vector `(1+b, b)` — the same independence; nothing collapses.
* `fiber`, `fiber_injective`: for one collapsed share the compatible `(k₁, d)` are exactly
  `(s̃ − c̃ad, d)` — one `k₁` per candidate `d`; consistent with every `d`, so **no key recovery**.
* `reuse_underdetermined` / `reuse_unique`: the same `(k₁, k₂)` in two sessions: `|F|` solutions for
  `(k₁, k₂, d)` without Δ (every `d` possible), a unique `(k₁, d)` with Δ when
  `a·((1+b₂)c₁ − (1+b₁)c₂) ≠ 0`. The BIP's "never run Sign twice with the same secnonce" becomes
  strictly stronger advice under Δ.
* `collapse_frost`: FROST's `z = d + ρe + cs` with `e = d + Δ` collapses identically.

## 3. Measured floors — the complete attacker measure (`musig/floors.py` → `results/floors.json`)

The adversary tests `q` precomputed offsets per session (one point comparison each). Relevant quantity:
the mass of the `q` most likely offsets, and what no sample can show directly — the collision probability
`P₂ = Σₓ pₓ²`, which bounds every `q`: `mass_q ≤ √(q·P₂)` (Cauchy–Schwarz). Secret uniform; model =
single compression from a uniform last-block state (checked against the full iteration at R = 6).

NonceGen position (W₄ bit 24), `H₂ = −log₂ P₂`:

| R | top-1 (2²² states) | top-`q` mass (2²² states) |
|---|---|---|
| 5 | 1 (deterministic: `+2²⁴` in words a, e) | 1 |
| 6 | 2.3·10⁻³ | top-32 = 6.9·10⁻² (≈ q·2⁻⁹; many near-equal patterns; H₂ = 11.2) |
| 7, 8, 9, 10, 12, 16 | < 2⁻²² (no repeat) | q/2²² for every observable q; Rényi-2 table below |

Reading. At R = 6 the per-session success of an adversary testing `q` candidates is ≈ `q·2⁻⁹` up to
`q ≈ 32` (then it saturates towards the total mass); from R = 7 on no pattern repeats in 2²⁹ states, so
**every** offset has mass below 2⁻²⁷·⁷ at R = 7 (p_max ≤ √P₂ < 2⁻²⁷·⁷), below 2⁻²⁶·⁷ at R = 8, and
`mass_q ≤ √(q·P₂)` bounds the q-candidate success for any `q` (e.g. `q = 2²⁰` ⇒ 2⁻¹⁷·⁷ at R = 7).
The floor therefore moves by one round relative to the top-1 reading (R = 6 → R = 7 is the last round
at which a practical adversary has anything to test), and the white-box model's R = 6 crossing of 2⁻²⁰
is refuted by measurement at R = 6 but its R = 8 crossing of 2⁻¹²⁸ is far above what sampling can see.

Signature level (`delta_pair.py` → `results/delta_pair.json`, genuine NonceGen on secp256k1 with the
R-round hash): R ≤ 4 identical nonces (k₁ = k₂, 500/500), R = 5 deterministic (500/500, collapse
equation verified on 5/5 genuine partial signatures), R = 6: 30/16384 = 2⁻⁹.¹ (model 2⁻⁸.⁹).

Other positions (top-1, 2²² states): FROST W₅ bit 16 — deterministic at R ≤ 6, first probabilistic round
R = 7 (one round later than NonceGen, as the entry round predicts). DeterministicSign W₁₀ bit 8 —
deterministic through R = 11 (genuine `deterministic_sign`, 300/300 at R = 5, 10, 11, collapse 5/5),
R = 12: 1/300 ≈ 2⁻⁸ (`results/det_collapse.json`).

Positions and design margin (`floors.py`; `std`/`frost`/`detsign` from the uniform last-block state,
`idx1`/`tags` by the full three-block iteration with uniform `rand`; 2²² states per cell):

| derivation | identical nonces (offset 0) through | first probabilistic round | per round (top-1 mass / H₂) |
|---|---|---|---|
| NonceGen (W₄ bit 24) | — | R = 6 | R6: 2e-03/H₂11, R7: <2⁻²², R8: <2⁻²², R9: <2⁻²², R10: <2⁻²², R12: <2⁻²² |
| FROST (W₅ bit 16) | R ≤ 6 | R = 7 | R5: det., R6: det., R7: 1e-03/H₂12, R8: <2⁻²², R9: <2⁻²², R10: <2⁻²², R12: <2⁻²² |
| DeterministicSign (W₁₀ bit 8) | R ≤ 11 | R = 12 | R9: det., R10: det., R11: det., R12: 1e-03/H₂12, R13: <2⁻²², R14: <2⁻²², R16: <2⁻²² |
| index byte in the secret block (W₈ bit 24) | R ≤ 8 | R = 9 | R5: det., R6: det., R7: det., R8: det., R9: <2⁻²², R10: <2⁻²², R12: <2⁻²², R14: <2⁻²² |
| distinct tag per nonce, no index byte | — | R = 1 | R1: 5e-07/H₂32, R2: <2⁻²², R3: <2⁻²², R4: <2⁻²², R5: <2⁻²², R6: <2⁻²², R8: <2⁻²², R10: <2⁻²² |

Reading. Every position follows the entry rule (word `w` is first read at round `w+1`), so the floor
moves exactly with the position: NonceGen R = 6, FROST R = 7, DeterministicSign R = 12 for the first
probabilistic round. Placing the index byte in the secret block (`idx1`) makes the *identical-nonce*
regime last to R = 8 (the word is unread), but its first probabilistic round (R = 9) already has **no
repeat in 2²² states** — the two extra blocks remove the near-equal-pattern mass that NonceGen has at
its own first probabilistic round (2⁻⁹). Distinct tags remove the input difference: nothing measurable
from R = 2. The margin is therefore real but is a slope, not a constant: one block of extra mixing
turns a 2⁻⁹ first round into a < 2⁻²² first round.

Rényi-2 at the NonceGen position (birthday counting; `floors_big.py`; the 2²⁹ cells ran in the foreground
(16 GB peak), the 2³⁰ cell on `root@overgeared4.orch.run` via tmux, 1304 s, 26 GB peak,
`logs/floors_R7_2e30_overgeared4.log`):

| R | H₂ = −log₂ P₂ (birthday counting) | any single offset: p ≤ √P₂ | q = 2²⁰ candidates | q = 2⁴⁰ candidates |
|---|---|---|---|---|
| 7 | > 57.4 (0 pairs in 2^30 states) | < 2^-28.7 | < 2^-18.7 | < 2^-8.7 |
| 8 | > 53.4 (0 pairs in 2^28 states) | < 2^-26.7 | < 2^-16.7 | < 2^-6.7 |
| 9 | > 53.4 (0 pairs in 2^28 states) | < 2^-26.7 | < 2^-16.7 | < 2^-6.7 |

(mass_q ≤ √(q·P₂) by Cauchy–Schwarz; the q = 2⁴⁰ column is what an adversary with a 2⁴⁰-entry candidate
list can be *guaranteed* at most — loose, but the only bound that covers unobservable q.)

White-box floor (`archive/session-repos/e1-musig-floor`, sol session; Lipmaa–Moriai beam search, input
state offset zero, block offset fixed to the single bit; **heuristic**, labelled as such): best path
`−log₂ p` for the NonceGen position: R = 6: 32, R = 7: 84, R = 8: 166, R = 9: 227, R = 10: 285 …
R = 20: 1151 — first above 2⁻²⁰ at **R = 6**, above 2⁻¹²⁸ at **R = 8**; FROST position: R = 7 / R = 9;
DeterministicSign word: R = 12 / R = 14. The model's absolute values are low by ≈ 23 bits at R = 6
(measured 2⁻⁹ vs modelled 2⁻³², the E1.3 finding of `REPORT.md` §15.3 repeated on the fixed layout); its
shape — ≈ 90 bits per round — is the number, and at R = 64 it leaves nothing.

## 4. End-to-end construction (`musig/attack.py` → `results/attack_R*.json`)

Genuine BIP-327 shares (`bip327.py`, all vectors), R-round SHA-256, 57-bit prime-order group
(`toygroup.py`, so the final combinatorial step is affordable; same algorithms, `mod r`). Adversary =
signer 2 of a 2-of-2. Steps: linked sessions by the detector; one list of `c̃` samples per linked session;
fixed target `R* = Π R₁⁽ʲ⁾·g^{r*}` with even parity, `c* = H(R*, Q, m*)`; Wagner tree (`ksum.py`, sol
session, 20/20 at λ = 64, k = 16) for `Σ c̃⁽ʲ⁾ ≡ c*`; complete the sessions, receive the genuine shares,
verify the collapse `s̃·G = R₁ + c̃·a₁·g'·X₁` on each; `S* = Σ s̃ + r* + c*·a₂·g'·x₂`; BIP-340 verify.

| R | sessions opened | linked | grindings | Wagner | collapse | forgery verifies | key recovered |
|---|---|---|---|---|---|---|---|
| 5 | 16 | 16 | 86 480 | 0.0 s | 16/16 | **yes** | no (not possible, §2) |
| 6 | 6 824 | 16 (p = 2⁻⁸·⁹) | 86 480 | 0.0 s | 16/16 | **yes** | no |

## 5. Reduction and cost (`Neo/MuSigReduction.lean`)

`ideal_offset_uniform`: in the ideal two-query experiment the offset of two distinct blocks is uniform
(`1/|Out|`). `predictor_bound`: real success ≤ `1/|Out| + Adv`. `union_bound`: `q` candidates ⇒
`q·(2⁻²⁵⁶ + ε)` per session. `markov_sessions`: `Pr[≥ ℓ linked] ≤ Σᵢ Pr[linkedᵢ]/ℓ` (no independence).
`instantiation`: `Pr[forgery] ≤ ε_AGM + n·q·(2⁻²⁵⁶ + ε)/ℓ` — the paper version of `REPORT.md` §15.4
with its loss: `n` sessions, `q` candidates, `ℓ` linked sessions needed. The independence/uniformity of
the session states is the marginal hypothesis `hlink` (product measure); the AGM bound is `hAGM`.

Cost at full order (MuSig2 paper §2.1, checked): `ℓ = 128` lists ⇒ ≈ 2³⁹ operations ("practical even on
off-the-shelf hardware"); Benhamouda et al.'s ROS solver: polynomial for `> log₂ p` concurrent sessions.
With the list method the total sampling `ℓ·2·2^(256/(1+⌊log₂ℓ⌋))` is minimised at ℓ = 2¹⁵ (2³²). The
session cost is `ℓ/p`: at R = 6 (p ≈ 2⁻⁹ for one candidate; ≈ 2⁻⁴ for 32) that is ≈ 2¹³ sessions for
ℓ = 16 — the number the demo used.

## 6. FROST (BIP-445)

Structure: `(d_i, e_i)` from one hash on inputs differing in `bytes(1, i−1)` (index byte W₅ bit 16 for
the standard call, from the spec text; the `bip-0445/python` reference exists on master but the vectors
were not fetched and no implementation was vector-checked here). Response `z_i = d_i + ρ·e_i + c·s_i`
with `ρ = H₁(B, A, m)`. Under `e_i = d_i + Δ`: `z_i − ρΔ = (1+ρ)d_i + c s_i` → `collapse_frost`: the same
one-nonce share, the same construction. The FROST paper (Komlo–Goldberg, eprint 2020/852, fetched):
Figure 2 line 1.a samples `(d_ij, e_ij) ← Z*_q × Z*_q` — **independent uniform nonces are the proof's
model**; the binding factor is justified against Drijvers et al. ("attackers cannot combine signature
shares across disjoint signing operations", §3.2) and the paper notes FROST is "not affected" by the
ROS solver. BIP-445's derivation violates the independence by construction exactly as BIP-327 does; the
floor is one round later (W₅). The design-margin and advisory statements of §8 apply unchanged.

## 7. Deterministic and counter modes

`DeterministicSign` (`det_collapse.py`, genuine shares): same one-bit pair, index byte at W₁₀ bit 8,
**deterministic regime to R = 11**, first probabilistic round R = 12 (p ≈ 2⁻⁸). `aggothernonce` is
attacker-supplied: it moves public words only (no change in the offset distribution over uniform
secrets) but places DeterministicSign in the D1 related-key setting (attacker-chosen aux enters the
block with the secret) — not exploited here. `CounterNonceGen` replaces `rand'` by a counter and requires
`sk`; the input format is NonceGen's, so the geometry and the collapse are unchanged.

## 8. Implications for security advisories

1. **Today**: no vulnerability. At R = 64 no predictable offset exists by any measure here (sampled mass
   below 2⁻²² per pattern from R = 7, collision entropy in `floors.json`, path model ≥ 2¹¹⁰⁰).
2. **Structural fact, absent from the BIP's argument**: both nonces of a signer are a one-bit related-input
   pair from one secret state; the MuSig2/FROST proofs model them as independent. `collapse` says exactly
   what a predictable `k₂ − k₁` would cost: the second nonce's protection disappears on every session the
   adversary can *identify* by `R₂ − R₁ = Δ·G`.
3. **Trigger for an advisory** (quantified): any SHA-256 result giving a secret-prefix one-bit related-
   message offset of mass `p` with `p > 2⁻ᵏ` converts into a concurrent forgery with ≈ `ℓ/p` sessions and
   the Wagner cost (≈ 2³⁹ at ℓ = 128, polynomial at ℓ > 256 by ROS). The loss is `n·q·(2⁻²⁵⁶ + ε)/ℓ`.
4. **Design margin** (§3): moving the index byte into the block that carries the secret (`idx1`) makes
   the difference traverse three blocks; distinct tags remove the input difference altogether. Either
   restores the independence the proofs assume at the cost of nothing (`idx1`) or one extra compression
   (tags). The measured floor shift is the quantitative content of a BIP-445 / BIP-327 note.
5. **Secnonce reuse**: BIP-327 line 95 already forbids it; under Δ a *single* reuse determines the key
   (`reuse_unique`), whereas without Δ two reuses are needed — the warning should stay.
6. **DeterministicSign** has the weakest floor of the three derivations (R = 11 vs 5): if reduced-round
   structure ever mattered, the stateless-signer variant is the first to be affected.

## 9. Files

| file | purpose |
|---|---|
| `musig/bip327.py` | faithful BIP-327 with one hash substitution point |
| `musig/vectors.py` | all 76 official vector cases pass at SHA-256 |
| `musig/toygroup.py` | 57-bit prime-order group with BIP-327 serialization conventions |
| `musig/delta_pair.py` | per-R offset distribution (uniform state), detector and collapse check on genuine NonceGen |
| `musig/floors.py` | top-`q` mass, Rényi-2 by birthday counting, design-margin variants, FROST/DetSign positions |
| `musig/det_collapse.py` | DeterministicSign position (exact) and collapse on genuine shares |
| `musig/attack.py` | end-to-end concurrent construction at R = 5, 6 |
| `musig/ksum.py`, `ksum_oracle.py` | Wagner tree and exhaustive references (sol session) |
| `Neo/MuSigDelta.lean` | collapse, direction independence, partial offsets, fibres, reuse, FROST |
| `Neo/MuSigReduction.lean` | ideal uniformity, predictor bound, union bound, Markov, instantiation bound |
| `musig/results/*.json` | data |

Reproduction (from `musig/`): `python vectors.py; python toygroup.py; python delta_pair.py; python
floors.py; python det_collapse.py; python attack.py --rounds 5 --k 16; python attack.py --rounds 6 --k 16`;
Lean: `lake env lean Neo/MuSigDelta.lean Neo/MuSigReduction.lean` from the repo root.

Corrections recorded from the theory session: the single-party two-message formula has the sign
`x = (s₁ − s₂ + Δ')/(c₁ − c₂)` for `k₂ = k₁ + Δ'`; the scalar-candidate count of a word-wise offset is up
to 2⁸ (per-word wraps), not 4.
