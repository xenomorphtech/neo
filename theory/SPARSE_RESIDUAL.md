# Sparse corrections extend the sharp degree range

Let P(d,m) be the [optimal unit-range deletion margin](DEGREE_SURPLUS.md) for d convex polynomials of degree at most d+m and x curvature at most 12. The designs can depend on dimension. Put L=1+log d. Use x=.44340416255… from the [Walsh schedule](WALSH.md), p=2−x and w=p/x. Define

    z = (w/2−p−1/12)/(w+1/3) = .03000855513…,
    h = p+1/12+4z/3 = w/2−(w−1)z = 1.6799405776…,
    γ₁ = 4/(5/2+h) = .95695140294… .

**Theorem.** For large d and 1≤m≤d^γ₁,

    m^(3/2)/(d⁴ L^13) ≲ P(d,m) ≲ m^(3/2)/d⁴.

Thus if m=d^(γ+o(1)) with 0≤γ≤γ₁ the optimal decay exponent is 4−3γ/2. Beyond the crossover, monotonicity gives at least d^(−2.56457289557…+o(1)), where the exact exponent is 4−3γ₁/2. This improves the earlier lower bound at γ=.96. It does not settle the smooth exponent or the question at γ=.99.

The [tensor construction](TENSOR_BANDS.md) subsequently closed the gap at γ=.96 and extended the match through γ=.96226944170… .

