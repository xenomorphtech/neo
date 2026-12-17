# Running and validating the solver

Use the requested interpreter (Python 3.14.9, NumPy 2.5.5 in this run):

```sh
/home/sdancer/neo/.venv/bin/python ksum.py
```

With that environment activated, `python ksum.py` runs the same self-test. No web access, external packages beyond NumPy, or global RNG initialization is required.

Recorded self-test output:

```text
PASS: 65 planted oracle trials across 13 settings; 40 default + 40 unfiltered lam=24 agreements; 340 small exact comparisons; 10 dense planted solves; boundaries/determinism/validation; 3.894s
lam=24 default-filter successes: 10/40; exhaustive reference: 20/40 (heuristic false negatives are expected with tiny lists)
```

The second line refers specifically to the separate eight-element-list tests. The 40 default-filter comparisons at the intended list sizes all agree with MITM. Exact default agreement is an observed result for these fixed seeds, not a general guarantee for a heuristic algorithm.

## Coverage

- **Planted oracle:** five seeds for every `(λ,k)` in `{32,48,64} × {4,8,16}` and `56 × {4,8,16,32}`. Two-element original lists keep exhaustive checking affordable. Each `plant` result passes `check`. Four contiguous groups enumerate every original index combination; `mitm` on these four group lists finds a solution, which is expanded and checked against the original lists. This also independently validates planting when original `k>4`, where the direct MITM API is unsupported.
- **Default Wagner versus MITM:** 20 seeds each at `λ=24, k=2,4`, using `required_list_size(..., factor=2)`, with alternating random and planted instances. All 40 presence/absence decisions agree; every returned tuple is checked.
- **Exact unfiltered agreement:** another 40 cases at `λ=24` use eight elements per list and `filter_bits=0`. Every half-list Cartesian product fits the retention bound, so Wagner is exhaustive for these cases. Its decisions agree with MITM, and `solve` also agrees. Default filters on these deliberately undersized lists may miss planted solutions.
- **Small exhaustive comparisons:** 20 seeds, four lists of length four, modulus 17, and every target: 340 exact agreement checks, including duplicate values and unsatisfiable cases.
- **Dense planted trees:** ten requested settings use full factor-two sizes and a nonzero target. All ten return checked solutions. The three expensive four-list settings at `λ≥48` use small exhaustive tests in the self-test and full sizes in the measurement grid.
- **Arithmetic boundaries:** centering around `q//2`, signed and unsigned 64-bit boundaries, nonzero targets, primes above `2**64`, Python-integer coercion, and 127-bit arithmetic with an 80-bit filter. Planting `q-1` above uint64 must promote storage rather than wrap.
- **API and memory behavior:** empty lists, invalid list counts, malformed/negative indices, singleton lists, modulus two, duplicate lists with uneven lengths, seeded replay, input immutability during solving, and unchanged Python/NumPy global RNG state.

`mitm` is exhaustive only for its supported `k=2,4`. The huge full-size benchmark instances are not sent to a quadratic-memory reference: for the largest size that would require around `10**14` half-list entries. Every full-size planting and every returned Wagner tuple is nevertheless independently checked.

## Reproducing the measurements

```sh
/home/sdancer/neo/.venv/bin/python benchmark.py --full --output measurements.jsonl
/home/sdancer/neo/.venv/bin/python benchmark.py --sweep --output measurements.jsonl
/home/sdancer/neo/.venv/bin/python benchmark.py --report --output measurements.jsonl
```

The first command measures 31 configurations, each with 20 random and 20 paired planted instances. The sweep adds eight new filter settings; its default 12-bit setting reuses the grid row. There are 1,560 unique recorded solver calls when complete. The report command requires exactly seeds 0–19 for every reported row and rejects duplicate records.

Existing complete records are skipped, allowing interrupted runs to resume. To measure afresh, use a different output filename in all three commands. The report is written to `RESULTS.md`; full-precision individual times and per-level retained/candidate counts remain in the JSONL file. Earlier fixed-cap exploration is preserved separately in `fixed_cap_sweep.jsonl`, using commit `ac45602`; final tables use the documented adaptive cap. Sequential runs avoid benchmark workers competing with one another. Wall time excludes instance generation, planting, and verification.

A short pilot is also available:

```sh
/home/sdancer/neo/.venv/bin/python benchmark.py --pilot --output pilot.jsonl
```

## API conventions

```python
from ksum import solve, required_list_size, wagner, mitm
from oracle import random_lists, plant, check

size = required_list_size(32, 8)
lists, q = random_lists(32, 8, size, seed=0)
planted_indices = plant(lists, t=123, q=q, seed=1)
assert check(lists, 123, q, planted_indices)
indices = solve(lists, 123, q)
assert indices is None or check(lists, 123, q, indices)
```

`random_lists` returns `(lists, q)` and supports integer `λ` from 1 through 64. `next_prime(n)` returns a prime strictly greater than `n`, using deterministic Miller–Rabin in its documented range. The solver accepts larger prime moduli through Python-integer fallbacks; primality of a caller-supplied modulus is assumed.

`plant` mutates only the selected last-list value, promoting that array if necessary. `wagner` and `solve` return original zero-based indices. `solve` uses exhaustive MITM for two lists and four-list inputs with at most one million entries in the first half product; otherwise it uses Wagner. A heuristic failure is reported as `None`.

For odd moduli, each internal merge tests `a+b ≡ 0 (mod 2**filter_bits)` in the current centered/quotient representation, then stores the exact quotient. The final join targets the shifted target zero modulo the original prime. Qualifying pairs are counted using sorted complementary residues; internal output is limited to `8*ceil(mean(input list lengths))` matches per node at the default filter width. Each bit below that width doubles this cap, up to `128*ceil(mean(input list lengths))`. This deterministic expansion exposes the workspace trade-off of loose filters while preserving a linear-memory bound. Persistent backpointers preserve each original index tuple. This bounds storage even on all-zero inputs, where retaining every pair would be quadratic. `wagner.last_stats` exposes the most recent call's filter width, cap, per-level lengths and pair counts, and peak widths; concurrent calls should not rely on this shared diagnostic attribute.
