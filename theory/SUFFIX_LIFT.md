# Positive remainders and independent scaling

Two questions arose from the [coefficient concentration test](ROW_CONCENTRATION.md). How restrictive is the requirement that successive Gram states lose directions permanently? Can extra small eigenvalues and concentrated rows by themselves indicate an improvement?

**Results.** With independent atom normalization one can replace the nesting requirement by a dimension charge, within a factor four in cost. A construction can acquire many small eigenvalues and concentrated rows at negligible asymptotic cost. A stronger trace test below measures the contribution of coefficients that meet both spectral subspaces. It also applies to unrestricted decompositions.

## A variational description

Take any ordered [identity decomposition](FACTORIZATION.md) with nonzero blocks D_j=U_j V_j. Use |U_j|≤1 entrywise and write a_j for the maximum absolute column sum of V_j. Define

    A_j = Σ_{i≥j} D_i,      S_j = span of all rows of V_i for i≥j,
    r_j = dim S_j,          M_j = max(N_j,r_j),
    J = (Σ_j (M_j² a_j)^(1/3))³.

Here N_j is the number of columns of U_j. The final empty remainder is zero. Write J₊ for the infimum of J when every A_j is symmetric positive semidefinite. Individual differences may be indefinite. Write G for the infimal cost of [Gram corrections](GRAM_STABILITY.md) with **independent** left-column normalization, starting from I and allowing arbitrary real states and width changes. Then

    J₊ ≤ G ≤ 4 J₊.                                                (1)

For the first inequality, a Gram correction has the form U_j X_j with A_j=X_jᵀ X_j. Every row of every later X belongs to the row space of X_j by kernel nesting. Scaling the coefficient rows preserves inclusion, so r_j≤N_j. Dropping zero blocks cannot increase the charge.

For the converse fix a decomposition and t>0. Put

    B_j = A_j + t² Σ_{i≥j} V_iᵀ V_i.

The range of A_j lies in S_j by symmetry. Thus B_j is positive semidefinite with range exactly S_j. Form X_j by stacking t V_j on top of any r_j-row Gram factor of

    A_j + t² Σ_{i>j} V_iᵀ V_i.

Such a factor exists by the spectral theorem and zero padding. Now X_jᵀ X_j=B_j and the desired correction B_j−B_{j+1} equals

    (t⁻¹ U_j + t V_jᵀ)(t V_j).

Use zero columns on the remaining coordinates. The width is N_j+r_j≤2M_j. Independent scaling gives mass at most (1+t² ‖V_j‖max) a_j, since each of the first N_j left columns has maximum absolute entry at most t⁻¹+t ‖V_j‖max. Prepend the transition from I to X₁ with left factor I−B₁ and right factor I. Its width is d and mass O(t²) for this fixed decomposition. Let t tend to zero, then take infima. This proves (1) without requiring a uniform positive lower bound for t.

The lift can involve arbitrarily large left factors before normalization. It has no claim to preserve a unit-column condition on transition maps or a single common normalization per block.

## Is the dimension charge itself restrictive?

Without positivity or symmetry, let J_all be the infimum over arbitrary orders and decompositions. Then

    W_d ≤ J_all ≤ 16 W_d.                                        (2)

Only the upper bound needs proof. For any given cost W use w_j=(N_j² a_j/W)^(1/3), x_j=N_j/w_j as in the matrix reduction. Group blocks with 2^(b−1)<x_j≤2^b by concatenation, ordering groups by decreasing b. Write h_b for the sum of their w_j. The group has width at most 2^b h_b and mass at most 4 W h_b/2^(2b). Its remaining row span has dimension at most

    Σ_{c≤b} 2^c h_c = 2^b z_b,        z_b = Σ_{c≤b} 2^(c−b) h_c.

These bounds still apply if zero groups are removed. Since z_b≥h_b and Σ_b z_b≤2 over the occupied bins, Hölder gives

    J^(1/3) ≤ (4W)^(1/3) Σ_b z_b^(2/3) h_b^(1/3) ≤ (16W)^(1/3).

In particular the same construction costs at most 64 W in the Gram infimum if the sums over x_j≤2^b are positive semidefinite at all occupied bins. The unrestricted exponent question can therefore be posed using the same functional J as the independent Gram question. The difference is the positivity of the ordered remainders. Sorting does not generally preserve this property.

