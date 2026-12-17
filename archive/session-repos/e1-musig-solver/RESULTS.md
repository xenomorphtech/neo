# Measured results

Measurements use seeds 0–19, target `t=0`, and the exact sizes from `required_list_size`. Each random instance is solved first, then planted in place with seed `100000 + seed` and solved again. Every planting and every returned tuple is checked independently with `oracle.check`.

Environment: Python 3.14.9, NumPy 2.5.5, `Linux-7.0.0-48-generic-x86_64-with-glibc2.43`. Runs are sequential in one process. Wall times use `time.perf_counter` around `wagner` only; generation, planting, and checking are excluded. Times below are rounded to six decimals; `measurements.jsonl` contains the full recorded precision.

“Peak list” is the largest single retained list, including the inputs. “Peak level” is the largest sum of retained list lengths on one tree frontier, including the input frontier. Both columns are maxima over the 20 seeds. Persistent ancestors and temporary sorting arrays are additional memory; these columns measure rows, not process RSS.

## Random instances

| λ | k | Factor | Size per list | Success | Mean seconds | Max seconds | Peak list | Peak level |
|---:|---:|---:|---:|:---|---:|---:|---:|---:|
| 32 | 4 | 1 | 1626 | 13/20 (65%) | 0.000553 | 0.000786 | 2767 | 6504 |
| 32 | 4 | 2 | 3251 | 20/20 (100%) | 0.001819 | 0.001897 | 10483 | 20815 |
| 32 | 4 | 4 | 6502 | 20/20 (100%) | 0.007193 | 0.007995 | 41718 | 83048 |
| 32 | 8 | 1 | 256 | 7/20 (35%) | 0.000302 | 0.000335 | 299 | 2048 |
| 32 | 8 | 2 | 512 | 20/20 (100%) | 0.000841 | 0.000896 | 4096 | 8192 |
| 32 | 8 | 4 | 1024 | 20/20 (100%) | 0.001882 | 0.001945 | 8192 | 16576 |
| 32 | 16 | 1 | 85 | 20/20 (100%) | 0.000493 | 0.000675 | 680 | 1360 |
| 32 | 16 | 2 | 169 | 20/20 (100%) | 0.000903 | 0.000978 | 1352 | 5408 |
| 32 | 16 | 4 | 338 | 20/20 (100%) | 0.001687 | 0.001994 | 2704 | 14453 |
| 48 | 4 | 1 | 65536 | 13/20 (65%) | 0.024216 | 0.025274 | 65984 | 262144 |
| 48 | 4 | 2 | 131072 | 20/20 (100%) | 0.077822 | 0.081155 | 263154 | 526302 |
| 48 | 4 | 4 | 262144 | 20/20 (100%) | 0.227081 | 0.243368 | 1050811 | 2099186 |
| 48 | 8 | 1 | 4096 | 9/20 (45%) | 0.002346 | 0.002517 | 4349 | 32768 |
| 48 | 8 | 2 | 8192 | 20/20 (100%) | 0.013276 | 0.015176 | 65536 | 131072 |
| 48 | 8 | 4 | 16384 | 20/20 (100%) | 0.041534 | 0.043018 | 131072 | 263425 |
| 48 | 16 | 1 | 777 | 20/20 (100%) | 0.002066 | 0.002152 | 6216 | 12432 |
| 48 | 16 | 2 | 1553 | 20/20 (100%) | 0.006076 | 0.006379 | 12424 | 49696 |
| 48 | 16 | 4 | 3105 | 20/20 (100%) | 0.015778 | 0.016294 | 24840 | 151139 |
| 64 | 4 | 1 | 2642246 | 13/20 (65%) | 1.560089 | 1.723684 | 3333295 | 10568984 |
| 64 | 4 | 2 | 5284492 | 20/20 (100%) | 4.417070 | 4.639566 | 13324790 | 26639369 |
| 64 | 4 | 4 | 10568984 | 20/20 (100%) | 15.541739 | 16.506186 | 53280310 | 106556762 |
| 64 | 8 | 1 | 65536 | 8/20 (40%) | 0.048400 | 0.050341 | 66316 | 524288 |
| 64 | 8 | 2 | 131072 | 20/20 (100%) | 0.306096 | 0.312216 | 1048576 | 2096809 |
| 64 | 8 | 4 | 262144 | 20/20 (100%) | 0.825332 | 0.858517 | 2097152 | 4200071 |
| 64 | 16 | 1 | 7132 | 20/20 (100%) | 0.024012 | 0.024960 | 57056 | 152318 |
| 64 | 16 | 2 | 14264 | 20/20 (100%) | 0.071938 | 0.074635 | 114112 | 456448 |
| 64 | 16 | 4 | 28527 | 20/20 (100%) | 0.203998 | 0.209161 | 228216 | 1591780 |
| 56 | 4 | 2 | 832256 | 20/20 (100%) | 0.670738 | 0.721636 | 2645291 | 5288257 |
| 56 | 8 | 2 | 32768 | 20/20 (100%) | 0.071591 | 0.080194 | 262144 | 524288 |
| 56 | 16 | 2 | 4706 | 20/20 (100%) | 0.018804 | 0.019954 | 37648 | 150592 |
| 56 | 32 | 2 | 1291 | 20/20 (100%) | 0.010312 | 0.010741 | 10328 | 82624 |

