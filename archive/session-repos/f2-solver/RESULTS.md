# Planted sum measurements

Computed largest 57-bit prime: **144115188075855859**. Deterministic primality tests also reject every larger odd integer below 2^57.

These experiments do **not** confirm the two proposed bounded-target threshold claims. The supplied tree returns exact modular equality. Its low-bit filters do not provide an output-error tolerance. An interval target admits every exact-T solution, so valid-solution success and planted-witness recovery are different measurements. The enumeration/brute-force comparison also needs a specified cost per candidate; equal-cost enumeration of a square-root-sized set is cheaper than enumeration of the whole field.

## Method and limits

* Lists are independent uniform residues stored as signed 64-bit arrays. Ordinary sum planting changes one selected list entry. Off-set planting chooses list entries first, then fixes one symmetric off-diagonal matrix entry. The diagonal is zero. Default planted signs are all +1; an additional tree audit plants alternating signs while the solver still searches all +1. Seeds, individual outcomes, residuals, tree statistics, and lattice basis parameters are in the JSON files.
* The fixed-pattern tree computes Q(z) and solves sum z_i*f_i = T-Q(z). This exactly accounts for every quadratic term for that pattern; no pair term is dropped. It searches a valid subset of the off-set problem. It is not an exhaustive reduction covering all unknown signs. For variable signs, merging arbitrary independent quadratic contributions would require enforcing their shared signs.
* The general lattice includes signed list-choice coordinates x_ij and product coordinates y_ih. Decoding requires at most one nonzero x per list, z_i=sum_j x_ij, and y_ih=z_i*z_h. These nonlinear constraints are checked after reduction. The fixed lattice instead fixes the public signs and uses differences from entry zero. The pattern lattice enumerates sign/support patterns and charges every reduction to its runtime.
* Every returned result passes an independent modular verifier. Solvers receive no planted choices. “z correct” counts exact equality with the planted sign vector; “witness” additionally requires all active list indices. For ordinary sums, the sign vector is fixed by definition. Finding another valid witness is a success.
* Each threshold row uses 10 trials. A passing threshold means at least 5/10 on the tested powers-of-two grid; it is not a certified population median or a minimum over arbitrary integer sizes. JSON summaries include Wilson 95% intervals. The 20-trial dense reliability gates are distinct from these deliberately lower-success threshold experiments.
* Times are measured solver wall seconds, including LLL import/fallback and candidate decoding, excluding instance generation. They are means with three worker processes per stage and numerical library threads set to one; overlapping stages used at most six workers. LLL uses the installed exact-domain implementation, with an exact rational implementation after its internal assertion fails. A chosen dimension cap of 66 bounds this experiment; excluded jobs have no measured success or time.
* “Not run” and “dimension cap” are missing measurements, never failures. The full requested lattice curves at the tree list sizes are **not measured**: these explicit embeddings have tens of thousands to millions of coordinates. No scalable lattice result is inferred from the small-list measurements.

## Reliability gates

| Solver | n | ℓ | s | Success | Mean seconds | z correct | Witness | Gate |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| ksum_tree | 4 | 20 | 0 | 20/20 | 3.865518 | 20/20 | 0/20 | pass |
| ros_tree | 4 | 20 | 0 | 20/20 | 3.992637 | 20/20 | 0/20 | pass |
| plain | 4 | 20 | 4 | 20/20 | 3.066208 | 20/20 | 0/20 | pass |
| enumeration | 8 | 16 | 4 | 20/20 | 0.735030 | 20/20 | 0/20 | pass |
| fixed_lattice | 2 | 1 | 0 | 20/20 | 0.044185 | 20/20 | 20/20 | pass |
| general_lattice | 2 | 1 | 0 | 20/20 | 0.007599 | 20/20 | 20/20 | pass |
| fixed_bounded_lattice | 2 | 1 | 24 | 20/20 | 0.003461 | 20/20 | 20/20 | pass |
| general_bounded_lattice | 2 | 1 | 24 | 20/20 | 0.021036 | 20/20 | 20/20 | pass |
| fixed_lattice | 2 | 0 | 0 | 20/20 | 0.083935 | 20/20 | 20/20 | pass |
| general_lattice | 2 | 0 | 0 | 20/20 | 0.009073 | 20/20 | 20/20 | pass |
| pattern_lattice (mixed planting) | 2 | 1 | 0 | 20/20 | 0.030340 | 20/20 | 20/20 | pass |
| ros_tree (mixed planting) | 4 | 20 | 0 | 20/20 | 5.494689 | 0/20 | 0/20 | pass |

Independent exhaustive agreement: 40/40 planted cases with two or four lists, size four; 4 exact determinant/volume checks. Strict verifier rejection cases are exercised in `bench.py validate`. The data audit recomputed 201 summaries from 2170 raw solver trial records and checked the reported grid minima.

## Tree thresholds

The formula and constant factors below are **derived comparisons**, not measured timings: N₀ = p^(1/(1+log₂ n)); factor = measured passing grid size / N₀.

| Solver | n | ℓ | Size | Success | Formula N₀ | Factor |
|---|---:|---:|---:|---:|---:|---:|
| ksum_tree | 4 | 19 | 524288 | 9/10 | 524288.000 | 1.0000 |
| ksum_tree | 8 | 15 | 32768 | 10/10 | 19483.969 | 1.6818 |
| ksum_tree | 16 | 12 | 4096 | 10/10 | 2702.352 | 1.5157 |
| ros_tree | 4 | 19 | 524288 | 8/10 | 524288.000 | 1.0000 |
| ros_tree | 8 | 15 | 32768 | 10/10 | 19483.969 | 1.6818 |
| ros_tree | 16 | 12 | 4096 | 10/10 | 2702.352 | 1.5157 |
| ros_tree_signed_plant | 4 | 19 | 524288 | 7/10 | 524288.000 | 1.0000 |
| ros_tree_signed_plant | 8 | 15 | 32768 | 10/10 | 19483.969 | 1.6818 |
| ros_tree_signed_plant | 16 | 12 | 4096 | 10/10 | 2702.352 | 1.5157 |

