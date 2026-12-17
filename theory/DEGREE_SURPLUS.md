# How much additional polynomial degree buys the smooth exponent?

Let P(d,m) denote the optimal deletion margin for d convex polynomials of degree at most d+m, with each maximum loss one and x curvature at most 12 on [1/2,2]. Let B_d be the [unrestricted smooth optimum](SMOOTH.md), so B_d=d^(−β+o(1)) by [factorization](FACTORIZATION.md). The designs here may depend on d. Write L=1+log d.

**Theorem.** For 1≤m≤d,

    P(d,m) ≲ min(B_d, m^(3/2)/d⁴).

For C L² ≤ m ≤ d, with a sufficiently large absolute C,

    P(d,m) ≳ B_{2d} (m/d)⁴ / L^10.

The [minimal degree bound](FINAL_SCORE.md) also gives P(d,m) ≳ d⁻⁴ throughout. The [weighted construction](WEIGHTED_BANDS.md) matches the endpoint upper bound up to logarithms through m=d^.8868083251… . The [shifted grid](SHIFTED_GRID.md) extends that range to d^.94000891697… and gives a separate improvement of the smooth transfer to a cubic dependence on m/d.

The [tensor construction](TENSOR_BANDS.md) reaches the Walsh exponent with m=d^(.96226944170…+o(1)), which is sharp for that exponent.

Consequences of the two original bounds above include the following.

* If m=d^(1−o(1)) with m≤d, then P(d,m)=d^(−β+o(1)). Even m=⌈d/log d⌉ suffices. This concerns the exponent, with no constant-factor comparison to B_d.
* For m=O(d^γ), γ<(4−β)·2/3, the smooth exponent is impossible. The [Walsh bound](WALSH.md) excludes γ=.96 since 4−1.5·.96=2.56>2.5566. The earlier single-test bound excluded .72.
* If β=5/2, these results would locate the threshold in the power exponent at one. Without that equality, a gap remains. For example, whether d^.99 additional degrees suffice is open here.

## 1. Testing many directions at the endpoint

