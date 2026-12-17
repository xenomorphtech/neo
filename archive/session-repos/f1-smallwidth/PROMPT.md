# Measurement task: exact distributions of an output-offset random variable for a width-parameterised ARX map

You are a numerical-software engineer. Work only inside this git repository; read only files in it:
`arxw.py` (a width-parameterised ARX map on 8 words; `--selftest`; code is authoritative over prose),
`WIDTH.md`, `fixtures.json`. Web search is allowed for implementation questions only (e.g. "numpy
enumerate 2^32 states in batches", "entropy of a discrete distribution estimator"), phrased as
mathematics or software. Interpreter: `/home/sdancer/neo/.venv/bin/python` (numpy, scipy).
Commit as you go. Deliverables: `tables.py`, `run.py`, `results/tables_u{3,4,5,6,7,8}.json`,
`RESULTS.md`, `REPORT.md`. Budget: 100 minutes, up to 8 CPUs.

## Object
`compress(s, B, R) = rounds(s, B, R) + s` is a map on 8 words of width `u` (`arxw.ARX(u)`, vectorised
in `arxw.compress_batch`). Fix two blocks `B` and `B' = B ⊕ e(j,b)` (they differ in bit `b` of word
`j`). For a uniform random state `S`, the word-wise modular output offset
`Δ = compress(S,B,R) − compress(S,B',R) ∈ (Z/2^u)^8` is a random variable. The task is to compute its
probability distribution exactly where that is feasible and to estimate it otherwise, for every
`(u, scaling, r, b)` with `r = R − j` the number of evaluated rounds from word `j` to the end. The
base block is the padding-shaped block in WIDTH.md. The rounds before word `j` form a bijection of
the uniform state, so start at round `j` with a uniform state.

## Tasks
1. Self-check from this workdir: `/home/sdancer/neo/.venv/bin/python arxw.py --selftest` prints `OK`
   (about 20 s). Then at `u = 32`, `r = 2`, top bit of the penultimate word, `2^20` states: the
   distribution has 256 atoms of equal mass — check every atom count against the Poisson 95% interval
   of `2^20/256` (compute the interval in code).
2. Exact enumeration at `u = 3` (all 2^24 states) and `u = 4` (2^32 states in batches of ≤ 2^24;
   report wall time), `r = 1..5`, every bit `b` of word `j`, both scalings (`floor`, `round`). For each
   `(u, scale, r, b)`: the full distribution as a sorted array of `(offset, count)` for `r ≤ 3`, and
   the summary — largest atom `p_max` and its offset, support size, `P₂ = Σ_Δ p_Δ²` (the probability
   that two independent states give the same offset), Shannon entropy.
3. `u = 5`: exact by class counting if you can make it affordable (the last round reads the entering
   state only through specific bits: the sign bits at the projection positions, the selector bits
   `f_top ⊕ g_top`, `b_top ⊕ c_top`, and the carry chains of `e + δ_e`, `a + δ_a`), otherwise `2^26`
   sampled states with the binomial standard error of `p_max` reported; say which you did.
   `u = 6, 7, 8`: `2^24` sampled states, same summary with standard errors.
4. Fit `p_max(u) ≈ 2^(−c·u + k)` over `u = 3..8` for each `(r, b)`; report `(c, k)` with residuals,
   and list the `(r, b)` for which `p_max` does not decrease with `u`.
5. For `r = 2`: compute the projection sets `P₁ = supp(Σ1 e_b)` and `P₀ = supp(Σ0 e_b)` with
   `ARX.projection` and tabulate `p_max` against `|P₁| + |P₀|` and the overlap `|P₁ ∩ P₀|`. Check the
   formula `p_max = 2^(−(|P₁| + |P₀| + 1))` and report every case where it fails, with the reason.
6. Base-block dependence at `r = 3`, `u = 4`: three base blocks (the default, all-zero except word
   `j`, one random); report whether the distribution of `Δ` changes and by how much (total variation
   distance between the three distributions).
7. Reference check of the enumeration code: for one seeded random table `T: {0,1}^{8u} → (Z/2^u)^8`
   (a PRF on the state) at `u = 4`, the offset of `T(S) − T(S)` over a random `S` must be 0 and the
   offset between two independent tables must be uniform on `(Z/2^u)^8`; verify with the same summary
   code.

RESULTS.md: one table per `u` with columns `(r, b, −log₂ p_max, support, −log₂ P₂, entropy, c)`,
every number labelled exact / sampled. REPORT.md: five sentences on how `p_max` scales with `u`.
No application, product or protocol names anywhere in the repository.
