# 7. How reliable are neighborhood tests?

**Checking all edges suffices for a finite Hamming bijection.** Sampling only some edges gives a weaker guarantee. Even a permutation moving only two vertices can stretch a single edge to the diameter.

## A local bound with a global consequence

Take words on a finite index set. Their Hamming distance counts disagreements. Correcting a single differing coordinate moves one step and reduces the remaining distance by exactly one. Repeating constructs a path of length equal to the distance.

Suppose the output distance satisfies the triangle inequality and is zero on the diagonal. If all distance-one pairs map to pairs of distance at most k, the image of a path of length d has endpoints at distance at most kd. The Lean theorem allows any nonnegative integer k and any alphabet with decidable equality. No invertibility is needed here.

For a bijection of a finite Hamming space, taking k = 1 yields equality everywhere. The map permutes ordered pairs, so the sum of all pair distances is unchanged. A strict decrease anywhere would require an increase somewhere else. This argument also shows why the bijection hypothesis matters. A constant map satisfies the upper bound and collapses all pairs.

## Exact examples

The map B from [Section 6](06-coordinates.md) is conjugate to a coordinate swap. Count the 12 undirected cube edges in the original metric.

| Rule | Length 1 | Length 2 | Length 3 |
|---|---:|---:|---:|
| Exchange S | 12 | 0 | 0 |
| Twist T | 8 | 4 | 0 |
| Conjugate B | 7 | 4 | 1 |

For B, the edge from 001 to 011 becomes the pair 100 and 111, of length two. The edge from 100 to 110 becomes 001 and 110, a pair at the diameter. The kernel verifies the histogram by counting both orientations of each edge. If we measure distance by $d_T(x,y)=d(Tx,Ty)$, B preserves every distance because $T B=S T$ and S simply permutes coordinates. The difference comes from holding the metric fixed versus transporting it with the points.

In dimension n ≥ 1, fix the all-zero vertex. Exchange a unit vector with the all-ones vertex. The unit edge from zero now has length n. This is maximal since words have only n coordinates. At n = 1 the two exchanged vertices coincide and the example reduces to the identity.

## What is measured?

Here the quantity is maximum expansion with the unit edge fixed. The scale-invariant bi-Lipschitz distortion commonly used in metric embedding theory combines forward and inverse expansion. See [MIT's notes on finite metric embeddings](https://math.mit.edu/~goemans/18409-2006/lec20.pdf) and [Mathlib's Hamming API](https://leanprover-community.github.io/mathlib4_docs/Mathlib/InformationTheory/Hamming.html).

[Lean proofs](../Neo/Geometry/Distortion.lean) include `local_to_global`, `finite_rigid`, `edges_iff_isometry`, `sharp`, `intrinsic` and `bent_edges`.


## 7.1. Which coordinate changes preserve the cost of reading bits?

For the Boolean cube we can classify **every** distance-preserving bijection. It permutes the coordinate positions and independently chooses which bits to complement. This is the binary case of the Hamming graph symmetry problem. See [Mirafzal and Ziaee on automorphisms of Hamming graphs](https://arxiv.org/abs/1901.07784) for broader background.

Here is a direct reconstruction. The image of the all-zero vertex determines the complements. Each of its neighbors must map to a different neighbor of that image. This determines a permutation of the coordinate directions. Finally, any word is closer to the unit vector in direction i than to zero exactly when bit i is set. Distances therefore determine the whole map once the origin and those neighbors are known.

This classification has two consequences.

- Under an isometric change of coordinates, a dynamical rule is affine in one representation exactly when it is affine in the other.
- Every adaptive tree reading a recoded input can be simulated on the raw input with the same output and cost on each individual word. Rename each queried coordinate. When the coordinate is complemented, interchange the two answer branches. The inverse permutation gives the converse simulation.

### Where the guarantee ends

If the maximum forward expansion is strictly below two, a unit edge cannot grow to length two. Injectivity prevents collapse, so every edge remains a unit edge. The classification above applies. Lean states the expansion certificate with a rational bound p/q.

At expansion **exactly two**, the [mixed feature representation](12-queries.md) is a counterexample to cost invariance in every positive ordinary dimension. Only its named output coordinate can differ from the input. Pair distances therefore change by at most one, in either direction. A changed edge must exist because the encoding is nonaffine. Its length must be two. The same representation changes the worst-case number of reads for exact prediction from n + 2 to one.

The example has a task-specific feature stored directly in the word. It demonstrates a possible separation when the word is supplied. It does not give a free way to produce the representation.

[Lean proofs of rigidity](../Neo/Geometry/Rigidity.lean) include `signed_permutation`, `affine_iff`, `simulate`, `below_two`, `within_one`, `expansion_two` and `tight`.

[Overview](../information-and-geometry.md)
