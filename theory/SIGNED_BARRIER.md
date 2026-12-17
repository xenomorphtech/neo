# A sharp exponent for a class of signed projections

The [repeated sparse projections](CASCADE.md) attain the optimal exponent **within a class of Gram decompositions**, even allowing arbitrary signs, unequal supports and arbitrary depth. The proof replaces a sufficient overlap estimate with a necessary energy estimate on the actual matrices.

Let p=(√17−1)/2. For the cost W of the decomposition specified below,

    W ≥ d^p / (16 H^(3/2)).                                      (1)

Here H measures two possible losses along the chain. Both can be kept bounded in an unsigned construction attaining W ≤ d^(p+o(1)). There are signed constructions with H=d^o(1) and the same exponent. Thus changing signs alone while retaining these estimates cannot improve p. This leaves the [unrestricted identity cost](FACTORIZATION.md) open.

The [nonnegative result](POSITIVE_BARRIER.md) removes both hypotheses for nonnegative maps. It also allows independent column normalization and arbitrary real entries of the indicated sign.

The [Walsh construction](WALSH.md) beats this exponent outside the hypotheses. Its natural integer representation loses a polynomial factor in column mass at the first transpose.

A [rotation-invariant lower bound](GRAM_STABILITY.md) gives exponent 14/9 without either hypothesis, retaining the common block normalization.

## Model and hypotheses

Start with X₀=I_d, T₀=1, N₀=d. Each step replaces an N × d integer matrix X by Y=GX with M<N rows. The integer matrix G has columns of common squared length t>0. Update T to tT. Write

    R = I_N − GᵀG/t,        U = XᵀR,        L = max_i ‖X[:,i]‖₁.

Use the exact expansion

    XᵀX/T = U X/T + YᵀY/(tT).

The correction is a width-N block of mass a=‖U‖max L/T, using the normalization by a single scalar from the [cascade](CASCADE.md). Terminate with XᵀX/T as one block of mass ‖X‖max L/T. Count W by the cube-root formula for these blocks, without further refactoring. Coordinates can have either sign. No randomness is assumed in (1).

For each **nonterminal** step require, with the same H≥1,

    L ≥ T/H,               ‖Xᵀ R‖_F² ≥ dT/(HN) · ‖R‖_F².       (2)

The second condition tests energy only in the directions used by this particular correction. A sufficient condition is the lower frame bound XXᵀ ⪰ dT/(HN) I_N. A single large column suffices for the first condition. The terminal matrix needs neither condition.

## Two necessary inequalities

Set E=‖R‖_F². Since GᵀG/t has trace N and rank at most M, Cauchy–Schwarz on its eigenvalues gives

    E = ‖GᵀG/t‖_F² − N ≥ N²/M − N > 0.

Thus U is nonzero by (2). The entries of tU are integers, so ‖U‖max ≥ 1/t even after cancellation. As W≥N²a, we have

    t ≥ N²/(H W).                                               (3)

Also ‖U‖max ≤ HW/N². Bounding the squared Frobenius norm by dN times the squared maximum and using (2) gives E T N² ≤ H³ W². Hence

    1/M ≤ 1/N + H³ W²/(T N⁴).                                  (4)

The additive term 1/N matters for small reductions in width. Dropping it would impose an extra restriction on the chain.

## Arbitrary depth, including very small changes of width

Use the [critical schedule](CASCADE.md) solely for comparison. Take n₀=1, s₀=0 and

    τ_j=2n_j−p,      n_{j+1}=s_j+2τ_j,      s_{j+1}=s_j+τ_j.

In particular n_j decreases to p/2. Suppose W < d^p/(16H^(3/2)). We prove simultaneously

    y_j = d^n_j/N_j ≤ 2−2^(−j),          T_j ≥ 2^j d^s_j.

Both hold initially. By (3), t ≥ 16√H d^τ_j/y_j² ≥ 4 d^τ_j, which propagates the second claim. Multiply (4) by d^n_{j+1} and use the schedule to get

    y_{j+1} ≤ y_j + 2^(−j) y_j⁴/256 ≤ 2−2^(−j−1).

