# 10. Which geometry survives a change of scale?

An observer sees the connected component of a point at a chosen threshold r. Two points are in the same component when some chain between them uses only steps of length at most r. This is single linkage. The observer retains a group label, without the exact distances inside that group.

## The first shared scale

Define $U_d(x,y)$ to be the least integer threshold at which x and y join. It always exists for a natural-valued distance d, since the direct step is available at threshold d(x,y). For a symmetric distance separating distinct points, the result is an ultrametric. Its strong triangle inequality is

$$
U_d(x,z) ≤ \max\{U_d(x,y),U_d(y,z)\}.
$$

Join the two chains and take the larger threshold. Symmetry follows by reversing chains. At threshold zero no chain can connect distinct points.

In fact, U is the **largest ultrametric bounded above by d**. Every ultrametric below d is bounded by the largest step on each chain, hence also by the smallest possible such bound. Applying the grouping construction to U again leaves it unchanged.

## A perturbation guarantee

If each corresponding distance increases by at most ε, then every merge height increases by at most ε. The argument simply reuses the original chain. In particular, the error does not grow with chain length. If the bound holds in both directions, the absolute change of every height is at most ε.

The same transport controls classification. If every step available at scale r in d is available at scale s in a second distance, then each original group lies within a second group. The best correct weight at the second scale can only decrease. For a two-sided distance error of ε, scores at a given scale are therefore bounded using the other hierarchy at scales shifted by ε, when those scales are nonnegative.

## Stable and still highly lossy

On the full n-bit Hamming cube, correcting one differing coordinate at a time connects every distinct pair at threshold one. At threshold zero each point stands alone.

| Threshold | Groups | Best reconstruction probability under uniform inputs |
|---|---:|---:|
| 0 | $2^n$ | 1 |
| 1 or greater | 1 | $2^{-n}$ |

For any deterministic observation on uniform inputs, the best decoder gets exactly one input right per occupied label. Each label permits at most one guess, and it can choose a representative. This explains the probability column. It also shows why stable heights alone do not imply stable scores at a fixed threshold. A large group of simultaneous merges can move just across that threshold.

The collapse uses the full cube. Removing intermediate vertices can break the short chains. A hierarchy retains exactly the original distances when d itself is ultrametric.

[Lean proofs](../Neo/Geometry/Scales.lean) include `height_le_iff`, `strong_triangle`, `greatest`, `height_idem`, `stable`, `score_compares`, `count_classes` and `cube_profile`.

For a broader treatment of hierarchical clustering and stability, see [Carlsson and Mémoli, JMLR 2010](https://www.jmlr.org/papers/v11/carlsson10a.html). Our stability theorem takes the point correspondence as given and uses integer distances.

[Overview](../information-and-geometry.md)
