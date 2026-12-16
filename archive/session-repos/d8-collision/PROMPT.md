# Measurement task: cost of finding two inputs with equal output for a reduced-width ARX compression

You are a numerical-software engineer. Work only inside this git repository; read only `arx.py`
(code and constants authoritative). Do NOT use web search. Use `/home/sdancer/neo/.venv/bin/python`
(numpy, z3 installed). `cc`/`gcc` is available — build a small C helper into the repo (ctypes) for
the heavy sampling (a previous attempt may have left `toy.py`, `toy_helper.c`, `run.py` here: you may
reuse them after checking them against the brief). Commit as you go. Deliverables: `toy.py`,
`toy_helper.c`, `run.py`, `RESULTS.md`, `REPORT.md`. Budget: 45 minutes single CPU.

## Object

`arx.py` defines a compression `compress(s, x, R)` on 8 words of 32 bits (R rounds). The event of
interest: two 256-bit values `x ≠ x'` with `compress(S1, x ‖ C, R) = compress(S1, x' ‖ C, R)` for
the public constants `S1`, `C` — when it happens, every downstream value computed from the two
states coincides. At 32-bit words the generic cost is 2^128 regardless of R, so the meaningful
experiment is reduced width.

## Task

1. Parametrise the module by word width u ∈ {4, 6, 8} bits (rotations reduced mod u, additions
   mod 2^u, selectors unchanged, constants truncated to u bits; a rotation that would be 0 becomes
   u/2 — state this). Keep the 8-word state, so the state has 8u bits.
2. For each u and R ∈ {8, 12, 16, 24, 32, 64}: find pairs `x ≠ x'` with equal output on the fixed
   layout (`S1_u`, `C_u` derived from the constants at width u with the same reduced function) by
   Pollard-rho with distinguished points (or, for u = 4, exhaustive over a 2^16 range), with the
   free part `x` of 8u bits. Report the number of compression evaluations per equal-output pair
   (random-function expectation ≈ 2^(4u)), for at least 3 pairs per setting when feasible within
   budget (u = 8 means 2^32 evaluations — do it only if the C helper sustains ≥ 10^7 evaluations/s;
   otherwise report the partial count and the rate).
3. Controls: (a) a random table of the same shape (numpy) — the reference cost curve; (b) a
   reduced-R variant with R < 8: words with index ≥ R are unread, so `x` and `x'` agreeing on the
   first R words give equal output trivially — exhibit this and show the measured cost drops to ~1.
4. Output the cost table (u, R, evaluations per pair, ratio to the random-table expectation),
   timings, and a short interpretation: does any R < 64 at any width show a cost below the random
   expectation by more than sampling noise? (Expected answer: no, except the R < 8 unread-words
   case.) Label measured vs expected. No external product or protocol names.
