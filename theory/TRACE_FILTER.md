# A logarithmic improvement for arbitrary smooth designs

Let W_d be the [identity decomposition cost](FACTORIZATION.md) and B_d the [smooth deletion margin](SMOOTH.md), with the same curvature and range conventions. For d≥3,

    W_d ≳ d^(3/2) (log d)^(1/4),
    B_d ≲ d^(−5/2) (log d)^(−1/4).

In particular no fixed positive multiple of d^(−5/2) is attainable for arbitrarily large d. These results allow arbitrary signs, independent atom normalizations, non-symmetric partial sums and unrestricted depth. They leave open β=5/2, since logarithmic losses disappear on the exponent scale.

The idea is to test the identity against a polynomial in a weighted sum of coefficient outer products. It suppresses the contribution of every middle block while retaining most of the trace. The small entrywise error can pay for a polynomial of logarithmic degree. The usual comparison B_d ≲ (log d)³/(d W_d) would lose this gain. We apply the test directly to the dyadic blocks instead.

## A finite trace inequality

Write in dimension n

    I = E + Σ_j U_j V_j + F,    ‖E‖max ≤ f,    rank F ≤ l,

with U_j having N_j columns and entries bounded by one in absolute value. Let a_j be the maximum absolute column sum of V_j, omitting zero blocks. Put N=Σ N_j. For any positive h_j with sum at most one and k a nonnegative integer power of three,

    n−2N−l ≤ nf (7^((k−1)/2) + √l) + (n/k) Σ_j a_j √(N_j/h_j).     (1)

### Constructing the test

For each nonzero row vᵀ of V_j put b_v=‖v‖₁, counting repetitions. Use

    M_j = (1/a_j) Σ_{v in j} vvᵀ/b_v,       M=Σ h_j M_j.

Each M_j is positive semidefinite of rank at most N_j. The absolute sum in column i is bounded by Σ |v_i|/a_j≤1. Thus M has induced 1-norm at most one, spectrum in [0,1] and rank at most N.

Set H₁(x)=1 and H_{3k}(x)=3H_k(x)−4xH_k(x)³. For 0≤x≤1,

    H_k(0)=k,     |H_k(x)|≤k,     x H_k(x)²≤1.

Indeed y=x H_k(x)² is replaced by y(3−4y)², whose complement is (1−y)(1−4y)². The multiplier 3−4y has absolute value at most three. The sum of absolute polynomial coefficients is at most 7^((k−1)/2), by induction using 3B+4B³≤7B³ for B≥1.

Consequently R=H_k(M)/k is a symmetric Euclidean contraction, equals the identity on ker M, satisfies RMR ≤ I/k² in positive semidefinite order, and has induced 1-norm at most 7^((k−1)/2). Let Q project orthogonally onto the row space of F R. Use T=R(I−Q). This order makes F T=0 even for nonsymmetric F. The trace of R is at least n−2N, and |tr(RQ)|≤l. Moreover the entrywise absolute sum of RQ is at most n‖RQ‖F≤n√l. This proves the left side and the error term of (1) by taking the trace after right multiplication by T.

### Paying for the middle blocks

The important point is that R M_j R is positive semidefinite with rank at most N_j and operator norm at most 1/(h_j k²), since h_j M_j ≤ M. No commutation with M_j is required. Hence

    Σ_{v in j} ‖Tᵀ v‖₂²/b_v ≤ a_j tr(R M_j R) ≤ a_j N_j/(h_j k²).

Each column u of U_j has norm at most √n and Σ b_v≤n a_j. Cauchy–Schwarz now gives

    |tr(U_j V_j T)| ≤ √n Σ ‖Tᵀ v‖₂ ≤ (n/k) a_j √(N_j/h_j).

Summing proves (1). Keeping the individual ranks in this step is responsible for the fourth root in the final bound.

## Applying the inequality

It suffices to work for large n. In both applications below use a budget Z≥n^(3/2), set f=C Z/n² with a sufficiently large fixed C≥1 and set m=1/(256 f²). If Z≥n^(3/2) log n the desired bound on Z already holds. Otherwise f≤C log(n)/√n, m≤n/256 and m tends to infinity. Choose k the largest power of three at most log(n)/(4 log 7). Then k ≍ log n and f 7^((k−1)/2)≤1/8 eventually. We arrange

    N≤n/8,     l≤m,     Σ a_j √(N_j/h_j) ≲ Z/m^(3/2).             (2)

Since f√m=1/16, (1) then implies

    log n ≲ Z/m^(3/2) ≲ Z⁴/n⁶.                                   (3)

### Arbitrary identity decompositions

