# How many independent directions must the wide coefficients carry?

The [two-end mass bound](SAMPLED_FILTER.md#6-faster-growth-when-the-two-ends-are-measured-together) permits large mass on a few repeated rows. Here we test the distance to every low-rank matrix. The cutoffs differ from those in the mass bound.

Use the [dyadic buckets](SCALE_GAP.md#1-a-robust-form-of-the-input) for either identity cost or direct smooth extraction. Write L=log n, g=Z/n^(3/2), f=C₁g/√n and m=1/(256f²). Thus

    I = F + E + Σ_x U_x V_x,     rank F ≤ m,     ‖E‖max ≤ f,
    ‖U_x‖max ≤ 1,     width ≤ 2x,     ‖V_x‖₁→₁ ≤ 2Z/x².

**Theorem.** Fix K and suppose g≤K L^(1/4). There are constants B≥1 and D≥1 depending only on K and the split constants. For sufficiently large n take any integer s≥1 with

    λ=(16B)^(−s) ≥ D/√L,       H=Bm,       J=λn/256.

Let I₀ contain at least n/2 inputs. Suppose on each of these inputs at most s entries through bucket scale H remain after discarding up to f in absolute mass there. Let V be the stack at scales x>J restricted to inputs I₀. For every real A of the same shape and rank ≤λn/64,

    Σ_i ‖(V−A)[i,:]‖₂ > √λ n f / 64,
    ‖V−A‖∞→₁         > √λ n f / (64√3).                          (1)

The second norm maximizes the output absolute sum over sign vectors. There is no entry bound on A. The intermediate buckets H<x≤J may be dense.

For fixed s, J is proportional to n. Even an approximation with a small positive fraction of n independent directions must incur sign error of order at least nf. Equivalently, if this approximation exists with smaller error, more than half the inputs require more than s narrow entries after the allowed deletion. The range extends to s≤(log L/2−log D)/log(16B), with losses in rank and accuracy given in (1). For fixed s, the sum of all absolute entries of V is O_s(nf), so the error is also a positive fraction of that sum.

**Singular values.** In the original stack, with r=floor(λn/64), we have

    σ_{r+1}(V) > √λ f / 8.

Indeed there are at most n/8 rows. For the rank-r singular truncation A, the sum of residual row norms is bounded by √(n/8) times the Frobenius error, which in turn is at most √(n/8) times σ_{r+1}. Apply (1). This also holds for replacement factorizations with the same row count bound. Without a width limit, duplicating a row many times and dividing its coefficients accordingly can arbitrarily reduce singular values.

Equivalently the first inequality of (1) lower bounds the sum of Euclidean distances of all rows to any common r-dimensional subspace. For a fixed subspace use the orthogonal projection row by row. This connects the problem to averaged widths. A neighboring result in [Malykhin, *Widths and rigidity*](https://arxiv.org/abs/2205.03453) uses probabilistic independence to obtain rigidity in function spaces including L¹. Our rows need no independence hypothesis. Their constraint comes from the identity decomposition. This comparison alone does not establish priority.

## 1. A local test

By the [trace bound](TRACE_FILTER.md), g≳L^(1/4), hence m≲n/√L. Choose B large first, then D large enough that H<J and 2m≤λn/64. Suppose Ω⊂I₀ has size h≥λn/4 and all retained narrow entries there use a common set of at most m rows. Restrict the identity to Ω on both axes. Put the narrow contribution into F and its discarded mass into E. Now rank F≤2m and ‖E‖max≤2f. Use V and A locally for their restrictions to Ω, and U for the corresponding wide left factor. We show

    e = Σ_i ‖(V−A)[i,:]‖₂ > h f/16.                              (2)

Let a=C f λ^(−2) bound the wide column sums by geometric summation above J, with C a sufficiently large absolute constant. Take k the largest power of three ≤L/(4 log 7). Increasing D ensures 4a≤kf. Write d_i for the row norms in e and put

    b_i=‖V[i,:]‖₁ + h a d_i/e,      X=diag((a b_i)^(−1/2)) V.

Omit the second term when e=0. Zero weights give zero scaled rows. Let Y be A with the same scaling. Then

    Σ b_i ≤ 2h a,    ‖Xᵀ X‖₁→₁ ≤ 1,    ‖X−Y‖F² ≤ e²/(h a²).       (3)

Indeed each row contributes at most |V[i,j]|/a to the absolute sum in column j of the Gram matrix. For the last bound sum d_i²/(a b_i) using the second term. This choice of weights allows the comparison matrix to be arbitrary.

For each intermediate block use the [normalized Gram matrix](TRACE_FILTER.md#constructing-the-test) M_x with local column charge a_x, skipping zero blocks. Set

    t_x=H/(4x),    ω=4(a/(kf))²,
    M=Σ t_x M_x + ω Xᵀ X,        R=(H_k(M)/k)².

The t_x sum to at most 1/2 and ω≤1/2. Thus M is positive semidefinite with induced 1-norm ≤1. R is a positive contraction with induced 1-norm ≤7^k≤n^(1/4), and RMR≤I/k².

The key extra estimate on [the triple-angle recurrence](TRACE_FILTER.md#constructing-the-test) is

    0 ≤ 1−(H_k(z)/k)² ≤ k²z      for 0≤z≤1.

It starts at zero deficit. At the next step p=(H_k(z)/k)² becomes p(1−4y/3)² with y=z H_k(z)²≤k²z. The deficit increases by at most 8y/3, which proves the induction. Hence I−R≤k²M.

Project onto the common kernel of Y and all intermediate right factors. Its codimension is at most 4J+rank A. On that subspace X agrees with X−Y. Taking the trace there and using I−R≤I on the complement gives

    tr(I−R) ≤ 4J + rank A + k² ω ‖X−Y‖F²
             ≤ h/8 + 4e²/(h f²).                                (4)

This charges only the approximation error outside the exceptional subspace. The polynomial itself uses the original coefficients.

## 2. The trace contradiction

Suppose e≤hf/16. Let Q project onto the row space of FR and set T=R(I−Q). Then FT=0, and by (4),

    h−tr T ≤ h/8+h/64+2m ≤ h/4.

The [intermediate trace estimate](TRACE_FILTER.md#paying-for-the-middle-blocks) applies since t_x M_x≤M. Its total charge is at most

    (h/k) Σ a_x √(2x/t_x) ≲ h Z/(k H^(3/2)) ≲ h K⁴/B^(3/2) ≤ h/8

by the initial choice of B. For W=E+UV we have |tr(WR)|≤h(2f+a)n^(1/4)≤h/8 eventually. To pay for Q, use ω Xᵀ X≤M to get ‖XR‖op≤1/(k√ω). Thus

    ‖UVR‖F ≤ ‖U diag(√(a b_i))‖F ‖XR‖op ≤ √2 h a/(k√ω) = h f/√2,
    |tr(WRQ)| ≤ (2+1/√2) h f √(2m) = (2√2+1)h/16 ≤ h/4.

The right side of the tested identity has trace at most h/2 while tr T≥3h/4. This proves (2).

## 3. Combining restrictions

While at least n/4 candidates remain, select floor(m) narrow rows uniformly without replacement from at most 4Bm rows, taking all if fewer. Since s=o(m), each list of at most s rows is contained with probability at least (16B)^(−s)=λ. Some selection therefore captures h≥λn/4 candidates. Remove all captured inputs as one group Ω and repeat. The groups cover at least n/4 inputs and their number q is at most 4/λ.

Apply (2) on each group with the restriction of the same A. The sum of local row norms across groups exceeds nf/64. For each row Cauchy–Schwarz bounds this sum by √q times its global norm. To obtain the stated constant, use the covered size P directly. The local sum exceeds Pf/16 and q≤4P/(λn), so the global sum exceeds f√(Pλn)/32≥√λ nf/64.

For a row v and independent uniform signs ε, the second and fourth moments of v·ε are ‖v‖₂² and at most 3‖v‖₂⁴ by expansion. Hölder gives E|v·ε|≥‖v‖₂/√3. Sum over rows and take the maximum to obtain (1).

## 4. Scope and checks

The local proof uses only the wide product and the existence of its given bounded factorization. It therefore applies to **every** replacement factorization of that same product on the candidate inputs with left entries bounded by one and column charge ≤a. In particular, adding cancelling rows cannot rescue a product that already admits a cheap factorization violating (1). The theorem concerns coefficient approximation. A [separate product test](WIDE_PRODUCT.md) forces both signs and nuclear error at a smaller rank threshold. Whether any design attains the assumed budget remains open.

[Lean](../Neo/WideRank.lean) checks the scalar recurrence step, weight, deficit and trace slack. [Tests](../experiments/wide_rank.py) check 132 rational responses and 96 mixed Gram systems, including exact low rank and zero rows. They test the matrix estimates on synthetic inputs. The selection, trace proof and asymptotics are analytic. No novelty claim is made.