The [tensor obstruction](TENSOR_KERNEL.md) gives matching bounds for preserving positivity while retaining a particular tensor symmetry. It rules out a direct application of the unrestricted multiplication argument.

## Why counting small eigenvalues can be misleading

Take the first narrow graph state X of the [Walsh construction](WALSH.md), with N=o(d) rows and A=XᵀX. Let E consist of k coordinate rows whose span meets the row space of X only at zero. Such rows exist for k≤d−rank A by extending a basis with coordinate vectors. Choose k≤d/4. Insert a state with rows X and tE immediately before X, replacing the transition from I to X. For large d this is still the first state of width below d/2.

The new Gram matrix A+t² EᵀE has rank rank A+k, and at least k positive eigenvalues at most t² by the min-max principle. The first correction mass increases by at most t². The next correction drops tE and has independent mass t² at width N+k. Its k nonzero coefficient rows have effective support one. The extra cube-root cost tends to zero for fixed d and can be made negligible along the sequence, for example with t=d^(−2).

This realizes both features at the level of counts. It does not improve the original cost and need not give the quantitative escape distances of the earlier theorem. Tiny coefficients contribute too little to force a trace change.

## A test that measures actual contributions

Consider any real decomposition I=E+D+F with ‖E‖max≤f, f≥1/√d and rank F≤1/(256 f²). Write D=Σ u vᵀ with ‖u‖∞≤1. Let A be the symmetric part of I−E. For λ>1 let H be its spectral projector onto eigenvalues at least λ, and put

    L = (I−A)₊^(1/2),        r = √(λ−1).

The positive part is defined by replacing negative eigenvalues by zero before taking the square root. Whenever tr(HA)≥d/2,

    Σ ‖u‖₂ min(‖Lv‖₂, r ‖Hv‖₂)
        ≥ r d/4 − √f Σ ‖u‖₂ ‖v‖₁.                              (3)

In particular a row entirely in either the low or the high subspace makes no contribution to the left side. Reciprocal scaling of an atom leaves both sides invariant.

**Proof.** Let P project onto range H intersected with the orthogonal complement of the row space of F. Then FP=0, and H−P has rank at most rank F. Since ‖A‖F≤√d+df≤2df, the lost trace is at most d/8 by Cauchy–Schwarz. The skew-symmetric part contributes zero against P. Hence tr(DP)=tr(AP)≥d/4. Spectral decomposition gives

    r² ‖Hv‖₂² ≤ vᵀ(A−I)v + ‖Lv‖₂² ≤ f ‖v‖₁² + ‖Lv‖₂².

After taking square roots one can cap the second term at r ‖Hv‖₂. Multiply by ‖u‖₂ and sum, using |vᵀPu|≤‖u‖₂ ‖Hv‖₂.

For an unrestricted instance use the [middle blocks](ROW_CONCENTRATION.md) with upper cutoff d/8, f=64W/d²≤1/16 and lower cutoff m=1/(256 f²). The rank of I−E is at most d/8 by the width budget. Its symmetric part has rank at most d/4, so λ=3/2 gives tr(HA)≥d(1−f)−3d/8≥d/2. No positive Gram hypothesis is needed.

For independent Gram chains use the segment between the first widths below d/2 and m, with f=4W/d² and the same m. If at least d/2 of the trace lies at eigenvalues ≥λ=1+c d f² for fixed c>0, the error on the right of (3) is at most √f d^(3/2) W/m². Dividing by r d gives at most 2^16 W f^(7/2)/√c. Thus when W=o(d^(14/9)) the left side must be Ω(r d). For the unrestricted instance with fixed λ=3/2 the analogous conclusion holds when W=o(d^(17/11)), since the ratio is O(√d W f^(9/2)). These are necessary conditions. Neither case rules out a decomposition with substantial contributions in both subspaces.

[Varying the coefficient weights](WEIGHT_SWEEP.md) proves W ≳ n^(3/2) (log n)^(1/4) (log log n)^(1/8) for all independently scaled Gram chains, and a necessary negative spectrum condition in the unrestricted case.

## Verification boundary

[Exact rational examples](../experiments/suffix_lift.py) lift a non-nested sequence, check telescoping and independent charges, and compare pure low rows with mixed rows on Walsh projections. [Lean](../Neo/SuffixLift.lean) verifies the matrix identity in the lift and the scalar capping inequality. The infimum comparisons, min-max argument and spectral trace proof are paper arguments.
