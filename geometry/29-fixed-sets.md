# 29. Which eleven inputs work?

There are $\binom{16}{11}=4{,}368$ choices of eleven fixed locations. Exactly **2,688 work**, a fraction $8/13$. The criterion uses only the geometry of the omitted locations.

> Among the five omitted vertices there must be no four distinct vertices whose XOR is zero.

Such a four-set is an affine plane in the binary cube. It consists of $a,b,c,a\oplus b\oplus c$ for three distinct vertices $a,b,c$. For example, omitting a square with vertices $0000,0001,0010,0011$ and any fifth vertex fails. Omitting the four weight-three words and the weight-four word succeeds.

## Why this detects every failure

For **any** number of fixed observations, a set identifies all promised optima exactly when the omitted vertices are affinely independent over the binary field. This means that no nonempty even subset of those vertices has XOR zero.

To see why, consider two different optima agreeing at all observed locations. The inputs where they differ are a nonempty subset of the omitted locations. Their difference is a quadratic, so the [five parity checks](27-quadratics.md) apply. The total number of differing inputs is even. For each coordinate the number of these inputs with that coordinate zero is even. Therefore the number with that coordinate one is even as well. The XOR of the differing inputs is zero.

Conversely, the indicator of any nonempty even subset with zero XOR passes the same checks. It is a quadratic and hence the XOR of two optimal tables. These tables give identical observations if the subset is omitted.

In a five-set, a nonempty even subset has size two or four. Two distinct words cannot sum to zero. The sole obstruction is a plane. A set containing no plane is also called a cap in this geometry. See [Crager and coauthors on caps in binary affine spaces](https://arxiv.org/abs/2212.05353).

## The exact count

Each triple of distinct vertices belongs to one plane, obtained by adding its XOR. Each plane contains four triples. This gives $\binom{16}{3}/4=140$ planes. Each belongs to twelve five-sets, one per extra vertex. A five-set cannot contain two different planes because they would share at least three points and those points have a unique completion.

Thus $140\cdot12=1{,}680$ five-sets fail. Taking complements is a bijection to sets of eleven queried locations. Subtracting from 4,368 gives 2,688 successful query sets.

## Evidence

[FixedSets.lean](../Neo/Geometry/FixedSets.lean) proves `checks_support`, `fixed_iff` and `eleven_iff`. [PlaneCount.lean](../Neo/Geometry/PlaneCount.lean) proves `plane_extension`, `unique_plane`, `plane_count`, `dependent_count` and `determining_count` using incidence counts. [Independent enumeration](learning_checks.py) tests all 65,536 subsets of the cube against the optimal family.

[Overview](../information-and-geometry.md) · [Next, best success at a smaller budget](30-fixed-accuracy.md)