## Planted instances

| λ | k | Factor | Size per list | Success | Mean seconds | Max seconds | Peak list | Peak level |
|---:|---:|---:|---:|:---|---:|---:|---:|---:|
| 32 | 4 | 1 | 1626 | 13/20 (65%) | 0.000535 | 0.000611 | 2764 | 6504 |
| 32 | 4 | 2 | 3251 | 20/20 (100%) | 0.001795 | 0.001851 | 10482 | 20815 |
| 32 | 4 | 4 | 6502 | 20/20 (100%) | 0.007243 | 0.008940 | 41724 | 83053 |
| 32 | 8 | 1 | 256 | 7/20 (35%) | 0.000290 | 0.000325 | 299 | 2048 |
| 32 | 8 | 2 | 512 | 20/20 (100%) | 0.000821 | 0.000885 | 4096 | 8192 |
| 32 | 8 | 4 | 1024 | 20/20 (100%) | 0.001873 | 0.001994 | 8192 | 16577 |
| 32 | 16 | 1 | 85 | 20/20 (100%) | 0.000475 | 0.000548 | 680 | 1360 |
| 32 | 16 | 2 | 169 | 20/20 (100%) | 0.000883 | 0.000910 | 1352 | 5408 |
| 32 | 16 | 4 | 338 | 20/20 (100%) | 0.001694 | 0.002766 | 2704 | 14453 |
| 48 | 4 | 1 | 65536 | 13/20 (65%) | 0.024409 | 0.025940 | 65984 | 262144 |
| 48 | 4 | 2 | 131072 | 20/20 (100%) | 0.078494 | 0.081158 | 263155 | 526303 |
| 48 | 4 | 4 | 262144 | 20/20 (100%) | 0.226854 | 0.237121 | 1050811 | 2099184 |
| 48 | 8 | 1 | 4096 | 9/20 (45%) | 0.002330 | 0.002405 | 4349 | 32768 |
| 48 | 8 | 2 | 8192 | 20/20 (100%) | 0.013173 | 0.014188 | 65536 | 131072 |
| 48 | 8 | 4 | 16384 | 20/20 (100%) | 0.041648 | 0.043741 | 131072 | 263433 |
| 48 | 16 | 1 | 777 | 20/20 (100%) | 0.002060 | 0.002109 | 6216 | 12432 |
| 48 | 16 | 2 | 1553 | 20/20 (100%) | 0.006054 | 0.006306 | 12424 | 49696 |
| 48 | 16 | 4 | 3105 | 20/20 (100%) | 0.015753 | 0.016492 | 24840 | 151138 |
| 64 | 4 | 1 | 2642246 | 13/20 (65%) | 1.549844 | 1.740306 | 3333295 | 10568984 |
| 64 | 4 | 2 | 5284492 | 20/20 (100%) | 4.410185 | 4.634217 | 13324790 | 26639366 |
| 64 | 4 | 4 | 10568984 | 20/20 (100%) | 15.485626 | 15.820205 | 53280312 | 106556764 |
| 64 | 8 | 1 | 65536 | 8/20 (40%) | 0.048480 | 0.050040 | 66315 | 524288 |
| 64 | 8 | 2 | 131072 | 20/20 (100%) | 0.307109 | 0.319523 | 1048576 | 2096811 |
| 64 | 8 | 4 | 262144 | 20/20 (100%) | 0.832938 | 0.960289 | 2097152 | 4200069 |
| 64 | 16 | 1 | 7132 | 20/20 (100%) | 0.023948 | 0.024976 | 57056 | 152320 |
| 64 | 16 | 2 | 14264 | 20/20 (100%) | 0.071738 | 0.074692 | 114112 | 456448 |
| 64 | 16 | 4 | 28527 | 20/20 (100%) | 0.203708 | 0.212651 | 228216 | 1591780 |
| 56 | 4 | 2 | 832256 | 20/20 (100%) | 0.670215 | 0.696900 | 2645290 | 5288258 |
| 56 | 8 | 2 | 32768 | 20/20 (100%) | 0.071914 | 0.080268 | 262144 | 524288 |
| 56 | 16 | 2 | 4706 | 20/20 (100%) | 0.018731 | 0.019910 | 37648 | 150592 |
| 56 | 32 | 2 | 1291 | 20/20 (100%) | 0.010286 | 0.010542 | 10328 | 82624 |

## Required performance checks

- `(λ=64, k=16, factor=2)`: 20/20 (100%), maximum 0.074635 s; PASS against 90% and 10 s per instance.
- `(λ=56, k=16, factor=2)`: 20/20 (100%), maximum 0.019954 s; PASS against 95% and 5 s per instance.