## Solver: ksum_tree

| n | ℓ | s | Success | Mean seconds | z correct | Witness | Notes |
|---:|---:|---:|---:|---:|---:|---:|---|
| 4 | 17 | 0 | 0/10 | 0.220757 | 0/10 | 0/10 |  |
| 4 | 18 | 0 | 1/10 | 0.544984 | 1/10 | 0/10 |  |
| 4 | 19 | 0 | 9/10 | 1.667020 | 9/10 | 0/10 |  |
| 8 | 12 | 0 | 0/10 | 0.021218 | 0/10 | 0/10 |  |
| 8 | 13 | 0 | 0/10 | 0.043444 | 0/10 | 0/10 |  |
| 8 | 14 | 0 | 3/10 | 0.085057 | 3/10 | 0/10 |  |
| 8 | 15 | 0 | 10/10 | 0.297712 | 10/10 | 0/10 |  |
| 16 | 9 | 0 | 0/10 | 0.004683 | 0/10 | 0/10 |  |
| 16 | 10 | 0 | 0/10 | 0.008079 | 0/10 | 0/10 |  |
| 16 | 11 | 0 | 0/10 | 0.021327 | 0/10 | 0/10 |  |
| 16 | 12 | 0 | 10/10 | 0.082422 | 10/10 | 0/10 |  |

## Solver: ros_tree

| n | ℓ | s | Success | Mean seconds | z correct | Witness | Notes |
|---:|---:|---:|---:|---:|---:|---:|---|
| 4 | 17 | 0 | 0/10 | 0.270578 | 0/10 | 0/10 |  |
| 4 | 18 | 0 | 2/10 | 0.657298 | 2/10 | 0/10 |  |
| 4 | 19 | 0 | 8/10 | 1.740636 | 8/10 | 0/10 |  |
| 8 | 12 | 0 | 0/10 | 0.017215 | 0/10 | 0/10 |  |
| 8 | 13 | 0 | 0/10 | 0.031980 | 0/10 | 0/10 |  |
| 8 | 14 | 0 | 3/10 | 0.070066 | 3/10 | 0/10 |  |
| 8 | 15 | 0 | 10/10 | 0.308375 | 10/10 | 0/10 |  |
| 16 | 9 | 0 | 0/10 | 0.004777 | 0/10 | 0/10 |  |
| 16 | 10 | 0 | 0/10 | 0.008608 | 0/10 | 0/10 |  |
| 16 | 11 | 0 | 2/10 | 0.019252 | 2/10 | 0/10 |  |
| 16 | 12 | 0 | 10/10 | 0.071055 | 10/10 | 0/10 |  |
| 4 | 17 | 0 | 0/10 | 0.396557 | 0/10 | 0/10 | planted signs [1, -1, 1, -1] |
| 4 | 18 | 0 | 1/10 | 1.313358 | 0/10 | 0/10 | planted signs [1, -1, 1, -1] |
| 4 | 19 | 0 | 7/10 | 2.924530 | 0/10 | 0/10 | planted signs [1, -1, 1, -1] |
| 8 | 12 | 0 | 0/10 | 0.045957 | 0/10 | 0/10 | planted signs [1, -1, 1, -1, 1, -1, 1, -1] |
| 8 | 13 | 0 | 0/10 | 0.115768 | 0/10 | 0/10 | planted signs [1, -1, 1, -1, 1, -1, 1, -1] |
| 8 | 14 | 0 | 2/10 | 0.189014 | 0/10 | 0/10 | planted signs [1, -1, 1, -1, 1, -1, 1, -1] |
| 8 | 15 | 0 | 10/10 | 0.354844 | 0/10 | 0/10 | planted signs [1, -1, 1, -1, 1, -1, 1, -1] |
| 16 | 9 | 0 | 0/10 | 0.012303 | 0/10 | 0/10 | planted signs [1, -1, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1] |
| 16 | 10 | 0 | 0/10 | 0.017655 | 0/10 | 0/10 | planted signs [1, -1, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1] |
| 16 | 11 | 0 | 0/10 | 0.035453 | 0/10 | 0/10 | planted signs [1, -1, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1] |
| 16 | 12 | 0 | 10/10 | 0.110076 | 0/10 | 0/10 | planted signs [1, -1, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1] |

## Solver: fixed_lattice

| n | ℓ | s | Success | Mean seconds | z correct | Witness | Notes |
|---:|---:|---:|---:|---:|---:|---:|---|
| 2 | 0 | 0 | 10/10 | 0.115407 | 10/10 | 10/10 | d=2 |
| 2 | 1 | 0 | 10/10 | 0.003427 | 10/10 | 10/10 | d=4 |
| 2 | 2 | 0 | 10/10 | 0.025538 | 10/10 | 10/10 | d=8 |
| 2 | 3 | 0 | 10/10 | 0.109305 | 10/10 | 10/10 | d=16 |
| 4 | 1 | 0 | 10/10 | 0.008738 | 10/10 | 10/10 | d=6 |
| 4 | 2 | 0 | 10/10 | 0.119412 | 10/10 | 10/10 | d=14 |
| 4 | 3 | 0 | 10/10 | 0.402675 | 10/10 | 10/10 | d=30 |
| 8 | 1 | 0 | 10/10 | 0.056488 | 10/10 | 10/10 | d=10 |
| 8 | 2 | 0 | 10/10 | 0.343030 | 10/10 | 10/10 | d=26 |
| 8 | 3 | 0 | 0/10 | 1.919129 | 0/10 | 0/10 | d=58 |
| 16 | 1 | 0 | 10/10 | 0.236883 | 10/10 | 10/10 | d=18 |
| 16 | 2 | 0 | 0/10 | 1.711602 | 0/10 | 0/10 | d=50 |
| 16 | 3 | 0 | unmeasured (0 trials) | — | — | — | dimension_cap; d=114 |

