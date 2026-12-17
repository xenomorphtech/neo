# 23. Different geometries with identical output laws

A change in one label alters the number of ones. Can we preserve that number exactly and still break optimality? In even dimensions of at least four, any swap of two opposite labels in an optimal table does this.

## How far apart are two optimal tables?

Define $d_H(e,g)$ to be the number of inputs where the tables differ. For any parity mask,

$$
|C_s(e)-C_s(g)|\le 2d_H(e,g).
$$

Each disagreement can change the sum by at most two. Two distinct optimal summaries have distinct transforms by inversion. Since every coefficient is $+q$ or $-q$, some coefficient differs by $2q$. Hence $d_H(e,g)\ge q=\sqrt N$.

This distance is attained. Split the inputs into two $d$-bit words. Let $\pi$ be any permutation of the $q$ row indices and $h$ any binary function on rows. Store

$$
E_{\pi,h}(x,y)=\pi(x)\cdot y\oplus h(x).
$$

For mask $(u,v)$ only the row $x=\pi^{-1}(v)$ contributes a nonzero total to the coefficient, and it contributes $\pm q$. Thus every such summary is optimal. Changing one value of $h$ changes one entire row of $q$ entries. Distinct choices of $\pi,h$ give distinct tables because the signed parity on each row uniquely determines both parameters there. This gives $q!\,2^q$ tables, including 384 of the 896 optima for four input bits.

This is a useful constructive family. It does not exhaust all optimal tables. The [independent checks](question_checks.py) compare every pair among the 896 four-bit optima and find 26,880 pairs at the minimum distance four.

## Exchange two opposite labels

Let $g$ be obtained from an optimum $e$ by swapping the labels at $x$ and $y$ where they differ. With $d\ge2$ we have $2<q$ and $4$ divides $q$.

- The distance is exactly two, so $g$ cannot be optimal.
- The coefficient bound gives $|C_s(g)|\ge q-4$ for all masks.
- The empty coefficient is unchanged and is a multiple of four. All coefficients of $g$ are congruent to it modulo four. Since optimality has failed, some nonempty magnitude must be below $q$, hence at most $q-4$.

The new worst-case accuracy is therefore $1/2+(q-4)/(2N)$. With four input bits this is exactly 50%, down from 62.5%. Both tables still have the same 6–10 histogram.

Under independent uniform input sampling, **every test seeing only the output sequence has identical acceptance probability for the two tables at every sample size**. The proof pairs the input sequences by applying the swap coordinatewise. The statement requires that the sampled input labels are hidden.

## The cost with a known reference

Suppose the alternatives are the reference and any single unknown exchange of opposite labels. Every exact adaptive test must inspect all entries of at least one output value along the reference path. Otherwise two uninspected entries of opposite value could be swapped without a change of transcript. Checking the smaller class suffices. Hence the exact worst-case inspection count is $\min(n_0,n_1)$, or $(N-q)/2$ for the optimal reference. This yields six inspections for the four-bit example.

## Evidence

[Separation.lean](../Neo/Geometry/Separation.lean) proves `coefficient_distance`, `nearby`, `minimum_distance`, `row_flat`, `row_unique` and `distance_attained`. [SameLaw.lean](../Neo/Geometry/SameLaw.lean) proves `permuted`, `hidden_alternative`, `exchange_worst`, `swap_lower` and `swap_attained`. The [Python checks](question_checks.py) include all 53,760 opposite-label exchanges starting from optimal four-bit tables. [Section 3](03-identifiability.md) gives the same observation-law obstruction for an unrelated edge-preservation problem.

[Overview](../information-and-geometry.md) · [Next, testing through four related labels](24-probes.md)
