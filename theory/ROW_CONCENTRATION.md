# What independent scaling would have to achieve

There are three results here.

* Low cost alone does not imply the scaling test at the end of [Gram stability](GRAM_STABILITY.md). An invertible example below makes that test arbitrarily bad.
* **Every** [identity decomposition](FACTORIZATION.md) of small cost has many independent coefficient rows with concentrated absolute mass. This restriction is invariant under reciprocal rescaling of individual atoms.
* For independently normalized Gram corrections a lower spectral bound at just one state suffices to recover the cost exponent 14/9. No spectral or normalization assumptions are needed at later steps.

These leave open whether independent scaling improves the optimal exponent.

## A cheap excursion

Let d be a power of four, Q an orthogonal Walsh matrix with constant first row vᵀ, and X=diag(η,1,…,1) Q for 0<η<1. Insert the two steps I → X → I before any Gram chain. Their differences are D and −D, where D=(1−η²)vvᵀ. The first left factor is D. The second is uniquely determined because X is invertible. It has just one nonzero column, −(1−η²)v/η.

Both independently normalized masses are (1−η²)/d. Each adds at most d^(1/3) to the cube root of the total cost. For the return step, the ratio of common to independent mass is (d−1+η)/η. The ratio using the Frobenius test in [Gram stability](GRAM_STABILITY.md) is this quantity divided by √d. Both diverge as η decreases. This example allows general real Gram states, with no unit-column constraint on the transition maps. It preserves the asymptotic exponent of any original chain since W ≥ d^(3/2). Removing the excursion recovers the original chain, so this separation of charges gives no gain in optimal cost.

## A necessary concentration theorem without Gram hypotheses

Use I=Σ U_j V_j, with entries of each U bounded in absolute value by one and a_j the maximum absolute column sum of V_j. As in the [matrix reduction](FACTORIZATION.md), omit zero blocks, set

    w_j = (N_j² a_j/W)^(1/3),       x_j = N_j/w_j.

Then Σw_j=1, N_j=w_j x_j and a_j=W w_j/x_j². Define

    f = 4W/d²,             m = 1/(64 f²).

Assume f≤1/8. The universal W≥d^(3/2) implies m<d/2. For each subspace S of dimension at most floor(m), some nonzero coefficient row v of a block with

    m ≤ x_j ≤ d/2

satisfies the quantitative escape estimate

    dist₂(v,S) / ‖v‖₁ > m²/(2√d W).                             (1)

Thus there are at least floor(m)+1 linearly independent such rows, each of **effective support**

    s(v) = ‖v‖₁²/‖v‖₂² < 4d W²/m⁴ = 2^42 W^10/d^15.             (2)

Effective support measures concentration and need not equal the number of nonzero entries. The conclusions are unchanged if each nonzero left column is first normalized to maximum entry one with the inverse factor put on the matching row. Use the resulting W and block sizes throughout.

**Proof.** Write I=E+D+F with blocks of x_j>d/2, m≤x_j≤d/2, x_j<m respectively. Then ‖E‖max≤f and rank F≤m. Let P project orthogonally off S and the row space of F, identifying row vectors with their transposes. Thus FP=0 and Q=I−P has rank r≤2m. Its entrywise absolute sum is at most d√r by Cauchy–Schwarz. Hence

    tr(DP) ≥ d−r−df(1+√r) > d/2.

Indeed r/d≤1/512 and f√r≤√2/8. Write D as a sum of outer products u vᵀ. Each term contributes at most √d ‖Pv‖₂ ≤ √d dist₂(v,S). Meanwhile

    Σ_{middle rows} ‖v‖₁ ≤ d Σ_{middle blocks} a_j ≤ dW/m².

If (1) failed for every row this would give tr(DP)≤d/2. To get (2), start with S=0 and take successive spans of rows already found. This proves the claim.

**Exponent interpretation.** For W≤d^(3/2+ε) with fixed 0≤ε<1/2 and d large enough, the theorem forces Ω(d^(1−2ε)) independent rows with s(v)=O(d^(10ε)). At the 14/9 threshold these powers are 8/9 and 5/9. In particular an improvement by d^δ over 14/9 forces the count exponent up by 2δ and the support exponent down by 10δ. Near the unrestricted lower exponent 3/2 the rows must be close to maximally concentrated on the exponent scale.