## Solver: general_lattice

| n | ℓ | s | Success | Mean seconds | z correct | Witness | Notes |
|---:|---:|---:|---:|---:|---:|---:|---|
| 2 | 0 | 0 | 10/10 | 0.005688 | 10/10 | 10/10 | d=5 |
| 2 | 1 | 0 | 10/10 | 0.012554 | 10/10 | 10/10 | d=7 |
| 2 | 2 | 0 | 10/10 | 0.084232 | 10/10 | 10/10 | d=11 |
| 2 | 3 | 0 | 10/10 | 0.204831 | 10/10 | 10/10 | d=19 |
| 4 | 1 | 0 | 10/10 | 0.226911 | 10/10 | 10/10 | d=16 |
| 4 | 2 | 0 | 10/10 | 0.612369 | 10/10 | 10/10 | d=24 |
| 4 | 3 | 0 | 0/10 | 1.243353 | 0/10 | 0/10 | d=40 |
| 8 | 1 | 0 | 0/10 | 1.771956 | 0/10 | 0/10 | d=46 |
| 8 | 2 | 0 | 0/10 | 2.806930 | 0/10 | 0/10 | d=62 |
| 8 | 3 | 0 | unmeasured (0 trials) | — | — | — | dimension_cap; d=94 |
| 16 | 1 | 0 | unmeasured (0 trials) | — | — | — | dimension_cap; d=154 |
| 16 | 2 | 0 | unmeasured (0 trials) | — | — | — | dimension_cap; d=186 |
| 16 | 3 | 0 | unmeasured (0 trials) | — | — | — | dimension_cap; d=250 |
| 2 | 1 | 0 | 20/20 | 0.017501 | 20/20 | 20/20 | planted signs [1, -1] |
| 4 | 1 | 0 | 20/20 | 0.246095 | 20/20 | 20/20 | planted signs [1, 0, -1, 1] |

## Solver: pattern_lattice

| n | ℓ | s | Success | Mean seconds | z correct | Witness | Notes |
|---:|---:|---:|---:|---:|---:|---:|---|
| 2 | 1 | 0 | 20/20 | 0.040500 | 20/20 | 20/20 | planted signs [1, -1] |
| 4 | 1 | 0 | 20/20 | 0.590957 | 20/20 | 20/20 | planted signs [1, 0, -1, 1] |

## Solver: plain

| n | ℓ | s | Success | Mean seconds | z correct | Witness | Notes |
|---:|---:|---:|---:|---:|---:|---:|---|
| 4 | 17 | 0 | 0/10 | 0.437634 | 0/10 | 0/10 |  |
| 4 | 18 | 0 | 0/10 | 0.962041 | 0/10 | 0/10 |  |
| 4 | 19 | 0 | 9/10 | 2.175669 | 9/10 | 0/10 |  |
| 4 | 17 | 4 | 0/10 | 0.416137 | 0/10 | 0/10 |  |
| 4 | 18 | 4 | 1/10 | 1.151342 | 1/10 | 0/10 |  |
| 4 | 19 | 4 | 9/10 | 2.001649 | 9/10 | 0/10 |  |
| 4 | 17 | 8 | 0/10 | 0.353575 | 0/10 | 0/10 |  |
| 4 | 18 | 8 | 1/10 | 0.574514 | 1/10 | 0/10 |  |
| 4 | 19 | 8 | 7/10 | 1.736257 | 7/10 | 0/10 |  |
| 4 | 17 | 12 | 0/10 | 0.530321 | 0/10 | 0/10 |  |
| 4 | 18 | 12 | 0/10 | 0.859612 | 0/10 | 0/10 |  |
| 4 | 19 | 12 | 7/10 | 1.812513 | 7/10 | 0/10 |  |
| 4 | 17 | 16 | 0/10 | 0.295175 | 0/10 | 0/10 |  |
| 4 | 18 | 16 | 1/10 | 0.649547 | 1/10 | 0/10 |  |
| 4 | 19 | 16 | 6/10 | 1.912201 | 6/10 | 0/10 |  |
| 4 | 17 | 24 | 0/10 | 0.332015 | 0/10 | 0/10 |  |
| 4 | 18 | 24 | 0/10 | 0.690917 | 0/10 | 0/10 |  |
| 4 | 19 | 24 | 10/10 | 2.225887 | 10/10 | 0/10 |  |
| 8 | 13 | 0 | 0/10 | 0.050654 | 0/10 | 0/10 |  |
| 8 | 14 | 0 | 2/10 | 0.091874 | 2/10 | 0/10 |  |
| 8 | 15 | 0 | 10/10 | 0.494540 | 10/10 | 0/10 |  |
| 8 | 13 | 4 | 0/10 | 0.030133 | 0/10 | 0/10 |  |
| 8 | 14 | 4 | 0/10 | 0.074444 | 0/10 | 0/10 |  |
| 8 | 15 | 4 | 10/10 | 0.374789 | 10/10 | 0/10 |  |
| 8 | 13 | 8 | 0/10 | 0.040017 | 0/10 | 0/10 |  |
| 8 | 14 | 8 | 5/10 | 0.091729 | 5/10 | 0/10 |  |
| 8 | 15 | 8 | 10/10 | 0.385099 | 10/10 | 0/10 |  |
| 8 | 13 | 12 | 0/10 | 0.060289 | 0/10 | 0/10 |  |
| 8 | 14 | 12 | 3/10 | 0.173395 | 3/10 | 0/10 |  |
| 8 | 15 | 12 | 10/10 | 0.410945 | 10/10 | 0/10 |  |
| 8 | 13 | 16 | 0/10 | 0.072595 | 0/10 | 0/10 |  |
| 8 | 14 | 16 | 4/10 | 0.173804 | 4/10 | 0/10 |  |
| 8 | 15 | 16 | 10/10 | 0.538674 | 10/10 | 0/10 |  |
| 8 | 13 | 24 | 0/10 | 0.065434 | 0/10 | 0/10 |  |
| 8 | 14 | 24 | 1/10 | 0.153984 | 1/10 | 0/10 |  |
| 8 | 15 | 24 | 10/10 | 0.447416 | 10/10 | 0/10 |  |
| 16 | 10 | 0 | 0/10 | 0.017659 | 0/10 | 0/10 |  |
| 16 | 11 | 0 | 1/10 | 0.045862 | 1/10 | 0/10 |  |
| 16 | 12 | 0 | 10/10 | 0.102169 | 10/10 | 0/10 |  |
| 16 | 10 | 4 | 0/10 | 0.036450 | 0/10 | 0/10 |  |
| 16 | 11 | 4 | 1/10 | 0.051696 | 1/10 | 0/10 |  |
| 16 | 12 | 4 | 10/10 | 0.144926 | 10/10 | 0/10 |  |
| 16 | 10 | 8 | 0/10 | 0.012075 | 0/10 | 0/10 |  |
| 16 | 11 | 8 | 4/10 | 0.027202 | 4/10 | 0/10 |  |
| 16 | 12 | 8 | 10/10 | 0.083678 | 10/10 | 0/10 |  |
| 16 | 10 | 12 | 0/10 | 0.010274 | 0/10 | 0/10 |  |
| 16 | 11 | 12 | 1/10 | 0.018337 | 1/10 | 0/10 |  |
| 16 | 12 | 12 | 10/10 | 0.067052 | 10/10 | 0/10 |  |
| 16 | 10 | 16 | 0/10 | 0.010307 | 0/10 | 0/10 |  |
| 16 | 11 | 16 | 2/10 | 0.022907 | 2/10 | 0/10 |  |
| 16 | 12 | 16 | 10/10 | 0.069242 | 10/10 | 0/10 |  |
| 16 | 10 | 24 | 0/10 | 0.009882 | 0/10 | 0/10 |  |
| 16 | 11 | 24 | 0/10 | 0.022005 | 0/10 | 0/10 |  |
| 16 | 12 | 24 | 10/10 | 0.068383 | 10/10 | 0/10 |  |

