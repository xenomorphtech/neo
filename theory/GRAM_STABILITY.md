# A rotation-invariant lower bound for Gram corrections

**Theorem.** Consider any finite sequence of real matrices X_j with d columns and N_j rows, starting with I_d. End with a zero state. At each step represent the Gram difference by

    X_jᵀ X_j − X_{j+1}ᵀ X_{j+1} = U_j X_j.

Use a single normalization for the left factor of each block, so its mass is

    a_j = ‖U_j‖max L_j,        L_j = max_i ‖X_j[:,i]‖₁.

Then the [matrix cost](FACTORIZATION.md) satisfies

    W ≥ Σ N_j² a_j ≥ 2^(−18) d^(14/9).                          (1)

This covers arbitrary depth, width increases, rotations, scaling, real signs and singular maps. It needs neither of the two assumptions in the [earlier signed theorem](SIGNED_BARRIER.md). The price for the larger class is a smaller lower exponent.

The [Walsh construction](WALSH.md) uses exactly this normalization. Thus the exponent of the infimal cost in this class, if it exists, is bracketed by

    14/9 = 1.555555…    and    1.556595837442…

The bounds apply to the lower and upper limits separately. Existence for the unrestricted cost does not imply existence for this class. The unrestricted smooth exponent still has only the lower bound 5/2 from this programme. An arbitrary identity decomposition need not share its right factors with the Gram states in the displayed way.

## Stability lemma

Write ‖·‖* for the nuclear norm (sum of singular values), and ‖·‖F for the Frobenius norm. Suppose A is a positive semidefinite d × d matrix of rank r≤d/16 with

    ‖A−I‖max ≤ f,          1/√d ≤ f ≤ 1/8.

If X has N rows, B=XᵀX and ‖B−A‖* ≤ d/64, then

    N ≥ 1/(16 f²),        max_i ‖X[:,i]‖₁ ≥ 1/(8√f),       ‖X‖F² ≤ 2d.     (2)

The last bound follows from the trace. For the first, let P project onto the range of B. Then

    3d/4 ≤ tr B ≤ tr(PA) + d/64 ≤ √N ‖A‖F + d/64,
    ‖A‖F ≤ √d + df ≤ 2df.

For the absolute column sum, pad X with zero rows if necessary. Use a polar factorization X=Q√B with QᵀQ=I and put Z=Q√A. Then

    ‖X−Z‖F² ≤ ‖B−A‖*.

This is the [Powers–Størmer inequality](https://arxiv.org/pdf/1403.1424). For completeness set D=√B−√A. The trace of sign(D)(B−A) equals tr |D|(√B+√A) by writing B−A=D√B+√A D and cycling the trace. In an eigenbasis of D, the diagonal entries of √B+√A dominate the absolute eigenvalues of D. Thus the trace is at least tr D² and at most ‖B−A‖* by norm duality.

For a row z of Z let w be the corresponding diagonal of the projection onto the column space of Z. Then 0≤w≤1 and the w sum to r. Take S={i : z_i² ≥ 2f}. The squared norm of this restricted row satisfies

    2f |S| ≤ ‖z_S‖₂² ≤ w ‖A_SS‖op ≤ w(1+f |S|).

For the middle inequality project the row coordinate vector into the column space before applying the transpose of the restricted matrix. The last inequality follows from the entry bound. Consequently ‖z_S‖₂² ≤ 2w, so the total energy on all large entries is at most 2r in **every** coordinate system, even after expansion. This estimate is where the small rank matters.

On the remaining entries Z_light, expand Z=X+(Z−X) in the inner product with Z_light. With L=max_i ‖X[:,i]‖₁,

    3d/4 ≤ ‖Z‖F² ≤ 2r + √(2f) d L + ‖Z‖F ‖Z−X‖F
                     ≤ d/4 + √(2f) d L + d/4.

This proves (2). For comparison, the full-rank identity meets the entrywise approximation bound for arbitrarily small f but has L=1.

## Proof of the theorem

In fact use the weaker block charge

    b_j = max(‖U_j X_j‖max, ‖U_j‖F L_j / √(d N_j)) ≤ a_j.

We prove (1) with b in place of a. Put C=Σ N_j² b_j. For bounded dimensions d<512 the diagonal of the telescoping sum gives C≥1, sufficient for the stated constant. Suppose otherwise that C<2^(−18)d^(14/9). Set f=d^(−4/9).

Stop at the first state of width below d/16, counting the final zero state as width zero. Every preceding difference has maximum entry bounded by its charge, so the Gram matrix A here satisfies

    ‖A−I‖max ≤ 256 C/d² ≤ f.

In particular the stop cannot already be at zero. This A is the fixed reference for all subsequent steps.

While the current Gram stays within d/64 in nuclear norm of A, (2) gives, suppressing subscripts,

    ‖U X‖* ≤ ‖U‖F ‖X‖F
            ≤ 8√2 d √(N f) b
            ≤ 1024 d f^(7/2) N² b.

The first inequality follows from the dual operator norm and Cauchy–Schwarz. The last uses N≥1/(16f²). Summing through the first hypothetical exit costs at most

    1024 d f^(7/2) C < d/64,

because f^(7/2)=d^(−14/9). Thus the chain cannot exit. This contradicts its zero endpoint since ‖A‖*=tr A ≥ 7d/8.

## Independent column scaling and the remaining gap

If each left column is normalized separately let a'_j be the resulting mass. It still bounds the maximum entry of the difference. Hence (1) holds with a' and a factor 1/H on the right whenever

    ‖U_j‖F L_j ≤ H √(d N_j) a'_j,           H ≥ 1.

This test is sufficient even if a few entries of U are large. A chain costing at most d^(14/9−δ) with independent scaling must violate the test for every H < 2^(−18) d^δ. The [row concentration analysis](ROW_CONCENTRATION.md) gives an invertible example where this ratio diverges at low cost and a separate spectral test that tolerates independent scaling. The [ordered formulation](SUFFIX_LIFT.md) identifies the independently scaled optimum within a factor four using positive semidefinite remainders. For [graph chains with independent scaling](FIBER_CHARGE.md), a local symmetry argument recovers 14/9 without this ratio test. Whether scaling improves the exponent remains open. That issue and the absence of Gram structure in unrestricted decompositions are separate obstacles.

[Varying the coefficient weights](WEIGHT_SWEEP.md) proves W ≳ n^(3/2) (log n)^(1/4) (log log n)^(1/8) for all independently scaled Gram chains, and a necessary negative spectrum condition in the unrestricted case.

## Checks and related results

[Lean](../Neo/GramStability.lean) checks the restricted-row scalar bound, the column mass implication and the scalar square-root energy inequality. [Diagnostics](../experiments/gram_stability.py) check the heavy-row constant on exact simplex examples and use floating-point polar decompositions and rotations for the stability estimates. The simplex examples approach the factor two for a single restricted row. They make no sharpness claim about the whole theorem. The full matrix and stopping arguments are paper proofs.