Take n=d and Z=W for any decomposition. The [elementary rank bound and tensor powers](FACTORIZATION.md#how-much-can-a-fixed-number-of-blocks-buy) give Z≥n^(3/2). Write w_j=(N_j² a_j/Z)^(1/3), x_j=N_j/w_j, so Σ w_j=1 and a_j=Z w_j/x_j². Put blocks with x_j>n/8 in E, those with x_j<m in F, and keep the rest. The first sum has maximum entry ≤64 Z/n². The total widths in the last two classes are at most m and n/8 respectively. Taking h_j=w_j on the middle blocks gives

    Σ a_j √(N_j/h_j) = Z Σ w_j/x_j^(3/2) ≤ Z/m^(3/2).

This proves (2) and the lower bound on W_d.

### Smooth witnesses without a logarithmic transfer loss

For a witness of distance ρ>0 in dimension d, put n=⌈d/2⌉. The [direct dyadic extraction](FACTORIZATION.md#extracting-matrices-from-arbitrary-witnesses) gives I_n with one initial width-one block, one per width 1,2,4,…,D/2 for D the smallest power of two ≥d, and one final width-n block. Every N_j² a_j ≤ Z=C₀/(ρ d). Take C₀ large enough that Z≥n^(3/2) by the [elementary smooth projection bound](SMOOTH.md#upper-bound-from-a-low-dimensional-approximation).

Put widths >n/32 in E and widths <m/4 in F. The error is O(Z/n²) by geometric summation, and the small widths total at most m. The remaining widths are distinct powers of two for large n and total at most n/8. Take h_j=m/(8N_j), so Σ h_j≤1. Then

    Σ a_j √(N_j/h_j) ≤ √(8/m) Z Σ 1/N_j ≲ Z/m^(3/2).

This gives (2). Substituting Z in (3) and taking the supremum proves the claimed smooth bound, which also applies to every polynomial surplus.

## Other powers of the width

The same proof gives a family of bounds. For each fixed α≥1/2 define

    W(α) = (Σ (N_j^α a_j)^(1/(α+1)))^(α+1).

Every identity decomposition in dimension n satisfies

    W(α) ≳_α n^(α−1/2) (log n)^(1/(2α)).

To avoid assuming a preliminary lower bound take Z=max(W(α),n^(α−1/2)), and w_j=(N_j^α a_j/Z)^(1/(α+1)), so Σw_j≤1. With x_j=N_j/w_j one now has a_j=Z w_j/x_j^α. We can assume Z≤n^(α−1/2) (log n)^(1/(2α)) since larger values already suffice. Use the same cutoffs with f=8^α Z/n^α, m=1/(256 f²). The small and large width estimates remain valid. The middle sum in (1) is bounded by Z m^(1/2−α) with h_j=w_j, so

    log n ≲_α Z f^(2α−1) ≲_α (Z/n^(α−1/2))^(2α).

This forces Z>n^(α−1/2) eventually, proving the assertion. At α=1/2 the middle sum is at most Z independently of m.

For the smooth-witness analogue, assume all generators obey a uniform piecewise linear interpolation error ≤C N^(−α) on the N-cell dyadic meshes, with α>1/2. Keep the range normalization. The same dyadic extraction gives N_j^α a_j ≲ 1/(ρ d), since the midpoint discrepancies and final errors are precisely the quantities used in that proof. Take Z=max(C₀/(ρ d),n^(α−1/2)), f=C_α Z/n^α and the smooth cutoffs above. For middle widths use h_j proportional to (m/N_j)^(α−1/2) with a small fixed multiplier, so the weights sum to at most one by a geometric series. The middle sum is O_α(Z m^(1/2−α)) by another geometric series. Hence

    ρ ≲ n^(−α−1/2) (log n)^(−1/(2α)).

For example, a uniform Hölder bound on the first derivative with exponent θ in (0,1] gives α=1+θ by subtracting the affine tangent on each cell. The endpoint α=1/2 of the matrix result is excluded from this dyadic argument because the geometric series no longer converges.

The [spectral window test](FILTER_WINDOW.md) gives a power improvement under a gap condition and shows that the uniform polynomial estimate below is sharp in order.

## Scope and checks

The filter is a multiple-angle polynomial, since √x H_k(x)=sin(k arcsin √x). The recurrence above suffices for the proof. The remaining loss in this method comes from the exponential estimate on its coefficient sum. A power gain would require additional control or a different test. For comparison, [Alon’s perturbed identity theorem](https://web.stanford.edu/class/cs114/readings/JL-Alon.pdf) tests the rank of a matrix with small off-diagonal entries. At error comparable to n^(−1/2) its rank scale is linear in n. Here (1) also tests how the approximation splits among blocks of different coefficient masses. A preliminary search on widths of diagonal operators and perturbed identities did not resolve priority.

[Lean](../Neo/TraceFilter.lean) checks the energy invariant, amplitude, coefficient growth step and scalar trace comparison. [Exact tests](../experiments/trace_filter.py) use rational signed matrices and nonsymmetric low-rank tails. They check the algebra of the test at finite sizes, where the resulting bound may be vacuous. The spectral, asymptotic and smooth extraction steps are paper proofs.