## Solver: enumeration

| n | ℓ | s | Success | Mean seconds | z correct | Witness | Notes |
|---:|---:|---:|---:|---:|---:|---:|---|
| 4 | 19 | 0 | 9/10 | 2.490918 | 9/10 | 0/10 | mean calls 1.00 (10 trials) |
| 4 | 17 | 0 | 0/10 | 0.550883 | 0/10 | 0/10 | mean calls 1.00 (10 trials) |
| 4 | 18 | 0 | 0/10 | 1.021401 | 0/10 | 0/10 | mean calls 1.00 (10 trials) |
| 4 | 19 | 4 | 10/10 | 1.883296 | 10/10 | 0/10 | mean calls 1.10 (10 trials) |
| 4 | 17 | 4 | 2/10 | 7.581727 | 2/10 | 0/10 | mean calls 27.20 (10 trials) |
| 4 | 18 | 4 | 9/10 | 7.538386 | 9/10 | 0/10 | mean calls 10.70 (10 trials) |
| 4 | 19 | 8 | 10/10 | 2.479861 | 10/10 | 0/10 | mean calls 1.40 (10 trials) |
| 4 | 16 | 8 | 3/10 | 72.402366 | 3/10 | 0/10 | mean calls 442.00 (10 trials) |
| 4 | 17 | 8 | 9/10 | 41.218708 | 9/10 | 0/10 | mean calls 127.40 (10 trials) |
| 4 | 19 | 12 | unmeasured (0 trials) | — | — | — | not_run_large_error_set |
| 4 | 19 | 16 | unmeasured (0 trials) | — | — | — | not_run_large_error_set |
| 4 | 19 | 24 | unmeasured (0 trials) | — | — | — | not_run_large_error_set |
| 8 | 15 | 0 | 10/10 | 0.374771 | 10/10 | 0/10 | mean calls 1.00 (10 trials) |
| 8 | 13 | 0 | 0/10 | 0.037848 | 0/10 | 0/10 | mean calls 1.00 (10 trials) |
| 8 | 14 | 0 | 2/10 | 0.069409 | 2/10 | 0/10 | mean calls 1.00 (10 trials) |
| 8 | 15 | 4 | 10/10 | 0.317340 | 10/10 | 0/10 | mean calls 1.00 (10 trials) |
| 8 | 13 | 4 | 0/10 | 1.069909 | 0/10 | 0/10 | mean calls 31.00 (10 trials) |
| 8 | 14 | 4 | 10/10 | 0.476693 | 10/10 | 0/10 | mean calls 4.70 (10 trials) |
| 8 | 15 | 8 | 10/10 | 0.292342 | 10/10 | 0/10 | mean calls 1.00 (10 trials) |
| 8 | 12 | 8 | 0/10 | 8.546252 | 0/10 | 0/10 | mean calls 511.00 (10 trials) |
| 8 | 13 | 8 | 1/10 | 17.543537 | 1/10 | 0/10 | mean calls 497.10 (10 trials) |
| 8 | 14 | 8 | 10/10 | 0.294978 | 10/10 | 0/10 | mean calls 2.80 (10 trials) |
| 8 | 15 | 12 | unmeasured (0 trials) | — | — | — | not_run_large_error_set |
| 8 | 15 | 16 | unmeasured (0 trials) | — | — | — | not_run_large_error_set |
| 8 | 15 | 24 | unmeasured (0 trials) | — | — | — | not_run_large_error_set |
| 16 | 12 | 0 | 10/10 | 0.106417 | 10/10 | 0/10 | mean calls 1.00 (10 trials) |
| 16 | 10 | 0 | 0/10 | 0.016438 | 0/10 | 0/10 | mean calls 1.00 (10 trials) |
| 16 | 11 | 0 | 1/10 | 0.055872 | 1/10 | 0/10 | mean calls 1.00 (10 trials) |
| 16 | 12 | 4 | 10/10 | 0.135050 | 10/10 | 0/10 | mean calls 1.00 (10 trials) |
| 16 | 10 | 4 | 0/10 | 0.344480 | 0/10 | 0/10 | mean calls 31.00 (10 trials) |
| 16 | 11 | 4 | 9/10 | 0.338830 | 9/10 | 0/10 | mean calls 14.40 (10 trials) |
| 16 | 12 | 8 | 10/10 | 0.128453 | 10/10 | 0/10 | mean calls 1.00 (10 trials) |
| 16 | 9 | 8 | 0/10 | 4.017193 | 0/10 | 0/10 | mean calls 511.00 (10 trials) |
| 16 | 10 | 8 | 0/10 | 4.557984 | 0/10 | 0/10 | mean calls 511.00 (10 trials) |
| 16 | 11 | 8 | 10/10 | 0.100047 | 10/10 | 0/10 | mean calls 4.90 (10 trials) |
| 16 | 12 | 12 | unmeasured (0 trials) | — | — | — | not_run_large_error_set |
| 16 | 12 | 16 | unmeasured (0 trials) | — | — | — | not_run_large_error_set |
| 16 | 12 | 24 | unmeasured (0 trials) | — | — | — | not_run_large_error_set |

