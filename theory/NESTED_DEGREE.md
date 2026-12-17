# The cost of restricting the polynomial degree

Use the [smooth measurement model](SMOOTH.md), with unit maximum losses, curvature at most 12 in x and s=(4x−5)/3. The dimension d counts scores. The largest sup distance to joint feasibility among targets passing all deletions is denoted by M.

**Degree theorem.** Any d polynomials of degree at most d+1 satisfy M=O(d⁻⁴). A single sequence of uniformly strongly convex polynomials, one of each degree starting at two, satisfies

    c/(d⁴ log d) ≤ M ≤ C/d⁴

for all sufficiently large prefixes. Thus the optimal decay exponent is four. With dimension-dependent designs the [last-score construction](FINAL_SCORE.md) reaches Θ(d⁻⁴). For one fixed sequence the necessity of the logarithmic loss remains open.

More generally, for degree at most N=d+m, 1≤m≤d/4,

    M ≤ C (m+1)² / d⁴.

This excludes the [unrestricted smooth exponent β](FACTORIZATION.md) at the minimal degree and with any m=O(d^γ) for γ<2−β/2. In particular γ=.72 is excluded by the existing upper bound on β. The [multiple-test argument and polynomial construction](DEGREE_SURPLUS.md) improve the exclusion to .96 and recover the smooth exponent at m=⌈d/log d⌉.

## Curvature forces a small margin

For a linear combination P of the normalized scores modulo affine terms, let a be its coefficient vector. If |P|≤1 on [−1,1] and one coefficient is zero, the [projection bound](../Neo/LossMargin.lean) gives

    M ≤ 4/‖a‖₁ ≤ 4H/‖P″‖∞

whenever P has nonzero curvature. Indeed its loss lies in [−2,2] and differentiating in s bounds its second derivative by H‖a‖₁ with H=12(3/4)². For a nested sequence of exact degrees use P=T_d, omitting the last score. The Chebyshev equation (1−s²)T_d″−sT_d′+d²T_d=0 follows by differentiating cos(dθ) at s=cos θ. Evaluating at one, then differentiating and evaluating again gives T_d″(1)=d²(d²−1)/3.

### Extra degree and arbitrary order

If the rank of the scores modulo affine terms is at most d−2, choose a basis subset. Each remaining coordinate is forced by that subset in some deletion retaining both. A witness for the subset then realizes the whole target. Otherwise select d−1 independent scores. Together with the affine polynomials their span has codimension m in degree ≤N.

We construct an (m+1)-dimensional space where every nonzero member has curvature at least a constant times (N+1)⁴/(m+1)² after sup normalization. Its intersection with the selected span is nontrivial and the omitted score has coefficient zero.

Write L=N+1, θ_j=2πj/L and

    K(θ) = |Σ_{r=0}^{L−1} exp(irθ)|²/L².

The L translates K(θ−θ_j) are nonnegative, sum to one by root orthogonality, and take cardinal values on the grid. For i=1,3,…,2m+1 pair the translates at ±θ_i. Each pair is even and hence a polynomial of degree at most N in cos θ. Assume d≥12 so 2m+2≤L/2. By the grid values the pairs are independent and the sup norm of any combination equals the largest absolute coefficient.

Normalize that coefficient to magnitude one, at index i. The adjacent grid values are zero. Both gaps in cosine from i to its neighbors are bounded by 8π²(m+1)/L² by the mean value theorem and |sin θ|≤θ. The linear interpolation remainder between the neighbors forces the second derivative somewhere to have magnitude at least twice the reciprocal product of the two gaps. This proves the claimed estimate. Smaller d are covered by the unit range.

## One sequence attaining exponent four

Put c=.99, D_j=T_j−2T_{j−2}+T_{j−4} with terms below degree two omitted. Define

    G₁=0,      G_j=D_j−cG_{j−1},
    F₂=T₂,     F_j=T₂+G_j/(2400j²)    (j≥3).

These are triangular with nonzero leading coefficients. For j≥4, D_j=−4(1−s²)T_{j−2} modulo affine terms. With r=j−2, the Chebyshev equation and |T_r′|≤r² give |D_j″|≤4(2+4r²)≤24j². The derivative bound follows from |sin(rθ)|≤r sin θ on [0,π]. The same curvature bound is direct for j=2,3. Geometric summation gives |G_j″|≤2400j². Thus 3≤F_j″≤5, the maximum losses lie in [4/3,20/9] by endpoint variance 8/9, and normalization gives x curvature at most 20/3.