Thus every block, terminal included, has width at least d^(p/2)/2. The triangle inequality on a diagonal entry of the identity gives Σ a ≥ 1. Therefore W ≥ Σ N²a ≥ d^p/4, a contradiction. This proves (1) with constants independent of depth.

The same argument works at fixed depth k with p replaced by the schedule q_k solving 2n_k=q_k, provided n_j decreases through step k. In particular for one, two and three projections the sharp exponents under (2) with H=d^o(1) are 8/5, 36/23 and 164/105. For these depths use the fixed schedules in the cascade for the opposite bounds.

## Why the construction qualifies

Use the independent random supports from the cascade, either with all entries positive on their supports or with independent equiprobable signs there. In the latter case apply the hit-count argument to absolute values. Column sums in absolute value are at most T, so (1) of the cascade and its upper cost estimates still apply.

To enforce the frame bound, stop the growing schedule a little earlier, at the first K with d^τ_K ≤ (log d)^8. This changes only the terminal estimate in the cost proof to O(d^p (log d)^7), still giving exponent p. Write L₀=log d. At every used step the width ratio N/M is at least a constant times

    d^(n_j−n_{j+1}) = (d^τ_j)^((1−λ)/2) > L₀^(4(1−λ)),     λ=2−p.

For j≥1 use the exact ratio of successive unrounded widths T_{j−1} t_{j−1}²/L₀ and T_j t_j²/L₀. Their ratio is t_{j−1}/t_j², which by the degree bounds is at least a constant times d^(τ_{j−1}−2τ_j), with τ_{j−1}−2τ_j = n_j−n_{j+1}. Rounding widths changes this by at most a factor two. The first step follows from N₀=d. Also t/M ≤ L₀/(Tt)=o(1) uniformly, with T≥t₀ after the first step. Fixed schedules with strict width drops have polynomial ratios and t/M polynomially small as well.

For a random column g of G, ggᵀ/t is a positive semidefinite matrix of norm one. Its expectation has diagonal 1/M and off-diagonal zero in the signed case or (t−1)/(M(M−1)) in the positive case. In both cases the smallest eigenvalue is at least (1−(t−1)/(M−1))/M. Apply [Tropp, Theorem 1.1](https://arxiv.org/pdf/1004.4389) to the N independent summands with δ_j=(j+2)^(−2). Except with probability at most M exp(−c δ_j² N/M),

    GGᵀ/t ⪰ (1−δ_j)(1−(t−1)/(M−1)) N/M · I_M.

The failure probabilities tend to zero even summed over O(log log d) levels since 4(1−λ)>2. At each stage we can impose this simultaneously with the hit counts conditional on the preceding X. Multiplying the frame bounds gives XXᵀ ⪰ c dT/N · I_N uniformly. Indeed Σδ_j is finite and the sum of (t−1)/(M−1) is o(1) by the degree and T bounds.

For positive entries L=T exactly. For signed entries, taking traces gives ‖X‖_F² ≥ c dT and the maximum entry in absolute value is at most (20 log d)^j. Therefore some column has absolute sum at least cT/(20 log d)^j. This is enough for H=d^o(1). This argument proves existence in both models and makes no assertion about every sampled chain.

## Why the hypotheses need checking

* An all-ones map of width r from 2r coordinates preserves absolute column mass at the first stage but has rank one. The full lower frame certificate then fails. To see failure of the directional test too, follow it by a map with R annihilating the all-ones vector. For r=8 take four columns (1,2,1,1,1)ᵀ and four columns (1,−2,−1,−1,−1)ᵀ. Their squared lengths are 8 and their sum is (8,0,0,0,0)ᵀ. Thus R is nonzero and XᵀR vanishes.
* For a Sylvester Hadamard matrix A of order r, let B have block rows [A,A] and [A,−A]. Apply [B,B] then [A,A], starting in dimension 4r. Both maps have orthogonal rows of equal length. The product has maximum absolute column sum 2r while T=2r². Thus even an exact frame certificate can lose a factor r in column mass.

[Exact checks](../experiments/signed_barrier.py) test the inequalities with rational arithmetic, certify frame bounds by fraction-free elimination, and check the two examples. [Lean](../Neo/SignedBarrier.lean) verifies the scalar energy and reciprocal-width implications and the normalized induction step. The full argument and the random construction remain paper proofs.