## Solver: fixed_bounded_lattice

| n | ℓ | s | Success | Mean seconds | z correct | Witness | Notes |
|---:|---:|---:|---:|---:|---:|---:|---|
| 4 | 19 | 0 | unmeasured (0 trials) | — | — | — | dimension_cap; d=2097151 |
| 4 | 19 | 4 | unmeasured (0 trials) | — | — | — | dimension_cap; d=2097151 |
| 4 | 19 | 8 | unmeasured (0 trials) | — | — | — | dimension_cap; d=2097151 |
| 4 | 19 | 12 | unmeasured (0 trials) | — | — | — | dimension_cap; d=2097151 |
| 4 | 19 | 16 | unmeasured (0 trials) | — | — | — | dimension_cap; d=2097151 |
| 4 | 19 | 24 | unmeasured (0 trials) | — | — | — | dimension_cap; d=2097151 |
| 8 | 15 | 0 | unmeasured (0 trials) | — | — | — | dimension_cap; d=262139 |
| 8 | 15 | 4 | unmeasured (0 trials) | — | — | — | dimension_cap; d=262139 |
| 8 | 15 | 8 | unmeasured (0 trials) | — | — | — | dimension_cap; d=262139 |
| 8 | 15 | 12 | unmeasured (0 trials) | — | — | — | dimension_cap; d=262139 |
| 8 | 15 | 16 | unmeasured (0 trials) | — | — | — | dimension_cap; d=262139 |
| 8 | 15 | 24 | unmeasured (0 trials) | — | — | — | dimension_cap; d=262139 |
| 16 | 12 | 0 | unmeasured (0 trials) | — | — | — | dimension_cap; d=65523 |
| 16 | 12 | 4 | unmeasured (0 trials) | — | — | — | dimension_cap; d=65523 |
| 16 | 12 | 8 | unmeasured (0 trials) | — | — | — | dimension_cap; d=65523 |
| 16 | 12 | 12 | unmeasured (0 trials) | — | — | — | dimension_cap; d=65523 |
| 16 | 12 | 16 | unmeasured (0 trials) | — | — | — | dimension_cap; d=65523 |
| 16 | 12 | 24 | unmeasured (0 trials) | — | — | — | dimension_cap; d=65523 |
| 2 | 1 | 0 | 10/10 | 0.113111 | 10/10 | 10/10 | d=5 |
| 2 | 1 | 4 | 10/10 | 0.005224 | 10/10 | 10/10 | d=5 |
| 2 | 1 | 8 | 10/10 | 0.007935 | 10/10 | 10/10 | d=5 |
| 2 | 1 | 12 | 10/10 | 0.007053 | 10/10 | 10/10 | d=5 |
| 2 | 1 | 16 | 10/10 | 0.007173 | 10/10 | 10/10 | d=5 |
| 2 | 1 | 24 | 10/10 | 0.006001 | 10/10 | 10/10 | d=5 |
| 4 | 1 | 0 | 10/10 | 0.017115 | 10/10 | 10/10 | d=7 |
| 4 | 1 | 4 | 10/10 | 0.021379 | 10/10 | 10/10 | d=7 |
| 4 | 1 | 8 | 10/10 | 0.016101 | 10/10 | 10/10 | d=7 |
| 4 | 1 | 12 | 10/10 | 0.018164 | 10/10 | 10/10 | d=7 |
| 4 | 1 | 16 | 10/10 | 0.019903 | 10/10 | 10/10 | d=7 |
| 4 | 1 | 24 | 10/10 | 0.020631 | 10/10 | 10/10 | d=7 |
| 8 | 1 | 0 | 10/10 | 0.058233 | 10/10 | 10/10 | d=11 |
| 8 | 1 | 4 | 10/10 | 0.073289 | 10/10 | 10/10 | d=11 |
| 8 | 1 | 8 | 10/10 | 0.087542 | 10/10 | 10/10 | d=11 |
| 8 | 1 | 12 | 10/10 | 0.091876 | 10/10 | 10/10 | d=11 |
| 8 | 1 | 16 | 10/10 | 0.084104 | 10/10 | 10/10 | d=11 |
| 8 | 1 | 24 | 10/10 | 0.093617 | 10/10 | 10/10 | d=11 |
| 16 | 1 | 0 | 10/10 | 0.183768 | 10/10 | 10/10 | d=19 |
| 16 | 1 | 4 | 10/10 | 0.224531 | 10/10 | 10/10 | d=19 |
| 16 | 1 | 8 | 10/10 | 0.242694 | 10/10 | 10/10 | d=19 |
| 16 | 1 | 12 | 10/10 | 0.253284 | 10/10 | 10/10 | d=19 |
| 16 | 1 | 16 | 10/10 | 0.261500 | 10/10 | 10/10 | d=19 |
| 16 | 1 | 24 | 8/10 | 0.301737 | 8/10 | 8/10 | d=19 |

