# A signed Walsh construction beats the nonnegative exponent

**Theorem.** Let R be the root in (4.9,5) of R³−5R²+2=0. Set

    x = 2/(R−2/R),        p = 2−x = 1.556595837442…

Then the [identity decomposition cost](FACTORIZATION.md) satisfies W_d ≤ C d^p. Consequently the optimal [smooth deletion margin](SMOOTH.md) is at least c d^(−1−p) and

    5/2 ≤ β ≤ 1+p < 2.55659583745.

The maps in the proof have signed real entries and unit Euclidean columns. The [nonnegative bound](POSITIVE_BARRIER.md) requires cost at least d^((√17−1)/2)/16384 in the corresponding nonnegative model. Thus allowing signs strictly improves the exponent within this model. For the common normalization used here the [Gram stability bound](GRAM_STABILITY.md) gives a cost exponent of at least 14/9. The unrestricted lower bound remains 3/2.

## Mechanism

A graph of a linear map has one occupied output per input. Compress the output using a family of linear maps with few collisions. This step introduces an extra label for the chosen compression. A Walsh transform then turns each resulting graph into the graph of its transpose. The transpose has just one occupied entry per **new** input, even if the compressed map has a large kernel. The rotation costs nothing in the current Gram correction and changes the coordinates available for the next one.

