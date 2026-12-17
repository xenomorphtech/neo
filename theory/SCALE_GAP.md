# A support bound across all middle scales

Two polynomial tests with a random restriction between them rule out **every fixed support size** at the logarithmic lower order. There is also a necessary distribution of coefficient mass for any hypothetical witness of that order.

Use the [usual split](TRACE_FILTER.md#applying-the-inequality) in dimension n with budget Z, normalized cost g=Z/n^(3/2), f=C₁g/√n and m=1/(256f²). In the matrix problem Z=W. For a smooth witness of distance ρ, n=⌈d/2⌉ and Z=C₀/(ρd). Write L=log n, l=log L. Let E₀=1, E_{j+1}=exp(E_j) and h=min{j:n≤E_j}, the iterated logarithm. Set

    s=floor(h/16),         K=E_{floor(h/4)}.

**Theorem.** For all sufficiently large n, if half the columns of the vertically stacked middle right factors have at most s nonzeros each, then

    g > K (log n)^(1/4).                                          (1)

In particular any fixed bound on these supports on half the columns forces g/(log n)^(1/4) to diverge, and forces ρ=o(d^(−5/2)/(log d)^(1/4)) in the smooth application. The thresholds in this result are extremely large. The [bounds for three](THREE_ENTRY.md), [four](FOUR_ENTRY.md) and [five entries](FIVE_ENTRY.md) give faster growing gains for those cases.

**Mass consequence.** If g≤K L^(1/4), more than half the columns still have absolute mass greater than f√s/256 after removing their floor(s/4) largest magnitudes. This refers to the original factors, with arbitrary signs. A small number of large entries and tiny extra entries cannot satisfy it.

Neither conclusion proves that the unrestricted lower order is attainable or excludes it. The proof only uses one-dimensional width estimates, matrix projections and finite sampling. In particular it does not need graph localization.

## 1. A robust form of the input

We prove (1) by contradiction under the bound g≤K L^(1/4). The [unconditional estimate](TRACE_FILTER.md) gives g≳L^(1/4). Write

    I=F+E+D+Σ U_i V_i,     rank F≤m,     ‖E‖max≤f,
    ‖D‖F≤nf/4,            ‖D‖max≤f n^o(1),       ‖U_i‖max≤1.       (2)

Here ‖·‖F is Frobenius norm. D may be zero. The right factors in this display are the ones whose supports are counted. This formulation allows replacing the entire middle sum at small root mean square error with the stated maximum entry control. For example, one may first discard up to f/4 of absolute coefficient mass per column.

Group the middle rows by dyadic intervals [x,2x) of their scales, concatenating matching left columns. The original scales are N_i/w_i in the matrix problem and N_i in the dyadic extraction. Use x for the bucket scale from now on. All we need is

    total width ≤n/8,    N_x≤2x,     a_x=max_j ‖V_x[:,j]‖₁ ≤ 2Z/x².

Indeed in the matrix problem N_i=w_i x_i and the original charges are Zw_i/x_i² with Σ w_i≤1. In the smooth problem each bucket has at most one block with charge ≤Z/x². The factor two in the charge leaves room for section 6. The number of rows through scale H is at most 4H. Above H one can take weights h_x=H/(2x), of sum ≤1, obtaining

    Σ_{x>H} a_x √(N_x/h_x) ≲ Z/H^(3/2).                          (3)

Both inequalities are geometric sums, valid also after masking out individual rows.

## 2. An interval avoided by many columns

Let S be a set of at least n/2 columns with at most s entries each. For each row i occurring there let d_i count its incidences on S. Assign it the number y_i=min(x_i,n/d_i), using bucket scales. There are at most (4+s)H rows with y_i≤H. A row with y_i≥n/T has scale at least n/T and meets at most T columns of S.

Define T₀=K and T_{j+1}=exp(exp(T_j^8)) for 0≤j<2s. These numbers satisfy

    T_{2s} ≤ E_{floor(h/4)+6s} ≤ log log log n

eventually. Indeed T_j^8≤exp(T_j) for large T_j, so each step costs at most three exponentials, and n>E_{h−1}. In particular even the last scale parameter is very small compared with l.

Among the 2s disjoint intervals (n/T_{j+1},n/T_j] one meets the rows of at most |S|/2 columns of S, by counting incidences. Write T=T_j, T'=T_{j+1} for that interval. Restrict the identity on both axes to the N≥n/4 avoiding columns. Put

    B=exp(T^4),       H=mB.

Then H<n/T' since n/m≍g²≳√L and BT'≤(T')²≤(log l)². Split the restricted middle as follows.

* Early rows have y_i≤H. Their number is at most (4+s)H.
* Intermediate rows have H<y_i≤n/T'. Their number r is at most (4+s)n/T', and they satisfy (3).
* Late rows have y_i>n/T. Each meets at most T columns and the stacked column charge is at most a=C f T² by geometric summation.

Rows not occurring on the restriction are irrelevant. Write Y for the early sum, U V for the late sum and Z_x V_x for the intermediate blocks, with Z_x denoting their left factors here only.

## 3. First filter and random restriction

Use the [local filter](FIVE_ENTRY.md#2-a-filter-with-small-neighborhoods) on V with the smallest power of three k≥max(1,a/f). Explicitly set M=Σ_i v_i v_iᵀ/(a ‖v_i‖₁) over nonzero late rows, written as columns v_i, and P=(H_k(M)/k)². If there are no such rows use P=I. The cited estimates yield

    0≤P≤I,    tr P≥N−n/8≥N/2,    ‖P‖₁→₁≤7^k,
    W=(E+D+UV)P,    ‖W‖F≤3Nf,    ‖W‖max≤f n^o(1).

Indeed ‖UVP‖F≤Na/k, and nf/4≤Nf on the restriction. Each row and column of P has at most D₀=(1+sT)^k nonzeros by polynomial propagation. Both D₀ and 7^k are at most exp(T³) eventually, since k=O(T²) and s≤T.

Apply the [thinned sampling procedure](FIVE_ENTRY.md#3-a-restriction-chosen-after-filtering) to the early columns of the left factors needed by each column of YP. Include automatically the at most s n^(3/4)=o(m) early rows meeting more than n^(1/4) coordinates. Sample another floor(m/2) early rows uniformly without replacement, or all if fewer. Each column requires at most sD₀ sampled rows. Keep it when all are present, thinning independently to the minimum inclusion probability λ. Then

    log(1/λ) ≤ sD₀ log(4(4+s)B) ≤ exp(T⁴),       λ ≥ 1/√T'.        (4)

The first bound uses sD₀=o(m) and the product of the sampling ratios. The second follows from D₀≤exp(T³) and log B=T⁴. The last follows from log T'=exp(T⁸).

Write J for the retained indices and d_J=|J|. We have E d_J=λN and

    E ‖W_JJ‖F² ≤ (9+o(1)) λ² N² f².                               (5)

As in the cited sampling proof, disjoint required sets give joint probability at most λ². There are at most N(1+s n^(1/4) D₀²) diagonal or overlapping pairs. Charging each at ‖W‖max² gives o(λ² N² f²) by (4) and the bound on T'. The same choice of at most m early rows represents every selected column of YP, so (F+Y)P restricted to JJ has rank ≤2m. All products here are formed before restriction.

## 4. Second filter on the intermediate blocks

After right multiplication by P and restriction, the equation is

    P_JJ = W_JJ + A_JJ + Σ_x Z_x[J,:] (V_x P)[:,J],
    A=(F+Y)P.

Unlike the original identity the left side need not be diagonal. Its trace will suffice. The intermediate right factors now have maximum column sums ≤7^k a_x. This inflation is why the early cutoff includes B.

For each realization apply the [trace polynomial](TRACE_FILTER.md#constructing-the-test) to these new intermediate factors, using the weights in (3), and square its normalized response. Call the result R. Choose its index k' to be the largest power of three ≤cL for a sufficiently small absolute c. Then R is a positive contraction with rank(I−R)≤r and induced 1-norm ≤7^(k'−1)≤n^(1/4). If the intermediate stack vanishes use R=I. Project by Q onto the row space of A_JJ R and put S_J=R(I−Q). This kills A_JJ on the right. Empty restrictions contribute zero.

The [weighted trace calculation](TRACE_FILTER.md#paying-for-the-middle-blocks) bounds the sum of absolute intermediate traces against S_J by

    C d_J 7^k Z/(H^(3/2) k') ≲ d_J 7^k g⁴/(B^(3/2) L) ≤ d_J/32.

Here Z/m^(3/2)≍g⁴, g⁴/L≤K⁴≤T⁴ and k=O(T²), while B=exp(T⁴). Squaring the normalized response preserves its energy bound. The error term satisfies

    |tr(W_JJ S_J)| ≤ d_J ‖W‖max n^(1/4) + √(2m) ‖W_JJ‖F.

The first term is ≤d_J/32 eventually. The second uses the Frobenius norm of RQ. The left side of the equation contributes at least

    tr(P_JJ S_J) ≥ tr P_JJ − r − 2m,

because I−R is a positive contraction of rank ≤r and Q has rank ≤2m. No commutation of P_JJ and R is needed.

## 5. Closing the estimates

The interval in section 2 ensures the loss r+2m is o(λN). Indeed r/(λN)≤4(4+s)/√T' by (4), and m/(λN)≲√T'/g². Taking expectations and using (5) gives

    λN/2 ≤ E tr P_JJ
          ≤ r+2m + λN/16 + 4√(2m) f λN
          ≤ λN (1/32 + 1/16 + 3/8).

This is impossible, since f√m=1/16. This proves (1). The two filters have distinct roles. The first makes the late contribution small in Frobenius norm while preserving locality. The second suppresses the intermediate contribution after the sampling step has made its rank affordable.

## 6. Absolute mass beyond the largest entries

Suppose at least half the original columns have mass at most f√s/256 beyond their floor(s/4) largest entries. Keep those largest entries. In each such column round the remaining coefficients independently across buckets as follows. Put τ=f/√s. For remaining mass b>0 the rule depends on its size.

* If b≥τ, average ceil(b/τ) independent signed coordinate vectors of magnitude b, choosing a coordinate with probability proportional to its absolute coefficient and retaining its sign.
* If b<τ, use one such signed coordinate of magnitude τ with probability b/τ and zero otherwise.

Each bucket estimate is unbiased. Its mass is at most b+τ, so the new total bucket charge including the untouched entries is ≤Z/x²+τ≤2Z/x² eventually, since s tends to infinity, f=C₁Z/n² and x≤n. The expected number of tail draws is ≤2Σ b/τ≤s/128. After applying the bounded left factors, the expected squared Euclidean error in the reconstructed column is at most nτΣ b≤nf²/256. Indeed a sampled left column has squared norm ≤n and independent centered errors have zero cross terms.

By Markov's inequality some outcome uses at most s/2 draws and has squared error ≤nf²/16. Fix one such outcome separately for each qualifying column and leave the others unchanged. The change D to the full middle sum has ‖D‖F≤nf/4. Its maximum entry is O(Z/m²)=O(f g⁴)=f n^o(1), by summing the geometric bucket charges starting at x≳m. We have produced (2) with at least half the columns supported on at most s rows. This contradicts the robust theorem and proves the mass consequence.

## Verification and limits

[Tests](../experiments/scale_gap.py) enumerate 12 exact bucket-rounding laws and exercise 64 pairs of noncommuting filters, rank updates and restriction order. [Lean](../Neo/ScaleGap.lean) checks scalar counting, budget and trace arithmetic. The sampling argument, matrix proof and asymptotic estimates are paper results. Priority is unverified. The mass bound is far below the full allowed column charge of order f g⁴. Dense middle stacks remain a possible route to the unrestricted lower order.

**Literature check.** [Lower Bounds for Matrix Factorization](https://drops.dagstuhl.de/storage/00lipics/lipics-vol169-ccc2020/LIPIcs.CCC.2020.5/LIPIcs.CCC.2020.5.pdf) relates sparse products to circuit size. [Low-Rank Approximations with Sparse Factors I](https://epubs.siam.org/doi/10.1137/S0895479899359631) treats sparse approximations and their error algorithmically. Here the target is the identity and the left factors can be dense. The hypothesis combines a rank allowance, per-scale charges and a support count on only half the input coordinates. The literature check does not settle priority or give a circuit lower bound.

[Sampling the filter itself](SAMPLED_FILTER.md) gives a larger mass requirement for dense tails and a separate tradeoff between narrow support and wide mass.
