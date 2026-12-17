# Sparse representations of the weighted residual

The [entry cost bound](APPROX_MASS.md) measures a residual in one row basis. A dense orthogonal mixing can give a sparse matrix large entry cost. Here we test the quadratic form on the input coordinates, which is invariant under orthogonal mixing of the weighted rows.

Use the full middle stack V and the [identity split](FREE_APPROX.md#2-adding-the-wider-blocks), in either the matrix or smooth problem. Write

    g=Z/n^(3/2),    f=C₁ g/√n,    m=1/(256 f²),    A=Z/m²,

with C₁ sufficiently large. Assume 1≤g≤n^(1/8) and n sufficiently large. Choose **any** positive row weights with Σ b_i≤2nA and any set J of at least 7n/8 columns. Put

    X = diag((A b_i)^(−1/2)) V[:,J].

For 0<t≤1/16 let L=min(g⁴ t^(3/4), g⁵ t). Let k be the smallest power of three (including one) at least D L for a sufficiently large absolute D.

**Theorem.** Suppose C is a positive semidefinite contraction on J of rank at most n/4. If

    XᵀX − t² C has at most 3m eigenvalues strictly above t²/k²,       (1)

then k>1 and

    log n ≲ L log(2 + |C|₁/n).                                      (2)

Here |·|₁ sums absolute entries. In particular a sparse comparison that violates (2) leaves more than 3m directions of excess energy, even when allowed a uniform additive error t²/k². All dimension bounds are interpreted with integer floors. The statement applies to every admissible J independently.

## Consequence for approximation on signs

Suppose H has rank ≤m, δ=‖V−H‖∞→₁/(nA)>0 and t=4 K_G δ≤1/16. The [probability factorization](FREE_APPROX.md#1-weights-from-the-sign-error) gives p,q for V−H. Take b_i=nA p_i plus any positive padding of sum ≤nA. On J={j:q_j≤8/n} the matrix

    R = √2 diag((A b_i)^(−1/2)) (V−H)[:,J] / t

is a contraction. We can discard another n/16 columns here by taking q_j≤16/n initially and t=4√2 K_G δ instead, provided the new t≤1/16.

Consider any representation

    R = B Y + Z₀ + G,       ‖B‖op, ‖Y‖op ≤ 1,
    rank Y ≤ n/4,           rank Z₀ ≤ 2m,        ‖G‖op ≤ 1/k.

The mixing matrix B can be dense, and there is no size bound on Z₀. Then

    log n ≲ L log(2 + nnz(Y)/n).                                    (3)

Indeed, intersect the kernels of Z₀ and the scaled restriction of H. On that subspace of codimension ≤3m we have

    ‖Xv‖² ≤ t² (‖Yv‖² + ‖v‖²/k²).

Apply the theorem at t. The eigenvalue condition follows by the dimension formula applied to the positive spectral subspace above the threshold. Use C=YᵀY. For rows y_i of Y,

    |C|₁ ≤ Σ ‖y_i‖₁² ≤ Σ |supp y_i| ‖y_i‖₂² ≤ nnz(Y).

Taking B orthogonal includes every change of orthonormal row basis after weighting. The rank limit on Y holds automatically if Y has the same shape as R. Another choice in (1) is C=RᵀR itself, since X agrees with tR/√2 off a space of dimension ≤m. Thus (2) forces large absolute Gram mass **after** cancellations between rows.

At g≤K(log n)^(1/4) and δ=o(1), (3) implies

    nnz(Y)/n ≥ exp(Ω_K(max(δ^(−3/4), 1/(gδ)))).

In particular a representation with O(n) entries forces constant sign error. This is conditional on the representation. Dense contractions can have large Gram mass, and the unrestricted constant lower bound at rank m remains open.

## Proof of the comparison theorem

Take the cheaper branch in L. For g⁴ t^(3/4) retain the rows V₀ up to scale Bm with B=t^(−1/2). For g⁵ t retain all rows. Write X₀ for the corresponding rows of X, and N₀ for their number. In the first branch let W=Σ h_i M_i over the remaining wider middle blocks, using the [coefficient matrices](TRACE_FILTER.md#constructing-the-test) and weights h_i=B^(−4)w_i or B^(−4) Bm/(8N_i) from the [wide sum estimate](FREE_APPROX.md#2-adding-the-wider-blocks). In the second branch W=0. Thus W is positive semidefinite of rank ≤n/8, with induced 1-norm ≤t². The same geometric sums give

    S=A√(2N₀) + Σ a_i √(N_i/h_i),       t S ≲ L.                  (4)

Indeed N₀≤2Bm in the first branch and N₀≤n/8 in the second. If the cutoff exceeds all middle scales the wide sum is empty.

Trim from J columns of C of absolute sum greater than 8|C|₁/n, losing at most n/8 indices. Restrict all square matrices on both axes to the remaining d≥3n/4 indices and all right factors on their input axis. Keep the original weights. By zero extension, (1) gives a subspace of codimension ≤3m on which

    ‖X₀v‖² ≤ t² (vᵀ C v + ‖v‖²/k²).

Let Z have rows spanning the orthogonal complement of that subspace. Form

    M=(C+W/t²)/2,      P=(H_k(M)/k)²,

using the [triple-angle polynomial](TRACE_FILTER.md#constructing-the-test). Then 0≤M,P≤I, rank M≤3n/8, P is identity on ker M and PMP≤I/k². Squaring keeps P positive, so its trace loses at most rank M.

Let Q project onto the combined row spaces of ZP and FP, where F is the original tail of rank ≤m. Put T=P(I−Q). Then ZT=FT=0 and rank Q≤4m. In particular

    tr T ≥ d−3n/8−4m,           |tr(E P Q)| ≤ nf√(4m) = n/8,
    ‖X₀ T‖op ≤ √3 t/k,         ‖Tᵀ W T‖op ≤ 2t²/k².

The energy bounds follow by applying the comparison to Tv and using C,W/t²≤2M. Projecting on the right places the image of T inside the required subspace even when P does not preserve it.

For the left factor U of V₀, the Frobenius norm of U diag(√(A b_i)) is at most √2 n A. Pair it with X₀T of Frobenius norm ≤√(3N₀)t/k. For the wider blocks use the [same row estimate](TRACE_FILTER.md#paying-for-the-middle-blocks) with h_i M_i≤W. The total absolute middle trace is at most √3 n t S/k ≤ n/16 by (4) and the choice of D.

Test the restricted identity with T. Since 4m≤n/64, these inequalities give |tr(E P)|>n/8. This rules out k=1, for which P=I and f<1/8. Hence k<3D L. The degree of P is at most k−1 and its coefficient sum at most 7^(k−1). The induced 1-norm of M is at most 1+4|C|₁/n using the **original** mass. Therefore

    n/8 < |tr(E P)| ≤ nf [7(1+4|C|₁/n)]^k.

Taking logs and using f=O(n^(−3/8)) proves (2).

## Checks and scope

[Lean](../Neo/FrameRigidity.lean) verifies scalar polynomial suppression, energy, trace and support inequalities. The matrix argument is a paper proof. [Numerical checks](../experiments/frame_rigidity.py) plant noncommuting comparisons and test both projection orders in 64 cases. These examples check the proof mechanism and do not exhibit near-optimal identity decompositions. The novelty of this comparison bound has yet to be established.

## What this adds to the entry test

Take n=8r with r a power of four and let R be an orthonormal Walsh matrix of order r padded to n columns by zeros. Its absolute entry sum is r^(3/2), yet RᵀR is a diagonal projection of mass r. Orthogonal row rotation reduces R to r nonzeros. Hence even entry sums of order n^(3/2) for a contraction cannot alone certify (2). This example illustrates the distinction between the tests. It need not arise from V.

[Lower Bounds for Matrix Factorization](https://arxiv.org/abs/1904.01182) studies explicit matrices and products of sparse factors. Our hypotheses start from a low-cost identity decomposition and a sign approximation. Only the right factor is charged for support, both factors have operator bounds, and the residual is weighted. There is no explicit hard family here unless the antecedent is realized. This comparison is a first literature check, with no claim of priority or circuit lower bound.

[Product averaging](HAMMING_COMPARISON.md) shows that even optimal comparisons at a fixed multiple of the sign error can have exponential cost under the sign and dimension hypotheses alone.
