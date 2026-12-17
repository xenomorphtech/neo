# 28. Learning under a promise

An oracle returns the stored bit $e(x)$ at each input $x$ we choose. We are promised that $e$ is one of the [896 optimal four-bit summaries](27-quadratics.md). We want to identify it exactly. Computation after the observations is free. A wrong promise can invalidate the inference.

| Task | Fewest labels in the worst case |
|---|---:|
| Identify the promised table, adapting to earlier answers | 10 |
| Identify the promised table, fixing all locations first | 11 |
| Decide optimality for an arbitrary table, allowing adaptation | 16 |

The last task is [certification](22-discovery.md). Guessing the omitted labels using a promise cannot verify that the promise is true.

## An adaptive procedure

Each interaction coefficient is the XOR of the four values on a coordinate square through zero. Write the six coefficients as $u$ and $v$ in the order of [Section 27](27-quadratics.md), so $u\cdot v=1$.

1. Query the origin and the four unit vectors. This determines the affine part.
2. Query the three pairs involving coordinate zero. Removing the affine part gives $u$. At least one entry is one.
3. Choose an index $i$ with $u_i=1$. Query the two opposite pairs corresponding to $v_j$ for $j\ne i$. Recover the last coefficient from

$$
v_i=1+\sum_{j\ne i}u_jv_j \pmod 2.
$$

These ten raw labels determine every coefficient and hence all sixteen labels. There are more than $2^9$ optimal tables. Nine binary results cannot identify them all, including in an adaptive decision tree. On a fixed deterministic tree, the answer path also determines which locations were queried.

The method needs only two rounds. [Section 31](31-stopping.md) gives a variant that chooses all remaining locations after seven answers and occasionally stops at nine.

## Why ten fixed inspections cannot suffice

Suppose a fixed set of locations distinguishes all optimal tables. Then it also distinguishes all $2^{11}$ quadratic tables. To see this, take any two different quadratics with identical answers on the set. Their XOR is a nonzero quadratic that vanishes at all queried inputs. By [Section 27](27-quadratics.md) it is also the XOR of two optimal tables. These optima would agree at all queries and differ somewhere else, a contradiction.

Thus a fixed experiment must admit at least $2^{11}$ distinct answer records on quadratics. Eleven labels are necessary. Querying all inputs of weight zero, one or two attains the bound by interpolation.

## Evidence

[Learning.lean](../Neo/Geometry/Learning.lean) gives the first eight raw answers as a bit, four axis labels and a triple. The last two locations are explicit functions of these eight answers. The kernel checks `ten_bits`, `ten_necessary`, `missing_value`, `ten_suffice`, `fixed_injective`, `eleven_necessary` and `eleven_suffice`. [PathCost.lean](../Neo/Geometry/PathCost.lean) proves the binary-tree size bound `leaf_bound` for variable-length paths.

[Overview](../information-and-geometry.md) · [Next, which fixed sets work?](29-fixed-sets.md)