## Independent scaling with a single spectral test

For Gram chains keep the original order. Let A be the first Gram state of width below d/2, regarding the zero endpoint as width zero. Use independently normalized masses a_j, so W is computed after multiplying each row of X_j by the maximum absolute value of the corresponding left column. Assume again f=4W/d²≤1/8. Since Σ N_j² a_j≤W, all preceding corrections together have maximum entry at most f. In particular ‖A−I‖max≤f and A is nonzero.

Stop the middle segment at the first subsequent width below m. Its remainder F is a Gram matrix of rank at most m. The proof of (1) still works with D equal to this middle segment, since its widths are all at least m and Σ a_j there is at most W/m². This version does not require sorting, even if widths increase.

Crucially every selected coefficient row belongs to the range of A. Indeed X h=0 implies X_nextᵀ X_next h=0 by the Gram difference formula, hence X_next h=0. Row spaces are therefore nested. Independent scaling preserves membership. For every selected v,

    vᵀ A v / ‖v‖₂² ≤ 1 + f s(v) < 1 + 2^26 d W² f^9.          (3)

This uses the entrywise bound on A−I. If the smallest positive eigenvalue of A is at least 1+c d f² for a fixed c>0, (3) gives

    c < 2^26 W² f^7 = 2^40 W^9/d^14,
    W > (c/2^40)^(1/9) d^(14/9).

The complementary case f>1/8 already gives W>d²/32. In particular the spectral test works when the positive spectrum is bounded below by a constant times d/rank(A), rank(A)=O(f^(−2)), and d f² grows without bound. The additive one in the test matters for small d f².

## Counting small positive eigenvalues

One can go further by averaging the projections over all the middle rows. Fix λ>1 and let k count the eigenvalues of A in (0,λ), with multiplicities. If k≤m then

    λ−1 ≤ 2^26 d W² f^8 (√f + √(k/d))².                        (4)

Let Q be the projector onto these low positive directions. Take P as in the trace proof with S=range Q. There is no kernel component in a middle row v. Hence

    (λ−1) ‖Pv‖₂² ≤ (λ−1) ‖(I−Q)v‖₂²
                 ≤ vᵀ(A−I)v + ‖Qv‖₂² ≤ f ‖v‖₁² + ‖Qv‖₂².

For each coordinate i, the sum of |v_i| over all middle rows is at most W/m². Thus

    Σ_v ‖Qv‖₂ ≤ Σ_i ‖Qe_i‖₂ Σ_v |v_i| ≤ √(dk) W/m².

Insert the square-root bound on ‖Pv‖₂ into d/2 < tr(DP) ≤ √d Σ_v ‖Pv‖₂. Squaring yields (4). This argument uses the common coordinate budget of all the rows. Linear independence of low-Rayleigh-quotient vectors alone would not give an eigenvalue count.

In particular, setting λ=1+c d f² shows that a chain of cost W≤d^(14/9−δ), for fixed c>0 and 0<δ≤1/18, requires

    k = Ω_c(d^(5/9+8δ)).

Indeed if k>m then m=d⁴/(1024 W²) already suffices. Otherwise use (√f+√(k/d))² ≤ 2(f+k/d) in (4). This gives k ≥ c d/(2^27 W² f^6) − df. The first term is at least a constant times d^(5/9+8δ) and df≤4 d^(5/9−δ). This test allows exceptional small positive eigenvalues. It remains open whether enough of them can be used to beat 14/9.

[Positive remainders](SUFFIX_LIFT.md) shows that the two counts alone can be manufactured cheaply and derives a stronger test weighting the contributions of the coefficient rows.

## Verification

[Exact tests](../experiments/row_concentration.py) check nine invertible excursions and the projection argument on four systems of pair contrasts, including repeated removal of previously selected directions. The contrast fixtures exercise the trace lemma with their actual entry error and a prescribed cutoff. They do not certify near-optimal W. [Lean](../Neo/RowConcentration.lean) checks the quadratic-form charge and the scalar sum argument that extracts a witness. The rank estimates and asymptotic implications are paper proofs.
