# 22. Certifying optimality and detecting a change

An unknown one-bit table on $N=2^{2d}$ states can be inspected one input at a time. An inspection reveals the bit at a chosen state. A strategy can use the full record to choose the next state. The following experiments have different quantifiers.

## Exact recognition without a reference

A deterministic test must decide correctly on **all** tables whether the [optimal one-bit guarantee](18-one-bit.md) holds. On **every optimal table** it must inspect all $N$ locations. If any location is untouched, changing it preserves the entire path and the verdict. [Section 21](21-defects.md) shows that the altered table is no longer optimal. Reading the entire table suffices.

This gives a sharp worst-case query count. Computing the verdict from the table is outside the inspection budget. A negative instance can sometimes be rejected earlier.

## A known reference and one unknown change

The alternative is the reference with one uniformly chosen location flipped. Suppose there are no false alarms on the reference. With at most $k$ adaptive queries the highest possible detection probability is

$$
\frac{\min(k,N)}{N}.
$$

Until the altered location is touched, the transcript agrees with the reference transcript. There are at most $k$ distinct locations on that path. Inspecting any $\min(k,N)$ distinct entries and reporting a disagreement achieves the bound. Choosing a tree randomly before seeing the input cannot improve this average because the upper bound applies separately to every tree.

With uniform random locations sampled independently **with replacement**, the miss probability is $(1-1/N)^k$. This formula does not need a prior over the changed location. It holds separately at each location.

For $N=16$ the distinctions are already visible.

| Experiment | Target | Inspections |
|---|---|---:|
| Full recognition | Exact on every table, worst case | 16 |
| One uniformly located change, chosen distinct inspections | At least 95% detection | 16 |
| One fixed change, independent uniform inspections | At least 95% detection | 47 |
| Two fully specified tables with a known changed location | Certain distinction | 1 |

[Section 26](26-comparison.md) holds both the prior and the target success rate fixed across five observation models.

## Evidence and scope

[Testing.lean](../Neo/Geometry/Testing.lean) proves `certification`, `full_scan`, `optimality_test`, `detected_le`, `detected_attained` and `with_replacement`. The with-replacement count uses [Sampling.lean](../Neo/Geometry/Sampling.lean). The integer 47 follows from comparing $20\cdot15^k$ with $16^k$ at 46 and 47. The mixture interpretation follows by averaging the deterministic bound.

The exact recognition result uses sensitivity of the property on truth tables. The distinction between exact recognition and testing inputs promised to be far from the property is central in [Chen's introduction to Boolean property testing](https://people.csail.mit.edu/victor/files/testing.pdf#page=3). One changed label is only a $1/N$ fraction of the table.

[Overview](../information-and-geometry.md) · [Next, a change invisible to output samples](23-output-law.md)
