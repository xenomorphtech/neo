# Measurement task: additive-character moments (Fourier over Z/2^u) of an output-offset random variable

You are a numerical-software engineer. Work only inside this git repository; read only files in it:
`arxw.py` (a width-parameterised ARX map on 8 words; `--selftest`; code authoritative), `WIDTH.md`,
`fixtures.json`. Web search is allowed for mathematics or implementation questions (e.g. "additive
characters of Z/2^n", "bit i of an integer product depends only on lower bits", "estimating a
trigonometric moment standard error"), never with application or product names. Interpreter:
`/home/sdancer/neo/.venv/bin/python` (numpy, scipy). Commit as you go.
Deliverables: `spectrum.py`, `run.py`, `results/moments_u4_exact.json`, `results/moments_w32.json`,
`RESULTS.md`, `REPORT.md`. Budget: 90 minutes, up to 8 CPUs.

## Object
`compress(s,B,R) = rounds(s,B,R) + s` on 8 words of width `u`. Fix blocks `B` and `B' = B ⊕ e(j,b)`.
For uniform `S`, the output offset `Δ ∈ (Z/2^u)^8` is a random variable. We compute its moments under
the additive characters of `Z/2^u`:
- **M1** `|E_S[exp(2πi·m·Δ_w / 2^u)]|` for each word `w` and multiplier `m`.
- **M2** the bias of bit `i` of `(m·Δ_w mod 2^u)`, `i = 0..u−1` (bit `i` of a product depends only on
  bits `≤ i` of the operands).
- **M3** whole-state moments `|E[exp(2πi·m·Δ / 2^(8u))]|` with `Δ = Σ_w Δ_w·2^(u·w)`, for a few `m`.
`m ∈ M_u = {1..min(63, 2^u−1)} ∪ {2^k ± 1} ∪ {16 random}`, and alongside them the GF(2) moments
`|E[(−1)^{<α, Δ_w>}]|` for `α` of weight ≤ 2 (the classical bit-pair moments), reported in the same
table.

Reference scale: if `Δ_w` were uniform on `Z/2^u`, the estimator of M1 on `N` samples would have
`|E| ≈ ρ_N` with `ρ_N²` exponentially distributed with mean `1/N`; report every M1/M3 value as the
ratio to this scale, and M2 as a z-score against `1/(2√N)`.

## Tasks
1. Self-check: `arxw.py --selftest` prints `OK`.
2. **Exact at small width.** `u = 4` (and `u = 5` by class counting if affordable): M1, M2, M3
   exactly for `r = 1..6`, every `b`, both scalings. Derive the closed form at `r = 2` from the
   sign-bit law in WIDTH.md: for `Δ_w = T + Σ_{i∈P} (1 − 2σ_i)·2^i` with independent fair `σ_i`,
   `E[exp(2πi m Δ_w / 2^u)] = exp(2πi m T/2^u) · Π_{i∈P} cos(2π m 2^i / 2^u)`; check it against the
   exact table; report the `m` with the largest moment.
3. **Width 32, sampled.** `N = 2^20` states per cell, `r ∈ {2,3,4,5,6,8,10,12,16}`, for the changed
   bit `b` = top bit of the penultimate word, and = bit 1 of the word two positions before the end.
   For each `(r, b)`: the maximum of M1 over `(w, m)` and the `m` attaining it; the maximum M2
   z-score; the maximum GF(2) moment; M3 for `m ∈ {1, 3, 2^32 ± 1}`.
4. **Width curve.** For the best `(m, w)` at each `r`: the M1 value as a function of `u = 3..8` (exact
   where available); fit `2^(−c·u + k)` and report `c`.
5. **Zero-moment criterion at `r = 2`.** Which `m` have EXACTLY zero M1 and which do not; state and
   prove the criterion in terms of the projection sets `P₁`, `P₀` (`ARX.projection`) and the cosines.

RESULTS.md: tables `(r, b) × (moment, m-class)` → ratio to the uniform scale; REPORT.md: the table of
maxima per `r` for M1, M2 and the GF(2) moments side by side, and five sentences on which multipliers
carry the largest moments.
No application, product or protocol names anywhere in the repository.
