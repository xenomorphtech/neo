# 30. Best chance of identifying a random optimum

Pick the unknown optimal table uniformly among the 896 possibilities. A correct answer must reproduce **all sixteen entries**. The observer chooses at most $k$ locations, sees their labels, and guesses the table. These probabilities differ from the accuracy of answering a single parity question.

| Budget | Best fixed success | Best adaptive success |
|---|---:|---:|
| $0\le k\le9$ | $2^k/896$ | $2^k/896$ |
| $k=10$ | $704/896=11/14$ | 1 |
| $k\ge11$ | 1 | 1 |

The maximum number of correct identifications is the number of distinct answer records. Choose a representative for each observed record. No rule can identify two different tables correctly when both produce the same record.

## Why ten fixed queries lose at least 192 distinctions

Fix the queries. By [Section 28](28-learning.md), some two distinct optima have identical records. Their XOR is a nonzero quadratic $D$ vanishing at every inspected location. For every optimum $e$ for which $e+D$ is also optimal, this gives a pair with the same record.

At least 384 optimal tables have such partners. The affine terms are free. Among the 28 valid shapes $(u,v)$, at least 12 stay valid after adding the six cross terms of $D$. Lean checks this last statement for all 64 possible shifts of the shape. The [independent count](learning_checks.py) finds 28 when the cross terms vanish and 12 otherwise.

These partners form disjoint pairs because applying the same XOR twice returns the original table, and $D$ is nonzero. At least $384/2=192$ distinctions must be lost, even if some records contain several pairs. Hence there can be at most $896-192=704$ records.

## One fixed order attains the entire curve

Use the [coefficient order of Section 27](27-quadratics.md). First read the origin and four axes, then the pair locations for

$$
u_0,\ u_1,\ v_0,\ v_1,\ u_2,\ v_2.
$$

Reading a pair location after the first five labels gives its coefficient by removing the known affine part. Each prefix has the same number of raw records as coefficient records.

- At nine reads **every** sequence occurs. Set $u_2=1$ and solve for $v_2$. This also proves all shorter prefixes attain their full capacity.
- At ten reads, if $u_2=1$ there are 16 choices for the first four measured interactions. If $u_2=0$, the first four must satisfy $u_0v_0+u_1v_1=1$. This leaves six choices. Multiplying the 22 records by the 32 affine parts gives 704.
- Eleven reads determine every coefficient. Further reads add no distinctions.

A binary tree of depth $k$ has at most $2^k$ leaves. The fixed order already attains that upper bound through nine reads. The [adaptive procedure](28-learning.md) identifies every table at ten. The benefit of adapting is concentrated at exactly one budget.

## Evidence

[Collisions.lean](../Neo/Geometry/Collisions.lean) proves `overlap_count`, `collision_bound` and `ten_fixed_upper`. [FixedAccuracy.lean](../Neo/Geometry/FixedAccuracy.lean) proves `best_wins`, `ten_fixed_exact`, `nine_full` and `fixed_curve`. [PathCost.lean](../Neo/Geometry/PathCost.lean) proves `success_bound` for guesses based on adaptive paths.

The [independent checker](learning_checks.py) counts records for every fixed query set. Among sets of size ten, 7,168 produce 704 records and 840 produce 416 records. These two multiplicities are enumeration results.

[Overview](../information-and-geometry.md) · [Next, minimize the mean query count](31-stopping.md)