The Walsh identity is the usual Fourier transform of a linear subspace indicator, as in [Fact 2.2 of this coding theory reference](https://people.cs.uchicago.edu/~csj/publications/LinearCodeLPHierarchy.pdf). The initial graphs use the linearized polynomial construction familiar from [Gabidulin codes](https://elib.dlr.de/187645/1/2203.12384.pdf). The proof below includes the needed identities. These references identify ingredients and do not establish priority for the cost bound.

## States and the first block

All sizes denoted by A,V,B,q below are powers of two. Use fixed binary coordinate bases. At a layer there are L labels. For each label l and measurement i there is a binary linear map f_li from a space of size A to one of size V. Let X have d columns and N=LAV rows indexed by (l,u,y). Its i-th column is

    X[(l,u,y),i] = 1{y=f_li(u)} / √(LA).

Every column has norm one, absolute sum √(LA), and maximum 1/√(LA). Thus the terminal block XᵀX can be used at cost N²a=N² after normalizing the left factor.

Initially choose q=2^floor(x log₂ d) and L=1, A=V=q. For sufficiently large d, q≥8 and q³≥d. Choose d distinct triples over the field with q elements and take the maps

    u ↦ a u + b u² + c u⁴.

They are binary linear by Frobenius. Two different triples agree at at most four inputs by the polynomial root bound. Hence I−XᵀX has maximum entry at most 4/q. Use it as a width-d block with right factor I and mass at most 4/q. Its cost is O(d^p). Equivalently X is the first unit-column map applied to I.

## One compression and transpose

Write v=log₂ V and b=log₂ B≥1. Partition the v bits of y into blocks of b bits, padding the last with zeros. Interpret them as coefficients in the field of B elements. For h in that field let P_h y be the polynomial evaluated at h. Each P_h is binary linear. For distinct inputs the fraction of h giving equal outputs is at most

    D/B,       D = ceil(v/b)−1.

Define H by sending each coordinate (l,u,y) with weight 1/√B to each (l,h,u,P_h y). Its columns have norm one. In HᵀH, different (l,u) have zero overlap. Within the same (l,u), the diagonal is one and every other entry is at most D/B.

After H the normalized graphs are those of P_h f_li. Act separately on each (l,h) by the orthogonal Walsh matrix on the product of the input and output spaces, interchanging the two output indices. Call this operation Q and set G=QH. For a binary linear map F from size A to size B and the normalized graph of F, the transformed entry at (z,w) equals

    1/(A√B) Σ_u (−1)^(w·u + z·F(u)) = 1{w=Fᵀ z}/√B.

For a nonzero frequency pairing the terms cancel by translation. Thus Y=GX is again a graph state, with updates

    (L,A,V) ↦ (LB,B,A),        f ↦ (P_h f)ᵀ.

The fused G has unit columns because Q is orthogonal. Its nonzero entries are ±1/(B√A). Since GᵀG=HᵀH, the width-N correction is

    XᵀX − YᵀY = [Xᵀ(I−HᵀH)] X.

For each fixed (l,u) the graph has only one occupied y per measurement. Hence the bracket has maximum entry at most D/(B√(LA)). Multiplication by the absolute column sum of X gives mass a≤D/B. This calculation uses the coordinates **before** the rotation. At the next stage the new graph coordinates are used. Summing these corrections with the initial and terminal blocks reconstructs the identity exactly.

For a simple view of the separation, already two such steps give p=176/113 using powers x=50/113, t₁=24/113 and t₂=20/113 for q,B₁,B₂. The widths after the first graph are d^(100/113), d^(98/113), d^(88/113) up to constant factors. The four costs have powers 226/113−50/113, 200/113−24/113, 196/113−20/113 and 176/113. All are strictly below (√17−1)/2. The rest of the proof optimizes the longer schedule.

## Balancing the widths

Let t₋₁=t₀=x. At step j≥1, use ideal exponents t_j for B_j. Before step j the width exponent n_j obeys

    n₁=2x,      n_{j+1}=n_j−t_{j−2}+2t_j.

Indeed the old output disappears while the label count and new input size each gain a factor B_j. To equalize costs require 2n_j−t_j=p, or

    t₁=5x−2,       t_{j+1}=5t_j−2t_{j−2}.

The cubic is strictly increasing between 4.9 and 5 and changes sign there. Its chosen root satisfies 5−R=2/R². Generate the sequence instead by

    t_j=(5−R)t_{j−1}+(2/R)t_{j−2},        j≥1.

The formula for x gives the required t₁. Substitution using the cubic gives the three-term update above. Both coefficients are positive and their sum is below one, so the terms tend to zero geometrically (bound each pair by the preceding pair maximum times that sum). In particular t_j ≥ (2/R)t_{j−2}. This lower bound keeps the polynomial degrees bounded.

## Rounding without a growing cost factor

Write u=log₂ d. Stop before the first step K≥1 with t_K u < 2K+2. For j<K take b_j=floor(t_j u)−j and B_j=2^b_j. Use b₋₁=b₀=floor(xu). Then b_j≥t_j u/2 for executed steps, and v/b_j=b_{j−2}/b_j ≤ R<5, giving D≤4.

The actual width at j≥1 is

    N_j = (Π_{i=1}^{j−1} B_i) B_{j−1} B_{j−2},      B₋₁=B₀=q.

For j≥2, the factor B_{j−1} occurs twice. Hence N_j ≤ d^n_j 2^(−2(j−1)), also true at j=1. Each correction costs at most

    N_j² D/B_j ≤ 4 d^p 2^(j+1−4(j−1)).

Their cube roots have a summable geometric bound. The terminal cost is

    N_K² ≤ d^p 2^(t_K u−4(K−1)) ≤ d^p 2^(6−2K).

Including the initial block and cubing the sum proves the claim. Bounded d are covered by enlarging the absolute constant and using one identity block.

## Scope and verification

The [conditional signed lower bound](SIGNED_BARRIER.md) does not apply uniformly here. For example, use the integer lift of G obtained by multiplying it by B√A. Applied to an unnormalized graph column, the new nonzero entries are A. The squared column length of the integer map is AB², but the absolute column sum grows by only B. Already at the first transpose the retained fraction of the nominal mass drops to 1/B. The cancellations are internal to the projection. In fact the graph states themselves remain nonnegative.

[Integer checks](../experiments/walsh_graph.py) construct the signed matrices without square roots, compute transposes independently over binary coordinates, and check all intermediate Gram identities, collisions and correction bounds. They also bracket the cubic root with rational arithmetic and check 20 finite schedules. The examples test identities at small sizes, not the asymptotic crossover. [Lean](../Neo/WalshGraph.lean) checks the graph character sum given orthogonality and the adjoint relation, invariance under left orthogonal changes, and the recurrence implication. The degree bounds, schedule estimates and asymptotic conclusion are paper proofs.

The [graph lower bound](GRAPH_COMPOSITION.md) proves that this exponent is optimal for these graph corrections even when either side may be compressed at each step.

The [initial probe theorem](PROBE_BALANCE.md) gives the sharp exponent p under independent scaling for the standard Walsh ordering, even after deleting zero atoms. It only tests distributions before the first compression.
