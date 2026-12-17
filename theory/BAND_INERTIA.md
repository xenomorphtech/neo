# Both signs inside the same spectral band

The [common trace theorem](COMMON_TEST.md) forces large negative eigenvalues in a narrow remainder, uniformly over middle replacements. Here **both signs** occur even after compression to each of a family of spectral intervals. The same intervals work for the complementary remainder. No bound on the support of a coefficient column is needed.

Use the matrix cost or direct smooth split of the [weight sweep](WEIGHT_SWEEP.md#unrestricted-matrices-and-smooth-witnesses) and assume g=Z/n^(3/2)≤K(log n)^(1/4) for fixed K. Recall

    I=F+Σ U_i V_i+E,      B_W=F+Σ W_i V_i,       A_W=(B_W+B_Wᵀ)/2,
    f=C₁g/√n,    m=1/(256f²),    G=C₂g⁴,    L=floor(log₂ g).

Each W_i has absolute entries at most one. The weighted coefficient Gram matrices are M_j=C+2^(−j)D₀, 1≤j≤L, with C,D₀ positive semidefinite and rank C≤n/g. Take the interval ratio D and constant C_D=4 log(63D) from [trace spacing](TRACE_SPACING.md#2-paying-for-arbitrary-roots-inside-the-interval). Set

    w₀=(log L)/(8C_D),    1≤w≤w₀,     a=w²/G²,    b=Da,
    Π=1_{(a,b)}(M_j),     A=exp(C_D w)≤L^(1/8).

All results below hold for sufficiently large n. The upper range for w grows very slowly.

**Theorem.** For all but o(L) indices j, simultaneously for all such w and W, the compression of A_W to ran Π has at least

    c n/(g² A² w²)                                                 (1)

eigenvalues above c g²/(A² w) and at least as many below −c g²/(A² w). The same holds for I−A_W on that subspace. Constants may depend on K and the split constants. For fixed w this gives order at least n/√log n directions of each sign at magnitude at least order √log n. Any fixed number of disjoint geometrically spaced bands can be used, with constants depending on the chosen bands.

**Ordered traces.** Write P_x for the entire eigenspace projector at x of M_j. In (a,b) the uncentered list u(x)=tr(P_x B_W) has a subsequence starting positive and alternating signs with consecutive spacings ≥δ, of length at least

    c min(w, log(a/δ))            for 0<δ<a.                       (2)

This survives any perturbation of total absolute size ≤n/(16A). Taking w=w₀ and δ=a exp(−w₀) gives Ω(log log log n) sign changes. This removes the log log log log n divisor of [the earlier uncentered result](TAIL_ALTERNATION.md) and places all these changes in one interval of fixed endpoint ratio.

For actual prefixes take W_i=U_i on the desired blocks and zero elsewhere. The complement then includes **E** as well as the remaining middle blocks. The [wide product result](WIDE_PRODUCT.md) excludes E and uses a separate narrow support assumption. The theorem here does not remove that assumption from the middle-only conclusion.

## 1. One dimension estimate for all bands

The whole family lies in (G^(−2),D w₀²/G²). Write d_j for the number of eigenvalues there with multiplicity. Adding C to 2^(−j)D₀ raises the count above the lower endpoint by at most rank C, by restricting the high subspace to ker C. It cannot lower the count at or above the upper endpoint, by positivity. Subtract to bound d_j by the unperturbed count plus rank C. Each positive eigenvalue of D₀ enters the open interval on at most ⌈log₂(D w₀²)⌉ steps. Hence

    Σ_j d_j ≤ n ⌈log₂(D w₀²)⌉ + Ln/g.

Discard indices with d_j>n/√L. Their fraction is O(log(2+w₀)/√L + √L/g)=o(1). All subsequent statements use one of the remaining indices. No commutation of C and D₀ is required. The interlacing step is classical. See [R. C. Thompson, *The behavior of eigenvalues and singular values under perturbations of restricted rank*](https://www.sciencedirect.com/science/article/pii/0024379576900446) for the general restricted-rank perspective. Here positivity gives the one-sided count directly.

## 2. Restoring the identity

The [centered spacing result](TRACE_SPACING.md) applies to v(x)=u(x)−rank P_x at every sweep weight. On our band the total difference is at most n/√L≤n/(16A) eventually. Its perturbation tolerance n/(8A) therefore gives (2) with the stated slack.

For inertia we only need two polynomials from that proof. Use q=1 and q=1−x/a respectively. The interval multipliers p₊ and p₋ have the indicated signs, absolute values ≤A, and each satisfies

    Σ_{a<x<b} p_±(x) v(x) ≥ n/4.

This uses the same bound A for both choices, including w=1. Put R_±=±Π p_±(M_j)/A. These are positive contractions independent of W. Restoring the identity costs at most n/√L, so

    ±tr(B_W R_±) ≥ n/(8A).                                        (3)

Dimension control alone would allow this trace to be spread over n/√L directions. We reduce the test ranks to obtain the larger eigenvalue threshold.

## 3. Compressing both tests

For either R let J=R^(1/2). Keep the middle blocks through scale Hm, where H=C₃ A w and C₃ is a sufficiently large fixed constant. Use scale N_i/w_i for the matrix budget and N_i for smooth extraction. Let Q project onto the joint row span of FJ and the retained V_i J. Set P=JQJ. Thus P≤R, rank P≤(1+2H)m, and the retained terms including F annihilate R−P on the right. Since R−P is a positive contraction supported on the band,

    (R−P) M_j (R−P) ≤ b I.

For the omitted blocks the [width sum](COMMON_TEST.md#3-reducing-the-rank-of-the-test) satisfies

    S_omitted = Σ a_i √(N_i/h_i) ≲ g⁴(1/H + 1/√g),

where a_i is the column charge and h_i the sweep weight. The estimate is uniform here since H=O(L^(1/8) log L)=o(√g), so Hm<n/(2g). The [middle trace inequality](TRACE_FILTER.md#paying-for-the-middle-blocks) bounds the lost trace by

    n √b S_omitted ≲ n w(1/H + 1/√g) ≤ n/(16A).

Choose C₃ first, then n large. Thus P₊ and P₋ have rank O(A w n/g²), are supported on the band and satisfy ±tr(B_W P_±)≥n/(16A) for every W. In particular these are common tests. Their ranges need not be mutually orthogonal.

## 4. Counting directions

Uniformly over replacements,

    ‖B_W Π‖F ≲ √n g w.                                             (4)

Indeed B_U=I−E has Frobenius norm O(√n g). In the [weighted factorization](COMMON_TEST.md#4-from-trace-to-many-eigenvalues) write B_W−B_U=Y X with XᵀX=M_j and ‖Y‖F≲n Z/m²≲√n g⁵. Since ‖X Π‖op≤√b=O(w/g⁴), this proves (4). The compressed symmetric part Π A_W Π has the same upper bound by symmetrizing after compression.

Diagonalize the compression on ran Π. The diagonal entries of P₊ in this basis are between zero and one with sum O(A w n/g²). Eigenvalues below τ=c₀ g²/(A² w) therefore contribute at most n/(32A) to its trace pairing for small enough c₀. The positive eigenvalues at least τ have total mass ≥n/(32A). Cauchy–Schwarz and (4) prove (1). Use P₋ with −A_W for the opposite sign. Since τ tends uniformly to infinity, subtracting from the identity preserves both counts at threshold τ/2, reversing the signs.

These are eigenvalues of compressions. Directions in different disjoint bands are orthogonal, but cross terms can couple them. One cannot sum their inertia counts to obtain a global count. The theorem leaves both attainability and the unrestricted exponent open.

## 5. What cross terms can hide

Consider h orthogonal coordinate blocks of dimension 2d, let v_j=1/j for j=1,…,h, and form

    Y = (v vᵀ) ⊗ diag(I_d,−I_d).

Each diagonal block has d eigenvalues of each sign at magnitude 1/j². The whole matrix has just d of each sign at magnitude ‖v‖₂². Moreover ‖Y‖F²=2d ‖v‖₂⁴≤8d independent of h. Thus even bounded total squared energy relative to d permits many bands to reuse the same rank. This is an example about compressions alone, with no claim that it realizes the identity budgets.

There is a necessary price for reusing rank. On the direct sum of any disjoint bands let Y be a symmetric compression of rank ≤r and let Y₀ keep only its diagonal blocks. If these blocks together have q>r eigenvalues of absolute size ≥τ, then

    ‖Y−Y₀‖F² ≥ (q−r) τ².

Indeed the span of the q eigenvectors meets ker Y in dimension at least q−r. Sum the squared action of Y−Y₀ on an orthonormal basis of that intersection. This applies to the symmetric part of F with r=2 floor(m). To force new rank by this route one needs enough directions at a common threshold and an independent upper bound on the off-diagonal energy.

## Verification

[Lean](../Neo/BandInertia.lean) checks scalar restoration, dyadic exclusion, trace compression and counting. [Tests](../experiments/band_inertia.py) check 768 noncommuting band counts and 1536 compressions with synthetic retained rows and 24 coupled examples. They test the finite steps and do not instantiate a near-optimal design. The matrix arguments, use of the earlier polynomial estimates and asymptotics are paper proofs. No priority claim is made.
