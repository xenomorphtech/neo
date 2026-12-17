# Measurement task: kernel dimensions of a GF(2) linear system defined by an ARX round with fixed constants

You are a numerical-software engineer doing exact linear algebra over GF(2). Work only inside this git
repository; read only files in it: `arxw.py` (width-parameterised ARX map; `--selftest`; code
authoritative), `WIDTH.md`. Web search is allowed for implementation questions (bit-packed Gaussian
elimination over GF(2), Möbius transform), never with application or product names. Interpreter:
`/home/sdancer/neo/.venv/bin/python` (numpy; z3 optional). Commit as you go.
Deliverables: `kernel.py`, `run.py`, `results/kernels.json`, `RESULTS.md`, `REPORT.md`.
Budget: 90 minutes, up to 8 CPUs. Nothing longer than ~5 s in the foreground; use `nohup … &` and poll.

## The linear system
Let `F : (Z/2^u)^8 → (Z/2^u)^8` be one round of arxw from a fixed state (`rounds(s, B, 1)` with the
block word `B[0]` fixed), or `r` rounds (`rounds(s, B, r)`, `r = 2, 3, 4`), or the single step
functions `Σ1`, `Ch(·, f, g)` with fixed `f, g`, `t1(·)`, etc. A Boolean function `g` on the `8u`
input bits with algebraic degree ≤ d has `N(d, u) = Σ_{j≤d} C(8u, j)` ANF coefficients. The condition

    g(F(x)) = g(x) ⊕ c      for every input x,   with c ∈ {0, 1} fixed,

is LINEAR in the coefficients of `g`: for each `x` it is one GF(2) equation. For `c = 0` the space
contains the constants `0, 1`; report the dimension minus those. (A function `g` with `c = 0` is an
invariant of `F`; with `c = 1` it is an anti-invariant: `g` flips every round, so `g` is periodic of
period 2 under iteration.)

## Tasks
1. Self-check: `arxw.py --selftest` prints `OK`. Then validate the pipeline on a known case: for
   `F` = one round with the round constant replaced by 0 and `Ch`, `Maj` replaced by XOR of their
   inputs, `Σ1`, `Σ0` replaced by the identity — the parity of each word is invariant; your kernel must
   contain the 8 word parities at `d = 1`, `c = 0`. Report the dimension.
2. **Dimensions.** For `u = 3, 4, 5, 6` (all `2^(8u)` equations; at `u = 6` use a random subset of
   `2^20` equations and confirm the kernel is stable under a second subset), `d = 1, 2, 3`, `c ∈ {0,1}`,
   for: (a) each single step function; (b) one round, for ALL 64 round constants `K[t]` truncated to
   `u` bits (does the dimension depend on the constant?); (c) `r = 2, 3, 4` rounds with the first `r`
   constants. Bit-packed elimination (uint64 columns) or a Möbius-transform evaluation of
   `g(F(x)) ⊕ g(x) ⊕ c` for all `x` at once.
3. **Reference.** For a seeded random function `F* : {0,1}^{8u} → {0,1}^{8u}` (a PRF on `x`), the
   kernel at `d = 1, 2, 3` must be exactly the constants' space at `u = 3, 4` — verify.
4. **Width curve.** For every non-trivial kernel found (dimension > 0 beyond constants), tabulate the
   dimension against `u`; report whether it persists at every width or vanishes; for the ones that
   persist, write the function `g` explicitly (which input bits, which monomials).
5. **Two-round anti-invariants.** For `c = 1`: an anti-invariant of one round composed with itself
   gives an invariant of two rounds; list the anti-invariants of one round (if any) that are not
   invariants (i.e. genuine period-2 behaviour) and check them on the two-round map.

RESULTS.md: table (object, u, d, c) → dimension (minus constants), and the explicit `g` for every
non-zero entry. REPORT.md: five sentences on what the dimensions say about the round function with
its constants. No application or product names anywhere in the repository.