Planted success is at least random success in every grid row.
Planting guarantees an existing solution; it does not force the planted tuple through Wagner’s filters. A finite paired sample does not mathematically guarantee ordered empirical rates.

## Filter-bit trade-off

`λ=48, k=8, factor=2, s=8192`, the same seeds and target as above. The default is 12 bits. “Candidate peak” counts all matching pairs in the largest individual join before its output cap. The default cap is `8*s=65536`; each bit below the default doubles it, up to `128*s=1048576`. This bounded expansion lets the sweep show the workspace cost of looser filters.

| Bits per merge | Random success | Planted success | Random mean s | Random max s | Peak list | Peak level | Candidate peak |
|---:|:---|:---|---:|---:|---:|---:|---:|
| 7 | 20/20 (100%) | 20/20 (100%) | 0.311539 | 0.323371 | 1048576 | 2099143 | 2153732720 |
| 9 | 20/20 (100%) | 20/20 (100%) | 0.125400 | 0.130793 | 524288 | 1048576 | 33781329 |
| 10 | 20/20 (100%) | 20/20 (100%) | 0.059516 | 0.062406 | 262144 | 524288 | 4266231 |
| 11 | 20/20 (100%) | 20/20 (100%) | 0.027653 | 0.028410 | 131072 | 262144 | 534116 |
| 12 | 20/20 (100%) | 20/20 (100%) | 0.013276 | 0.015176 | 65536 | 131072 | 67276 |
| 13 | 20/20 (100%) | 20/20 (100%) | 0.004958 | 0.005463 | 8559 | 65536 | 8559 |
| 14 | 4/20 (20%) | 4/20 (20%) | 0.003628 | 0.003883 | 8192 | 65536 | 4274 |
| 15 | 0/20 (0%) | 0/20 (0%) | 0.003593 | 0.004182 | 8192 | 65536 | 2165 |
| 16 | 0/20 (0%) | 0/20 (0%) | 0.003530 | 0.003722 | 8192 | 65536 | 1079 |

Earlier fixed-cap exploration used `8*s` even for loose filters. It measured random/planted success of 3/20 versus 2/20 at 7 bits and 17/20 versus 14/20 at 9 bits. Those superseded measurements are preserved in `fixed_cap_sweep.jsonl` (solver commit `ac45602`). The final deterministic cap rule expands workspace with filter slack; the seeds and planting procedure are unchanged.

Too few bits create excessive pair counts and wider retained levels: without truncation, the usual uniform-residue estimate at 7 bits is `s²/2⁷ = 524288` rows per first-level list and `s⁴/2²¹ = 2147483648` rows per second-level list. These are analytical estimates, not allocated or measured lists. The cap prevents this explosion, at the cost of discarding potentially useful tuples. Too many bits shrink the lists until the final equality join usually has no solution.

## Implementation and interpretation

At each nonfinal level, adjacent centered-residue lists are joined on complementary low bits. For an accepted pair the exact integer quotient `(a+b)/2**b` is stored. Division is multiplication by the inverse of `2**b` modulo odd `q`; the target is shifted into the last leaf, so the final modular join targets zero. Thus the filters remove new bits at each level, without replacing the prime modulus by `2**λ` or incorrectly reducing before testing divisibility.

All qualifying pairs are counted, but each internal list retains at most `8*ceil(mean(input sizes))` evenly spaced matches at the default filter width. Each bit below that width doubles the cap, bounded by `128*ceil(mean(input sizes))`. This explicit truncation is needed to meet the requested linear-memory bound when factors exceed one or filters are too loose. It makes Wagner heuristic. Keeping every qualifying pair and guaranteeing linear memory for arbitrary inputs are incompatible (for example, all-zero lists have `s²` matches). Index tuples are preserved through persistent binary backpointers and expanded to original indices for the result.

Sorts, bounded vectorized joins and bounded bucket tables take `O(N log N)` per level and `O(N log k)` total storage, where `N` is total input length. Small `filter_bits` never cause unbounded pair materialization. These bounds count arithmetic operations; Python big-integer costs also depend on modulus size. A `None` result from Wagner does not prove that no solution exists. `mitm` is exhaustive for `k=2,4`.

For `λ=64`, `q=18446744073709551629` exceeds uint64. The oracle uses exact 65-bit rejection sampling and promotes exceptional values to Python integers. The solver uses overflow-safe quotient arithmetic and exact integer fallbacks.

Prime moduli used: `λ=32: q=4294967311`, `λ=48: q=281474976710677`, `λ=56: q=72057594037928017`, `λ=64: q=18446744073709551629`.

The full-size benchmark validates planting and returned tuples on every instance. Exhaustive MITM oracle checks use small instances, including exhaustive grouped versions for k>4; the huge benchmark lists are not passed to the quadratic-memory reference. See `TESTS.md` for exact coverage and commands.