The upper bound is the [endpoint trace argument](DEGREE_SURPLUS.md#1-testing-many-directions-at-the-endpoint). The [shifted-grid theorem](SHIFTED_GRID.md) already suffices for m≤d^.94. We consider d^.94≤m≤d^γ₁ below. The new construction bypasses the [common-normalization restriction](SHIFTED_GRID.md#3-limitation-of-this-implementation) by representing the shared part with several asymmetric products. The residual need not be symmetric or positive. We only need a bound on each entry.

## 1. What a group needs

Use the shifted grid with R=d/m. The fine sites form groups indexed by dyadic t between 1 and R, each of size at most Cmt, with split radii comparable to t/(dR L²). The groups occupy disjoint measurement coordinates. We will obtain in each group an exact decomposition

    I = A + Σ_b U_b V_b,
    ‖A‖max ≲ L⁷ t/√m,     ‖U_b‖max ≤ 1,
    Σ_b N_b² a_b ≲ L⁵ m^h/t,                                     (1)

where N_b is the column count of U_b and a_b the maximum absolute column sum of V_b. Each N_b≤m/L⁴ and there are O(L) blocks per group. The term A uses one fine direction per measurement. The other terms use shared directions.

For t≥m^z use the [Walsh group construction](WEIGHTED_BANDS.md#2-a-different-graph-size-for-each-group) with the largest power of two q≤√m/(t L²). Indeed t≤R≤m^(3/47), so q³ exceeds d for large d. The initial graph error is at most 4/q, the subsequent widths at most q², and their total squared-width cost is O(q^w). The budget follows from

    t q^w ≤ m^(w/2) t^(1−w) ≤ m^h.

For smaller t the next three sections prove (1).

## 2. Three independent sparse sketches

Let the group size be k. Start in dimension K=2k and retain k indices at the end. Use n=⌊m/L⁴⌋ and r=max(1,K/n)≲t L⁴. Set

    s₁=⌈m^(1/6) t^(2/3)⌉,   s₂=⌈m^(1/6) t^(−1/3)⌉,
    s₃=⌈m^(1/6) t^(−4/3)⌉.

For 1≤t≤m^z all three grow and are at most m^.19 eventually. Their product is at least √m/t. Independently for each stage j form an n by K matrix H_j. Its columns are independent uniform s_j-subsets of the rows with independently chosen signs and entry magnitudes 1/√s_j on those subsets. Starting at A₀=I_K define

    D_j=A_{j−1} H_jᵀ,      A_j=A_{j−1}(I−H_jᵀ H_j).

Then I_K=A₃+Σ_{j=1}^3 D_j H_j in this order. We require simultaneous bounds on the same retained indices at every stage.

### Second moments

For a fixed row v and an independent sketch H, each column has norm one, mean zero and second moment matrix I_n/n. Therefore

    E ‖v Hᵀ‖₂² = ‖v‖₂²,
    E ‖v(I−HᵀH)‖₂² = ((K−1)/n) ‖v‖₂².

For the second identity condition on the column of the output coordinate. The diagonal cancels, and the other inner products are independent and centered with variance 1/n. Summing over coordinates gives the claim. Consequently the expected squared norms of any given row of D_j and A_j are at most r^(j−1) and r^j respectively. By Markov and a union bound on six events, the expected fraction of rows violating any of

    ‖D_j[i,:]‖₂ ≤ 10 r^((j−1)/2),     ‖A_j[i,:]‖₂ ≤ 10 r^(j/2)

is at most .06. With probability at least .88 at least k rows satisfy all these bounds.

### Entrywise cancellation

For each stage, with probability 1−o(1), simultaneously for all rows v of the preceding residual,

    ‖v(I−HᵀH)‖∞ ≲ √(L/n) ‖v‖₂ + (L/s) ‖v‖∞,                     (2)

with s the column support size. Here the preceding residual is independent of the new sketch. We give the tail argument to avoid conditioning incorrectly on a global overlap bound.

Fix the output column and condition on it. In each other summand independently replace the inner product by zero if its support overlap exceeds 20. Each remains centered by sign symmetry. The probability of overlap at least 20 is at most (s²/n)^20 by a union bound over subsets. This is o(d⁻³) uniformly since s≤m^.19, n≥m/L⁵ and m≥d^.94. Thus with probability 1−o(1) no pair at any stage needs truncation. For the truncated sum each term has magnitude at most b=20‖v‖∞/s and the summed variances are at most V=‖v‖₂²/n. For independent centered terms X of magnitude at most b, the inequality exp(u)≤1+u+u² on [−1,1] gives E exp(λΣX)≤exp(λ²V) for 0≤λ≤1/b. Taking λ=min(√(10L/V),1/b) gives a two-sided tail at most 2 exp(−10L) at 2√(10LV)+20Lb, with the zero case immediate. A union bound proves (2), also for the random previous matrices by conditioning at each stage.

Intersect this event with the row event above and fix a realization. On the common good rows set e_j to the largest entry magnitude of A_j over **all** columns. Then

    e₀=1,      e_j ≲ √(L/n) r^((j−1)/2) + L e_{j−1}/s_j.

Because each s_j grows by a fixed power and r≥1, unrolling the three stages gives

    e₃ ≲ √(L/n) r + L³/(s₁s₂s₃) ≲ L⁷ t/√m.

Restrict the identity to a principal submatrix on k good indices. Restrict D_j only on its output rows and H_j only on its input columns. All original intermediate coordinates in the products defining D_j remain present. This yields the required fine residual A.

## 3. Factoring the shared terms

Use the [Walsh identity decomposition](WALSH.md) of I_n. Denote its blocks by U V, with |U|≤1 entrywise, width N and maximum absolute column sum a of V. It has O(L) blocks of widths at most n and Σ N²a≲n^p. For each stage insert the same diagonal sign matrix S_j on both sides of the identity, so

    D_j H_j = Σ (D_j S_j U)(V S_j H_j).

There is a choice for which every entry of every left factor has magnitude O(√L r^((j−1)/2)). Indeed independent signs give each signed sum variance proxy at most the squared row norm of D_j since U has bounded entries. The moment generating function is bounded by exp(λ²‖D_j[i,:]‖₂²/2) using cosh u≤exp(u²/2). A union bound over polynomially many entries suffices. The right factor has absolute column sums at most a√s_j by the triangle inequality. Normalize each left factor and transfer the scale to the right. Thus the summed cost for this stage is at most

    C n^p √(L r^(j−1) s_j)
        ≲ L⁵ m^(p+1/12) t^(1/3).

Here s_j t^(j−1)≍m^(1/6)t^(2/3) for all three stages. Multiplying by t and using t≤m^z gives (1). The three-stage cost increases with t and the cost of using the graph directly decreases. Their crossing determines z.

## 4. Returning to polynomial scores

Take separating weights with |λ_i| comparable to 1/t on group t and λ·1=0. As in [weighted bands](WEIGHTED_BANDS.md#3-matching-the-separating-weights-to-the-costs), sign greedily and scale the heavier side. The total H=‖λ‖₁ is O(mL) and at least order m by the bounded-t groups. For σ=sign λ use the projection P v=v−σ(λ·v)/H of sup norm at most two.

Apply the [simultaneous interpolator](SHIFTED_GRID.md#1-a-grid-with-room-for-wide-splits) to the directions ±P U_b[:,l] on wide sites of radii comparable to 1/(N_b L²), zero at a neutral wide site and −σ_i P A[:,i]/‖A[:,i]‖∞ on fine sites. Omit a zero correction by requesting zero. Its O(L²) block allowance and width bound hold by (1). Divide by C L and add the constant one vector before integrating twice. This gives the same curvature and degree controls.

For one unit of directional correction −σ_i P e_i the wide mass costs O(L^10 m^h/t) by (1). The fine mass costs

    O(L⁵ (dR)² ‖A‖max/t²) = O(L^12 d⁴/(m^(5/2) t)).

Since m^(h+5/2)≤d⁴ the second budget covers both. Put δ=c m^(5/2)/(d⁴ L^12) for sufficiently small c. Scaling by δ/|λ_i| keeps masses small. The [neutral top-up and singleton](SHIFTED_GRID.md#2-the-resulting-degree-bound) therefore give a target with score δ, deletion discrepancies −δ/λ_i and distance at least δ/H after normalization. This proves the result. For m=d^(γ₁+o(1)) above the exact cutoff use monotonicity at ⌊d^γ₁⌋.

## Verification and limits

[Exact tests](../experiments/sparse_residual.py) enumerate signed-column second moments for five support sizes, check ordered residual products and signed inner Walsh identities in three dimensions and enclose the crossover with rational arithmetic. They use the initial and terminal graph blocks for the small identity. The asymptotic schedule and polynomial interpolation have their own [Walsh](../experiments/walsh_graph.py) and [shifted-grid](../experiments/shifted_grid.py) tests. [Lean](../Neo/SparseResidual.lean) verifies the telescoping identity without commutation, diagonal sign cancellation and the exponent algebra. The concentration estimates, selection argument and complete asymptotic theorem are paper proofs. The tests do not certify finite practical gains or publication priority.

### A numerical consequence and a conditional extension

At m=⌈d^.96⌉ the endpoint estimate and monotonicity give

    2.56 ≤ liminf (−log P / log d) ≤ limsup (−log P / log d)
         ≤ 4−3γ₁/2 = 2.56457289557… .

This statement does not require existence of a limit. For comparison the shifted grid alone gives upper endpoint 4−.96−1.04x ≈ 2.57886.

The role of the inner identity is separable. In the definition of z and h one may replace p **only in the small-t term** by β−1, leaving w fixed, if subpower losses are allowed. Indeed [dyadic extraction](FACTORIZATION.md#extracting-matrices-from-arbitrary-witnesses) from dimension 2n gives O(log n) blocks of width ≤n and total cost n^(β−1+o(1)). The same signs work for these factors. The new switch stays between .030 and .045 for 5/2≤β≤1+p. The largest support exponent is then below .20, which still gives the stated vanishing overlap probability using s≤m^.20 in that calculation. The new threshold 4/(5/2+h) is an exponent statement, without the explicit L^13 guarantee. This illustrates how an improvement in the unrestricted smooth exponent would feed back into polynomial design.

### Literature comparison

[Kane and Nelson](https://arxiv.org/abs/1012.1577) study sparse linear embeddings for Euclidean distortion. [Cohen, Nelson and Woodruff](https://arxiv.org/abs/1507.02268) give spectral-norm guarantees for approximate matrix products. [Gower and Richtárik](https://arxiv.org/abs/1506.03296) analyze iterative randomized sketches for linear systems. Here an individual step can increase the expected squared row norm by a factor (K−1)/n greater than one. We control entrywise residuals on a retained principal submatrix while charging the factorization of every correction and keeping the final decomposition exact. The comparison does not establish novelty of the sketching ingredients or the combined result.
