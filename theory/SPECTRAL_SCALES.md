# A necessary range of coefficient eigenvalues

Take the [weighted coefficient matrix M](FILTER_WINDOW.md#finite-version) associated with a matrix decomposition or the dyadic extraction from a smooth deletion witness. In dimension n write g=Z/n^(3/2) for the normalized budget. In the matrix application Z=W. In the smooth application n=⌈d/2⌉ and Z=C₀/(ρd) for distance ρ. Use the middle blocks and weights from the [trace filter](TRACE_FILTER.md#applying-the-inequality).

**Results.** With G=C g⁴ for a sufficiently large fixed C, consider only eigenvalues of M above G^(−2).

* If they take at most r distinct values, then g ≳_r n^(1/(16r+2)). At r=1 this gives matrix cost at least a constant times n^(14/9). The hypothesis allows an arbitrary number of eigenvalues below the cutoff.
* If they lie in at most r intervals of the form [u/2,u], for fixed r≥1, then g ≥ exp(c_r (log n)^(1/(r+1))) for large n.
* At the current lower order g=O((log n)^(1/4)), the spectrum must meet **every** interval (a,Da) with G^(−2)≤a and Da≤1/2, for some fixed D>1 depending on the implied constant. Already below 1/log n this forces Ω(log log n) disjoint intervals, each with n^(1−o(1)) eigenvalues.

The last assertion strengthens the [single spectral window](FILTER_WINDOW.md). The window near 1/log² n by itself cannot account for all the required directions. These are necessary conditions. No claim is made that a design of this order exists.

## Allow large polynomial values inside a tested interval

Use the finite decomposition I=E+Σ U_j V_j+F, the matrices M_j, M=Σ h_j M_j and S=Σ a_j √(N_j/h_j) of the [previous test](FILTER_WINDOW.md#finite-version). Suppose

    ‖E‖max ≤ f,    rank F ≤ l ≤ n/256,    f√l ≤ 1/16,
    N=Σ N_j ≤ n/8,    G ≥ max(2,8S).

Write B(p) for the sum of absolute coefficients of a real polynomial. Let p(0)=1, f B(p)≤1/8. On all eigenvalues x outside a set J⊂(0,1] require

    |p(x)| ≤ 1,       √x |p(x)| ≤ 1/G.

On J require only |p(x)|≤A for some A≥1. Then the count r_J with multiplicities satisfies

    f A √r_J > 1/4.                                               (1)

**Proof.** Write P for the spectral projector of J and R=p(M). The contraction R₀=R(I−P) equals the identity on ker M. Let Q project onto the row space of F R₀ and put T=R₀(I−Q). Then F T=0 and tr T≥n−2N−l. As in the [middle trace estimate](TRACE_FILTER.md#paying-for-the-middle-blocks), Tᵀ M T≤I/G² implies that the middle blocks contribute at most nS/G≤n/8. For the error use

    T=R−RP−R₀Q,    |tr(E T)| ≤ nf (B(p)+A√r_J+√l).

Here M has induced 1-norm at most one, while the Frobenius norms of RP and R₀Q are bounded by A√r_J and √l. Comparing the estimates gives (1), even if the trace lower bound is weakened by r_J≤N. In particular a polynomial satisfying both response bounds on the entire spectrum is impossible with this coefficient budget.

In the two applications take f=C₁ g/√n and G=C g⁴, using S=O(g⁴) from the [budget estimates](TRACE_FILTER.md#applying-the-inequality). We can assume g≤n^(1/4) throughout, since larger g already gives the first two bounds and is excluded in the third.

### Which eigenvalues carry the error?

The proof gives a signed test. Since tr T is large and positive and T=R−RP−R₀Q, the inequalities actually require

    −tr(E RP) > n/4.

Take an orthonormal eigenbasis v_i on J, with eigenvalues λ_i. Even for nonsymmetric E this implies

    Σ_{λ_i in J} |v_iᵀ E v_i|² > n²/(16 A² r_J).

Indeed expand the signed trace and use Cauchy–Schwarz. Thus simply appending eigenvalues with no diagonal interaction with E cannot pass the test. For any disjoint tested intervals with corresponding amplitude bounds A_j, summing over one fixed orthonormal eigenbasis gives

    Σ_j 1/(A_j² r_j) < 16 f²,                                   (1a)

since the total squared diagonal in any orthonormal basis is at most the squared Frobenius norm of E. This joint restriction is stronger than applying the count separately. Moreover, if each interval has |v_iᵀ E v_i|≤ε_j on every eigenvector of a chosen orthonormal eigenbasis, then r_j ε_j A_j>n/4.

## Few spectral values or clusters

For r distinct values λ_i>G^(−2), take

    p(x)=∏ (1−x/λ_i).

It vanishes on these values and lies in [0,1] on [0,G^(−2)]. Since J may be empty, (1) forces

    1/8 < f B(p) ≤ f (1+G²)^r.

This gives the first result. More precisely, the product of 1+1/λ_i over the distinct values must exceed 1/(8f). For g=n^o(1) at least Ω(log n/log(2g)) distinct values are needed.

Now order r covering intervals [u_i/2,u_i] by increasing upper endpoint, discarding those below the cutoff. Start with p₀=1. For each interval set

    k_i=⌈log₂(G B(p_{i−1}))⌉,    p_i(x)=p_{i−1}(x)(1−x/u_i)^k_i.

On that interval intersected with [0,1] the response is at most 1/G in absolute value. Later factors have absolute value ≤1 there. All factors are in [0,1] below the cutoff. Since 1/u_i≤G²,

    log B(p_i) ≤ log B(p_{i−1}) + k_i log(1+G²).

Induction gives log B(p_r)=O_r((log G)^(r+1)). But (1) with J empty forces log B(p_r)≥(log n)/4−O(1), proving the claim. This bound is for fixed r. The next argument controls the growing number of bands.

## Testing an arbitrary interval

Suppose G^(−2)≤a, 4a≤b≤1/2 and write D=b/a. There are absolute constants C₂,C₃ such that if

    log(1/(8f)) ≥ C₂ G log(D)/√D,                               (2)

then

    # {eigenvalues in (a,b)} > exp(−C₃ G √a log D)/(16 f²).    (3)

To prove it we make a polynomial that can be large inside the interval. Use H_j from the [triple-angle construction](TRACE_FILTER.md#constructing-the-test), so √x H_j(x)=sin(j arcsin √x) for powers of three j. Let L be the largest power of three ≤1/√b, and k the smallest power of three ≥4G√a. Set

    y(x)=x H_L(x)²,       δ=4 L² a,       A=(7/δ)^k.

On [0,1] we have 0≤y≤1 and 4/(9D)≤δ≤1. On [0,a] we have L²x/4≤y≤δ. Indeed L arcsin √x≤2L√x≤1 and sin t≥t/2 on [0,1]. Hence the polynomial H_k(y/δ)/k has magnitude at most one on [0,a] and there

    √x |H_k(y/δ)/k| ≤ 2√δ/(L k) = 4√a/k ≤ 1/G.

Its magnitude on the entire unit interval is at most A by the coefficient bound on H_k and y≤1. Rescaling through y keeps log A of order at most G√a log D, independent of the absolute location except for the factor G√a.

Multiply this polynomial by H_L(x)/L and by the shifted Chebyshev ratio

    C_j((1+b−2x)/(1−b)) / C_j((1+b)/(1−b)),
    j=⌈log(6G√b A)/(2√b)⌉.

Both multipliers equal one at zero and have magnitude at most one on [0,1]. On [b,1] the first has magnitude at most 3√b/√x and the second at most 2 exp(−2j√b) by the [Chebyshev estimate](FILTER_WINDOW.md#polynomial). The product p of all three factors therefore has magnitude ≤1/(G√x)≤1 there. This verifies the response hypotheses with J=(a,b).

Finally B(y)≤7^L, so B(p)≤7^(L(k+1)) A 11^j. Since G√a≥1 and k<12G√a,

    log B(p) ≲ Lk + log A + (log(6G√b)+log A)/√b
             ≲ G log D / √D.

This proves (3) from (1) and (2).

At the lower order in the statement, G=Θ(log n) by the [universal logarithmic bound](TRACE_FILTER.md). Choose D sufficiently large and fixed so (2) holds. Each interval in the third result then contains eigenvalues. Taking successive lower endpoints D^i/G² up to 1/(D log n) yields Ω(log log n) disjoint open intervals. In each, G√a=O(√log n), so (3) gives at least n exp(−O(√log n)) eigenvalues. This is compatible with total rank O(n), since the guaranteed count decreases with the scale.

[Varying the coefficient weights](WEIGHT_SWEEP.md) proves W ≳ n^(3/2) (log n)^(1/4) (log log n)^(1/8) for all independently scaled Gram chains, and a necessary negative spectrum condition in the unrestricted case.

## Limits and checks

If a single polynomial only has a uniform spectral estimate, the [coefficient barrier](FILTER_WINDOW.md#sharp-limit-of-the-uniform-polynomial-estimate) applies. The present estimates use the freedom to grow inside a gap and pay for that growth through (1). An unconditional power improvement remains open.

[Exact arithmetic](../experiments/spectral_scales.py) constructs three interval tests and one cluster test and evaluates their actual rational coefficients. [Lean](../Neo/SpectralScales.lean) checks the trace contradiction, square-root count comparison and endpoint response arithmetic. The matrix proof, filter construction and limiting estimates are paper arguments. Spectral filtering with Chebyshev polynomials is established in numerical linear algebra. For example, [Pieper et al.](https://arxiv.org/abs/1510.04895) use polynomials approximating spectral windows to compute interior eigenvalues. Here the specific question is how the monomial coefficient budget and the error matrix constrain the number of eigenvalues in each interval. A preliminary literature check leaves priority of those bounds unresolved.
