# Best possible measurement design under a curvature budget

## Problem and bounds

Keep [the unit-range convention](BASIS.md) on I=[1/2,2]. Let B_d be the supremum of the hidden sup-norm margin over d twice continuously differentiable convex generators with maximum loss one and second derivative at most 12 in the original x variable. Every deletion must be exactly feasible. For universal positive constants c and C,

    c d⁻³ ≤ B_d ≤ C d⁻⁵ᐟ²,      d ≥ 3.

The upper bound holds for any fixed curvature ceiling, with a constant proportional to the ceiling. The lower construction has linearly independent, uniformly strongly convex generators. They depend on d and need not be polynomials. The [two-scale construction](TWO_SCALE.md) below improves this lower bound to order d^(−13/5), and the [three-scale construction](THREE_SCALE.md) reaches d^(−119/46)/(log d). The [matrix reduction](FACTORIZATION.md) proves that the exponent exists. [Repeated sparse projections](CASCADE.md) improve the lower bound further to c d^(−(1+√17)/2)/(log d). The strongest lower bound here is c d^(−1−p) from the [Walsh construction](WALSH.md), p ≈ 1.55659583744. The number 12 fixes the curvature convention.

The [polynomial trace test](TRACE_FILTER.md) improves the upper bound above to C d^(−5/2) (log d)^(−1/4) for all smooth designs.

## Upper bound from a low-dimensional approximation

Let F(x) be the column of the d generators, and z a target. For each i take a feasible witness wⁱ=z−tᵢeᵢ. If any tᵢ vanishes the conclusion is immediate. The mixture with weights proportional to 1/|tᵢ| gives sup error

    1 / Σᵢ (1/|tᵢ|).

We bound this harmonic sum using a single orthogonal projection. For d≥8 take m=floor(d/2) equispaced knots including endpoints. Let Π project onto the orthogonal complement of z and all m columns of values F(xⱼ). Its rank is at least d−m−1. Piecewise linear interpolation between knots has componentwise error at most

    E = ‖F″‖_∞ (3/2)² / [8(m−1)²],

where the norm is the maximum over components and x. This follows from the scalar two-point interpolation remainder. The interpolant lies in the kernel of Π. Consequently ‖ΠF(x)‖₂ ≤ √d E for every x. Each witness is the expectation of F(X)−F(Y), so

    |tᵢ| ‖Πeᵢ‖₂ = ‖Πwⁱ‖₂ ≤ 2√d E.

Because 0 ≤ ‖Πeᵢ‖₂ ≤ 1 and Σ‖Πeᵢ‖₂² = rank Π, summing yields

    Σᵢ 1/|tᵢ| ≥ (d−m−1)/(2√d E).

If E=0 the family is affine and its losses vanish. Otherwise the claimed upper rate follows. A finite enlargement of C handles smaller d by the unit-range bound.

The same argument works when the entire evaluation curve is within Euclidean distance D of any m-dimensional linear subspace. The resulting upper bound is 2D/(d−m−1). This is one link to approximation theory worth pursuing.

## Lower bound from disjoint curvature profiles

Write p=floor(d/2), q=d−p and let λ have p entries +1 and q entries −p/q. Then λ is perpendicular to the all-ones vector 1, and 1/2 ≤ |λᵢ| ≤ 1. Let V₁,…,V_{d−2} be mutually orthogonal vectors spanning the space perpendicular to both 1 and λ. Use zero-mean cosine columns separately in the two blocks. On a block of length b, use entries cos(π k(j+1/2)/b) for 0≤j<b, 1≤k<b, zero elsewhere. Orthogonality and squared norm b/2 follow by summing the elementary cosine progressions. Thus entries are bounded by one and squared norms are at least d/6.

Partition [3/4,5/4] into 2(d−2) equal intervals, one per signed vector ±Vⱼ. Let h=1/[16(d−2)] be the radius of the central half of each interval. Define the vector of second derivatives to be 1 ± Vⱼ/2 on that central half. Interpolate continuously and linearly back to 1 on either side. Elsewhere the vector is 1 except for a continuous triangular bump in [3/2,7/4] in direction −λ/2, of unit peak before scaling. Integrate twice, with both integration constants fixed at x=1.

All curvatures lie in [1/2,3/2]. The generator family is independent modulo affine functions because its curvature vectors span all d directions. The weighted sum λ·F is concave because λ·F″≤0, so all feasible loss vectors z satisfy λ·z≤0. Each maximum loss mᵢ is between 1/8 and 3/8 by the endpoint variance 1/2. Dividing each generator by mᵢ gives maximum loss one and curvatures between 4/3 and 12.

For a signed slot of center y, place two equal conditional masses at y−h and y+h and group them to y. Its vector of losses per unit reference mass is exactly

    s (1 ± Vⱼ/2),          s=h²/2.

Mix these slots with any nonnegative weights with total t ≤ 1/2. The remaining mass at a singleton can enforce overall mean one, since all centers are in [3/4,5/4] and the required singleton lies in that same interval. Keep the label of each slot. This realizes every vector

    s(t 1 + Σ bⱼ Vⱼ),     2 Σ |bⱼ| ≤ t ≤ 1/2,

by giving the appropriate signed slots masses 2|bⱼ| and splitting any spare mass equally between opposite signs.

Choose τ=1/(256d). In unnormalized coordinates take the proposed vector

    z=s(1/4 · 1 + τλ).

Its positive score λ·z=sτ‖λ‖₂² excludes it. To delete i replace τλ by

    u=τ(λ−‖λ‖₂² eᵢ/λᵢ).

This changes only coordinate i and sets λ·u=0. Write u=b₀1+Σ bⱼ Vⱼ. Since ‖u‖₂ ≤ 3dτ, one has |b₀|≤3dτ/√d and Σ|bⱼ|≤√6 ‖u‖₂≤3√6 dτ by orthogonality and Cauchy–Schwarz. Therefore 2Σ|bⱼ| ≤ 1/4+b₀ ≤ 1/2, as needed. All proper projections are feasible.

The raw distance is at least sτ‖λ‖₂²/‖λ‖₁ ≥ sτ/2. After unit-range scaling it is at least (8/3)sτ/2. This is Ω(d⁻³).

## Verification and next question

[The rational checker](../experiments/smooth_design.py) uses balanced Walsh columns for powers of two in place of cosines. It verifies all slot weights, the mean repair, the prescribed retained coordinates and the sign of the separating score. The interpolation upper bound and the all-d construction are paper proofs. The checker is independent of the polynomial experiment.

Is the Euclidean projection exponent sharp? An answer must either strengthen the estimate for the class of evaluation curves with componentwise bounded curvature, or produce a design attaining exponent 5/2. Restricting to nested families or to polynomial bases changes the optimization problem.
