# Continuation brief (fresh session; the previous two turns of this thread were interrupted client-side)

Salvage you may reuse ONLY after checking it against PROMPT.md: `layout.py` (geometry check passes:
53 message words → 64 padded words, index at block 3 / word 4), `engine.cpp` + `engine.so` (scalar
parity 612/612; ≈ 4 M pairs/s), `exhaustive.py` (validate / benchmark / suite modes), `results/validation.json`
(OK), `results/u3_R64_*` (u = 3, R = 64, all 2^24 secrets), and whatever `suite` produced before the
interruption (`results/`, `suite.log`). Read `git log` and `suite.log` first.

## Hard constraints
- Every exec under ~5 s. Long jobs: `nohup <cmd> > <name>.log 2>&1 < /dev/null &`, then poll with
  short `tail`/`ps` execs (sleep ≤ 4 between polls). No `setsid`. At most 4 workers. Commit after each item.

## Remaining items (in order; see PROMPT.md for the statistics)
1. u = 3 exhaustive for R ∈ {4,5,6,7,8,10,12,16,24,32,48,64}: output distribution of A(sec,0) (support,
   top-1, P2, per-word marginals — the iterated map is NOT a bijection of sec because the feedforwards
   are Davies–Meyer sums; report the exact support and max load), the pair offset A(sec,0)−A(sec,1)
   (support, top-1, P2, entropy, equal-output count), k = int(A(sec,0)) mod p_u (p_u = largest prime
   below 2^(8u−1)): exact TV from uniform. → results/u3_tables.json
2. u = 4 exhaustive for R ∈ {6, 64} (budget), same summaries with wall time → results/u4_tables.json.
3. u = 5: 2^24 sampled secrets, R ∈ {6, 8, 64}, with standard errors → results/u5_tables.json.
4. First R with offset support > 2^(8u−1); first R with P2 within a factor 2 of 2^(−8u).
5. Reference check on a seeded random table at u = 4 (PROMPT.md task 5).
6. RESULTS.md (tables (u, R) → support, top-1, −log2 P2, equal-output count, TV of k; exact / sampled)
   and REPORT.md (five sentences; read the u = 3 full-round numbers through the extrapolation caveat:
   small-width numbers do not transfer, only formulas do).