## Solver: general_bounded_lattice

| n | ℓ | s | Success | Mean seconds | z correct | Witness | Notes |
|---:|---:|---:|---:|---:|---:|---:|---|
| 4 | 19 | 0 | unmeasured (0 trials) | — | — | — | dimension_cap; d=2097161 |
| 4 | 19 | 4 | unmeasured (0 trials) | — | — | — | dimension_cap; d=2097161 |
| 4 | 19 | 8 | unmeasured (0 trials) | — | — | — | dimension_cap; d=2097161 |
| 4 | 19 | 12 | unmeasured (0 trials) | — | — | — | dimension_cap; d=2097161 |
| 4 | 19 | 16 | unmeasured (0 trials) | — | — | — | dimension_cap; d=2097161 |
| 4 | 19 | 24 | unmeasured (0 trials) | — | — | — | dimension_cap; d=2097161 |
| 8 | 15 | 0 | unmeasured (0 trials) | — | — | — | dimension_cap; d=262175 |
| 8 | 15 | 4 | unmeasured (0 trials) | — | — | — | dimension_cap; d=262175 |
| 8 | 15 | 8 | unmeasured (0 trials) | — | — | — | dimension_cap; d=262175 |
| 8 | 15 | 12 | unmeasured (0 trials) | — | — | — | dimension_cap; d=262175 |
| 8 | 15 | 16 | unmeasured (0 trials) | — | — | — | dimension_cap; d=262175 |
| 8 | 15 | 24 | unmeasured (0 trials) | — | — | — | dimension_cap; d=262175 |
| 16 | 12 | 0 | unmeasured (0 trials) | — | — | — | dimension_cap; d=65659 |
| 16 | 12 | 4 | unmeasured (0 trials) | — | — | — | dimension_cap; d=65659 |
| 16 | 12 | 8 | unmeasured (0 trials) | — | — | — | dimension_cap; d=65659 |
| 16 | 12 | 12 | unmeasured (0 trials) | — | — | — | dimension_cap; d=65659 |
| 16 | 12 | 16 | unmeasured (0 trials) | — | — | — | dimension_cap; d=65659 |
| 16 | 12 | 24 | unmeasured (0 trials) | — | — | — | dimension_cap; d=65659 |
| 2 | 1 | 0 | 10/10 | 0.023583 | 10/10 | 10/10 | d=8 |
| 2 | 1 | 4 | 10/10 | 0.024903 | 10/10 | 10/10 | d=8 |
| 2 | 1 | 8 | 10/10 | 0.032867 | 10/10 | 10/10 | d=8 |
| 2 | 1 | 12 | 10/10 | 0.031514 | 10/10 | 10/10 | d=8 |
| 2 | 1 | 16 | 10/10 | 0.033313 | 10/10 | 10/10 | d=8 |
| 2 | 1 | 24 | 10/10 | 0.032021 | 10/10 | 10/10 | d=8 |
| 4 | 1 | 0 | 10/10 | 0.141973 | 10/10 | 10/10 | d=17 |
| 4 | 1 | 4 | 10/10 | 0.168930 | 10/10 | 10/10 | d=17 |
| 4 | 1 | 8 | 10/10 | 0.184480 | 10/10 | 10/10 | d=17 |
| 4 | 1 | 12 | 10/10 | 0.174433 | 10/10 | 10/10 | d=17 |
| 4 | 1 | 16 | 10/10 | 0.194432 | 10/10 | 10/10 | d=17 |
| 4 | 1 | 24 | 10/10 | 0.228257 | 10/10 | 10/10 | d=17 |
| 8 | 1 | 0 | 0/10 | 0.991580 | 0/10 | 0/10 | d=47 |
| 8 | 1 | 4 | 0/10 | 1.244309 | 0/10 | 0/10 | d=47 |
| 8 | 1 | 8 | 0/10 | 1.330671 | 0/10 | 0/10 | d=47 |
| 8 | 1 | 12 | 0/10 | 1.531954 | 0/10 | 0/10 | d=47 |
| 8 | 1 | 16 | 0/10 | 1.392135 | 0/10 | 0/10 | d=47 |
| 8 | 1 | 24 | 0/10 | 1.512196 | 0/10 | 0/10 | d=47 |
| 16 | 1 | 0 | unmeasured (0 trials) | — | — | — | dimension_cap; d=155 |
| 16 | 1 | 4 | unmeasured (0 trials) | — | — | — | dimension_cap; d=155 |
| 16 | 1 | 8 | unmeasured (0 trials) | — | — | — | dimension_cap; d=155 |
| 16 | 1 | 12 | unmeasured (0 trials) | — | — | — | dimension_cap; d=155 |
| 16 | 1 | 16 | unmeasured (0 trials) | — | — | — | dimension_cap; d=155 |
| 16 | 1 | 24 | unmeasured (0 trials) | — | — | — | dimension_cap; d=155 |

## Lattice basis and recovery

For the fixed-pattern basis, D = Σ(|L_i|−1) over active lists. For the general basis, D = Σ|L_i| + n(n−1)/2. The unbounded square basis has dimension D+2 and absolute determinant pC. For the bounded basis, W=2^s, C=8(D+3)W, dimension D+3, and absolute determinant p·C·W^(D+1). The item/product coordinates and target-embedding coordinate have weight W; the error coordinate has weight 1, giving relative weight 1/2^s. Item rows contain W on the diagonal and C times the modular coefficient in the residue column. The modulus row has Cp in that column, the target row has −Ct and final coordinate W, and the optional error row has coordinate 1 and residue −C. The determinant follows by expansion along the diagonal and embedding columns. Exact integers for every measured basis are in the JSON records.

