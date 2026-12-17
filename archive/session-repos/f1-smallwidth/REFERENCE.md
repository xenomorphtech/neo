# Random-table reference check

Sampled 16,777,216 distinct u=4 states using seed 20261216; both tables are fixed, lazily evaluated pseudorandom functions with separate keys. The identical-table offset is always zero. Both offset arrays were independently regenerated in the native kernel and passed through its shared sort/count/statistics path; support, modal count and tie choice, P2, and entropy agree with the Python summary function.

| check | method | p_max | support | P2 (empirical) | entropy |
|---|---|---:|---:|---:|---:|
| same table | sampled | 1 | 1 | 1 | -0.000000000 |
| independent tables | sampled | 1.78813934326e-07 | 16744461 | 5.9837674371e-08 | 23.996093455 |

The independent-table collision count is 32,796, versus the uniform-ensemble expectation 32767.998047 and Poisson 95% interval [32414, 33123]. The unbiased collision estimate of P2 is 2.3302960951e-10, versus the uniform value 2.32830643654e-10. All eight word-marginal uniformity tests and counts are stored in the JSON.

Exact equality of atom masses is not the correct requirement for one fixed random table pair: even exhaustive sampling of 2^32 inputs gives random occupancies (mean one per output). Uniformity holds over the random-table ensemble. At this sample size, empirical support and entropy are bounded by 2^24 and 24 bits; they cannot recover population support 2^32 or entropy 32 bits.
