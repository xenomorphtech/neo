# Exhaustive toy results

Run `python3 counterexamples.py > RESULTS.md` to reproduce this file.
All toy parameters are fixed in the script. See Section 5 of REPORT.md for the proofs.

| Toy | Planted weakness | Statistic | Observed | Flag at or above |
|---|---|---|---:|---:|
| Mask | Inner block drops four bits | Equal t pairs | 1920 | 1024 |
| Bias | Outer data block drops four bits | Equal y pairs | 1920 | 1024 |
| Correlation | Inner block fixes one bit | Absolute bit correlation | 1 | 0.25 |

For every toy, all 16,777,216 state-block pairs were checked. Each output occurs
256 times at every fixed state and once at every fixed block. Each block also
induces a permutation before feed-forward.

Pair counts use all 32,640 unordered pairs of distinct a values at d = 0x35.
Mask has 16 distinct t values. Bias has 256 distinct t values and 16 distinct y
values. Correlation has 128 inner values. Its statistic uses all 65,536 (d,a)
pairs and compares bit 0 of d with bit 1 of y, numbered from the low end.
All tests fix p = 0x42 and use an empty m.

The thresholds use independent uniform words as the reference for the measured
map. They are diagnostics for these synthetic examples, without a claim of
calibration for a random iterated construction.
