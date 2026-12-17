# 31. How soon can an exact learner stop?

Keep the uniform prior on the 896 optimal tables. Require exact identification of each table. We can now minimize the **mean** number of labels without putting any cap on the worst case. The smallest possible mean is

$$
\frac{128\cdot9+768\cdot10}{896}=\frac{69}{7}\approx9.857.
$$

The same strategy attains the ten-query worst-case optimum.

## Seven fixed labels determine the remaining experiment

Read the origin and axes, then the two pair entries giving $u_0,u_1$. Recall $u_0v_0+u_1v_1+u_2v_2=1$ in binary arithmetic.

| Measured coefficients | Remaining pair locations to query | What the equation determines |
|---|---|---|
| $u_0=1$ | $u_2,v_1,v_2$ | $v_0$ |
| $u_0=0,\ u_1=1$ | $u_2,v_0,v_2$ | $v_1$ |
| $u_0=u_1=0$ | $v_0,v_1$ | Both $u_2$ and $v_2$ are one |

In the last row there are four possible choices of the two free components of $v$ and 32 affine parts. These 128 tables take nine queries. The other 768 take ten. The branch depends only on the first seven raw labels. This is a two-round procedure.

## Why no other stopping rule improves the mean

For any binary decision tree separating $M$ objects, let $L$ be the sum of the lengths of their answer paths. For every nonnegative integer $k$,

$$
L+2^k\ \ge\ (k+1)M.
$$

At a leaf $M\le1$ and $k+1\le2^k$. At a query node every path pays one, so the case $k=0$ holds. For $k>0$, apply the bound with $k-1$ in each subtree, add the inequalities and count the first query once for each object. This argument permits longer paths for some tables and earlier stopping for others.

With $M=896$ and $k=10$ the lower bound is $11\cdot896-1024=8{,}832$ total reads, exactly what the procedure uses. The paths form a binary prefix code. For context see [Stanford's notes on the Kraft–McMillan inequality and Huffman coding](https://web.stanford.edu/class/ee376a/files/lecture_6.pdf). Here the allowed questions are restricted to the actual labels of the table. Those restricted questions attain the general tree bound.

## Evidence

[PathCost.lean](../Neo/Geometry/PathCost.lean) proves `length_bound` and `uniform_lower`. [Stopping.lean](../Neo/Geometry/Stopping.lean) implements the branch as a decision tree with the actual queried locations. It proves `strategy_identifies`, `early_count`, `strategy_total` and `optimal_stopping`. The [independent checker](learning_checks.py) verifies all paths are distinct, and that no shorter answer path is a prefix of a longer one.

[Overview](../information-and-geometry.md) · [Next, correcting errors and erasures](32-errors.md)