* fixed_lattice: minimum tested planted setting n=2, size=1 (ℓ=0), 10/10, mean 0.115407 s, dimension 2, determinant 3458764513820540616.
* general_lattice: minimum tested planted setting n=2, size=1 (ℓ=0), 10/10, mean 0.005688 s, dimension 5, determinant 6917529027641081232.

Independent algebra checks: 12/12 bases preserve volume, satisfy exact LLL inequalities, and contain the planted vector; 15/15 strict-error boundary cases pass.

Size one is a degenerate planted case: fixing H makes the only list selection solve the public full-support pattern. The first nontrivial list size is two; its measurements are listed separately. No claim about a hard arbitrary-sign distribution follows from all-positive planting. Mixed-sign/sparse-support audits appear in the solver tables.

## Bounded-target list-size curve

Extra list bits are differences between observed passing powers of two and the same solver/n baseline at s=0. Measured points use 10 trials; exclusions use zero. A lattice point at ℓ=1 is the lower tested grid boundary, not an optimized list-size threshold. Enumeration was measured at the Task-2 sizes for s≤8, with the entire signed error set allowed, and stops on any verified solution. Enumeration thresholds for s≤8 use a grid extending two or three powers below the Task-2 size. For larger s their curve is unmeasured. Lattice curves below use small lists; the requested tree-sized lattice curves remain resource exclusions.

| Solver | n | s | Passing ℓ | Extra list bits vs s=0 | Trials at each tested size |
|---|---:|---:|---:|---:|---:|
| plain | 4 | 0 | 19 | 0 | 10 |
| enumeration | 4 | 0 | 19 | 0 | 10 |
| plain | 4 | 4 | 19 | 0 | 10 |
| enumeration | 4 | 4 | 18 | -1 | 10 |
| plain | 4 | 8 | 19 | 0 | 10 |
| enumeration | 4 | 8 | 17 | -2 | 10 |
| plain | 4 | 12 | 19 | 0 | 10 |
| enumeration | 4 | 12 | unmeasured | unmeasured | 0 |
| plain | 4 | 16 | 19 | 0 | 10 |
| enumeration | 4 | 16 | unmeasured | unmeasured | 0 |
| plain | 4 | 24 | 19 | 0 | 10 |
| enumeration | 4 | 24 | unmeasured | unmeasured | 0 |
| plain | 8 | 0 | 15 | 0 | 10 |
| enumeration | 8 | 0 | 15 | 0 | 10 |
| plain | 8 | 4 | 15 | 0 | 10 |
| enumeration | 8 | 4 | 14 | -1 | 10 |
| plain | 8 | 8 | 14 | -1 | 10 |
| enumeration | 8 | 8 | 14 | -1 | 10 |
| plain | 8 | 12 | 15 | 0 | 10 |
| enumeration | 8 | 12 | unmeasured | unmeasured | 0 |
| plain | 8 | 16 | 15 | 0 | 10 |
| enumeration | 8 | 16 | unmeasured | unmeasured | 0 |
| plain | 8 | 24 | 15 | 0 | 10 |
| enumeration | 8 | 24 | unmeasured | unmeasured | 0 |
| plain | 16 | 0 | 12 | 0 | 10 |
| enumeration | 16 | 0 | 12 | 0 | 10 |
| plain | 16 | 4 | 12 | 0 | 10 |
| enumeration | 16 | 4 | 11 | -1 | 10 |
| plain | 16 | 8 | 12 | 0 | 10 |
| enumeration | 16 | 8 | 11 | -1 | 10 |
| plain | 16 | 12 | 12 | 0 | 10 |
| enumeration | 16 | 12 | unmeasured | unmeasured | 0 |
| plain | 16 | 16 | 12 | 0 | 10 |
| enumeration | 16 | 16 | unmeasured | unmeasured | 0 |
| plain | 16 | 24 | 12 | 0 | 10 |
| enumeration | 16 | 24 | unmeasured | unmeasured | 0 |
| fixed_bounded_lattice | 2 | 0 | 1 | 0 | 10 |
| fixed_bounded_lattice | 2 | 4 | 1 | 0 | 10 |
| fixed_bounded_lattice | 2 | 8 | 1 | 0 | 10 |
| fixed_bounded_lattice | 2 | 12 | 1 | 0 | 10 |
| fixed_bounded_lattice | 2 | 16 | 1 | 0 | 10 |
| fixed_bounded_lattice | 2 | 24 | 1 | 0 | 10 |
| fixed_bounded_lattice | 4 | 0 | 1 | 0 | 10 |
| fixed_bounded_lattice | 4 | 4 | 1 | 0 | 10 |
| fixed_bounded_lattice | 4 | 8 | 1 | 0 | 10 |
| fixed_bounded_lattice | 4 | 12 | 1 | 0 | 10 |
| fixed_bounded_lattice | 4 | 16 | 1 | 0 | 10 |
| fixed_bounded_lattice | 4 | 24 | 1 | 0 | 10 |
| fixed_bounded_lattice | 8 | 0 | 1 | 0 | 10 |
| fixed_bounded_lattice | 8 | 4 | 1 | 0 | 10 |
| fixed_bounded_lattice | 8 | 8 | 1 | 0 | 10 |
| fixed_bounded_lattice | 8 | 12 | 1 | 0 | 10 |
| fixed_bounded_lattice | 8 | 16 | 1 | 0 | 10 |
| fixed_bounded_lattice | 8 | 24 | 1 | 0 | 10 |
| fixed_bounded_lattice | 16 | 0 | 1 | 0 | 10 |
| fixed_bounded_lattice | 16 | 4 | 1 | 0 | 10 |
| fixed_bounded_lattice | 16 | 8 | 1 | 0 | 10 |
| fixed_bounded_lattice | 16 | 12 | 1 | 0 | 10 |
| fixed_bounded_lattice | 16 | 16 | 1 | 0 | 10 |
| fixed_bounded_lattice | 16 | 24 | 1 | 0 | 10 |
| general_bounded_lattice | 2 | 0 | 1 | 0 | 10 |
| general_bounded_lattice | 2 | 4 | 1 | 0 | 10 |
| general_bounded_lattice | 2 | 8 | 1 | 0 | 10 |
| general_bounded_lattice | 2 | 12 | 1 | 0 | 10 |
| general_bounded_lattice | 2 | 16 | 1 | 0 | 10 |
| general_bounded_lattice | 2 | 24 | 1 | 0 | 10 |
| general_bounded_lattice | 4 | 0 | 1 | 0 | 10 |
| general_bounded_lattice | 4 | 4 | 1 | 0 | 10 |
| general_bounded_lattice | 4 | 8 | 1 | 0 | 10 |
| general_bounded_lattice | 4 | 12 | 1 | 0 | 10 |
| general_bounded_lattice | 4 | 16 | 1 | 0 | 10 |
| general_bounded_lattice | 4 | 24 | 1 | 0 | 10 |
| general_bounded_lattice | 8 | 0 | no passing measured point | unmeasured | 10 |
| general_bounded_lattice | 8 | 4 | no passing measured point | unmeasured | 10 |
| general_bounded_lattice | 8 | 8 | no passing measured point | unmeasured | 10 |
| general_bounded_lattice | 8 | 12 | no passing measured point | unmeasured | 10 |
| general_bounded_lattice | 8 | 16 | no passing measured point | unmeasured | 10 |
| general_bounded_lattice | 8 | 24 | no passing measured point | unmeasured | 10 |
| general_bounded_lattice | 16 | 0 | unmeasured | unmeasured | 0 |
| general_bounded_lattice | 16 | 4 | unmeasured | unmeasured | 0 |
| general_bounded_lattice | 16 | 8 | unmeasured | unmeasured | 0 |
| general_bounded_lattice | 16 | 12 | unmeasured | unmeasured | 0 |
| general_bounded_lattice | 16 | 16 | unmeasured | unmeasured | 0 |
| general_bounded_lattice | 16 | 24 | unmeasured | unmeasured | 0 |

