# Measurement task: output offsets of a Davies–Meyer compression from one uniform state with related final blocks

You are a numerical-software engineer. Work only inside this git repository; read only files in it
(`arx.py` reference module; `charsearch.py` is a previous transition-count search you may reuse —
its conventions are authoritative). Do NOT use web
search. Use `/home/sdancer/neo/.venv/bin/python` (numpy, z3). Commit as you go. Deliverables:
`paths.py`, `run.py`, `RESULTS.md`, `REPORT.md`. Budget: 40 minutes single CPU.

## Object

`compress(s, B, R) = rounds(s, B, R) + s` on 8 words of 32 bits. Two evaluations from the SAME
state `S` (uniform, unknown) with blocks `B` and `B' = B ⊕ ΔB`. The quantity of interest is the
signed modular output offset `Δ = compress(S,B,R) − compress(S,B',R) ∈ (Z/2^32)^8`, for
R ∈ {1, …, 24}: which `Δ` occur with the highest probability over uniform `S`, and what that
probability is (report −log₂ p).

Three layouts of the differing block:
 A: words 0–7 free (ΔB arbitrary there), words 8–15 fixed to zero offset (padding block of a 32-byte message).
 B: all 16 words free.
 C: one-bit offset `2^b` at byte position p of the block (b ∈ 0..7, p ∈ 0..63) — the one-byte
    case {bit 0 of one byte}; all other words zero offset; report all 64 positions.

## Tasks

1. For each layout and R: find the offset path maximising the product of transition fractions with
   input state offset ZERO at the block input (every condition is paid probabilistically; no condition
   may be satisfied by choice of state). Use `charsearch.py`'s transition counts (Lipmaa–Moriai
   addition rule, selector counts) and its beam search; extend the beam to signed weight ≤ 4 where
   affordable. Report per (layout, R): best −log₂ p, the best Δ, the signed-weight profile.
2. Verify with Z3 (bit-vectors, 20 s timeout) that for R ≤ 6 the best path is realised by at least
   one state S (SAT witness), and for R ≤ 4 enumerate all S at word width 5 to compare the measured
   p with the model (exact at that width). Timeouts are "unknown".
3. Empirical check on the real function: for layout C at the best (p, b) and R ∈ {4, 5, 6, 7, 8},
   sample 2^20 uniform states and count how often the output offset equals the predicted Δ; report
   the count against the model prediction (expected 2^20 · p) with a Poisson 95% interval.
4. Thresholds: report the first R at which the best −log₂ p exceeds 18.4, 32, 64, 128, 256 per layout.
5. Controls: `Ch` replaced by `e ^ f ^ g` and rotations of `S0` set to (2, 2): best −log₂ p per R
   must be lower (state the table).

Label every number exact / sampled / heuristic. No external product or protocol names beyond the
No external product or protocol names.
