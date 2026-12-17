# Low-rank approximation on sign vectors

We give a necessary condition on the **right factors themselves** in the [matrix and smooth problems](TRACE_FILTER.md). It does not require computing the spectral traces of the remainder.

Use dimension n, budget Z and g=Z/n^(3/2) as in the [common test](COMMON_TEST.md). In the matrix problem Z=W. For smooth witnesses of distance ρ in dimension d, use the [direct extraction](FACTORIZATION.md#extracting-matrices-from-arbitrary-witnesses), n=⌈d/2⌉ and Z=C₀/(ρd). Define

    f=C₁ g/√n,     m=1/(256 f²),    A=Z/m²,

with a sufficiently large fixed C₁. Thus m≍n/g² and A≍g⁵/√n. Fix B≥4. Stack the following coefficient matrices vertically into V, concatenating their bounded left factors horizontally into U.

* For an identity decomposition use m≤x_i≤Bm, where w_i=(N_i² a_i/Z)^(1/3), x_i=N_i/w_i, and a_i is the maximum absolute column sum of V_i. Keep only x_i≤n/8.
* For smooth extraction use m/4≤N_i≤Bm among the middle dyadic widths N_i≤n/32.

V has at most 2Bm rows and maximum absolute column sum at most C₀' A for an absolute C₀'. Write |H|₁ for the sum of all absolute entries and

    ‖H‖∞→₁ = max_{s in {−1,1}^n} ‖H s‖₁.

**Theorem.** Suppose g≤K(log n)^(1/4). For each fixed C>0 there are constants B and c>0 depending on K,C such that for large n every matrix H of the same size as V satisfying

    rank H ≤ m,      |H|₁ ≤ C n A

obeys

    ‖V−H‖∞→₁ ≥ c n A.                                           (1)

In particular one cannot approximate the action on all sign vectors to vanishing relative error with the specified rank and entry budget. The constant fraction is relative to the natural upper bound n A up to constants. This also applies when H is obtained by replacing the rows by their averages within at most floor(m) classes, since averaging contracts the entry sum. The theorem permits dense, signed approximants. The entry budget is an assumption on H.

**Quantitative form.** For g≤n^(1/8), 4≤B≤n^(1/8) and fixed C, there are constants c₁,c₂>0 depending on C such that at least one of

    g⁴ ≥ c₁ √B log n / log B,                                   (2)
    ‖V−H‖∞→₁ ≥ c₂ n A / (B² log B)                              (3)

holds for every admissible H at large n. Choosing a sufficiently large fixed B gives (1). For B=n^η with fixed 0<η≤1/8, approximation error o(n A/(B² log B)) would force g≳_η n^(η/8). This is conditional on a stronger accuracy requirement as B grows.

## 1. A large quadratic form on every large set

Write D=V−H. Remove columns with absolute sum in D exceeding A₀=8(C+C₀')A. At most n/8 are removed. Let I be the remaining coordinates. For each row vᵀ of D restricted to I let b_v=‖v‖₁. Omit zero rows. Form

    M₀ = (1/A₀) Σ vvᵀ/b_v.

Its induced 1-norm is at most one. Crucially, on any subset J of I we use the principal restriction of M₀ with the **same denominators** b_v. We claim that if (2) fails, then

    ‖(M₀)_{JJ}‖op > 1/B²    whenever |J|≥3n/4.                 (4)

To see this, restrict the identity to J on both axes. Keep E, the wide error from the [original cutoffs](TRACE_FILTER.md#applying-the-inequality), and add U H to the narrow tail F before restriction. The new tail has rank at most 2m and ‖E‖max≤f. The remaining middle is U D and the blocks above Bm. The middle total width is ≤n/8. Use the test matrix

    M=(M₀)_{JJ} + Σ h_i (M_i)_{JJ}

where M_i are the [normalized coefficient matrices](TRACE_FILTER.md#constructing-the-test) of the blocks above Bm. Take h_i=w_i/B² for the matrix problem and h_i=m/(8N_i B²) for the dyadic problem. Their sum is ≤1/B². Hence ‖M‖₁→₁≤2, and failure of (4) implies spectrum in [0,u], u=4/B².

Take k the largest power of three at most log n/(8 log(14/u)), using k=1 if the ratio is below one. With H_k from the [trace filter](TRACE_FILTER.md#constructing-the-test), put R=H_k(M/u)/k. Then ‖R‖op≤1, R equals the identity on ker M, RMR≤u I/k² and

    ‖R‖₁→₁ ≤ n^(1/8).

For k>1 the coefficient estimate is at most (14/u)^k by the induced norm of M and the polynomial degree ≤k. At k=1 we have R=I. In particular k≳log n/log B even when the largest available power is one.

Let Q project onto the row space of the new tail times R, and put T=R(I−Q). The tail annihilates T. The same [trace comparison](TRACE_FILTER.md#paying-for-the-middle-blocks) gives

    tr T ≥ |J|−2(n/8)−2m ≥ n/2−2m,
    |tr(E T)| ≤ nf(n^(1/8)+√(2m)) ≤ n/8

eventually. The combined middle trace in absolute value is at most

    (n√u/k) [ A₀ √(2Bm) + Σ a_i √(N_i/h_i) ].                  (5)

For D, the rank of Tᵀ(M₀)_{JJ}T is ≤2Bm, its operator norm is ≤u/k² and Σ b_v≤n A₀. Thus the weighted Cauchy–Schwarz proof works even though b_v can exceed the restricted row mass. For the other terms the same argument uses the original row masses and weights h_i.

The sum in brackets excluding the D term is bounded by B Z/(Bm)^(3/2) in the matrix problem. In the dyadic problem it is O(B Z/(√m Bm)) by summing 1/N_i. The entire bracket is O_C(√B g⁴). If (2) fails with c₁ sufficiently small, (5) is at most n/8, contradicting the trace lower bound. This proves (4).

## 2. A sign vector from a large quadratic form

Here is the rounding argument, including the loss for dispersal over different coordinate sizes. Write λ=1/B² and take J as in (4). Choose a real unit vector x supported on J with xᵀ M₀ x>λ. Split the nonzero coordinates into bands

    S_j={i : 2^(−j−1)<|x_i|≤2^(−j)},    j≥0,

and write x_j for x restricted to S_j and extended by zero. Let h=⌈log₂(8/λ)⌉. Pairs of bands with index difference greater than h contribute at most 2·2^(−h) in absolute value. Indeed the smaller coordinate is at most 2^(−h) times the larger, and M₀ has absolute column sums ≤1. For the remaining ordered pairs use

    2 |x_iᵀ M₀ x_j| ≤ x_iᵀ M₀ x_i + x_jᵀ M₀ x_j

by positivity. Hence some nonempty band S has restricted vector y satisfying

    yᵀ M₀ y ≥ λ ‖y‖₂² / (2(2h+1)).

Scale y within that band so its coordinates there have magnitudes in (1/2,1]. For a row v let b_v(S)=Σ_{i in S}|v_i|. For the signed threshold vector s_t with coordinates sign(y_i) when |y_i|≥t and zero elsewhere, 0<t≤1,

    |vᵀ y|² ≤ b_v(S) ∫₀¹ 2t |vᵀ s_t| dt.

Indeed vᵀ y is the integral of vᵀ s_t and the integral up to time t has magnitude at most t b_v(S). Integrate the derivative of the squared partial integral. Averaging now gives a threshold s supported in S with

    Σ_v (b_v(S)/b_v) |vᵀ s| ≥ A₀ λ |S| / (8(2h+1)).            (6)

The factors b_v(S)/b_v allow us to combine many such vectors.

## 3. Joining the witnesses

Start with J=I. Find S,s by section 2 and remove the **whole band S**, including any zeros of s. Repeat until |J|<3n/4. The disjoint bands cover at least n/8 coordinates. Multiply their vectors by independent uniform signs and add, obtaining z with ‖z‖∞≤1. In each row, conditioning on all signs except that of one band shows

    E |vᵀ z| ≥ max_S |vᵀ s_S| ≥ Σ_S (b_v(S)/b_v) |vᵀ s_S|.

The first inequality uses |x+y|+|x−y|≥2|y|. The second uses disjointness. Summing (6) and extending by zero outside I proves (3), since the maximum on the cube is attained at a sign vector. In particular we do not need one sign choice that maximizes every row separately.

## Consequence for repeated row patterns

Choose H by preserving the floor(m/2) rows of greatest absolute mass, then averaging the rest in at most floor(m/2) arbitrary classes. The approximant has rank ≤m and |H|₁≤|V|₁. Each remaining row and each average has mass O(n A/m). Thus for some sign input, Ω(m) rows have responses differing from their class mean by Ω(n A/m), since at most 2Bm rows contribute and B is fixed. This holds for **every** such partition, with the input allowed to depend on the partition. A few unusually large rows cannot explain (1).

The [Grothendieck factorization argument](FREE_APPROX.md) strengthens the quantitative estimate and removes the entry budget at ranks up to n^(1−ε) for fixed ε>0.

## Verification and limits

[Exact checks](../experiments/sign_rigidity.py) exercise the threshold integral, disjoint sign averages and the rescaled polynomial including k=1. The same script runs 100 numerical rounding trials after subtracting two class means, retaining the original denominators and completing each witness to a full sign vector. These fixtures check the rounding step rather than the existence of near-optimal decompositions. [Lean](../Neo/SignRigidity.lean) checks a discrete integral step, the two-sign inequality, the spectral rescaling arithmetic and trace contradiction. The matrix argument and asymptotics are paper proofs. The lower bound does not apply to unlimited entry sums or establish the existence of designs attaining the logarithmic order. Priority has not been established.
