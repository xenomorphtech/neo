# A sharp obstruction to tensoring positive remainders

Unrestricted identity decompositions multiply by tensor products. Positivity of ordered remainders creates a concrete obstruction. Even allowing fractional scheduling and arbitrary refactorization of each difference, keeping the inherited tensor symmetry can cost a polynomial factor.

**Main result.** Let r≥4 be a power of two, q=r², m=q², d=rm, 1≤k≤r/2 and D=d^k. For the projection Q of rank m specified below, put P=(I−Q)^{⊗k}. In the [Gram model](GRAM_STABILITY.md), require each Gram remainder H to satisfy

    P H P = scalar · P.                                           (1)

The optimal cost with this restriction is Θ(D²/(kq)), with absolute constants, for both common and independent normalization. For fixed k the exponent in D is 2−2/(5k). Already k=2 gives 9/5, whereas unrestricted tensor products of the original two-block decomposition achieve 8/5.

Condition (1) holds for every linear combination of tensor words in the original two blocks. It concerns only the compression onto one subspace. The lower bound permits any behavior on the other subspaces and arbitrary mixing between them. It does **not** separate the optimal exponents for independent Gram scaling and unrestricted decompositions. More general positive constructions can break (1).

## Frame and product kernel

Use the [two-scale character matrix](TWO_SCALE.md) over a field of q elements. Select r distinct quadratic labels and all m linear label pairs for each. The resulting d × m sign matrix V stacks r orthogonal bases, each scaled by √m. Thus VᵀV=rm I. Set

    A = V Vᵀ/m = r Q,          E = I−A.

The diagonal of A is one. Within each basis the off-diagonal entries vanish. Between different bases the entries are ±1/q. Thus Q is an orthogonal projection with diagonal 1/r and absolute off-diagonal row sum q(r−1)/r. The two blocks A,E have respective widths m,d and masses 1,1/q by using V and I as their respective bounded left and coefficient factors as in the two-scale proof.

On range P, every tensor word containing A vanishes and E^{⊗k} is the identity. For k=2 no order of the four unsplit words works. A⊗A has eigenvalue r², E⊗A and A⊗E have eigenvalue r, and E⊗E has eigenvalue (1−r)². Each exceeds one, so subtracting any first word from I violates positivity. The following bound also covers splitting and regrouping.

## Exact entrywise distance

For q≥r≥4 in the same frame construction and 1≤k≤r/2, the minimum of ‖I−H‖max over positive semidefinite H with PHP=0 is

    f₀ = (r−k)/(r−k + k q (r−1)).                               (2)

This lies between 1/(2kq) and 1/(kq).

For a positive semidefinite H put g=tr(H)/D, b=tr(PH)/D, f=‖I−H‖max. Let Q_i act by Q on factor i and by the identity elsewhere. The commuting projections satisfy I−P ⪯ Σ Q_i, since on a joint eigenvector the right side counts the occupied factors. Consequently

    g−b ≤ Σ_i tr(Q_i H)/D ≤ k [g/r + f q(r−1)/r].

The last bound uses the flat diagonal and absolute off-diagonal row sum. Using g≥1−f gives the more general estimate

    (r−k) ≤ r b + (r−k + k q (r−1)) f.                          (3)

For b=0 this proves the lower bound.

For equality set B=(rI−A)/(r−1), a positive multiple of I−Q with unit diagonal. Take H equal to (1−f₀) times the average of the k products with A in one factor and B elsewhere. This is positive semidefinite and kills range P. The diagonal discrepancy is f₀. For an off-diagonal entry let h≥1 be the number of changed coordinates. If any changed pair is from a single basis the entry vanishes. Otherwise its magnitude before scaling by 1−f₀ is

    (hr−k) / [k (q(r−1))^h].

Indeed a changed coordinate contributes opposite signs for A and B, with B smaller by a factor r−1. The maximum is attained at h=1 since (hr−k)/(r−k)≤2h≤[q(r−1)]^(h−1) for h≥2. Scaling gives exactly f₀ at h=1.

