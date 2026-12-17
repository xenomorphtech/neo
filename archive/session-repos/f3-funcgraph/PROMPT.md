# Measurement task: functional-graph statistics of an explicit map on (Z/2^u)^8 at word width 3–5

You are a numerical-software engineer. Work only inside this git repository; read only files in it:
`arxw.py` (width-parameterised ARX map; `--selftest`; code authoritative), `WIDTH.md`. Web search is
allowed for mathematics or implementation questions ("random mapping Flajolet Odlyzko cycle length
distribution", "Brent cycle detection", "functional graph statistics"), never with application or
product names. Interpreter: `/home/sdancer/neo/.venv/bin/python` (numpy, scipy). Commit as you go.
Deliverables: `funcgraph.py`, `run.py`, `results/*.json`, `RESULTS.md`, `REPORT.md`. Budget: 90
minutes, up to 8 CPUs. Nothing longer than ~5 s in the foreground; use `nohup … &` and poll.

## Object
For a fixed block `B` and `R` rounds, `f(S) = compress(S, B, R)` (`arxw.ARX(u)`) is a map of the set
`{(Z/2^u)^8}` of size `N = 2^(8u)` to itself. Its functional graph (cycles, trees hanging off cycles,
tail lengths, in-degree distribution) is compared with the law of a uniformly random mapping on `N`
points: expected number of cyclic nodes ≈ √(πN/2), expected longest cycle ≈ 0.782·√N... (derive the
exact expectations you use from the Flajolet–Odlyzko formulas and state them), expected tail length
≈ √(πN/8), in-degree distribution Poisson(1) conditioned as for random mappings.

## Tasks
1. Self-check: `arxw.py --selftest` prints `OK`.
2. **Exhaustive at u = 3** (`N = 2^24`; the whole table `f` fits in memory as uint32): the full
   functional graph for `R ∈ {8, 16, 24, 32, 48, 64}` and three blocks (the padding-shaped default,
   all-zero, one random): number of cyclic nodes, number of cycles, longest cycle, expected tail
   length from a random start, in-degree histogram, number of connected components. Compare with the
   random-mapping law (exact expectations and standard deviations from the formulas; a seeded random
   mapping on `N = 2^24` points as the empirical reference, 3 seeds).
3. **u = 4** (`N = 2^32`, the table does not fit in 16 GB comfortably — iterate instead): from `2^12`
   random starts, find the cycle reached (Brent's algorithm), record cycle length and tail length;
   estimate the number of cyclic nodes from the cycle lengths found and the repeat pattern; compare
   with the law and with a seeded random mapping sampled the same way. `R ∈ {16, 32, 64}`.
4. **u = 5** (`N = 2^40`): `2^10` starts, `R = 64` only; the expected cycle length is ≈ 2^20 steps —
   report the distribution of cycle lengths found and the fraction of starts whose walk exceeded
   `10^7` steps.
5. **Permutation regime.** For `R ≤ 16` the map is a permutation of the state (rounds 0–7 bijective in
   the block words is NOT what is meant: here the block is fixed and the STATE varies — decide
   whether `compress(·, B, R)` is a bijection of the state for every `R`; prove it or find the
   first `R` at which it is not by checking in-degree ≥ 2 at u = 3 exhaustively). If it is a
   permutation, the graph is a union of cycles: report the cycle-length distribution against the
   uniform-random-permutation law (expected number of cycles = H_N, longest ≈ 0.624·N... — state the
   formulas) at u = 3 for `R = 8, 16, 64`.
6. **Round-constant control**: the same at u = 3, R = 64, with all constants zero and with the
   constants replaced by seeded random values — does the graph statistic move?

RESULTS.md: table (u, R, block) → statistics with the law's expectation and a z-score; REPORT.md: five
sentences. No application or product names anywhere in the repository.
