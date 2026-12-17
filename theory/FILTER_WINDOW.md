# Which spectra could approach the smooth lower exponent?

Write Z for the [matrix cost](FACTORIZATION.md) of a decomposition in dimension n, or the dyadic budget C₀/(ρd) extracted from a smooth deletion witness of distance ρ in dimension d, with n=⌈d/2⌉. Put g=Z/n^(3/2)≥1. The [polynomial trace test](TRACE_FILTER.md) proved g≳(log n)^(1/4).

**Result.** If g=n^o(1), a weighted matrix of the middle coefficient rows must have Ω(n/g²) eigenvalues in

    (c/g⁸, C (log(2+g⁴/log n) / log n)²).

Both ends tend to zero. The count excludes the kernel and arbitrarily small positive eigenvalues. In particular, at the order g=O((log n)^(1/4)) the required count is Ω(n/√log n) at scale Θ(1/log² n).

A fixed gap above zero for this matrix, even allowing a small number of exceptions, forces a **power** increase in g. This is a conditional result. We have no proof of a gap for general decompositions. We also show below that changing the polynomial alone cannot yield a power via the uniform coefficient estimate of the previous test.

## Finite version

Use the notation of the [finite trace inequality](TRACE_FILTER.md#a-finite-trace-inequality),

    I = E + Σ U_j V_j + F,   ‖E‖max ≤ f,   rank F ≤ l,
    M = Σ h_j M_j,    M_j = (1/a_j) Σ_{v in j} vvᵀ/‖v‖₁.

Here v runs over nonzero coefficient rows transposed, a_j is the maximum absolute column sum of V_j and the positive weights have sum ≤1. Write N=Σ N_j for total middle width and S=Σ a_j √(N_j/h_j). Suppose

    N ≤ n/8,   l ≤ m ≤ n/256,   f√m ≤ 1/16,
    f 32^k ≤ 1/8,     G ≥ 8 S,     G ≥ k,

where k is a power of three. For 0<b≤1/2 with

    2 G exp(−2k√b) ≤ k,

**more than m** eigenvalues of M lie strictly between G^(−2) and b. All counts include multiplicities. The statement allows real m. Thus even if the proposed interval is empty the test has content, since then the hypotheses are inconsistent.

### Polynomial

Take H_k from the previous test. Let C_k be the first-kind Chebyshev polynomial given by C₀=1, C₁=x, C_{j+1}=2xC_j−C_{j−1}. Define

    p(x) = (H_k(x)/k) C_k((1+b−2x)/(1−b)) / C_k((1+b)/(1−b)).

The recurrence gives C_k(cos θ)=cos(kθ) and C_k((q+q⁻¹)/2)=(q^k+q^(−k))/2. The latter is increasing for q≥1. Taking q=(1+√b)/(1−√b) bounds the denominator below by exp(2k√b)/2, since log q≥2√b by integration. The shifted argument maps [b,1] onto [−1,1]. Consequently p(0)=1, |p|≤1 on [0,1], and

    √x |p(x)| ≤ 1/G     for x in [0,1] outside (G^(−2), b).

For x≤G^(−2) use |p|≤1. For x≥b use √x |H_k(x)|≤1 and the denominator estimate. The shift has absolute coefficient sum ≤5. The Chebyshev recurrence gives an absolute coefficient sum ≤11^k after substitution. With the earlier factor 7^((k−1)/2), the product has absolute coefficient sum ≤32^k.

### Removing the spectral exceptions

Suppose the interval contains r≤m eigenvalues. Let R=p(M), and project by Q onto the **sum** of their eigenspaces and the row space of F R. Then rank Q≤l+r and T=R(I−Q) satisfies F T=0. As in the [trace proof](TRACE_FILTER.md),

    tr T ≥ n−2N−l−r,     |tr(E T)| ≤ nf(32^k+√(l+r)) ≤ n/4.

The range of I−Q is orthogonal to the exceptional eigenvectors. Thus Tᵀ M T ≤ I/G², even though Q need not commute with R. Each Tᵀ M_j T has rank ≤N_j and operator norm ≤1/(h_j G²). The same weighted Cauchy–Schwarz argument now bounds the total absolute middle trace by nS/G≤n/8. This contradicts the trace lower bound. Simply projecting away the exceptional eigenvectors after eliminating F could spoil the exact cancellation.

### The exceptional subspace must be spread across coordinates

Let P be the spectral projector of the interval and write Q=P+Q₀, where Q₀ is an orthogonal projector of rank ≤l. This decomposition works for arbitrary r. Denote the sum of absolute matrix entries by |·|₁. From T=R−RP−RQ₀ we get the stronger statement

    r + f |RP|₁ ≥ n/3.                                         (2)

Indeed |tr(E T)|≤nf(32^k+√l)+f |RP|₁, the middle trace is still ≤n/8 and the trace lower bound is unchanged. Subtracting the budgets from n gives at least n(1−1/4−1/256−1/8−1/8−1/16)>n/3.

Since r≤N≤n/8, this implies f |RP|₁≥n/5. If f>0 and v_i are any orthonormal eigenvectors spanning the window, then

    Σ_i |p(λ_i)| ‖v_i‖₁² ≥ n/(5f).

In particular the subspace cannot be supported on fewer than n/(5 f √r) coordinates, by applying Cauchy–Schwarz on the support square to RP with Frobenius norm at most √r. More robustly, if J is a coordinate set of size ≤n/(10 f √r), the entries outside J×J have absolute sum ≥n/(10f). Their squared sum is at least 1/(100 f²). By symmetry this gives

    Σ_i |p(λ_i)|² ‖(v_i)_{Jᶜ}‖₂² ≥ 1/(200 f²).

When r=O(m) and m=1/(256 f²), even after deleting a sufficiently small fixed fraction of coordinates a positive fraction of the spectral energy must remain. The estimate concerns the aggregate subspace and allows individual localized eigenvectors.

## Consequences for the two budgets

Use the respective cutoffs and weights of the [two applications](TRACE_FILTER.md#applying-the-inequality), with f=C g/√n for a sufficiently large fixed C≥1 and m=1/(256 f²). The bounds there give S≤C₁ g⁴. For example the matrix weights are w_j=(N_j² a_j/Z)^(1/3) on the retained blocks. The statement also works for any replacement weights satisfying the same bound on S.

Assume g≤n^(1/4), since larger g already gives a power. Take k the largest power of three ≤log n/(8 log 32). Then f 32^k≤1/8 for large n. By the [logarithmic lower bound](TRACE_FILTER.md), a fixed C₂ suffices to make G=C₂ g⁴≥max(k,8S). Set

    b = (log(2G/k)/(2k))².

For g=n^o(1) this is eventually ≤1/2. Substitution proves the stated count. In particular adding negligible coefficient rows that create eigenvalues below G^(−2) cannot by itself meet the test.

**Quantitative gap corollary.** Fix 0<δ≤1/2. If at most m eigenvalues belong to (0,δ), then

    g ≳ n^(√δ/(48 log 32)).

Indeed the finite test at b=δ must fail its exponential condition. Hence G>(k/2) exp(2k√δ), and k>log n/(24 log 32). This applies even if the formula for b above would exceed 1/2. For smooth witnesses with this property the distance is O(d^(−5/2−√δ/(48 log 32))). The gap refers to M, which depends on the factorization and weights. It is distinct from the [earlier gap test](ROW_CONCENTRATION.md) on a positive Gram remainder.

## Calibration on an actual decomposition

The [two-scale frame](TWO_SCALE.md#the-coding-step) realizes the lower spectral and multiplicity scales simultaneously in a polynomial regime. Take t a power of two, q=t², u=q², n=t u. Use t complete bases to form the n×u sign matrix V, so VᵀV=nI. The identity splits into VVᵀ/u and E=I−VVᵀ/u with ‖E‖max=1/q. Their block costs are u² and n²/q=u². Hence W=8u² and g=8√t.

The coarse block has right factor Vᵀ/u and weight 1/2. For large t it is the only middle block. Each coefficient row has absolute sum n/u, and M=P/(2u) for P=VVᵀ/n. Thus the positive eigenvalue is Θ(g^(−8)) with multiplicity u=Θ(n/g²). Also |P|₁/n=(1+(t−1)q)/t, so ‖E‖max |P|₁ is of order n. This last identity follows by counting the entries between different bases in each row. These examples have g=8 n^(1/10). They do not settle sharpness in the subpower regime or require the exponential condition of the finite test.

## Sharp limit of the uniform polynomial estimate

For any real polynomial p with p(0)=1, write B for its absolute coefficient sum and η=max_{0≤x≤1} √x |p(x)|. Then

    η ≳ 1 / log(2B).

To prove this, truncate p after degree L=⌈4 log₂(2B)⌉, calling the result P. On [0,1/4] the discarded tail has magnitude ≤B 4^(−L−1). The odd polynomial A(t)=t P(t²/4) has degree at most j=2L+1, derivative one at zero, and maximum absolute value ≤2η+B 4^(−L−1) on [−1,1].

For clarity the needed derivative bound follows by alternation. The polynomial C_j(t)/C'_j(0) has derivative one at zero and alternates between ±1/j at the j+1 extrema, since j is odd. If A had norm below 1/j, the difference would have at least one zero in each of the j intervening intervals. In the central interval the zero at zero has multiplicity at least three by oddness and matching derivatives. This exceeds the degree. Hence 1/j≤2η+B 4^(−L−1). The tail is ≤1/(2j), since B≤2^(L/4) and L≥4. This gives η≥1/(4j).

The original H_k/k attains the logarithmic order for an allowed coefficient budget B by choosing k comparable to log B. Thus controlling the error solely through f B and using a uniform η on the full spectral interval cannot supply a power gain for polynomially bounded B. This limitation leaves open sharper estimates for actual matrix norms, spectrum-dependent tests and different trace witnesses.

The [multiple scale test](SPECTRAL_SCALES.md) shows that near the logarithmic lower order, the spectrum must also populate a growing number of intervals above this window.

## Verification

[Lean](../Neo/FilterWindow.lean) checks the shift, growth step, normalization identity, trace contradiction and final scalar truncation implication. [Tests](../experiments/filter_window.py) check 1,572 exact rational responses and three numerical examples with noncommuting projections, plus two exact character frames. The counts, polynomial alternation and asymptotic statements are paper arguments. Priority has not been established.
