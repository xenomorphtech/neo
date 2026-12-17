# A two-scale design improves the smooth lower bound

**Theorem.** In the [smooth design problem](SMOOTH.md), B_d ≥ c d^(−13/5) for an absolute constant c>0. Together with the projection argument this brackets the exponent between 2.5 and 2.6 by the [existence theorem](FACTORIZATION.md). The construction is dimension dependent and uses twice continuously differentiable generators. It does not assert the same rate for nested polynomial bases.

## The coding step

Let q be the smallest power of two at least d^(2/5), and m=q². Work over the field of q elements. Choose a nonzero linear functional ℓ into the binary field and set χ(t)=(−1)^ℓ(t). For each of d distinct triples (a,b,c) take a length-m row indexed by field pairs:

    V[(a,b,c),(x,y)] = χ(a x y + b x + c y).

There are q³≥d choices. Rows have norm √m. In a pairwise inner product with matching a, orthogonality of the nontrivial additive character gives zero for distinct labels. With different a, summing over y leaves exactly one x and gives ±q. Therefore A=VVᵀ/m has unit diagonal and off-diagonal magnitudes at most 1/q. This elementary construction is related to mutually unbiased bases, for which see [Wocjan and Beth](https://arxiv.org/abs/quant-ph/0407081). The proof uses only the displayed character sum.

As in the simpler design let p=floor(d/2), λ have p entries 1 and d−p entries −p/(d−p), and P be orthogonal projection onto the perpendicular space of λ. Then P1=1, |λᵢ|≥1/2, and ‖P‖ from sup norm to sup norm is at most 3 since ‖λ‖₁/‖λ‖₂²≤2.

Use two collections of column vectors:

    Cⱼ = PV[:,j]                   (m coarse columns)
    Rᵢ = q P(eᵢ−A eᵢ)             (d fine columns).

Their entries lie in [−3,3]. The key exact identity is

    P eᵢ = Σⱼ V[i,j] Cⱼ/m + Rᵢ/q.

The coarse combination costs one unit of absolute coefficient mass. The fine correction costs only 1/q. The identity also shows that the columns together span the full projected space.

## Implementing the columns by convex losses

For N=m or d, each column v receives two slots, one for each sign. Place the 2m coarse slots in [1/2,5/8] and the 2d fine slots in [5/8,3/4], equally spaced within their respective intervals. Duplicate each by reflection about 1. A slot is an interval of width 1/(16N). On its central half set the vector of generator curvatures to 1 ± v/6 for the selected sign and interpolate linearly to 1 at the edges. Elsewhere use curvature 1, with one exception: on [13/8,7/4] subtract a continuous triangular bump times λ/2. Integrate twice with value and derivative zero at 1.

All curvatures lie between 1/2 and 3/2. The bump makes λ·F concave and ensures independence modulo affine functions. Thus λ·z≤0 for all feasible unscaled losses. The bump is never sampled inside a splitting interval. As before, the maximum of each loss is between 1/8 and 3/8. Unit-range normalization gives curvature at most 12.

In a selected slot with center y, group equal conditional masses at y±1/(64N) to y. Use the reflected slot with equal mass so the combined mean is one. This realizes loss per unit mass

    s_N (1 ± v/6),           s_N = 1/(8192 N²).

A neutral split at 1±1/16 grouped to one has gain 1/512 in every coordinate. A singleton at one has zero gain. Disjoint labels allow arbitrary mixtures.

## The target and witnesses

Take

    δ = 2^(−21)/(m²+d²/q),          z = 1/4096 · 1 + δ λ/‖λ‖₂².

The separating score is δ. For deletion i, realize the same target plus b eᵢ where b=−δ/λᵢ. The new vector equals 1/4096 · 1 + b P eᵢ.

For each coarse column use the sign of bV[i,j] and mass 6|b|/(m s_m). For Rᵢ use the sign of b and mass 6|b|/(q s_d). Their combined mass is

    6·8192 |b| (m²+d²/q) ≤ 12·8192·2^(−21) < 1/16.

The common baseline they add is 6|b|(1+1/q) < 1/4096. Top up with the neutral split, costing at most 1/8, and put the remaining mass at one. This is an exact realization of the deletion. Each split is deterministic once its input atom and mixture label are specified.

The unscaled sup distance is at least δ/‖λ‖₁ ≥ δ/d. Unit normalization increases this bound by at least 8/3. Since m²=q⁴<16d^(8/5) and d²/q≤d^(8/5), the stated lower bound follows.

## Verification

Run `python3 experiments/two_scale.py`. It constructs examples over fields of orders 4, 8 and 16 and checks every omitted coordinate for d=15,32,63,128,129. It verifies field multiplication permutations, coherence, projection, positivity, total mass and the retained coordinates using exact arithmetic. The calculation of slot gains by integration and the asymptotic argument are paper proofs. The code checks the finite algebraic reduction, not a numerical quadrature.

The [three-block construction](THREE_SCALE.md) improves this exponent by controlling both the amplitude and the number of correction columns. Small off-diagonal errors alone do not establish the required mass budget.
