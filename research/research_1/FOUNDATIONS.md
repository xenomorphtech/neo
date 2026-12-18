# Tagged digests through round 24

[What can an observation tell us?](INFORMATION.md) connects the neo2, neo3 and neo4 results on support overlap, finite maps and repeated observations.

The [original study](README.md) asks whether a classifier can identify a tag from a complete SHA-256 digest. The follow-up work in `neo3` and `neo4` also studies intermediate states. **Round 24 is a milestone in the structural analysis.** The available reports do not establish above-chance tag classification at that round with standard word width and a uniform 32-byte suffix.

## What the evidence covers

| Observation | Evidence | Interpretation |
| --- | --- | --- |
| First block through round 15 | Theorem 2.2 in the neo3 T2 notes and reported tests | The theorem gives exact separation at round 15 for qualifying prefix pairs. The endpoint depends on the pair. |
| First block at round 16 | T2, under the uniform suffix assumption | The two state distributions coincide. This statement concerns a single observation time. |
| Round 17 onward | T7–T9 in the neo4 notes | The value near 0.5238 serves as a random-map comparison. Agreement in a smaller model does not establish that value at standard width. |
| Round 24 at four bits per word | neo4 report §4.5, experiment G | The enumeration reports total variation 0.52377289. This model has 32 state bits in all. |
| Round 24 at 32 bits per word | neo4 report §4.6, experiment H | The authors report no clear signal in the selected statistics across the sweep with five million samples per tag. This leaves other statistics unresolved. |
| Rounds 24 and later | T10–T11 in the neo4 notes | The analysis includes conditional estimates and experiments with restricted randomness. Neither establishes an efficient classifier under the original sampling rules. |

Total variation measures the largest probability gap over all events. A classifier with a fixed computational budget may achieve a much smaller gap. The reported experiments above have not been rerun for this summary.

## Full digest follow-up

The following slot numbers refer to separate evaluations in neo3. Each retained report scored five classifiers on 100,000 held-out digests. The table shows the highest observed count in each slot and its reported simultaneous interval for advantage over chance in percentage points. The intervals account for the planned comparisons.

| Slot | Classifier | Correct | Advantage | Interval |
| --- | --- | ---: | ---: | --- |
| 3 | F | 50,333 | +0.333 | [−0.146, +0.811] |
| 4 | K | 50,077 | +0.077 | [−0.402, +0.556] |
| 5 | P | 50,160 | +0.160 | [−0.319, +0.639] |

All 15 intervals include zero. The first follow-up was invalidated and the second had its inferential claims withdrawn. The independent reviews of slots 3–5 recorded procedural or protocol qualifications. The figures above summarize the reports with those reservations.

Source records in neo3 are the report and qualifications files under `r3/run_r3_slot3`, `r4/run_r4_slot4` and `r5/run_r5_slot5`. The [original evaluation](results/report.md) has its own protocol and data.

## Lean proof index

The [import module](../../Neo/Foundations.lean) includes the following 33 theorems on finite probability and algebra. These results apply under their stated hypotheses. None certifies the numerical observations above.

| Stream | Checked result | Source in neo3 |
| --- | --- | --- |
| T1 | [Total variation](../../Neo/Foundations/Contraction.lean) and information loss under grouping, including `empirical_tv` and `fiber_loss_le` | T1Contraction |
| T3 | [Decision bounds](../../Neo/Foundations/Spectral.lean) including `advantage_identity` and `energy_bound` | T3Spectral |
| T4 | [Conditional variance](../../Neo/Foundations/Variance.lean) and `quadratic_loss` | T4FeedForward, §4.4 only |
| T5 | [Decision trees and orthogonality](../../Neo/Foundations/Ensemble.lean) including `depth_degree` | T5Ensemble |
| T6 | [Kernel identities](../../Neo/Foundations/Kernels.lean) including `cross_half_orthog` | T6Kernels |
| T7 | [Invariance under permutations](../../Neo/Foundations/Invariance.lean) including `same_events` | T7Manifold |
| T8 | [Mixtures and uniformity](../../Neo/Foundations/Mixtures.lean) including `mixture_ratio_sufficient` | T8Round17, results 2–4 |
| T9 | [Product spaces](../../Neo/Foundations/Products.lean) including `split_uniform` and `common_factor_iff` | T9MultiRound |

The sources come from `neo3/lean_theorems/Neo3Theorems`. The eight modules in `neo4/lean` matched the existing Neo files byte for byte. T2, T10 and T11 appear here as research history only. The separate [finite differences module](../../Neo/FiniteDifference.lean) proves `second_iff` and gives an `injective_example` showing why a second-order collision need not imply an ordinary collision.

Run `lake build Neo.Foundations Neo.FiniteDifference` from the repository root to check the proofs.
