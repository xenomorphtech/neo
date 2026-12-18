# What can an observation tell us?

Two distributions can have the same possible outcomes and different probabilities. For example, a coin that lands heads 75% of the time and one that lands heads 25% of the time both produce heads and tails. No single outcome identifies the coin with certainty. Yet the distributions differ by 0.5 in total variation.

This distinction connects the constant statistic question in neo2, the finite map results in neo3 and the repeated observation models in neo4. The [earlier study](FOUNDATIONS.md) records the experimental results through round 24.

## When is exact recovery possible?

Suppose three sources can respectively produce {red}, {red, blue} and {blue}. A statistic constant for each source must give red and blue the same value because the middle source can produce both. The first and third sources have disjoint supports, yet they must receive the same value.

The [overlap proofs](../../Neo/Foundations/Overlap.lean) formalize this observation in two directions.

- `constant_on_chain` propagates equality along any finite chain of overlapping supports.
- `exists_statistic_iff` proves the converse when every observation belongs to some support. A prescribed value for each source can be read from the observation exactly if sources that share an observation agree on the value.

These are new proofs motivated by the question in neo2's SYNTHESIS.md and the limitations documented in GAP.md. They do not assert connectivity for any particular data set.

## A fixed map and a randomly chosen map answer different questions

[Fixed maps](../../Neo/Foundations/FixedMaps.lean) start with uniform inputs on a nonempty finite set. Two functions from that set to itself give identical output probabilities exactly when one can be obtained from the other by permuting inputs. The theorem `tv_zero_iff_perm_equiv` captures this equivalence. For example, the output lists (red, red, blue) and (blue, red, red) give the same probabilities. The lists (red, red, blue) and (red, blue, blue) have identical supports but different probabilities.

[Random maps](../../Neo/Foundations/RandomMaps.lean) average over all functions on a finite set of size N. For a signed mass vector whose entries sum to zero, `shared_energy` proves that n independent uniform maps multiply the expected normalized sum of squares by $(1-1/N)^n$. The theorem `binary_energy` adds an initial pair of independent uniform maps. These expectations alone give no numerical value for a particular fixed map.

For a deterministic grouping, `js_processing` shows that Jensen–Shannon divergence cannot increase. It also characterizes equality under the theorem's positivity assumptions. The grouping preserves the relevant likelihood ratio within each group.

## Repeated observations and binary channels

The [product laws](../../Neo/Foundations/TensorLaws.lean) assume product weights. Under independent repetitions the Bhattacharyya coefficient rises to the nth power, as proved by `sibson_half_tensor_exact`. In the coin example the coefficient is $\sqrt{3}/2$ for one observation and $3/4$ for two independent observations. Reading the same toss twice does not give two independent observations.

The [binary channel results](../../Neo/Foundations/BinaryChannels.lean) include `kl_ge_half_sq`, a lower bound on divergence from a fair coin in natural logarithm units, and `blackwell_zero_mean_degradation`, which shows how random flips can reduce the magnitude of a binary bias while preserving a fair coin.

## Evidence after round 24

The latest neo3 synthesis and neo4 reports cover later intermediate states, complete compression and two-block outputs. The following distinctions matter when interpreting them.

| Source | What the record supports |
| --- | --- |
| neo2, SYNTHESIS.md and GAP.md | Finite examples motivate the support question. Their counts depend on the model. |
| neo3, FINAL_SYNTHESIS.md and slot audits | The synthesis counts 20 classifiers across four evaluation slots. The slot 2 audit withdrew inference for five of them. The other 15 reported intervals include zero, with the [audit qualifications](FOUNDATIONS.md#full-digest-follow-up) retained. |
| neo4, persistent_information_report.md, sections 3–4 | Exhaustive smaller-width counts, standard-width samples and predictions averaged over random functions have different scopes. The imported theorems give no numerical mutual information estimate for standard SHA-256. |
| [Original held-out report](results/report.md) | The three original classifiers were inconclusive. They belong to a separate evaluation. |

The full-digest question remains open for classifiers outside the evaluations. A positive average over functions cannot establish an advantage for one specified function.

## Proof provenance

| Local module | Origin | Public theorems |
| --- | --- | ---: |
| Overlap | New formalization of the neo2 question | 2 |
| RandomMaps | neo3, T14HolographicEnergy | 4 |
| FixedMaps | neo3, T15FixedRigidity | 4 |
| TensorLaws | neo4, T20, first six results | 6 |
| BinaryChannels | neo4, T21, finite sum and binary channel results | 4 |

Run `lake build Neo.Foundations` to check the [combined library](../../Neo/Foundations.lean). The five modules above add 20 public theorems to the 33 in the first integration. The empirical claims are summaries of existing records. No experiments were rerun for this chapter.