Use [the paired cardinal polynomials](NESTED_DEGREE.md#extra-degree-and-arbitrary-order) at indices 1,3,…,4m−1, now taking k=2m pairs. For clarity take m≤d/10 and d sufficiently large. Larger m follow from the smooth upper bound O(d^(−5/2)) with a changed constant. At rank below d−1 modulo affine functions the margin vanishes as in the degree theorem. Otherwise choose d−1 independent scores and omit index j.

Denote the cardinal polynomials by ψ_l. They are nonnegative, sum to at most one, and their coefficient combination with vector v has sup norm ‖v‖∞. They lie in degree ≤d+m. For each l let R_l evaluate a polynomial at its designated cosine node minus linear interpolation from the two neighboring cosine nodes. Then R_l ψ_b=1 if l=b and zero otherwise. The two physical gaps are O(m/d²), so |R_l F_i|≲m²/d⁴ on every normalized generator by the curvature bound. These tests annihilate affine functions.

The chosen scores together with affine functions have codimension m. Hence the subspace E of v whose combination belongs to this span has dimension at least k−m=m. Write Q for orthogonal projection onto E. Let T map v to the unique coefficients on the chosen scores representing Σ_l (Qv)_l ψ_l modulo affine functions, inserting zero at j. With R the k by d matrix of generator tests,

    R T = Q,      m ≤ tr Q = Σ_i ⟨R[:,i],T[i,:]⟩
                           ≲ √k (m²/d⁴) Σ_i ‖T[i,:]‖₂.

For each nonzero row i take v equal to that row transposed and normalized in Euclidean norm. The coefficient vector Tv has i-th entry ‖T[i,:]‖₂. Its polynomial modulo affine terms has sup norm at most one since ‖Qv‖∞≤1. Its loss varies by at most four, and it ignores j. Use a zero test for zero rows. Comparing each deletion witness to the j witness and applying the [row mixing lemma](../Neo/DesignMargin.lean) gives

    M ≤ 4 / Σ_i ‖T[i,:]‖₂ ≲ m^(3/2)/d⁴.

The gain of √m uses different bounded test polynomials for different deletions.

## 2. Extract one residual per deletion

Take a smooth design in dimension 2d with a target at distance ρ≥B_{2d}/2. Put K=1/(ρd). Follow the [dyadic extraction](FACTORIZATION.md#extracting-matrices-from-arbitrary-witnesses) on d coordinates whose deletion discrepancies t_i satisfy 1/|t_i|≤K. They exist by the harmonic mixture inequality. Stop at a dyadic D comparable to c m/L² for a small absolute c, chosen below. This requires only that m≥C L².

The resulting identity has shared blocks U_b V_b and a final residual,

    I_d = Σ_b U_b V_b + U_* diag(v_1,…,v_d).

All U entries have absolute value ≤1. The shared target column has width N_b=1, and the hat blocks have widths N_b=1,2,…,D/2 in powers of two. The maximum absolute column sum of V_b is O(K/N_b²), and |v_i|≲K/D². Indeed the last column for deletion i is the signed loss of the interpolation error divided by an O(D⁻²) bound, and the inverse discrepancy contributes at most K. No rank approximation is dropped at the cutoff.

Use the [balanced vector λ and orthogonal projection P](TWO_SCALE.md#the-coding-step) with P projecting onto λ perpendicular. We have P1=1, |λ_i|≥1/2, ‖λ‖∞=1 and ‖P‖∞→∞≤3. Request two curvature directions ±Pu per shared column u. For residual column i request just

    sign(−v_i/λ_i) P U_*[:,i].

This one direction is sufficient since only deletion i uses that column. Request one additional neutral direction zero. Thus d fine sites suffice. All other sites will be called coarse, including the neutral one treated as a separate width-one block.

## 3. A polynomial interpolating triangular averages

A split of equal masses at y±h grouped to y has loss

    (h²/2) A_{y,h}(F″),    A_{y,h}(g)=∫_{−1}^1 (1−|t|)g(y+ht) dt.

This follows by integrating twice. We construct a scalar linear interpolator taking arbitrary requested values at the above sites to a polynomial of degree ≤n=d+m−2 with exactly those averages. Its sup norm is at most O(L²) times the largest absolute request. The radii will have orders

    h_b ≍ m/(d L N_b)       at a coarse site in block b,
    h_* ≍ m/(d² L²)         at each fine site.

### Grid and estimates

Use x=5/4+(3/4) cos θ, angular grid θ_j=2πj/p with p=2n+1. Prescribe values w_j at indices 0 through n and extend evenly to all p indices. The cardinal interpolant is

    g(θ) = Σ_j w_j sin(p(θ−θ_j)/2) / [p sin((θ−θ_j)/2)].

Here and below use continuous values at removable singularities. The geometric sum over frequencies −n through n proves interpolation and constant reproduction. Evenness makes this a polynomial in x of degree at most n. The estimates used are

    ‖g‖∞ ≲ L ‖w‖∞,       ‖∂_θ g‖∞ ≲ d L ‖w‖∞.

Indeed at circular distance r in grid spacings a cardinal has magnitude O(1/(1+r)) and angular derivative O(d/(1+r)). For r≥1 differentiate the quotient and use the chord bound for sine. For smaller r use the frequency sum. Summing proves both estimates.

A contiguous block of equal grid values one and zero elsewhere contributes O(1/R) at distance at least R≥1 grid spacings from that block. The numerator alternates sign along consecutive indices. Split at the antipode and grid wrap if needed. On each piece the reciprocal denominator is monotone in magnitude and the alternating sum costs at most its largest term. This estimate also bounds the error from one inside a block at distance R from the complement, by constant reproduction.

### Placing the sites

Reserve a central run of ⌊m/3⌋ grid indices near θ=π/2. In it place disjoint constant blocks, one per coarse site of width in grid spacings

    w_b = ⌊c₀ m/(L N_b)⌋.

Take c₀ small enough that they fit, since there are O(L) levels with at most 2N_b sites each, plus the neutral site. Choose the earlier c small enough that w_b≥C₀ L for a large absolute C₀. Consecutive widths in the same block type agree. Center each split near the middle of its run with physical radius a small constant times w_b/d. All points of its split interval stay in the middle half of the run in angle, since the central angular region stays a fixed distance from the endpoints.

Choose d other grid indices outside the central run and at least ⌊m/8⌋ indices away from either endpoint, possible since n+1=d+m−1. Their sines are ≳m/d. At each take physical radius c₁ m/(d² L²). The angular displacement is O(c₁/(d L²)) by the cosine difference identity, with c₁ small. In particular all split intervals lie in the physical domain.

### Solving for the averages

Assign a separate value to each coarse run and each fine grid point, setting all unused grid values to zero before even reflection. The map from assigned values to requested averages has block form

    [ C  B ]
    [ E  F ]

in coarse, fine order. Norms here are maximum absolute row sums. At a coarse interval, the contribution from its own run differs from one by O(1/(C₀ L)). The other constant runs, including reflections, have distances bounded below in increasing order by a constant times j C₀ L, up to a bounded multiplicity. This follows from disjointness and the minimum run length. Summing the alternating estimates gives ‖C−I‖≤1/4 for C₀ large. Also ‖B‖≲L by the uniform interpolation bound.

At a fine center the values are exact. Integrating the derivative estimate over the allowed displacement gives ‖E‖+‖F−I‖≲c₁/L. Hence C is invertible with bounded inverse, and F−EC⁻¹B is within 1/2 of the identity for c₁ small. Solving by elimination bounds assigned fine values by O(1) and coarse values by O(L) for requests of norm one. The uniform bound proves the claimed O(L²) norm. No approximation of a retained loss is needed.

## 4. Realization and normalization

Apply the interpolator coordinatewise to the requested directions, giving a polynomial vector G with λ·G identically zero by linearity. Use curvature

    F″ = 1 + G/S,      S=C₂ L²,

with C₂ large enough that the perturbation is at most 1/4 in sup norm. After integration the degrees are at most d+m. A site of direction u and gain s=h²/2 has exact unscaled loss s(1+u/S) per unit mass.

Write R=d/m≥1. Take δ=c₂/(K R⁴ L^10) with c₂ small. For deletion i aim to produce a directional gain b P e_i where b=−δ/λ_i. For coefficient v in column i use mass S|bv|/s at the site of the appropriate sign. The residual sign has already been chosen. Summing these masses costs at most

    O(δ S K [Σ_b 1/(N_b² h_b²) + 1/(D² h_*²)])
      = O(δ K [R² L⁵ + R⁴ L^10]).

In particular it is below 1/32 for small c₂. The common gain from these masses is O(δ S K) by geometric summation. It is below s₀/32, where s₀ ≍ 1/(R² L²) is the neutral gain. Top up to s₀/32 using the neutral site. Total used mass is at most 1/16. A singleton in [1/2,2] restores mean one, since used centers lie in that interval. Give all split classes distinct labels.

Thus the witnesses realize

    (s₀/32) 1 + b P e_i = z + b e_i,     z=(s₀/32) 1 + δ λ/‖λ‖₂².

The target has λ score δ whereas every feasible loss has score zero. If independence modulo affine functions is desired, there is room for a nonzero scalar curvature polynomial of degree ≤n with all site averages zero since the number of sites is d+O(D)<n+1. Normalize it to sup norm one and add it times ηλ to F″. This preserves the witnesses and gives full rank because their loss vectors span λ perpendicular: the neutral direction supplies 1 and the projected identity supplies all P e_i. The λ combination now has nonzero curvature. Choose 0<η≤1/4 small enough that every λ loss has magnitude ≤δ/2 by comparison with a quadratic (η‖λ‖₂²/4 suffices as a bound).

In either version curvatures lie in [1/2,3/2]. The maximum loss of each score lies in [1/8,3/8], so unit normalization gives curvature at most 12 and only increases the separation distance. The resulting margin is at least δ/(2d) ≳ ρ/(R⁴ L^10). This proves the lower estimate.

## Evidence and limitations

[Lean](../Neo/DegreeSurplus.lean) checks the trace summation, the omitted-coordinate mixture using row-dependent tests, the residual cost identity and the .96 comparison. [Numerical checks](../experiments/degree_surplus.py) test projected row bounds and 319 deletions on four synthetic factorizations. They integrate polynomial curvatures with Gauss quadrature on each side of the triangular weight, solve the interpolation systems and check the witnesses before normalization. The finite grids test the mechanism with small run lengths and explicit radii. They do not certify the asymptotic constants or the optimal smooth input. The full theorems are paper proofs. No literature priority claim is made.

### Literature comparison

This part of the problem is related to polynomial histopolation. [Bruni Bruno and Erb](https://arxiv.org/abs/2309.00328) analyze existence, uniqueness and conditioning for interpolation of segment averages. [Bruni Bruno, Dell'Accio, Erb and Nudo](https://arxiv.org/abs/2407.16825) study mock-Chebyshev segments and stability. Here each symmetric grouped split imposes a triangularly weighted average. The construction chooses unequal interval sizes to control the probability required for each block, and uses unused grid values to bound the norm of a right inverse. Uniqueness of an interpolant is unnecessary. A closer comparison should track the available degree, minimum interval radii and operator norm simultaneously.
