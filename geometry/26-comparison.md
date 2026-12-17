# 26. What should we record from a probe?

We can compare the sample costs of five observations under one decision problem. The observer knows an optimal four-bit table $e$. With probability $1/2$ the table is unchanged. With probability $1/2$ a uniform location $z$ has been edited. That location is chosen **once**, before all observations, and is hidden. The goal is at least 75% average success in deciding which case holds. There is no separate restriction on false alarms.

| Record retained | Minimum records | Success one earlier | Success at minimum | Label requests per record |
|---|---:|---:|---:|---:|
| Chosen input and label | 8 | 71.8750% | 75.0000% | 1 |
| Uniform random input and label | 11 | 73.7770% | 75.4159% | 1 |
| Change across a fixed translation | 52 | 74.8988% | 75.4275% | 2 |
| Output alone | 192 | 74.9722% | 75.0734% | 1 |
| Agreement of two change indicators | 465 | 74.9790% | 75.0008% | up to 4 |

Each minimum is sharp. Chosen inspections permit adaptation and have a hard budget. The other rows use independent uniform starting points with replacement. In the last three rows the observer receives exactly one bit per record. For both translation experiments, fix any nonzero direction before sampling. The counts measure records under the stated access rules. The observer cannot retain the underlying labels or cache them across trials in those two experiments.

## When input locations are visible

With chosen inspections a clean reference path of length $k$ visits at most $k$ distinct locations. If it reports the unchanged table, the best success is $(1+\min(k,N)/N)/2$, attained by inspecting distinct locations. Reporting an edit on that path loses every unchanged case and cannot do better than a half. Under uniform sampling the best success is $1-\tfrac12(1-1/N)^k$. Until a disagreement is observed the reference is at least as likely as the edited table. See [Section 22](22-discovery.md) for the distinct question of exact certification.

## Why the pair result beats the agreement flag

Write $N$ for the number of states. Let $b(x)=e(x)\oplus e(x\oplus a)$ for a fixed nonzero direction $a$. Exactly half of the starts give $b(x)=1$. An edit at $z$ reverses two indicators, at $z$ and at $z\oplus a$. They originally agreed. Conditional on the chosen edit the probability of a change is therefore $1/2+2/N$ or $1/2-2/N$. Each sign occurs equally often.

A single indicator averaged over edit locations has exactly the same law as under the original table. Repeated indicators **share the same unknown sign**. A count far enough from half, in either direction, supplies evidence for the edit. Drawing a new edit for every observation would erase this evidence completely.

The sharp growth rate for these observations is $\Theta(N^2)$. If $k$ observations suffice then $N^2+16\le32k$. Conversely, $N^2\le k$ suffices. For the lower bound, some fixed edit must attain the proposed average or better. Apply the [single-bias inequality](25-trials.md#fourth-power-sample-cost) with $W=N$ and $D=\pm4$. For the upper bound, report an edit when the observed change fraction differs from a half by at least $1/N$. Under either hypothesis a wrong answer requires a deviation of at least $1/N$ from the conditional mean. The sample fraction has variance at most $1/(4k)$.

If the observer replaces two separate results with their agreement flag, the displacement from a fair coin falls to $8/N^2$. The resulting sample cost grows as $\Theta(N^4)$. This comparison isolates the loss from that specific operation on the data.

## Exact likelihoods with a fixed hidden edit

Suppose the unedited observation has $r$ true starts and $s$ false starts, with $r+s=N$. An edit changes $d$ starts from the edited location's original observation value to its opposite. The two cases are $(r,s,d)=(6,10,1)$ or $(10,6,1)$ for outputs, and $(8,8,2)$ for pair changes. A particular record of length $k$ with $j$ ones has the following weights, both with denominator $N^{k+1}$.

$$
\begin{aligned}
L_0(j)&=N r^j s^{k-j},\\
L_1(j)&=r (r-d)^j(s+d)^{k-j}+s(r+d)^j(s-d)^{k-j}.
\end{aligned}
$$

The powers come **inside** the mixture over the fixed edit. The best success is

$$
1-\frac{\sum_{j=0}^k {k\choose j}\min(L_0(j),L_1(j))}{2N^{k+1}}.
$$

On each record choose the larger likelihood. Each additional sample can be ignored. Two consecutive integer comparisons therefore identify each cutoff. Output samples work here because a single edit changes the histogram. Under the [opposite-label exchange](23-output-law.md) even arbitrarily many output samples give only 50% success.

## Evidence

- [Experiment.lean](../Neo/Geometry/Experiment.lean) derives the agreement law from ordered vertex pairs in `probe_law` and proves `four_bit_cutoff` simultaneously for every edit location.
- [Comparison.lean](../Neo/Geometry/Comparison.lean) proves `chosen_iff`, `passive_iff`, `flags_iff` and `matched_cutoffs` under a common prior.
- [OutputSamples.lean](../Neo/Geometry/OutputSamples.lean) proves `mixture`, `output_iff` and `output_cutoff` by counting all records, including the hidden edit.
- [PairSamples.lean](../Neo/Geometry/PairSamples.lean) proves `two_starts`, `pair_cutoff` and the joint theorem `five_cutoffs`. [PairRate.lean](../Neo/Geometry/PairRate.lean) proves `either_sign` and `pair_rate`.
- [Independent calculation](question_checks.py) uses the actual 16 single edits of the paired table to recover the mixtures and checks the displayed rounded probabilities using exact fractions.

[Overview](../information-and-geometry.md) · [Next, classify all optimal four-bit rules](27-quadratics.md)
