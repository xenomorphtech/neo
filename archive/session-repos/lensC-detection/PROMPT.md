# Statistics research task: detecting structured deviations in a 256-bit output generator

You are a statistician/engineer. Work only inside this git repository; read only files
in this repository. Do NOT use web search. Use the Python interpreter at
`/home/sdancer/neo/.venv/bin/python` (numpy, scipy, sympy, z3 already installed); do not
install anything else. Commit your work as you go (`git add -A && git commit`).

Deliverables: `REPORT.md`, a test library `detect.py`, a planted-weakness generator
module `planted.py`, a driver `run_tests.py`, and `RESULTS.md` with measured tables.

## Setting

A black-box generator `G` produces, for `i = 1..N`, a pair `(c_i, y_i)` where
`c_i in {0,1}^256` is a public "context" value and `y_i in {0,1}^256` is an output.
Internally `G` also depends on a hidden fixed secret value `d`. We want to test
`H0: y is uniform on {0,1}^256 and independent of c` against structured alternatives.

## Required tests

For each test give: the statistic, its exact or asymptotic null distribution, the sample
complexity `N` needed to detect an effect size `eps` with probability `1 - delta`, and a
numpy implementation that scales to `N = 2^20` with 256-bit values (bit-pack as
`np.uint64 x 4` or `uint8 x 32`).

 T1 fixed-bit bias: for each of the 256 bit positions `j`, the bias of bit `j` of `y`.
    Null: binomial; report the chi-square/Bonferroni and the Benjamini-Hochberg variants.
 T2 word uniformity: chi-square over the 256 byte values, and over pairs of bytes.
 T3 affine correlation: does there exist `(u, v)` with `v` of low Hamming weight (<= 3)
    and `u` of low weight (<= 3) such that `<u, y> XOR <v, c>` is biased? Use a
    Walsh-Hadamard / FWHT approach (numpy FFT-based) over a restricted family, give the
    sample complexity for bias `eps` with probability `1 - delta`, and the total
    complexity. Implement and run it.
 T4 entropy compression: collision-count (birthday) statistics and distinct-count
    estimators for "effective support smaller than 2^256". State explicitly what `N`
    is needed to detect support sizes `2^256/2`, `2^200`, `2^128`; and explain honestly
    that for support sizes close to `2^256` no feasible `N` detects it.
 T5 serial dependence: correlation between `y_i` and `y_{i+1}` (consecutive draws),
    and correlation between `y` across different contexts sharing the same index; give
    the statistic and its null.
 T6 stuck bits: for each bit position `j`, test whether `y_i[j]` is constant across
    all `i` (more powerful than T1 when the alternative is "always 0/always 1" or
    "constant for a long run"). Give the run-length statistic and its null.

## Ground truth: planted-weakness generators (`planted.py`)

 G0 (null): `y = SHA-256(c || m_i)` using `hashlib`.
 G1 (planted bias): as G0, but bit 0 of `y` is overwritten by bit 0 of `c` with
    probability 3/4 (so bias `eps = 1/4` on that affine relation).
 G2 (structurally weak hash): a from-scratch implementation of the standard SHA-256
    round function (message schedule, 64 rounds, padding) in pure Python, parameterised
    by the number of rounds `R`. Validate: with `R = 64` it must reproduce
    `hashlib.sha256` on at least 50 random test vectors of lengths 0..200 bytes
    (put this in `test_sha256.py`). Then use `R in {1, 2, 3, 4}` as the structurally
    weak generator. Also include a variant G2b with `R = 64` but with the message
    schedule's `σ0` rotation constants altered (a "near-miss" implementation) so that
    the output is still a deterministic 256-bit function but structurally different.

## Driver (`run_tests.py`)

Run T1-T6 on G0, G1, G2 (R = 1, 2, 3, 4) and G2b at `N in {2^12, 2^16, 2^20}` with
20 seeds each. Record for each (generator, N, test, seed) the statistic, the p-value,
and the detection decision at family-wise level 0.01. Output `RESULTS.md` tables:
detection rate per (generator, test, N). The whole run must finish in under 15 minutes
on a laptop CPU; if T3 at `N = 2^20` is too slow, restrict to `N = 2^16` for T3 and say so.

In `REPORT.md`, interpret the tables: which tests detect which planted weakness at
which `N`, which weaknesses are undetectable at any feasible `N` (and why), and what
this implies about the power of such a test suite to rule out a structural deviation
that is not present in the planted catalogue.

## Style requirements
- Every statistical claim with its derivation or a precise citation of the classical
  result name (no web search needed; derive what you can).
- Self-contained code; no external product, protocol or standard names beyond "SHA-256"
  as the name of the classical hash function you re-implement.
