# Overlapping splits extend the sharp polynomial range

Use the [degree surplus model](DEGREE_SURPLUS.md) with optimal hidden margin P(d,m) for d scores of degree at most d+m. Put

    L=1+log d,    R=d/m,    x=.443404162557… as in the Walsh schedule,
    w=(2−x)/x,    γ₀=4x/(1+2x)=.94000891697… .

**Theorem.** Uniformly for 1≤m≤d and d sufficiently large,

    m min(√m,(dR)^x) / (d⁴ L⁹) ≲ P(d,m) ≲ min(B_d,m^(3/2)/d⁴).

B_d is the smooth optimum. Thus for m=d^(γ+o(1)), 0≤γ≤γ₀, the optimal decay exponent is **4−3γ/2**. For γ₀<γ≤1 this construction gives decay exponent at most 4−γ−(2−γ)x. The earlier [smooth transfer](DEGREE_SURPLUS.md) may give a better bound near one.

The later [sparse residual factorization](SPARSE_RESIDUAL.md) uses the interpolation result below to extend the matching range through γ=.95695140294… .

This disproves a universal transition at 2x=.8868083251… . The [weighted-band barrier](WEIGHTED_BANDS.md#4-where-the-construction-itself-stops-improving) charges the shared splits against a total width O(m/d). Here they occupy a fixed fraction of the interval and may overlap the fine splits. All splits carry their own labels, so this overlap creates no conflict for deterministic grouping. The issue is whether a single polynomial curvature can realize every required average. We give a deterministic interpolation proof.

## 1. A grid with room for wide splits

Assume m>L⁶. Write n=d+m−2, D=d+⌊m/2⌋ and k=n−D ≍ m. Work with the angular coordinate X(θ)=5/4+(3/4) cos θ on [0,π]. For a scalar curvature g write

    A_{y,h} g = ∫_{−1}^1 (1−|t|) g(y+ht) dt.

The gain of a split to y from y±h is (h²/2) A_{y,h} g. We will interpolate the following averages with a polynomial of degree ≤n and sup norm O(L) times the largest absolute datum.

* Use D fine centers X(θ_i) with cos(Dθ_i)=1/2. Designate d of them for the measurements by discarding the outermost ⌊m/2⌋, divided as equally as possible between the two ends. At retained centers take h_i=c sin(θ_i)/(d L²) with a small absolute c. At discarded centers prescribe value zero using point evaluation, solely to complete the interpolation system.
* For O(L²) blocks of widths N_b≤m/L⁴, give each of the 2N_b signed shared sites a split of radius h_b=c₀/(N_b L²). Include one neutral site with N_b=1. Place all these wide intervals with disjoint doubles inside [3/4,7/4]. This is possible by taking c₀ sufficiently small since the sum of doubled lengths per block is O(c₀/L²). In particular h_min ≳ L²/m among the wide sites. No fine center needs to be excluded from them.

All implied constants may depend on the fixed bound for the number of blocks divided by L². The retained angles have sine ≳m/d. On each fine split the angular displacement is O(c/(d L²)) by the cosine difference identity. Thus the fine splits stay inside the physical domain.

### The fine interpolator

For fine data a take the degree D−1 interpolant U a at all D centers. Its sup norm is O(L)‖a‖∞. To see this, put s=cos θ, s_i=cos θ_i. The cardinal is

    (T_D(s)−1/2)/[(s−s_i)T_D′(s_i)].

The absolute derivative in the denominator is D√3/(2 sin θ_i). The cosine difference formula gives |s−s_i|≳sin θ_i |θ−θ_i|, while the numerator is bounded by min(2,D|θ−θ_i|). The resulting bound C/(1+D|θ−θ_i|) sums to O(L) since the angles are separated by at least 2π/(3D).

An angular polynomial of degree D has derivative bounded by O(D L) times its sup norm. For a direct proof convolve with the derivative of the Dirichlet kernel using normalized circle measure. At circular distance u from zero its magnitude is O(D²) by the frequency sum and O(D/u+1/u²) by differentiation of the sine quotient. Integrating with a split at 1/D gives the claim. Thus fine averaging on U differs from the identity by at most O(c) in maximum row sum norm.

### The wide interpolator

Given data b on the wide sites, take a continuous piecewise linear function equal to each b_j throughout its interval, tapering to zero at the ends of the doubled interval and zero elsewhere. Compose with X for an even periodic function f. It has sup norm ≤‖b‖∞ and Lipschitz constant O(‖b‖∞/h_min).

Let H be the degree k Fejér mean of f. Its convolution kernel is

    |Σ_{r=0}^k exp(iru)|² / (k+1).

With normalized circle measure it has integral one and is bounded by C min(k+1,1/((k+1)u²)) for 0<|u|≤π by geometric summation. Its first absolute moment is O(L/m). Thus H has norm at most ‖b‖∞ and differs from f by O(1/L)‖b‖∞ uniformly.

Take the wide interpolator

    V b = (1−2 cos(Dθ)) H(θ).

It is even of degree at most D+k=n, hence polynomial in the physical coordinate. It vanishes at every fine center. On each fine interval the multiplier is O(c/L²) by angular displacement, so all fine averages of V have that operator norm bound.

At a wide split H is within O(1/L)‖b‖∞ of the desired constant b_j. The oscillatory part has small average. Indeed the pushforward of the normalized triangular weight to θ has density

    |X′(θ)| (1−|X(θ)−y|/h)_+ / h

on [0,π]. Its total variation is O(1/h) by the product rule for variation. Integration by parts bounds its cosine coefficient at D by O(1/(Dh)). Thus wide averaging of V differs from the identity by O(1/L) in operator norm. The constant term in the multiplier is essential here. Zeros of unshifted T_D would allow the multiplier cos(Dθ), whose wide average tends to zero.

### Simultaneous solution

For the candidate U a + V b the fine and wide data are

    F a + E b,       B a + C b.

The previous bounds give ‖F−I‖≤1/4, ‖E‖≲c/L², ‖B‖≲L and ‖C−I‖≲1/L in the sup operator norm. Choose c small and d sufficiently large. Then F and C−BF⁻¹E both have bounded inverses by geometric series. For data bounded by one, elimination gives ‖b‖∞≲L and ‖a‖∞≲1. The curvature has norm O(L), as claimed. Every average is realized exactly, including the small effect of fine averaging away from the roots.

## 2. The resulting degree bound

The upper bound is the [endpoint trace estimate](DEGREE_SURPLUS.md#1-testing-many-directions-at-the-endpoint). The [minimal degree construction](FINAL_SCORE.md) gives the stated lower bound when m≤L⁶. Otherwise put

    Q=min(√m/L²,(dR)^x),       Q^(w+1)≤d²R²,       m≤Q⁶.

Use the [weighted-band decomposition](WEIGHTED_BANDS.md#2-a-different-graph-size-for-each-group). We detail the interfaces with the new grid. Group the retained fine centers by dyadic t with t≤max(1,R sin θ_i)<2t. The spacing bound gives O(mt) indices per group and h_i≍t/(dR L²). For t<Q choose a power of two q between Q/(2√t) and Q/√t. On that group write

    I = E₀ + Σ_b U_b V_b,
    ‖E₀‖max ≲ 1/q,    ‖U_b‖max ≤ 1,    Σ_b N_b² a_b ≲ q^w,

where a_b is the maximum absolute column sum of V_b. The [Walsh schedule](WALSH.md) applies as before since group sizes are O(mQ), m≤Q⁶ and q≥√Q/2. Across the groups there are O(L²) blocks, each N_b≤q²≤m/L⁴. For t≥Q use E₀=I and no shared blocks.

Choose signs and balanced λ as in [weighted bands §3](WEIGHTED_BANDS.md#3-matching-the-separating-weights-to-the-costs), with |λ_i| comparable to t^(−3/2) for t<Q and Q/t² otherwise. The same counting argument applies since at least order m retained centers have bounded t. We have λ·1=0 and H₀=‖λ‖₁≲m. With s=sign λ use P v=v−s(λ·v)/H₀.

Request ±P U_b[:,l] on the wide signed sites, zero at the neutral site and −s_i P E₀[:,i]/r_i on fine sites, with r_i the sup norm of the residual column. For a zero residual request zero. Apply the simultaneous interpolator coordinatewise. The resulting vector lies identically in λ perpendicular by linearity. Divide it by S=C₁L and add the constant one vector to obtain curvatures between 3/4 and 5/4. Integrating twice gives generators of degree ≤d+m.

To produce the directional correction −s_i P e_i, the coefficient of magnitude v at a site of radius h requires mass 2S v/h². Put T=L⁵ d² R²/Q. For t<Q the wide and fine costs are bounded respectively by

    C L⁵ q^w ≤ C T t^(−w/2) ≤ C T t^(−3/2),
    C L⁵ d²R²/(q t²) ≤ C T t^(−3/2).

For t≥Q the direct fine cost is at most C T Q/t². The only change in the power budget is removal of the old R² multiplier on the wide cost. This changes the balance from Q^(w+1)≤d² to Q^(w+1)≤d²R².

Choose δ=c₂/T and scale the correction by δ/|λ_i|. The mass is O(c₂). All gains are bounded by a constant times the neutral gain s₀, so for small c₂ one can top up to s₀/32 and restore mean one with a singleton. The [weighted realization](WEIGHTED_BANDS.md#target-and-normalization) gives target (s₀/32)1+δ s/H₀ with deletion errors −δ/λ_i. Its λ score is δ, whereas feasible losses have score zero. Unit normalization keeps curvature below 12 and increases distances. The optional independence perturbation still works by counting only the actual sites, d+O(L² Q²)<n+1. Thus the margin is at least

    δ/H₀ ≳ m Q/(d⁴ L⁵) ≥ m min(√m,(dR)^x)/(d⁴ L⁷).

Finally, the crossover solves γ/2=(2−γ)x. It is strictly larger than 2x because 0<x<1/2. For 2x<γ<1 the new lower bound improves the earlier prescribed graph witness exponent by a positive power.

## 3. Limitation of this implementation

The [common-normalization argument](WEIGHTED_BANDS.md#4-where-the-construction-itself-stops-improving) still applies with the shared width budget replaced by Σ_j N_j h_j≲1. For the same prescribed mass rule on a bounded-t group of size Ω(m) it gives

    1/|b_i| ≳ d²R²/q + q^w ≥ (dR)^(2−x)

up to a constant, where b_i is the witness discrepancy before normalization. Split at q=(dR)^x and use xw=2−x. A direct group costs at least d²R². Mixing these witnesses gives distance O(m(dR)^x/d⁴). Hence γ₀ is the crossover for this implementation with bounded total shared width. The argument does not exclude other designs, including ones with overlapping shared sites among themselves or other matrix factorizations.

## 4. A separate improvement for arbitrary smooth inputs

The same weighting idea improves the [general transfer](DEGREE_SURPLUS.md) by a factor R even without Walsh structure. For m≥C L²,

    P(d,m) ≳ B_{2d} / (R³ L^10).

Use the original disjoint grid and its dyadic extraction up to cutoff comparable to m/L². Write K=1/(ρd) for the starting smooth margin ρ≥B_{2d}/2. Keep the earlier coarse radii but replace each fine radius by c sin(θ_i)/(d L²), exactly as in [weighted bands §1](WEIGHTED_BANDS.md#1-radii-and-groups). No change to the interpolation norm O(L²) is required. Take separating weights comparable to t⁻² in the dyadic groups above. Their sum is O(m), and the same signing and oblique projection work because order m indices have bounded t.

For a unit projected correction at i the original coarse terms cost O(K R² L⁵), and the single residual term now costs O(K R⁴ L^10/t²). Since t≤R the latter bound covers both. Set δ=c/(K R⁴ L^10) and use discrepancy −δ/λ_i. As before all masses are small and the neutral gain dominates the others up to constants. The score bound δ/O(m) gives the claim. This estimate yields decay exponent at most β+3(1−γ) for fixed 0<γ≤1. It can help near γ=1 if a better unrestricted construction is found.

## Verification and literature

[Lean](../Neo/ShiftedGrid.lean) checks scalar absorption, the shifted average estimate and the exponent comparison. The [numerical tests](../experiments/shifted_grid.py) form both interpolation matrices and integrate their Chebyshev expansions twice. They test 817 deletion witnesses in four dimensions, including overlapping supports, the two matrix residuals, positivity, means, separation and retained coordinates before normalization. These finite examples use synthetic shared matrices and discrete Fejér approximations. They test the interpolation and realization separately from the [Walsh schedules](../experiments/walsh_graph.py). Neither the floating-point tests nor the scalar lemmas certify the full analytic proof.

[Bruni Bruno and Erb](https://arxiv.org/abs/2309.00328) examine function averages on segments and interpolation conditioning. [Bruni Bruno, Dell'Accio, Erb and Nudo](https://arxiv.org/abs/2407.16825) study mock-Chebyshev segments and their stability. The relevant comparison here is simultaneous interpolation of triangularly weighted averages with fine and wide supports overlapping, degree close to the number of fine sites and a sup norm bound on a linear right inverse. The comparison is preliminary. No priority claim is made.
