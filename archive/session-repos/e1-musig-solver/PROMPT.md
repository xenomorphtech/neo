# Numerical task: a k-list modular sum solver (generalized birthday) with a planted-instance oracle

You are a numerical-software engineer. Work only inside this git repository (it is empty except this
file). Do NOT use web search. Python at `/home/sdancer/.hermes/cache/scratch/../bip340-research` —
use `/home/sdancer/neo/.venv/bin/python` (numpy available). Commit as you go. Deliverables:
`ksum.py`, `oracle.py`, `RESULTS.md`, `TESTS.md`. Budget: 40 minutes.

## Problem

Given `k` lists `L₁, …, L_k` of integers in `Z_q` (`q` prime, `λ = log₂ q` bits), and a target `t ∈ Z_q`,
find indices `i₁, …, i_k` with `L₁[i₁] + … + L_k[i_k] ≡ t (mod q)`, or report failure. This is Wagner's
k-list generalized-birthday problem. `k` is a power of two.

## Deliverable 1 — `ksum.py`

* `solve(lists, t, q) -> list[int] | None` — returns one index per list, or `None`.
* `required_list_size(lam, k, factor=2.0) -> int` — `ceil(factor * 2**(lam / (1 + log2(k))))`.
* `wagner(lists, t, q, filter_bits=None)` — the level-wise tree merge: pair adjacent lists, keep pairs
  whose sum is ≡ 0 on the low `filter_bits` bits (default `lam // (1 + log2 k)`), join to the next
  level, final level joins against `t`. Must keep the index tuples through every merge.
* `mitm(lists, t, q)` — meet-in-the-middle reference for `k = 2` and `k = 4` (dictionary on half the
  lists), exhaustive in the sense that it finds a solution whenever one exists in the given lists.
* Deterministic given a seed; no global RNG state. Pure Python + numpy; sort-based merges, O(n log n)
  per level. Keep memory ≈ O(total list size × levels).

## Deliverable 2 — `oracle.py` (planted instances)

* `random_lists(lam, k, size, seed)` — uniform random values in `[0, q)` with `q = next_prime(2**lam)`.
* `plant(lists, t, q, seed)` — picks one random index per list and adjusts the LAST list's chosen element
  so that the chosen tuple sums to `t` exactly (returns the planted indices).
* `check(lists, t, q, idx)` — verifies `sum ≡ t (mod q)`.

Self-check the oracle before trusting it: `plant` then `check` must pass; `mitm` must find a solution on
every planted instance (it is exhaustive on the lists, so a planted instance guarantees success);
`wagner` must find a solution on a planted instance at least as often as the random-instance success
rate (the planted solution is not special for Wagner; report both rates).

## Deliverable 3 — measurements (`RESULTS.md`)

For `lam ∈ {32, 48, 64}`, `k ∈ {4, 8, 16}`, list size `s = required_list_size(lam, k, factor)` for
`factor ∈ {1, 2, 4}`: success rate of `wagner` on random instances over 20 seeds, wall time, peak list
size at the widest level. Then the same at `lam = 56, k ∈ {4, 8, 16, 32}, factor = 2` (the
demonstration regime). Success criterion: at `lam = 64, k = 16, factor = 2` success ≥ 90 % within 10 s
per instance; at `lam = 56, k = 16, factor = 2` success ≥ 95 % within 5 s.

Also report: the empirical success rate as a function of `filter_bits` for one setting (lam = 48, k = 8),
showing the trade-off (too few filter bits → widest level explodes; too many → no survivor at the end).

## Deliverable 4 — `TESTS.md`

How to run: `python ksum.py` runs a self-test (planted instances for every (lam, k), mitm vs wagner
agreement on k = 2, 4 at lam = 24). Record the measured tables in RESULTS.md with exact numbers.
