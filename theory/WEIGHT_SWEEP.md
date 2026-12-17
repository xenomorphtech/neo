# Varying the coefficient weights forces negative spectrum

Let W be the [identity decomposition cost](FACTORIZATION.md) in dimension n. For every [Gram chain with independent atom scaling](SUFFIX_LIFT.md),

    W ≳ n^(3/2) (log n)^(1/4) (log log n)^(1/8).                (1)

This holds at arbitrary depth, with unrestricted width changes and arbitrary real Gram states. It applies also to the ordered positive remainder cost J₊ by [the lift](SUFFIX_LIFT.md#a-variational-description). It improves the [general logarithmic bound](TRACE_FILTER.md) for this class. The stronger [power bound for common scaling](GRAM_STABILITY.md) uses different assumptions.

For unrestricted matrix decompositions and smooth witnesses we obtain a necessary condition. At the order allowed by the earlier logarithmic bound, the symmetric part of the remainder after the wide blocks must have negative eigenvalues of magnitude at least c log log n with **total absolute value Ω(n)**. The cutoffs are specified below. Thus merely allowing a few negligible negative directions cannot recover that order. We do not know whether the order is attainable or whether allowing indefinite remainders improves the optimal exponent.

## 1. A positive trace required at every choice of weights

Consider I=E+Σ U_i V_i+F as in the [polynomial trace test](TRACE_FILTER.md#a-finite-trace-inequality), with ‖E‖max≤f, rank F≤l≤n/256 and f√l≤1/16. The coefficient matrices and weights are

    M_i = (1/a_i) Σ_v vvᵀ/‖v‖₁,      M=Σ h_i M_i,
    S=Σ a_i √(N_i/h_i),              G≥max(2,8S).

Here v runs over nonzero rows of V_i transposed, a_i is its maximum absolute column sum, N_i is its row count, the entries of U_i are bounded by one and the positive h_i sum to at most one. We require only rank M≤n/8. This condition on the joint span of the coefficient rows replaces the earlier sufficient bound on total width. In the trace proof it is rank M that determines the dimension of ker M. The individual bounds rank M_i≤N_i remain valid.

Take a power of three k with

    f (1+G²) 7^(2k) ≤ 1/8.

Set h(x)=H_k(x)/k from the [triple-angle construction](TRACE_FILTER.md#constructing-the-test), and put

    p(x)=(1−G²x) h(x)^4,       Φ(x)=k²x h(x)^4,
    A=I−(E+Eᵀ)/2,              Y=(I−A)₊.

Positive parts replace negative eigenvalues by zero. The absolute coefficient sum of p is at most (1+G²) 7^(2k). Below and including G^(−2) one has |p|≤1 and √x |p|≤1/G. Above this cutoff p≤0. Therefore the [signed exceptional trace inequality](SPECTRAL_SCALES.md#which-eigenvalues-carry-the-error) on J=(G^(−2),1] gives

    n/4 < −tr(E p(M) P_J) ≤ (G²/k²) tr(Y Φ(M)).                (2)

Indeed −p(M) P_J is positive semidefinite and dominated by (G²/k²) Φ(M). The skew part of E contributes zero. The signed inequality follows by deleting J from p(M), then projecting off the row space of F times the resulting contraction. The proof works for rank M≤n/8 as noted above. Neither A nor Y depends on the weights.

## 2. Summing the tests

Suppose M(t)=C+tD for positive semidefinite C,D with rank C≤r, and the hypotheses of (2) hold with the same k,G for t=2^(−j), 1≤j≤L. Write K_r(Y) for the sum of the largest r eigenvalues of Y, using floor(r) for noninteger r. Then

    n L k²/(24 G²) < tr Y + L K_r(Y).                          (3)

To see this, 0≤Φ(x)≤1 and, with u=k²x,

    Φ(x) ≤ 6 [1/(1+u) − 1/(1+2u)].

Indeed h²≤1 and uh²≤1 give (1+u)(1+2u)h⁴≤6. Put R(t)=(I+k² M(t))⁻¹. Functional calculus yields

    Φ(M(t)) ≤ 6 [ R(t) − R(2t) + P(t) ],
    P(t)=R(2t)−(I+2k² M(t))⁻¹.

The two matrices being inverted in P(t) differ by k² C. Inversion reverses positive definite order, and the difference-of-inverses identity bounds rank P(t) by r. Hence 0≤P(t)≤I and tr(Y P(t))≤K_r(Y), by expanding in an eigenbasis of Y. The differences R(t)−R(2t) telescope with sum bounded above by I. This proves (3) from (2). Commutation of C and D is unnecessary.

If A is positive semidefinite, Y≤I. For Lr≤n, (3) implies G²> L k²/48.

More generally let A₋=(−A)₊. From Y≤I+A₋ and 0≤Φ≤I, splitting A₋ at any threshold H>0 gives

    n L k²/(4 G²) < 6(1+H)(n+Lr) + L Σ_{λ(A)<−H} |λ(A)|.    (4)

Here the bounded part uses the telescoping estimate with Y replaced by I, and the high part uses Φ≤I at each individual weight.

## 3. The width split

Write Z for the cost W, or the direct smooth budget C₀/(ρd) in dimension n=⌈d/2⌉ for a witness of distance ρ. Set

    g=Z/n^(3/2),   f=C₁ g/√n,    m=1/(256 f²),    r=n/g,
    L=⌊log₂ g⌋,    G=C₂ g⁴.

Take sufficiently large fixed constants. The [general bound](TRACE_FILTER.md) gives g≳(log n)^(1/4). We may assume g≤log n since larger g already satisfies (1). Thus L grows, Lr≤n for large n, and we can take k comparable to log n, for example the largest power of three ≤log n/(16 log 7). The coefficient budget in section 1 holds eventually.

### Independently scaled Gram chains

Use the chain order. The prefix E ends just before the first state of width ≤n/8. The middle starts there and ends just before the first subsequent state of width ≤m, including the zero endpoint as a state. If the first narrow state already has width ≤m, take an empty middle. F is the Gram remainder at the second cutoff. Thus I−E is positive semidefinite and rank F≤m.

Write w_i=(N_i² a_i/Z)^(1/3), x_i=N_i/w_i on nonzero blocks. Then Σ w_i=1 and a_i=Z w_i/x_i². Independent normalization makes each entry of the difference at most a_i in absolute value. As x_i≥N_i the prefix has maximum entry ≤64 Z/n². Zero differences do not affect any charge. All coefficient rows are rescaled rows of the current Gram factor. Their spans are nested before rescaling because a vector killed by the current factor is killed by the next one by the Gram difference equation. Consequently rank M≤n/8. The rows contributed by widths ≤r lie in the span of the first such state in the middle, of dimension ≤r, even if later widths increase.

For middle blocks with N_i≤r take h_i=w_i. They form C. For N_i>r take h_i=t w_i. At t=1 these latter blocks form D. Using x_i≥N_i gives

    S ≤ Z/m^(3/2) + t^(−1/2) Z/r^(3/2) ≲ g⁴,

since t≥1/g. This verifies the hypotheses with G=C₂g⁴. By (3), g⁸≳L k²≳(log log n)(log n)², proving (1).

### Unrestricted matrices and smooth witnesses

Use the [two original cutoffs](TRACE_FILTER.md#applying-the-inequality). For unrestricted matrices E consists of x_i>n/8, F of x_i<m. Use w_i on the middle x_i≤r and t w_i on larger middle x_i. The same estimate for S holds, since the total width at x_i≤r is at most r. For smooth witnesses E consists of dyadic widths >n/32 including the final error block, and F of widths <m/4. Use h_i=m/(8N_i) on middle widths ≤r/2 and multiply by t above r/2. The fixed widths sum to at most r. Geometric summation gives

    S ≲ Z/m^(3/2) + t^(−1/2) Z/(√m r) ≲ g⁴.

These decompositions have rank M≤n/8, rank F≤m and ‖E‖max≤f by the original estimates. Thus (3) and (4) apply. In particular (1) holds for Z whenever A≥0 at this one cutoff. For general g=O((log n)^(1/4)), k²/G² is bounded below by a positive constant. In (4) take H=L k²/(384 G²). Since L grows and Lr≤n, the first term on the right is eventually at most half the left side. This proves the claimed negative spectral mass at magnitude Ω(log log n). For smooth witnesses this is a condition on the extracted matrix of coefficients and losses. Convexity of the individual generators gives no positivity assumption on A here.

### Counting negative directions

In both unrestricted applications ‖A‖F≤√n+nf=O(√n g). If g=O((log n)^(1/4)), the eigenvalues below −H from (4) have total absolute value Ω(n). Cauchy–Schwarz forces at least Ω(n/g²)=Ω(n/√log n) of them. Moreover, for any B>0, the mass at absolute values above B g² is at most ‖A‖F²/(B g²)=O(n/B). Choosing a sufficiently large fixed B shows that the count and the mass already hold in the interval

    [−B g², −c log log n].

Conversely if A≥−K I, then Y≤(1+K)I. Equation (3) yields g⁸ ≳ (log n)² log log n/(1+K) in the range g≤log n. Thus the extra factor in (1) survives any uniformly bounded negative spectrum at the specified cutoff.

## General width powers

For fixed α>1/2, the [generalized matrix cost](TRACE_FILTER.md#other-powers-of-the-width)

    Z = (Σ (N_i^α a_i)^(1/(α+1)))^(α+1)

on independently scaled Gram chains satisfies

    Z ≳_α n^(α−1/2) (log n)^(1/(2α)) (log log n)^(1/(4α)).

Indeed put g=Z/n^(α−1/2), which already grows at least as (log n)^(1/(2α)) up to a constant by the general trace filter. We can assume g≤(log n)^(2/α). Take w_i=(N_i^α a_i/Z)^(1/(α+1)), so a_i=Z w_i/x_i^α. Retain the Gram cutoffs with C₁≥8^α, r=n/g, and now take L=⌊(2α−1)log₂ g⌋. Then

    S ≤ Z m^(1/2−α) + t^(−1/2) Z r^(1/2−α) ≲_α g^(2α).

Take G=C₂ g^(2α) and k as before. Equation (3) gives the assertion since Lr≤n eventually and L≳_α log log n. The sweep length degenerates at α=1/2.

The [common negative trace test](COMMON_TEST.md) strengthens the magnitude threshold to c√log n at the earlier lower order and covers all bounded replacements of the middle left factors.

## Verification and scope

[Exact rational tests](../experiments/weight_sweep.py) check the matrix envelope, the order and trace of each inverse difference, and telescoping for six pairs of noncommuting positive semidefinite matrices at five weights each. [Lean](../Neo/WeightSweep.lean) checks the scalar envelope and auxiliary comparisons. The chain, spectral and asymptotic arguments are paper proofs. The result does not establish a different limiting power exponent for the two models. Priority remains unestablished.
