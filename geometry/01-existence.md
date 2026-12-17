# 1. What structure exists?

Fix the three-bit cube with bitwise XOR as addition and Hamming distance as the number of differing coordinates. These choices make two questions precise. Does a map respect addition? Does it send neighbors to neighbors?

Consider the map T(a,b,c) = (a,b,c XOR (a AND b)). Applying it twice cancels the same toggle, proving reversibility. It fixes both (1,0,0) and (0,1,0), yet sends their sum to (1,1,1). This violates additivity. Since T fixes zero, it cannot be affine either.

The edge from (0,1,0) to (1,1,0) stretches to distance two. The full count explains why. Changing the first bit toggles the third output bit precisely when the second input bit is one. There are two such edges. Interchanging the first and second bits gives two more. The four edges along the third coordinate keep their length.

[Lean proofs](../Neo/Geometry/Existence.lean) establish involution, failure of additivity, a stretched edge and the complete counts. The kernel evaluates all 64 ordered pairs. It finds 24 directed edges, of which 16 retain length one and eight acquire length two.

**Scope.** This is an existence proof for a specified geometry. Nonlinearity alone does not specify a distance or how often it changes. For instance, assigning distance one to every distinct pair makes every permutation distance preserving, including T.

[Next — Retention](02-retention.md)
