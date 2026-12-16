# Measurement task: a two-block ARX pipeline with related first blocks — exact difference structure after block 1, the family of differences entering block 2, and agreement statistics in block 2

You are a numerical-software engineer. Work only inside this git repository; read only files in it
(`arxref.py` is the reference module; its code and constants are authoritative over any prose here.
Run `python arxref.py` first; it must print `arxref.self_test: all assertions passed`). Do NOT use
web search. Python: `/home/sdancer/neo/.venv/bin/python` (numpy, scipy, sympy, z3 installed); do not
install anything. Commit as you go. Treat everything as computation about the given map; no external
product, protocol or standard names. Total compute budget: 2 CPU-hours. Use the numpy path
(`compress_np`, uint32, vectorised over a leading axis of 2^14..2^20 states); check it against the
scalar path on a few rows at every R you use.

## Object

`arxref.compress(S, B, R) = rounds(S, B, R) + S` (word-wise mod 2^32): a Davies–Meyer compression on a
state of 8 words keyed by a 16-word block, R rounds of the add–rotate–xor step. Two-block pipeline:
S2 = compress(S1, B1, R); out = compress(S2, B2, R). S1 is any fixed public state (use `IV` or a random
constant); B1 = 16 words; B2 = payload ‖ padding (`payload_block`, payload 0..55 bytes).

## Two related computations

Copy 1 differs from copy 0 as follows. First block: word 7 of B1 is +α (mod 2^32) in copy 1, α = 2^b,
b ∈ {0, 31}; and — in the second of two variants — words 8..15 of B1 are XORed with a fixed pattern
ω = (ω_8, …, ω_15) (one random 32-bit word each; the pattern is public, its position in the block is
fixed). Second block: copy 0 uses payload block B2, copy 1 uses payload block B2' (same payload length).
Base states/blocks other than these differences are uniform; S1 fixed.

## Task 1 — exact structure of the block-1 output difference (R = 8..14)

For variant (i) ω = 0 and variant (ii) ω random (three draws), N = 2^16 base blocks per cell, b ∈ {0, 31}:
per output word, the fraction of pairs whose modular difference is exactly 0, exactly +α, exactly −α,
other; and the fraction of all-zero difference. Expected for (i), R = 8..11: the words (0,4), (1,5),
(2,6), (3,7) carry exactly +α and (for R = 8) all others are 0. Produce the table; state which cells are
deterministic (fraction 1.000) and which are not.

## Task 2 — the family of differences entering block 2 (R = 9, 10, 11; variant (ii))

Fix ω. Sample N = 2^18 base blocks B1 (copy 0) uniformly, form copy 1, compute the modular difference
vectors V = out1 ⊖ out0 ∈ (Z/2^32)^8 after block 1. Tally the vectors: support size, the mass of the most
frequent vector, the mass of the top 8, and for the top vector its Hamming distance (in words) from
(0, α, 0, 0, 0, α, 0, 0) ⊕ (ω_8 ⊕ c, 0, 0, 0, ω_8 ⊕ c', 0, 0, 0) for the constants c, c' you derive from
the step (Σ1 and Σ0 of a one-bit change — compute them). Repeat for three ω draws and both b. Explain in
`REPORT.md`, from the step function, on which bits of the base state the words 0 and 4 of V depend
(carry/borrow at bit b of the two words that receive +α; the signs at the rotated positions), and how
many values V can take as a function of those bits.

## Task 3 — agreement statistics in block 2 (R = 8..12)

For each R and b = 0, N = 2^18 per cell, variant (i) (ω = 0; block-1 words 8..15 equal), base state S1
fixed, B1 uniform, S2 = compress(S1, B1, R): count
    agreements := #{ pairs with compress(S2 ⊞ ΔS, B2', R) = compress(S2, B2, R) },   ΔS = out1 ⊖ out0,
for four strategies of choosing (B2, B2'):
  (a) B2' = B2 (must be 0 for every R — the round chain is a bijection; report any nonzero count as a bug);
  (b) B2, B2' independent random payloads of 32 bytes (expected 0; this is the sampling floor);
  (c) "greedy cancel": start from δw = 0; for t = 0..7 in order, try the candidate values
      {0, ±2^j (j = 0..31), ±Σ0(2^b), ±Σ1(2^b), Σ0(2^b) ⊕ Σ1(2^b), −(Σ0(2^b) ⊕ Σ1(2^b))} for δw_t
      (modular difference; Σ0(x) = x rotr 2 ^ x rotr 13 ^ x rotr 22, Σ1(x) = x rotr 6 ^ x rotr 11 ^ x rotr 25),
      keep the value with the largest agreement count on a fresh sample of 2^14 states; two passes;
      then report the final pattern and its agreement count on an independent 2^18 sample;
  (d) control: the same measurement on a modified step with Ch := e ⊕ f ⊕ g and Maj := a ⊕ b ⊕ c
      (linearised; implement as a flag in your own copy of the compression) — here agreements should be
      frequent for some strategies; report the counts, to show the rig can detect agreements.
Report every count with a binomial 95% upper bound when it is 0 (i.e. "p ≤ 3/N").

## Task 4 — planted two-scalar consistency (cheap, exact)

When an agreement occurs (strategy (d) at least, (c) if ever), let x = Σ_{i<8} out_i · 2^{32(7−i)} (a
256-bit integer), draw e0, e1 uniform in [1, p−1] for a 256-bit prime p (take p = 2^256 − 189), a
uniform z in [1, p−1], and form u0 = x + e0·z, u1 = x + e1·(z + α) mod p. Check
    z = (u1 − u0 − e1·α) · (e1 − e0)^{−1} mod p
for every instance (it must hold identically; this is a consistency check of the pipeline bookkeeping).
Also do the same at R = 7 with the +α difference confined to word 7 (identical outputs for every
payload — explain why from the schedule: word 7 is first read at round 7).

## Deliverables

`rig.py` (pipeline + linearised variant), `measure.py`, `run.py` (reproduces everything),
`RESULTS.md` (the tables of Tasks 1–3 with counts, bounds and timings), `REPORT.md` (which facts are
exact, which measured with what floor; the dependence of the family on base-state bits), `results.json`.
Deterministic seeds.
