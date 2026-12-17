# Individual hats across many cuts at unchanged supremum

The [persistent hat theorem](HAT_PERSISTENCE.md) gives independent projected columns at the last cut. Here we get simultaneous independence for **individual genuine hats** across a long sequence by showing that general position can be imposed without changing the smooth deletion supremum. The conclusion is exact linear independence. Its smallest singular values need not be bounded uniformly as the perturbation goes to zero.

## 1. Stability of deletion feasibility

Fix d and the [unit-range model](SMOOTH.md). Let a design F and a target z have positive distance ρ from its loss body and exact deletion witnesses

    w_i=z−t_i e_i,      1≤i≤d.

All t_i are nonzero. Fix the witness laws and write L_i for their loss functionals. Let w̄ be the average of these vectors. For small λ>0 move the target to z'= (1−λ)z+λ w̄.

After deleting coordinate i the d projected vectors are the vertices of a full-dimensional simplex. Relative to the projection of w_i, its edges are −t_j e_j for j≠i. The projected z' has barycentric weights 1−λ+λ/d on vertex i and λ/d on all others. All are strictly positive. The vertices vary continuously with the generators by evaluating the **same** laws. Invertibility and strict positivity persist on an open neighborhood of (F,z') in the relative product topology. Take the intersection over all deletions. Mixtures of the original witness laws remain feasible by using disjoint copies of the underlying alphabets and recording the mixture label in the grouping. In particular the perturbation can use finite deterministic witnesses when the original witnesses were finite and deterministic.

Each loss vector changes in sup norm by at most twice the uniform change of the generators, by evaluation on a common law in either direction. The resulting change in distance is at most that bound plus the displacement of the target. Thus for every η>0 the neighborhood and λ can be chosen so the new margin exceeds ρ−η and stays positive.

One may also ensure strict curvature slack. Mix every generator by a sufficiently small positive amount with 2(x−1)², of unit maximum loss and constant curvature four. The maximum-loss functional on convex generators is linear by the [endpoint formula](BASIS.md#measurement-design). This places all curvatures strictly between zero and 12 while staying in the neighborhood. Subsequent perturbations can be arbitrarily small in C², within the affine constraints of unit maximum loss.

## 2. A general position condition for all finite dyadic meshes

Work in the preceding open neighborhood of strict designs and targets. Use any subset of n coordinates. Denote the first normalized midpoint column up to sign by b, and the subspace spanned by the target and all normalized midpoint columns through dyadic scale x by S_x. There are 2x spanning vectors including the target. For 1≤x≤y dyadic and 2y<n, impose these conditions:

* The 2y vectors defining S_y are independent.
* For every collection of k distinct later hats, at scales strictly above y, with k≤min(2x−1,n−2y), their projections onto S_x∩b^⊥ are independent and their projections onto S_y^⊥ are independent.

Every finite list of these conditions is open dense. Indeed the affine map from the generators and target to a finite array of midpoint columns and target coordinates is onto before restricting to the open neighborhood. One can prescribe the midpoint differences recursively by prescribing values at successive dyadic knots, starting with zero endpoint values for the perturbations. The point 1 has relative position 1/3 in [1/2,2], hence never occurs on a finite dyadic mesh. Set the perturbation to zero there and interpolate the prescribed values by polynomials, separately for each coordinate. This supplies a continuous linear right inverse for each finite array of perturbations, preserving unit range. The target is free in an open ball by section 1.

Projection matrices on full-rank arrays are rational functions of the entries by the Gram inverse formula. For the first projection subtract the projection onto span(b) from that onto S_x. Clearing denominators in the Gram determinants gives nonzero polynomial tests. For a witness to nonvanishing, make the 2y earlier vectors orthonormal, then assign each selected later column a sum of one distinct unit vector in S_x∩b^⊥ and one in S_y^⊥. A nonzero polynomial cannot vanish on an open set. This proves density, including all finite intersections.

There are only countably many tests, even allowing every finite dyadic mesh and every coordinate subset. The affine C² constraints with the target factor form a complete metric space, so the Baire category theorem gives a dense intersection in the open neighborhood. For a fixed finite collection of meshes the finite argument alone suffices.

**Conclusion.** The supremum B_d is unchanged when one restricts to strict designs and targets satisfying all these conditions and having all projected targets in the interiors of their deletion bodies. This is a supremum statement, without an assertion of attainment. The perturbation is in the full C² model. It need not preserve a degree bound or a prescribed basis.

## 3. Applying general position to the common stack

Use the notation H,J,T,g,ε,r₀ of [hat persistence](HAT_PERSISTENCE.md#4-consequences-for-dyadic-prefixes). Suppose g=O((log n)^(1/4)) and ε is fixed in (0,1/2]. Choose x the first dyadic scale at least H and y the last dyadic scale at most r₀/2. Then y<J, y/x grows at least as a constant times (log n)^(1/4), and 2y=o(n). In general position the common crossing stack for S_y has coefficient rank >n−2y−εn/2. All its hats are at later scales than y. Select 2x−1 independent coefficient rows, possible for large n since x=o(n).

By section 2 the matching left columns remain independent on S_x∩b^⊥ and S_y^⊥. For every intermediate subspace S with S_x⊆S⊆S_y this implies independence on **both** S∩b^⊥ and S^⊥. Indeed projecting a dependence further onto the corresponding endpoint space would contradict endpoint independence. Thus the same Θ(n/√log n) individual hats have independent coefficient rows and independent left projections after removing the normalization direction across Ω(log log n) consecutive dyadic cuts. Here x≍n/√log n by the [general lower bound](TRACE_FILTER.md). All selected hats also meet the original uncentered length thresholds of the common stack.

If designs exist at the assumed order along a subsequence, section 1 with arbitrarily small relative loss and section 2 give designs of the same order with this conclusion along that subsequence. No assumption of general position is needed for [the quantitative two-hat result](HAT_PAIRS.md). The two claims have different quantifiers.

## Checks and limits

[Finite tests](../experiments/generic_hats.py) check simplex stability, interpolation and projected ranks. The density and asymptotic statements are paper proofs. General position is a standard method. No priority claim is made. Exact independence by itself cannot bound the distance to the exceptional set, so using it to strengthen the unrestricted exponent would require a further estimate.
