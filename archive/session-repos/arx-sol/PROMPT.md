# Engineering task: a measurement tool for the algebraic/differential structure of an ARX function

You are a numerical-software engineer. Work only inside this git repository; read only files
in this repository (`arx.py` is the reference module; its code and constants are
authoritative over any prose here). Do NOT use web search. Use
`/home/sdancer/neo/.venv/bin/python` (numpy, scipy, z3 installed); do not install anything.
Commit as you go (`git add -A && git commit -m ...`). Deliverables: `analyze.py` (library),
`run.py` (driver), `RESULTS.md` (measured tables), `REPORT.md` (interpretation). The whole
run must finish in under 20 minutes on one CPU.

## Object

`arx.py` defines `F_R : (F_2^32)^8 -> (F_2^32)^8` (an ARX compression chain over 256-bit words,
see module docstring) for a round count R; the "full" function is R = 64. Build a measurement
tool that, for R in a configurable list (default 1..16 plus 20, 24), computes:

 M1 (affinity)   For every output bit: the three-point linearity criterion f(x)^f(y)^f(z)^f(x^y^z)
                  on N random triples (N = 2^14 default). Report #affine bits, #constant bits,
                  and the first R at which both are zero. Use bit-sliced numpy (pack 64 inputs
                  per uint64 word) so that N triples cost O(N/64) evaluations of the round function.
 M2 (dependency) For every (output bit, input word): dependence by random sampling (2^12 pairs);
                  report the dependency matrix per R and the first R with full dependence.
 M3 (differential) For every single-bit input difference, the minimum Hamming weight of the
                  output difference found by (a) 2^12 random inputs, (b) simulated annealing /
                  greedy bit-flip local search over the 256 input bits from the best random start.
                  Report per R: min, median, max of the found weights (these are upper bounds on
                  the true minimum; label them as such).
 M4 (linear masks) For R up to 12: estimate the best linear correlation over all output masks
                  (Walsh-Hadamard over 2^20 samples per fixed input mask, for 64 random input
                  masks) and report max |correlation| per R with its standard error; for R >= 10
                  the expected maximum under the null is ~sqrt(2 ln 2^8 / 2^20) — calibrate by
                  running the identical statistic on uniform random outputs (synthetic null).
 M5 (booleans)   A bit-level "boolean trail" search (Matsui-style, breadth-limited) for the
                  lowest-weight differential trail through R rounds of the round update,
                  treating each modular addition's differential probability with the carry
                  bound; report the best trail weight found per R and mark it as a lower-bound
                  estimate (not exact).

## Ground truth (mandatory)

Validate the tool on three planted variants of the function implemented in `analyze.py`
(alter rotation constants of `s0`; replace `Ch` by a linear function; drop the modular
additions in the schedule). Each planted defect must be detected by the specific metric that
is designed to see it (M1 for the linear-Ch variant, M2/M5 for the schedule variant, etc.) at
the expected round counts; put the detection table in `RESULTS.md`.

## Output

`RESULTS.md`: one table per metric (rows = R, columns as specified), with timings, plus the
ground-truth detection table. `REPORT.md`: what the tables show about how the structure
disappears with R, where each metric loses power, and which conclusions are upper bounds,
which are lower bounds, and which are exact. Label every number with its status.

## Constraints
- Deterministic seeds; every number reproducible by `run.py`.
- Memory < 2 GB; runtime < 20 min; if a metric is too slow at some R, skip that R for that
  metric and say so rather than subsampling silently.
- Treat everything as abstract computation about the given function; no external product,
  protocol or standard names.
