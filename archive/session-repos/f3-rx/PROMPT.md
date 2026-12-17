# Measurement task: rotation-equivariance defect of an ARX map with fixed constants

You are a numerical-software engineer. Work only inside this git repository; read only files in it:
`arxw.py` (width-parameterised ARX map; `--selftest`; code authoritative), `WIDTH.md`. Web search is
allowed for mathematics questions ("rotational symmetry ARX constants", "rotational-XOR Ashur Liu",
"Khovratovich Nikolic Rechberger rotational"), never with application or product names. Interpreter:
`/home/sdancer/neo/.venv/bin/python` (numpy). Commit as you go. Deliverables: `rx.py`, `run.py`,
`results/*.json`, `RESULTS.md`, `REPORT.md`. Budget: 75 minutes, up to 8 CPUs. Nothing longer than
~5 s in the foreground; use `nohup … &` and poll.

## Object
Let `ρ` denote the simultaneous rotation of all eight words of a state (and all sixteen words of a
block) by the same amount: `ρ_σ(S)_w = rotr(S_w, σ)`, `ρ_σ(B)_w = rotr(B_w, σ)`. The ARX round
without constants and with the XOR selector is equivariant: `F(ρS, ρB) = ρF(S, B)` for the rotation-
XOR parts; the round constants `K[t]` and the bit selectors `Ch`, `Maj` break it. Define the defect

    D_σ(S, B, R) = F_R(ρ_σ S, ρ_σ B) ⊕ ρ_σ F_R(S, B)        (word-wise XOR, 8 words)

for `F_R(S, B) = compress(S, B, R)` (`arxw.ARX(u)`). The quantity of interest is the distribution of
`D_σ` over uniform `S` for fixed `B`, per round count `R`: the probability that `D_σ = 0` (exact
equivariance), the per-word probability that `D_σ,w = 0`, and the per-bit probability of a set defect
bit.

## Tasks
1. Self-check: `arxw.py --selftest` prints `OK`. Then the two calibration anchors: (a) with all
   round constants set to 0 AND `Ch`, `Maj` replaced by the XOR of their inputs, `D_σ = 0` for every
   `S` at every `R` and every `σ` (exact equivariance of the linear+rotation part — prove it in one
   line and verify on 2^16 states); (b) with the constants zero but the real selectors, the per-bit
   defect probability at `R = 1` equals the probability that a selector bit changes under rotation of
   its inputs — compute that probability exactly for `Ch` and `Maj` (it depends only on `σ` and the
   Hamming weights) and verify.
2. **Exact at small width.** `u = 4, 5`: `D_σ` exhaustively for `σ ∈ {1, 2, 3}`, `R ∈ {1..8, 12, 16}`,
   three blocks (default padding-shaped, all-zero, random), with the real constants: `P[D_σ = 0]`,
   per-word zero probabilities, per-bit zero probabilities (as an 8×u table). Note which bits of
   `D_σ` are zero with probability 1 (carries never reach them) and which are balanced.
3. **Width 32, sampled** (`2^20` states): `σ ∈ {1, 2, 3, 4, 7, 8, 16}`, `R ∈ {1..16, 20, 24, 32}`,
   default block: `P[D_σ = 0]` (expected 0 beyond a few rounds — report the first `R` at which no
   zero defect is observed), per-word and per-bit zero probabilities as `8×32` tables for `R = 1, 2, 3,
   4`, and the bias of each defect bit (z-score against `1/(2√N)`).
4. **Constants control.** At `u = 32`, `R = 8`, `σ = 1`: with the real constants, with all constants
   zero, with seeded random constants: the same statistics; state exactly which part of the defect the
   constants cause and which the selectors cause.
5. **Rotation-XOR relation.** For the rotation by `σ` of the STATE only (block unrotated), the input
   relation `ρ_σ S ⊕ S` is the "rotational-XOR" mask; report the distribution of the output relation
   `ρ_σ y ⊕ y` for `R = 1..4` at `u = 32` (`2^20` samples): its modal value and probability, against
   the uniform reference.

RESULTS.md: tables `(σ, R) → P[D_σ = 0]`, per-bit zero-probability tables, the first `R` with no zero
defect; REPORT.md: five sentences on how the constants and the selectors each break equivariance and
at which round the defect is fully mixed. No application or product names anywhere in the repository.
