# Repeated sparse projections improve the smooth exponent

**Theorem.** Put p = (√17−1)/2. The [identity decomposition cost](FACTORIZATION.md) obeys

    W_d ≤ C d^p log d,        d ≥ 3.

Consequently the [smooth design margin](SMOOTH.md) is at least c d^(−1−p)/log d. Its limiting decay exponent obeys

    5/2 ≤ β ≤ (1+√17)/2 = 2.5615528128…

Already three blocks suffice for β ≤ 59/23, improving the [walk construction](THREE_SCALE.md). Repeated projections need only nonnegative incidence matrices. Their Gram differences supply the negative corrections. Each stage controls the number of overlaps with a support, even when paths to a single vertex have different multiplicities.

## A single step

Let X be an N × d nonnegative integer matrix with column sum T ≥ 1, maximum entry A and N ≤ d. Choose a new width M ≤ d and degree 1 ≤ t ≤ M satisfying

    T t² / M ≤ L,          L = log d.

There is an M × N incidence matrix G with exactly t ones per column for which Y = GX satisfies

    max Y ≤ C L A,         ‖t Xᵀ − Yᵀ G‖max ≤ C L A.           (1)

To see this, choose each column support independently and uniformly among t-subsets of [M]. For a fixed column of X let S be its support, of size at most T. For a fixed output row the number of hits from S has mean at most Tt/M ≤ L. For the second bound fix a column b of G and condition on its support. Count all hits from S excluding b on that support. The conditional mean is at most Tt²/M ≤ L. The contribution from b itself cancels exactly, since its squared norm is t.

For either count represent each random subset by t ordered draws without replacement. If the target has size h, any specified r draws all hit with probability at most (h/M)^r by sampling without replacement within columns and independence across columns. With D draws in total the tail at r is at most binom(D,r)(h/M)^r ≤ (eL/r)^r. Taking r = ceil(16L) and a union over at most 2d² events gives a simultaneous choice. Each hit is weighted by at most A. Thus C = 20 suffices. This argument uses fresh choices for each fixed X.

The algebra is exact. With U = t Xᵀ − Yᵀ G,

    XᵀX/T = U X/(tT) + YᵀY/(tT).                             (2)

Normalize the left factor U by its maximum entry in absolute value and put the compensating scalar on the right. The first term costs N²a ≤ N² C L A/t because every column of X sums to T. A zero term can be omitted. The remaining Gram matrix has the same form as before with column sum tT. Terminating at X costs at most N²A using Xᵀ and X/T.

## Which powers to choose?

Start from X₀ = I_d. Denote the powers of d in width, column sum and outgoing degree by n_j, s_j and τ_j. Ignoring logarithms, balance the cost and the overlap budget by

    n₀ = 1,      s₀ = 0,
    τ_j = 2n_j − p,     n_{j+1} = s_j + 2τ_j,     s_{j+1} = s_j + τ_j.

For λ = 2−p in (0,1), substitution using p²+p=4 gives

    n_j = p/2 + (1−p/2) λ^j,     s_j = (p/2)(1−λ^j),     τ_j = λ^(j+1).

This choice is optimal for the displayed power constraints. Indeed, for a smaller budget q, one needs τ ≥ 2n−q and the new width exponent at least s+2τ to keep the hit mean subpolynomial. The column sum exponent increases by τ. By induction both exponents dominate the critical sequence, so the terminal requirement 2n ≤ q is impossible. This is a limitation of these sufficient estimates. It gives no lower bound on arbitrary factorizations.

For a fixed depth k one can replace p by q in the recurrence and solve 2n_k=q. For k=1,2,3 this gives 8/5, 36/23 and 164/105 respectively. Use degrees floor(d^τ) and widths ceil(d^n). For these schedules all degrees are positive powers no larger than the next width, and Tt²/M ≤ 1. Equation (1) then costs at most a fixed power of log d over the entire construction. In particular the two projections for q=36/23 have degrees d^(10/23), d^(4/23) and widths d^(20/23), d^(18/23), before rounding.

## Uniform control as the depth grows

Here are explicit choices that retain just one logarithm. Take B = 20, C = 20 and d sufficiently large. Stop at the first K for which d^τ_K ≤ 2B√L. Then K ≥ 1 and K = O(log log d). Use

    t₀ = floor(d^τ₀),      t_j = floor(d^τ_j/(B√L)) for 1 ≤ j < K,
    T₀ = 1,   T_{j+1} = T_j t_j,    N₀ = d,   N_{j+1} = ceil(T_j t_j²/L).

All degrees are at least half their unrounded values. In particular T₁ ≥ L for large d, and t₀ ≥ L. Thus N_{j+1} ≥ t_j at each step, and rounding the width costs a factor at most two. The definitions give, for 1 ≤ j ≤ K,

    N_j ≤ 2 d^n_j / [L (B√L)^(j−1)] ≤ d.

Indeed the first degree has no logarithmic divisor, and for j≥2 the degree t_{j−1} enters twice. Apply (1) successively to obtain A_j ≤ (CL)^j. There is no need to take a probability bound over all possible intermediate matrices.

The initial correction costs at most 2C d^p L. For 1 ≤ j < K each correction costs at most

    N_j² (CL)^(j+1)/t_j ≤ 8 B C² d^p √L (C/B²)^(j−1).

The terminal block costs at most

    N_K² (CL)^K ≤ 4 C d^p d^τ_K (C/B²)^(K−1)/L.

Since C/B² < 1, the cube roots form a summable geometric bound. Cubing their sum gives W_d ≤ O(d^p L). Telescoping (2) starts with the identity, and the terminal block retains the full remainder. Increasing the constant covers bounded d. Apply the lower side of the [smooth comparison](FACTORIZATION.md).

## Verification and related work

[Lean](../Neo/SparseProjection.lean) verifies (2) before division, the weighted overlap bound given a hit count, and the algebraic recurrence for the critical schedule. [Exact experiments](../experiments/sparse_projection.py) check 40 rational schedules and reconstruct identities using integer products and rational denominators at three depths. The incidence selection, power schedule proof and logarithmic estimates are paper arguments.

[Kane and Nelson](https://arxiv.org/abs/1012.1577) study sparse dimension reduction for Euclidean norm preservation. Here we retain the full Gram difference at each stage, bounding its factorization cost entry by entry. The comparison establishes related technique only. Priority remains open.

The [Walsh construction](WALSH.md) improves the unrestricted upper exponent by allowing signed changes of coordinates. The [signed projection lower bound](SIGNED_BARRIER.md) shows that the exponent is sharp for the stated Gram corrections when column mass and directional energy are retained up to subpower factors. Arbitrary matrix decompositions remain open.
