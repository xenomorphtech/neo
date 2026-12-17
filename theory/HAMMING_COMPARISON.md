# Sharp cost of quadratic comparison from sign approximation alone

Can a small sign error automatically give a cheap comparison for the [weighted residual test](FRAME_RIGIDITY.md)? There is a sharp obstruction even for nonnegative column-stochastic matrices. Write |C|₁ for the sum of absolute entries.

**Result.** There are n-column matrices V with n/16 rows, column sums one and row sums 16, and t tending to zero, such that

* V admits an approximation H of rank ≤m with ‖V−H‖∞→₁ ≤ nt, where m=κ n/√log n for any fixed κ>0 and n sufficiently large.
* Put X=V/4 and M=XᵀX. Among positive semidefinite contractions C of rank ≤n/4 satisfying

      M ≤ 2t² C + (t²/16) I    on a subspace of codimension ≤3m,       (1)

  the minimum of |C|₁/n is exp(Θ(1/t)). The upper bound even allows zero additive error. The same order holds on every principal restriction retaining at least 7n/8 coordinates, keeping the original n and m in all budgets.

[Every such rank-m fit](#every-comparably-accurate-low-rank-fit-has-large-entry-mass) even at a fixed multiple of this error has |H|₁/n ≥ exp(Ω(1/t)).

The order of m agrees with the rank scale at the logarithmic lower order. The weights in X correspond to A=1 and b_i=16. The residual (V−H)/(4t) is a contraction. Thus uniform weights certify the bilinear estimate at scale nt with constant one.

This isolates a limitation of using the sign approximation, row and column sums, and dimensions alone. At g≈(log n)^(1/4) the first branch of the frame inequality needs a lower bound of order t^(−3/4) on the log mass. This example already forces order 1/t at comparison scale √2 t. It does **not** supply a low-cost identity decomposition. In particular it does not enforce the decay in available column mass at large block widths. The unrestricted sign question for actual middle stacks remains open.

## Product construction

Let J tend to infinity through integers. Use natural logarithms and put

    d=(16^J J!)²,       q=16d,       n=q^d,       t²=J/d.

Columns are words of length d over q symbols. For each coordinate and each fixing of the other coordinates take the indicator row of the corresponding line divided by d. This gives V with dn/q=n/16 rows. Write A_i for orthogonal averaging in coordinate i. Then

    M = (1/d) Σ A_i.

Indeed each pair on a common i-line contributes 1/(16d²)=1/(dq). Splitting each coordinate into constants and mean-zero vectors diagonalizes M. The level with exactly j constant coordinates has eigenvalue j/d and relative dimension

    p_j = binom(d,j) (q−1)^(d−j) / q^d.

Let P_j denote its projection. We have

    p_J = d^(−1/2) (1−1/q)^(d−J) ∏_{i=0}^{J−1}(1−i/d)
        ∼ exp(−1/16) / √d.

The successive probability ratios above J are at most d/((J+1)(q−1)), so Σ_{j>J} p_j = O(p_J/J). Since log q is of order J log J, we have

    n Σ_{j>J} p_j = o(m),        m = o(n p_J).

Use H=V Σ_{j>J} P_j. The residual has operator norm 4t, giving sign norm ≤nt by Cauchy–Schwarz. A product of balanced signs on d−J coordinates, constant on the others, lies on level J. Each of the J constant coordinates gives n/q line sums of magnitude q/d, the rest zero. The resulting norm is nt². An earlier version incorrectly claimed equality at nt from this input. The order nt follows from the lower bound below.

## Why even nonsymmetric choices of the exceptional space cannot help

Let c_j=tr(C P_j)/(n p_j). These numbers lie in [0,1]. From rank C≤n/4 and p₀≥1−d/q=15/16 we get c₀≤4/15. On the intersection of level J with the subspace in (1), every unit vector has C-energy at least 15/32. The intersection loses at most 3m dimensions. Positivity gives c_J≥7/16 eventually, hence

    c_J−c₀ > 1/6.                                                   (2)

No invariance of C or the exceptional subspace was used. In fact the proof needs only tr C≤n/4 in place of the rank condition.

### Arbitrary deletion of up to n/8 columns

Write D₀ for the diagonal projection retaining the selected coordinates and extend C by zero. Test (1) on vectors D₀v for v on level J. This imposes at most 3m linear constraints on v. Write r₀=n p_J. Since P_J has constant diagonal p_J, the compression of D₀ to level J has trace ≥7r₀/8. Its squared Frobenius norm is at least (7/8)² r₀ by Cauchy–Schwarz. Dropping up to 3m orthonormal directions costs at most 3m in this squared norm since D₀ is a contraction.

Now M≥t² P_J. Summing (1) on the retained level directions and using positivity on the omitted ones therefore gives

    2 c_J ≥ (7/8)² − 3m/r₀ − 1/16.

Hence c_J≥1/3 eventually. We still have c₀≤4/15, so the gap exceeds 1/16. In the polynomial argument below the difference after truncation then exceeds 1/48, which only changes constants. For the upper bound restrict the full comparison matrix to the same coordinates and intersect its good subspace with the coordinate subspace. Neither rank nor entry mass increases.

## Distance shells turn entry mass into a degree bound

For words x,y at Hamming distance ℓ the entry P_j[x,y] is p_j times

    K_ℓ(j) = Σ_i binom(j,i) binom(d−j,ℓ−i) (−1/(q−1))^(ℓ−i) / binom(d,ℓ).

To see this, choose the j constant coordinates uniformly. On a differing coordinate the constant projector has off-diagonal to diagonal ratio one, and the mean-zero projector has ratio −1/(q−1). Average their product. In particular K_ℓ is a polynomial of degree at most ℓ in j, using falling factorials for the binomial coefficients.

For integers 0≤j≤d/4,

    |K_ℓ(j)| ≤ (1/(q−1) + j/d)^ℓ ≤ 3^(−ℓ).

Indeed bound each absolute ratio by 1/(q−1) plus the indicator of a constant coordinate. In the product expansion the probability that any specified h coordinates are all constant is at most (j/d)^h.

Let b_ℓ be the signed sum of C entries at distance ℓ divided by n. Then

    c_j = Σ b_ℓ K_ℓ(j),      Σ |b_ℓ| ≤ B=|C|₁/n.

Truncate after r=⌈log₃(48(1+B))⌉ shells to obtain a polynomial P. At integer points from 0 to D=d/4 the error is at most 1/48. Thus |P|≤2 there and P(J)−P(0)>1/8.

For completeness put s=max |P| on the continuous interval [0,D]. Then max |P'|≤u s for u=4r²/D. Indeed on [−1,1] the endpoint derivative bound r² follows by Lagrange interpolation at the extrema cos(iπ/r). At 1 the basis derivatives have signs (−1)^i by the product formula, so their absolute sum is the derivative of the Chebyshev polynomial there, r². Reflect for the other endpoint. For any point of [0,D] apply this on the longer subinterval having that point as endpoint and rescale.

If u>1/2 we already have r≳√d. Otherwise comparison with an adjacent integer gives s≤2+u s≤2+s/2, hence s≤4. The mean value theorem now gives

    1/8 < J u s ≤ 16 J r²/D.

In either case log(2+B)≳√(d/J)=1/t, proving the lower bound. This step bounds actual entry mass even when shell sums undergo cancellations.

## A matching universal upper bound

For any positive contraction M with induced 1-norm ≤1, rank ≤n/4 and at most 3m eigenvalues above t², take the smallest power of three k≥4/t (0<t≤1). Use the [triple-angle polynomials](TRACE_FILTER.md#constructing-the-test) and write h_k=H_k/k. Set

    C = I − h_k(M)².

This is a positive contraction vanishing on ker M. Its induced 1-norm is ≤1+7^(k−1), so |C|₁/n≤exp(O(1/t)). For 0≤x≤t² we claim 1−h_k(x)²≥x/(2t²).

If k²x≥2 then h_k²≤1/2. Otherwise put a=k/3, z=h_a(x)² and y=a²xz≤2/9. The recurrence gives h_k²=z(1−4y/3)². If z≤1/2 the claim follows immediately. If z>1/2, then

    1−h_k² ≥ 1−(1−4y/3)² ≥ 4y/3 ≥ 2k²x/27 ≥ x/(2t²).

The claim proves (1) on levels at most t² with zero additive error. The product example satisfies all these assumptions since M is an average of coordinate averages. This completes the matching bound.

## Every comparably accurate low-rank fit has large entry mass

For each fixed K≥1, the same family satisfies

    rank H ≤ m,    ‖V−H‖∞→₁ ≤ Knt   ⇒   |H|₁/n ≥ exp(Ω_K(1/t)).     (3)

This is a lower bound only. The truncation above shows that the hypotheses are attainable. The matching upper bound in the main result concerns comparisons.

Put D=V−H and B=|D|₁/n. Take the [probability weights](FREE_APPROX.md#1-weights-from-the-sign-error) for D and set ε=1/64. Discard columns with probability above 1/(εn), and rows with probability above 16/(εn) or absolute row sum above 16B/ε. Let Q,R be the respective coordinate projections. The discarded fractions are at most ε and 2ε. For L=RDQ/4 we have

    ‖L‖op ≤ a t,       a=K_G K/ε,       |LᵀL|₁ ≤ n B²/ε.

The first bound follows by testing the probability factorization on unit vectors. The second follows by summing squared absolute row sums. Define C=LᵀL/(at)² and use the same c_j as above.

First c₀=o(1). On the kernel of RHQ the matrix L equals RXQ. The remaining at most m orthogonal directions contribute at most m to tr C. Hence

    tr C ≤ m + ‖X‖F²/(at)² = m + n/(16 a² J) = o(n),

using the diagonal of M. This argument replaces the rank estimate for c₀, which would give too large a constant here.

Next let P=P_J, r₀=tr P. The loss from removing rows satisfies

    ‖(I−R) X P‖F² ≤ 2ε t² r₀

by transitivity on lines and ‖XP‖F²=t² r₀. For the columns put S=I−Q. Then

    ‖X S P‖F² = Σ_{x,y discarded} M[x,y] P[y,x] ≤ ε t² r₀.

Indeed M vanishes beyond distance one and is nonnegative. On distance one the projector entry divided by p_J is (qJ/d−1)/(q−1)>0. Thus one can extend the y sum to all words and use the constant diagonal of MP=t²P.

Let P' project onto level J intersected with ker(RHQ). Since rank P'≥r₀−m, the triangle inequality yields

    ‖L P'‖F = ‖R X Q P'‖F
       ≥ t √(r₀−m) − (√(2ε)+√ε) t √r₀ ≥ t √r₀/2

eventually. In particular every rank-m fit has sign error at least a constant times nt. Indeed repeat the operator estimate with the actual normalized sign error δ in place of Kt. Then ‖L P'‖F≤(K_G/ε)δ√r₀, so δ≥εt/(2K_G).

Returning to fixed K, we have c_J≥1/(4a²). Apply the distance-shell argument with truncation error 1/(32a²) and c₀≤1/(16a²). This gives log(2+|C|₁/n)≳_K 1/t. Since |C|₁/n≤B²/(ε a² t²), the polynomial loss in t can be absorbed into the exponential. Finally |H|₁/n≥B−1 proves (3).

## Verification and scope

[Tests](../experiments/hamming_comparison.py) check the explicit line matrix, projector entries, rational shell decay and degrees, probability estimates and 64 filter scales. [Lean](../Neo/HammingComparison.lean) checks the level gap, truncation loss, grid interpolation arithmetic and degree implication. The asymptotics and matrix arguments are paper proofs. The shell formula is the elementary product-space form of the classical Krawtchouk polynomials. Priority for the comparison statement is unverified.

[Changing the alphabet and the critical level](WIDTH_PRODUCT.md) places the block at the budgeted middle width and gives matching lower and upper bounds on fit mass in that regime.
