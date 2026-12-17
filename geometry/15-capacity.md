# 15. How many parity questions can stay easy?

Let $x$ be an $n$-bit word, $N=2^n$, and $e(x)$ any $m$-bit representation. The encoding can change distances, merge states or leave stored words unused. For each subset $s$ of the input bits, the question asks for the XOR of the bits in $s$. The empty subset always answers zero. Let $t_s$ be any decision tree reading at most $k$ stored coordinates, even adaptively.

First take the input uniformly at random. Write $p_s$ for the accuracy on question $s$, and $b_s=2p_s-1$ for its signed advantage on the scale from $-1$ to $1$. Let $r$ be the number of occupied codewords.

$$
\boxed{\displaystyle
 \sum_s b_s^2 \ \le\ \min\!\left(r,D(m,k)\right),\qquad
 D(m,k)=\sum_{j=0}^k {m\choose j}.}
$$

There is a different tree for each question. The representation is shared. This is a hard cap per path. Unrestricted preprocessing of the input is allowed.

## Consequences

- **Exact coverage.** Each perfectly answered question costs one unit of the sum. There are at most $D(m,k)$ such questions, including the empty one. For $m\le n$, keeping any $m$ input bits as the representation attains this bound. A parity of at most $k$ of those bits can be evaluated exactly. Every other parity has exactly chance accuracy with the best such decoder. For a discarded input bit this follows by pairing its two possible values. For a larger retained mask use [the adaptive pairing argument](12-queries.md).
- **Approximate coverage.** If $L$ questions each have accuracy at least $1/2+\epsilon$ for $\epsilon>0$, then $4L\epsilon^2\le\min(r,D)$. When counting only nonempty masks, subtract one from the right side because the empty mask can always be answered exactly.
- **Every question.** For $N>1$ at least one nonempty question has accuracy at most $\frac12(1+\sqrt{(\min(r,D)-1)/(N-1)})$. [Section 18](18-one-bit.md) obtains the sharp integral version for one bit in even dimension.

For three input bits summarized by at most two stored bits, the best exact counts are 1, 3 and 4 at budgets 0, 1 and 2. An independent check considered all $4^8=65{,}536$ maps, including constant maps.

## Why arbitrary compression is allowed

Use signs for Boolean answers. A parity has sign $\chi_s(x)=(-1)^{s\cdot x}$, where the dot product is modulo two. These $N$ vectors have pairwise zero inner product and squared length $N$. They form a basis for real functions on the input cube.

1. Any tree of depth at most $k$ has zero correlation on the **full stored cube** with a parity of more than $k$ coordinates. Pair each path with the path obtained by changing one unqueried bit of that parity. The prediction stays fixed and the answer reverses.
2. Expand the tree in the stored parity basis and substitute $e(x)$ for the stored word. All predictions now lie in the span of the same $D(m,k)$ functions $\chi_u(e(x))$ with $|u|\le k$. This argument never needs the stored words to be uniform. Indicators of the $r$ occupied codewords give a second spanning family.
3. For a common span $V$ let $P$ be orthogonal projection onto $V$. The predictor's squared length is $N$. By Cauchy–Schwarz, $b_s^2\le\|P\chi_s\|^2/N$. The sum of these projected lengths divided by $N$ equals $\dim V$ by orthogonality of the input basis.

The pullbacks $\chi_u\circ e$ may be dependent. Treating them as an orthogonal basis on the inputs would introduce an error. [Projection.lean](../Neo/Geometry/Projection.lean) constructs a scaled projection with integer coefficients, skips zero residuals and proves `span_bound`. [ParityBasis.lean](../Neo/Geometry/ParityBasis.lean) proves `orthogonal`, `parseval` and `high_zero`. [Capacity.lean](../Neo/Geometry/Capacity.lean) proves `low_card`, `tree_in_span`, `squared_bound`, `many_at_margin`, `exact_bound` and `restriction_attains`.

## 15.1. What if the source is biased?

For input probabilities $p(x)$ and question accuracies computed under that law, put $B=N\sum_x p(x)^2$. Then

$$
\sum_s b_s^2 \le B\min(r,D(m,k)).
$$

With zero reads the left side equals $B$ for any deterministic constant answer chosen separately for each question. This is the predictability already contained in the input law. It equals one under uniform inputs and $N$ for a single certain input. For the latter distribution, every question can already be answered exactly.

Multiply the prediction vector pointwise by the input weights before applying the projection argument. Its squared length is now the sum of squared weights. The same weights multiply the common spanning functions. [Priors.lean](../Neo/Geometry/Priors.lean) proves `weighted_correct`, `no_reads`, `occupied_bound`, `weighted_budget` and `combined_bound` for nonnegative integer weights. Normalize any nonzero weight vector to obtain rational probabilities. The extension to real probabilities by continuity is an observation outside the formal statement.

For background on Boolean Fourier analysis and decision trees see [O'Donnell, *Analysis of Boolean Functions*, Chapters 1 and 3](https://arxiv.org/abs/2105.10386) and [his lecture on paths in decision trees](https://www.cs.cmu.edu/~odonnell/boolean-analysis/lecture9.pdf#page=2).

[Overview](../information-and-geometry.md) · [Next, exact reads at each input](16-exact-cost.md)