## Threshold checks

Direct measured counterexamples at the 57-bit prime use the unchanged exact tree:

| Case | s | Planted E | Valid solution | Planted witness | Seconds | Trials |
|---|---:|---:|---:|---:|---:|---:|
| small_nonzero_error | 1 | 1 | 0/1 | 0/1 | 0.000416 | 1 |
| zero_error_filtered | 0 | 0 | 0/1 | 0/1 | 0.000079 | 1 |
| large_error_with_exact_alternative | 24 | 16777215 | 1/1 | 0/1 | 0.000209 | 1 |

A nonzero error of one can fail despite being far below p^(1/3); even an exact planted sum can be removed by intermediate filters. Conversely a large-error planted instance can yield another exact-T witness. These are executable counterexamples, not estimates from random success rates. The formula p^(1/(1+log₂ n)) is a list-size scale for this family of trees, not a resolution in the target residue.

The following complete scans use the same equality predicate per candidate. They measure enumeration-domain cost on smaller primes, not a universal comparison between unspecified solvers. Every row has five timing trials:

| p | s=ceil(log₂ sqrt(p)) | Error candidates | Whole-field candidates | Mean error-scan seconds | Mean field-scan seconds | Trials each |
|---:|---:|---:|---:|---:|---:|---:|
| 251 | 4 | 31 | 251 | 0.000003 | 0.000014 | 5 |
| 4093 | 6 | 127 | 4093 | 0.000008 | 0.000279 | 5 |
| 65521 | 8 | 511 | 65521 | 0.000035 | 0.009243 | 5 |
| 1048573 | 10 | 2047 | 1048573 | 0.000134 | 0.071028 | 5 |

At the 57-bit prime the first integer s with 2^s≥sqrt(p) is 29. The strict signed interval then has 1073741823 residues, compared with p=144115188075855859. These are derived exact counts, not timed full-size scans. Enumeration takes (2^(s+1)−1) times the per-target solving cost in the worst case. A crossover with a brute-force method of cost B(p) requires that per-target cost and B(p); it cannot be deduced from 2^s≥sqrt(p) alone. The supplied assertion is therefore not a valid general threshold.

Measured early-exit searches at the actual 57-bit prime and s=29 (10 trials each):

| Solver | n | ℓ | s | Success | Mean seconds | z correct | Witness | Mean target calls |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| plain | 4 | 19 | 29 | 7/10 | 3.161612 | 7/10 | 0/10 | 1.00 |
| enumeration | 4 | 19 | 29 | 10/10 | 4.729750 | 10/10 | 0/10 | 1.50 |
| plain | 8 | 15 | 29 | 10/10 | 0.648683 | 10/10 | 0/10 | 1.00 |
| enumeration | 8 | 15 | 29 | 10/10 | 0.573041 | 10/10 | 0/10 | 1.00 |
| plain | 16 | 12 | 29 | 10/10 | 0.074552 | 10/10 | 0/10 | 1.00 |
| enumeration | 16 | 12 | 29 | 10/10 | 0.131048 | 10/10 | 0/10 | 1.00 |

These searches stop at any valid interval solution. A large error set does not force exhaustive enumeration when exact-target solutions already exist. They do not measure full-field brute force or recovery of a particular large-error planted witness.

## Reproduce

Use the requested interpreter from the repository root:

```sh
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 /home/sdancer/neo/.venv/bin/python bench.py all --workers 3
```

Stages can also be run separately: `validate`, `algebra`, `trees`, `signed-trees`, `lattice`, `bounded`, `threshold`, `large-bound`, `audit`, `report`. The report reads the recorded JSON and does not rerun experiments. All measurements are toy planted-instance results.
