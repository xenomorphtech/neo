# 37. Counting mixtures of errors and erasures

Let $N=2^{2d}=q^2$, take $u$ known erased positions, allow up to $t$ persistent errors on the visible positions and assume $2t+u=q$. We count the $u$-element erased sets $E$ for which at least one pair of optima could produce identical observations.

For $E\ne\varnothing$, take its **affine span**, the smallest affine subspace containing $E$. There is an exact test.

$$
E\text{ admits ambiguity}\quad\Longleftrightarrow\quad
|\operatorname{aff}(E)|\le q.
$$

To use the test, pick $a\in E$ and form all differences $x\oplus a$ for $x\in E$. The dimension of their binary linear span must be at most $d$. With no erasures there is only one pattern. It admits ambiguity at $2t=q$ by splitting the disagreements of a closest pair.

## Why the test works

The intersection of all affine subspaces containing a nonempty $E$ contains $E$ and is closed under $x\oplus y\oplus z$. Thus it is itself affine. Every affine subspace has size a power of two. When the smallest one has fewer than $q$ points, translate it through the origin, adjoin outside vectors one at a time to double it to size $q$, and translate back. It now satisfies the [containment criterion](35-boundary.md). Conversely, containment in any such space bounds the smallest one's size.

This explains both ends of the range. At most $d+1$ erased points always fit, since the differences from one point span dimension at most $d$. More than $q/2$ erased points in a space of size $q$ span all of it, since a proper affine subspace has size at most $q/2$.

## Counting without duplicates

A given erased set can fit in many subspaces of size $q$. It has a unique smallest span. Let $S(r,u)$ be the number of $u$-element subsets spanning a fixed $r$-dimensional affine space. For $u>0$ subtract from all subsets those with smaller span, grouping by the dimension and location of that span.

$$
S(r,u)=\binom{2^r}{u}-\sum_{i=0}^{r-1} A(2^r,i)\,S(i,u).
$$

Here $A(m,i)$ is the [affine subspace count](36-counts.md) in an ambient space of $m$ points. The recurrence also shows that the answer is independent of which $r$-dimensional space was chosen. The total number of ambiguous patterns is

$$
M(N,u,d)=\sum_{i=0}^{d} A(N,i)\,S(i,u).
$$

## Six input bits

| Allowed errors $t$ | Erasures $u$ | Ambiguous sets | All possible sets | Fraction |
|---:|---:|---:|---:|---:|
| 0 | 8 | 11,160 | 4,426,165,368 | $5/1{,}983{,}049$ |
| 1 | 6 | 312,480 | 74,974,368 | $15/3{,}599$ |
| 2 | 4 | 635,376 | 635,376 | $1$ |
| 3 | 2 | 2,016 | 2,016 | $1$ |
| 4 | 0 | 1 | 1 | $1$ |

For six erasures each successful containment is unique. The count simplifies to $11{,}160\binom86=312{,}480$. With four erased points, every set fits in some eight-point affine space. All rows use the same value of $2t+u$. The geometry of the erased positions still determines whether the visible labels can distinguish every possible pair under the allowed errors.

The fractions assume uniform erasure locations. The errors may be chosen adversarially. A fraction of one means every location pattern admits some ambiguous record. It leaves open the probability of a wrong decision under a law on actual tables and errors.

## Evidence

[Hull.lean](../Neo/Geometry/Hull.lean) proves `hull_closed`, `affine_power`, `affine_enlarge` and `span_criterion`. [SpanCount.lean](../Neo/Geometry/SpanCount.lean) proves `contained_count`, `partition_by_rank` and `partition_by_hull`. [MixedCount.lean](../Neo/Geometry/MixedCount.lean) proves `spanning_recurrence`, `spanning_size`, `small_spans`, `mixed_count`, `empty_mixed` and all five ambiguous-set counts in `six_bit_counts`.

[Independent checks](affine_checks.py) generate erased subsets of each candidate disagreement set through six input bits, assign the visible disagreements evenly to two tables, and check equality of the resulting observations. They remove duplicates and compare the totals with the span recurrence.

[Overview](../information-and-geometry.md) · [Next, the probability of a wrong decision](38-erased-records.md)
