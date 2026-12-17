# How long do the same atoms cross successive cuts?

[Atom mixing](ATOM_MIXING.md) gives large projected columns near the narrow end. Here we keep **all final blocks**, including the interpolation error in the smooth case. A different conclusion holds at the wide end. Almost the full remaining dimension must be represented by coefficients of atoms that cross a cut, and one such collection persists across many cuts.

## 1. Statement

Use the [exact matrix or direct smooth decomposition](FACTORIZATION.md#extracting-matrices-from-arbitrary-witnesses)

    I_n=Σ u vᵀ,       ‖u‖∞≤1,       g=Z/n^(3/2).

In the matrix problem Z is the cost and each block has scale x=N/w, with width N, weight w=(N² a_i/Z)^(1/3) and column charge a_i=Z w/x². In the smooth case n=⌈d/2⌉, Z=C₀/(ρd), scale x=N and a_i≤Z/x². Count the initial width-one term and the final width-n term. We assume g≥1 as in the trace bound.

There are absolute constants C large and c small such that for sufficiently large n and

    0<ε≤1/2,     g≤c ε³ log n,     H=C (Z/(ε log n))^(2/3),
    J=ε n/64,    a=4Z/J²,         τ=ε/(16a),

we have H≤J. Let Q be any orthogonal projector of rank r≤(1−ε)n whose range contains the column space of the sum through H. Write P=I−Q. Call an atom crossing if

    x>J,     ‖Q u‖₂>τ,     ‖P u‖₂>τ.

Let V_Q stack their coefficient rows vᵀ. Thus the required relative projection size τ/√n is a constant times ε³/g. The projections may depend on the factorization.

**Single cut.** For every matrix A of the same shape with rank ≤n−r−ε n/2,

    Σ_i ‖(V_Q−A)[i,:]‖₂ > ε^(3/2) √n / 128.                      (1)

**Successive cuts.** Take any finite nested sequence of eligible ranges. It can be partitioned into consecutive intervals, numbering at most

    1 + O(ε^(−7/6) g^(1/3))      for matrix cost,
    1 + O(1/ε)                   for direct smooth extraction.     (2)

On each interval take just the atoms crossing **every** cut in it, with stack V. With r the rank at the first cut, every approximation of rank ≤n−r−ε n satisfies

    Σ_i ‖(V−A)[i,:]‖₂ > ε^(3/2) √n / 256.                        (3)

In particular V has rank greater than n−r−ε n. The error bounds in (1) and (3) also hold divided by √3 for the operator norm from ℓ∞ to ℓ₁, by the [random signs calculation](WIDE_RANK.md#3-combining-restrictions).

For example, take ranges spanned by **all left columns** through each successive scale, starting at H. These ranges are nested even if the ranges of the partial products are not. In the direct smooth case at g=O((log n)^(1/4)), with ε fixed, H is of order n/√log n by the [unconditional bound](TRACE_FILTER.md). Through n/8 the ranks are at most n/4+1. There are Θ(log log n) dyadic cuts in this range. Some consecutive interval of Ω_ε(log log n) cuts therefore shares a crossing stack of rank Ω(n). For the matrix budget the number in (2) may exceed the number of dyadic cuts, so this last inference is specific to the smooth extraction.

**A cut with almost full rank.** If g=o(log n), choose ε=C₄(g/log n)^(1/3) with C₄ large enough for the premise and take Q to span the left columns through J. Then r≤εn/16 eventually. At least

    n − O(n (g/log n)^(1/3))

independent coefficient rows occur above scale J, each paired with a left column whose two projected lengths are at least c′√n/log n. At fourth-root order the rank deficit is O(n/(log n)^(1/4)). This shrinking ε conclusion concerns one cut. The bounded number of intervals in the smooth application uses fixed ε.

**Cost consequence at a fixed cut.** Fix 0<ε≤1/2 and use the span Q of all left columns through J=εn/64. Its rank is at most εn/16 eventually in either application. If the crossing stack above J has rank ≤(1−ε)n, then g≳_ε log n. Indeed under the small-budget hypothesis Q contains the required prefix, and (1) rules out that rank. This yields conditional cost Ω_ε(n^(3/2) log n) or smooth distance O_ε(d^(−5/2)/log d). The length threshold τ in the crossing condition depends on the actual budget. A sufficient hypothesis independent of that budget is that at most (1−ε)n wide atoms have both projected parts nonzero.

## 2. A filter that sees only the crossing rows at the wide end

The blocks through H are killed on the left by P. Intermediate blocks H<x≤J have total width ≤4J. Take normalized [Gram matrices](TRACE_FILTER.md#constructing-the-test) M_i and weights h_i=w_i/2 in the matrix case or H/(4x) in the smooth case. Their sum of weights is ≤1/2 and

    Σ a_i √(N_i/h_i) ≲ Z/H^(3/2).

The entire wide stack at x>J has maximum absolute column sum ≤a. This follows by the weight budget or dyadic summation including the final block. Thus Σ_wide ‖v‖₁≤na.

Suppose (1) fails. On the crossing stack let d_i be the residual row norms and e their sum. Set

    b_i=‖v_i‖₁+n a d_i/e,      X=diag((a b_i)^(−1/2)) V_Q,

dropping the second term when e=0 and setting zero-weight rows to zero. Scale A the same way to obtain Y. As in the [wide rank argument](WIDE_RANK.md#1-a-local-test),

    Σ b_i≤2na,    ‖Xᵀ X‖₁→₁≤1,    ‖X−Y‖F²≤e²/(n a²).

Let k be the largest power of three ≤log n/(8 log 7). Form

    ω=(16√n a/(ε k))²,    M=Σ_intermediate h_i M_i + ω Xᵀ X,
    R=(H_k(M)/k)².

The assumed bound on g makes ω≤1/2 for c small. The positive contraction R has induced 1-norm ≤7^k, satisfies RMR≤I/k² and obeys I−R≤k² M by the [scalar deficit bound](WIDE_RANK.md#1-a-local-test). On the common kernel of Y and the intermediate rows, X agrees with X−Y. Charge its orthogonal complement by dimension. This gives

    tr(I−R) ≤ 4J + rank A + k² ω e²/(n a²)
             ≤ εn/16 + rank A + εn/64.

Consequently tr(P R)≥n−r−tr(I−R)≥27εn/64. No commutation of P and R is assumed.

## 3. The four trace charges

Test the identity by summing ⟨P u,Rv⟩ over atoms. The intermediate absolute sum is at most C' n Z/(k H^(3/2))≤εn/16 for C large by the [middle estimate](TRACE_FILTER.md#paying-for-the-middle-blocks), using ‖P u‖₂≤√n.

For crossing columns the associated left matrix U satisfies

    ‖P U diag(√(a b_i))‖F ≤ √2 n a,
    ‖X R‖F ≤ √n/(k√ω).

Thus their absolute trace pairing costs at most √2 εn/16 by Frobenius Cauchy–Schwarz. For the remaining wide atoms either P u or Q u has norm ≤τ. Use the shorter side in the pairing, adding the full pairing if Q u was shorter. These two charges are bounded by

    τ Σ_wide ‖Rv‖₂ ≤ τ n a = εn/16,
    Σ_wide |⟨u,Rv⟩| ≤ 7^k n a ≤ εn/16

eventually, since a/ε≲log(n)/√n. The four charges sum to less than 27εn/64, a contradiction. The critical point is that the Gram matrix spends dimension only on the crossing portion of the wide stack. Filtering the entire suffix would lose the rank conclusion.

## 4. Persistence by counting departures

Give each wide atom weight

    p_i=min(1/(ε n), ‖v_i‖₂/(ε^(3/2) √n)).

In the smooth case the total number of rows is O(n), giving total weight O(1/ε). For the matrix problem split at T=n(g/√ε)^(1/3). Width through T is at most T, and the absolute mass beyond T is at most n Z/T². Hence

    Σ p_i ≤ T/(ε n) + √n Z/(ε^(3/2) T²) = 2 ε^(−7/6) g^(1/3).

In a nested sequence ‖Q u‖₂ increases weakly and ‖P u‖₂ decreases weakly. Each atom crosses on a single interval, possibly empty. Count its weight at the transition where it stops crossing, once at most. Greedily start a new interval just before including a transition that would bring the total departure weight above 1/256. The excluded transition belongs to the boundary, so even a single large departure causes no issue. Each completed interval together with its following boundary consumes more than 1/256. This proves (2).

Within one interval, the atoms crossing at the first cut but absent later have total weight ≤1/256. For those charged by the first branch of the minimum, copy the missing rows exactly, raising approximation rank by at most εn/256. For the others insert zero rows, costing at most ε^(3/2)√n/256. Failure of (3) would then violate (1) at the first cut. This proves the claim, regardless of atoms entering partway through the interval.

## Scope

The theorem constrains coefficient directions and projected left column lengths. It does not say the crossing **product** has that rank, or that the selected left columns are uniformly independent. The earlier [atom theorem](ATOM_MIXING.md) supplies a stronger independence conclusion on a smaller set at narrower scales. Neither result proves attainability of the unrestricted lower order.

[Lean](../Neo/PrefixMixing.lean) checks scalar deficit, projection and trace inequalities. [Numerical and integer checks](../experiments/prefix_mixing.py) cover 96 synthetic suffixes with noncommuting projectors, including 16 exact low-rank comparisons, and 96 interval sequences. They test the finite estimates and the partition rule. The full matrix and asymptotic results are analytic. No priority claim is made.
