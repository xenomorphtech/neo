# 36. Counting the critical erasure patterns

Suppose the original table is optimal, the erased locations are known, and all surviving labels are correct. Erase exactly $q=2^d$ of the $N=q^2$ locations, uniformly among sets of that size. What is the probability that the surviving locations fail to distinguish **at least one pair** of optimal tables?

[Section 35](35-boundary.md) reduces the problem to counting affine subspaces of size $q$. Only the erasure pattern is random in this question. No probability law on the original table is required.

| Input bits | Erasures | Ambiguous sets | Fraction of all erasure sets |
|---:|---:|---:|---:|
| 2 | 2 | 6 | $1$ |
| 4 | 4 | 140 | $1/13$ |
| 6 | 8 | 11,160 | $5/1{,}983{,}049$ |
| 8 | 16 | 3,212,592 | $1/3{,}137{,}264{,}738{,}884{,}462{,}725$ |

With six input bits, the first size of erased set for which the worst-case guarantee fails gives a probability of about $0.00025214\%$. The eight-bit probability is about $3.18749\times10^{-19}$. The distinction between worst-case and random locations is substantial.

## A count by independent choices

In a binary linear space with $m$ points, the number of ordered, linearly independent lists of length $r$ is

$$
B(m,r)=\prod_{i=0}^{r-1}(m-2^i).
$$

Start with the origin. Each additional vector must lie outside the span so far. Adjoining an outside vector doubles the span by adding a disjoint translate. After $i$ independent choices the forbidden set has size $2^i$. A space of size $2^r$ has $B(2^r,r)$ ordered bases. Dividing the list count by that number gives the number of linear subspaces of dimension $r$. This is the binary Gaussian binomial coefficient. See [Goldman and Rota on counting subspaces in finite vector spaces](https://www.isibang.ac.in/~soumyashant/misc/foundations_of_combinatorial_theory_Rota_et_al.pdf#page=131).

Now mark a point in each affine subspace. There are $2^r$ choices of mark per subspace. Equivalently pick one of the $m$ points as the mark and translate a linear subspace so that the origin goes to that mark. The number of affine subspaces is therefore

$$
A(m,r)=\frac{m\,B(m,r)}{2^r B(2^r,r)}.
$$

The desired probability is $A(N,d)/\binom{N}{q}$. Lean proves the integer identity with the denominator multiplied through. This keeps the proof valid without rounding and makes the divisibility explicit.

## Evidence

[SubspaceCount.lean](../Neo/Geometry/SubspaceCount.lean) proves `extend_size`, `completed_fiber` and `space_count`. [BoundaryCount.lean](../Neo/Geometry/BoundaryCount.lean) proves `marked_count`, `affine_count`, `bad_sets`, `bad_count` and the exact four-, six- and eight-bit numerators in `critical_examples`.

[Independent checks](affine_checks.py) generate the linear spaces by repeatedly adjoining one point, removing duplicates, and then taking all translates. This enumerates all required affine sets through six bits. For eight bits the check uses a separate recurrence that splits subspaces according to containment in a fixed hyperplane.

For six bits the denominator is $4{,}426{,}165{,}368$. The check constructs the 11,160 witnesses directly. It does not loop over the billions of other sets. Necessity of the geometric criterion is proved in Lean.

[Overview](../information-and-geometry.md) · [Next, count mixtures of errors and erasures](37-mixed.md)