## Cost lower bound and quantitative escape from symmetry

Let H run from I to zero. For each difference use the [block cost](FACTORIZATION.md) with width N and mass a, so its entrywise maximum is at most a. In a Gram chain the current rank is at most N. This also holds with the charged widths of the [ordered remainder formulation](SUFFIX_LIFT.md).

Up to and including the step that first makes PHP zero, every source rank is at least rank P=D(1−1/r)^k≥D/2 by (1). Thus Σ a over these steps is at least f₀ by (2), and

    W ≥ Σ N²a ≥ D² f₀/4 ≥ D²/(8kq).

There is a useful version **without** (1). Stop at the first H of rank at most rank P/2. Before this stop all widths exceed D/4, hence f≤16W/D² there. If W≤D²/(64kq), then f≤f₀/2. By (3), tr(PH)≥D/4. The compression PHP is positive semidefinite with at least half its eigenvalues zero on range P. Therefore

    inf_s ‖PHP−sP‖* = tr(PH) ≥ D/4,

where ‖·‖* is the nuclear norm. For nonnegative s the zero eigenvalues compensate any decrease in absolute distance on the others. Negative s only increases the sum. Every sufficiently cheap positive chain must therefore break the tensor symmetry by a macroscopic amount in this norm.

## Matching positive construction

Use q=r² from now on. For j=0,…,k let H_j be the average of products with A on a uniformly chosen j-subset S of factors and I elsewhere. Then H₀=I, each H_j is positive semidefinite and H_j kills range P for j≥1. Append zero after H_k.

Let F=Vᵀ/√m, so FᵀF=A. For each S let F_S be the product with F at S and I elsewhere. A state X_j with X_jᵀ X_j=H_j is the vertical stack of F_S divided by √C_j, where C_j=binom(k,j). Its width and absolute column sum are

    N_j = D C_j/r^j,       L_j = √C_j m^(j/2).

To move from j to j+1 choose one more factor uniformly outside S. On the unselected factors define R_S as the average of E acting on one factor and I on the rest. Its maximum entry is at most 1/[(k−j)q]. The summands have disjoint entry supports because E has zero diagonal.

After permuting coordinates to group S first, the left block matching F_S/√C_j in the difference H_j−H_{j+1} is

    (Fᵀ)^{⊗j} ⊗ R_S / √C_j.

Indeed averaging over the pairs (S, new factor) gives the uniform law on (j+1)-subsets. The left maximum times L_j is at most 1/[(k−j)q]. At j=k use X_kᵀ as the terminal left factor, giving mass one. All differences are in the span of the original tensor words after expanding I=A+E.

For j<k,

    N_j² a_j ≤ D²/(kq) · (j+1)/4^j,

because C_j/r^j ≤ (k/r)^j ≤ 2^(−j) and k/(k−j)≤j+1. The terminal cost D²/r^(2k) is at most D²/(kq). The cube roots sum geometrically up to the indicated polynomial factor. This proves the upper bound under common normalization and therefore also under independent scaling.

## What this rules out

The base cost is at most 8 d^(8/5). Its unrestricted k-fold product costs at most 8^k D^(8/5). For fixed k≥2 the gap from the symmetry-restricted optimum grows as a power of D. Even splitting tensor words into scalar fractions, sorting them differently and changing their factorizations cannot remove this gap if (1) is retained. This explains why the [unrestricted exponent proof](FACTORIZATION.md) does not directly transfer to the positive model. The [three-factor phase construction](TENSOR_COUPLING.md) breaks (1) for these frames and restores the 8/5 exponent. Existence of a limiting exponent for optimal independent Gram scaling is still open here.

[Exact checks](../experiments/tensor_kernel.py) verify two finite-field frames, a direct stacked factorization, all relevant entry patterns for the sharp distance and 62 averaged schedules. [Lean](../Neo/TensorKernel.lean) checks the scalar occupation inequality, trace rearrangement and first-step obstruction for the error word. The matrix inequalities, asymptotic cost and matching construction are paper proofs.