Let a_{2l}=l+1, a_{2l+1}=c(l+1) for l≥0 and a_r=0 for negative r. Inverting the recurrence gives, modulo affine functions,

    T_j = Σ_{k=2}^j b_{jk} F_k,
    b_{jk}=2400 k² a_{j−k}  (k≥3),
    b_{j2}=a_{j−2}−Σ_{k=3}^j b_{jk}.

Indeed the inverse series is (1+cz)/(1−z²)² acting on the G sequence. Hence the unit-range coefficient norm is O(j⁴). Both parities receive positive coefficients for k≥3. The factor c below one makes the curvature sum converge and keeping it close to one limits the special correction at the left endpoint.

### Deletion functionals

Use n=d+1≥512 and the [extrema construction](EXTREMAL_BASIS.md#lower-bound) with h=1/32, ε=1/(20000 H_n), H_n=Σ_{i=1}^n 1/i. In unscaled coordinates increase only the last baseline score by ε/b_{nn}. For deletion k define

    V(F_j) = ε (1_{j=n}/b_{nn} − 1_{j=k}/b_{nk}),   V(affine)=0.

This gives V(T_n)=0 and V(T_j)=−ε b_{jk}/b_{nk} for 2≤j<n with missing entries treated as zero. We verify the bounds needed to reuse the construction.

For k≥3 the ratio is the column a_{j−k}/a_{n−k}. For k=2 it is a signed combination of these same types of columns starting at indices 2 through n. The sum of absolute mixing coefficients is

    (S+a_{n−2})/(S−a_{n−2}) ≤ 1.001,     S=Σ_{k=3}^n b_{nk}.

Indeed S≥2400n². This also verifies that every denominator is nonzero.

For each column, through j<n the two parity subsequences are nondecreasing with values at most 1/c. Consequently |V(T_j)|≤1.02ε there. For the [grid cardinals](EXTREMAL_BASIS.md#a-signed-repair-and-its-missing-constraint), put u_i=V(L_i). Summation by parts separately on each parity gives

    |u_i| ≤ 3ε/min(i,n−i)        (0<i<n).

In fact each progression of cos(ijπ/n) with j increasing by two has sum bounded in magnitude by 1/sin(iπ/n), and the cardinal prefactor is 2/n. At i=n, pair j=k+2l with k+2l+1 in each column starting at k. Each complete pair costs at most (1−c)/c after cancellation, and there is at most one unpaired term costing 1/c. Hence

    |u_n| ≤ 1.001 ε ((1−c)/2+1/n)/c < .008 ε.

### Completing the witnesses

Use the same output indices O, cardinal sums A,B and nearby input z as in the [centering argument](EXTREMAL_BASIS.md#uniform-reserves-for-all-repairs). Write p for the largest even integer ≤n/2, the index nearest z used there. As |V(B)|≤(.51+.008)ε, the change t=V(B)/B(z) has magnitude ≤3ε/h. The absolute mass change on O is bounded by

    .008 ε+(3ε/h)(h²/4+.52h/n) < ε/16.

Take idle mass ε/16 at zero and reserve 4ε/h at z. At the exceptional left input in odd degree reserve ε/32 since |u_n−tL_n(z)|≤(.008+1.56/n)ε. At every other grid site besides the two main input endpoints reserve

    4ε/min(i,n−i) + (7ε/|i−p| if i≠p, otherwise 7ε/h).

These strictly cover all changes u_i−tL_i(z). The total nonidle reserve is at most 22ε H_n+11ε/h+ε/32 < .005. Thus [the conditional splits](EXTREMAL_BASIS.md#realizing-the-laws) apply unchanged. In particular the signed repairs preserve total mass and first moment, the idle class restores the separate output mass, and all conditional input weights are nonnegative.

The baseline deficit in T_n loss is at most

    2ε/16 + 2ε/32 + (4ε/h)h²/2 < ε/2.

The target violates the loss bound by at least ε/2. Dividing by the O(n⁴) coefficient norm proves the lower bound.

## Checks and limits

[Exact tests](../experiments/nested_degree.py) compare the inverse and forward recurrences through degree 64 and check 141 rational deletion witnesses on rounded grids using the [shared verifier](../experiments/extremal_basis.py). The finite certificates use measured reserves as in the earlier checks. [Numerical tests](../experiments/degree_cap.py) check kernel interpolation and curvature for 45 degree caps and random subspaces. [Lean](../Neo/NestedDegree.lean) derives the derivative certificate from the convex projection lemma and checks deficit arithmetic. The polynomial estimates and full theorem are paper proofs. No priority claim is made.
