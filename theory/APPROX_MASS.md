# The entry cost of low-rank sign approximation

Use the full stack V of middle right factors from [the unrestricted approximation theorem](FREE_APPROX.md#one-fixed-stack). The budget Z is the identity decomposition cost or the [direct dyadic budget](FACTORIZATION.md#extracting-matrices-from-arbitrary-witnesses) for a smooth witness. Write

    g=Z/n^(3/2),    f=C₁ g/√n,    m=1/(256 f²),    A=Z/m²,

where C₁ is a sufficiently large absolute constant. Measure sign error and total entry mass by

    δ=‖V−H‖∞→₁/(nA),          C=1+|V−H|₁/(nA).

Here |·|₁ sums all absolute entries, and the sign norm is the maximum absolute output sum on sign inputs. Since |V|₁≲nA, the quantities C and 1+|H|₁/(nA) agree up to absolute factors.

**Theorem.** Suppose 1≤g≤n^(1/8), rank H≤m and 0<δ≤1/16. For large n,

    log n ≲ min(g⁴ δ^(3/4), g⁵ δ) log(C/δ).                    (1)

At the order g≤K(log n)^(1/4), this implies

    log(eC) ≳_K max(δ^(−3/4), 1/(gδ)).                           (2)

Thus approximations at rank m with vanishing sign error must have exponentially growing normalized entry mass in a power of the inverse error. For instance:

* If C≤(log n)^p with fixed p>0, then δ≳_{K,p}(log log n)^(−4/3).
* If δ≤D/g⁵ for fixed D, then C≥n^c for some c=c(K,D)>0.
* Bounded normalized mass gives a constant lower bound on the sign error. The unrestricted rank-m constant lower bound remains open.

Indeed (1) yields (2) first with log(C/δ) on the left. The term log(1/δ) is o(δ^(−3/4)) as δ tends to zero, and otherwise the constants can be adjusted. A zero error is impossible since then rank V≤m, so I−E would have rank at most 2m and maximum entry error f from the identity, contradicting the [elementary rank estimate](FACTORIZATION.md#how-much-can-a-fixed-number-of-blocks-buy).

## 1. Preserve the spectral estimate while changing the row weights

For the first branch of (1) put B=δ^(−1/2). Use the [same split as before](FREE_APPROX.md#2-adding-the-wider-blocks) into a stack V₀ of middle scales up to Bm, with left factor U, and the remaining wider middle blocks. The widths in the stack sum to at most 2Bm. For the second branch take V₀=V and no wider blocks. Its total width is at most n/8. Write H₀ for the matching rows and D=V₀−H₀. Both |D|₁ and its sign norm are bounded by the corresponding quantities for V−H.

The identity now has the form

    I = E + U D + Σ_{wide i} U_i V_i + F',     F'=F+U H₀,

where ‖E‖max≤f, rank F'≤2m, and the left factors are bounded by one entrywise. For this step rank(U H₀)≤m suffices. In the full-stack branch this can be used even if rank H is larger.

Use the row and column probabilities p,q from the [Grothendieck factorization step](FREE_APPROX.md#1-weights-from-the-sign-error) for D. Keep columns J on which q_j≤8/n and the absolute column sum of D is at most 8CA. At least 3n/4 columns remain. Restrict the identity on both axes to J. For each row v_iᵀ of D before restriction use

    b_i=‖v_i‖₁/C + n A p_i,       X[i,:]=v_iᵀ|_J/√(A b_i).

Set zero rows to zero. Then

    Σ b_i≤2nA,    ‖X‖op≤√8 K_G δ,    ‖Xᵀ X‖₁→₁≤8C².            (3)

The first estimate is immediate. For the second, apply the probability factorization with a unit row test vector divided componentwise by √(A b_i), omitting zero denominators. Its weighted norm is at most 1/(√n A). A unit column vector on J has weighted norm at most √(8/n). The Grothendieck bound therefore yields the stated operator norm. Finally, summing the absolute entries in any column of Xᵀ X costs at most C/A times the corresponding absolute column sum of D. Dividing just the first part of b_i by C keeps the trace budget independent of C. The induced 1-norm is where the entry mass enters.

## 2. A short polynomial forces a large error pairing

Use M=Xᵀ X+Σ h_i (M_i)_{JJ} with the [usual coefficient matrices](TRACE_FILTER.md#constructing-the-test) and the wider-block weights from [the previous argument](FREE_APPROX.md#2-adding-the-wider-blocks). They are B^(−4)w_i for matrix decompositions and B^(−4) Bm/(8N_i) for dyadic extraction. Their sum is at most B^(−4)=δ², even if B is so large that no wider blocks remain. In the full-stack branch the sum is empty. Thus with u=(8K_G²+1)δ² and N=M/u,

    0≤N≤I,    rank N≤n/8,    ‖N‖₁→₁≤9(C/δ)².

Let k be a power of three and P=H_k(N)/k for the [triple-angle polynomials](TRACE_FILTER.md#constructing-the-test). Then P is a contraction, equals the identity on ker N and satisfies P M P≤u I/k². Project by Q onto the row space of F' P and set T=P(I−Q). This kills the new tail. We have

    tr T ≥ |J|−2(n/8)−2m,       |tr(E P Q)| ≤ nf√(2m) ≤ n/8.

As in the [weighted trace argument](FREE_APPROX.md#3-truncating-the-polynomial-on-the-exceptional-space), the total absolute middle trace is at most n√u S/k. Here

    S=A√(2N₀) + Σ_{wide i} a_i √(N_i/h_i),

where N₀ is the stack width. The first term uses (3) and rank X≤N₀. In the first branch S≲√B g⁴ by geometric summation for dyadic widths or the normalized width budget in the matrix problem. In the full-stack branch S≲A√n≲g⁵.

Choose the smallest power of three k≥8√u S, allowing k=1. Then the middle trace is at most n/8, so

    |tr(E P)| > n/8.                                             (4)

In particular k cannot equal 1 because then P=I and |tr E|≤nf. Consequently k≲√u S, which is O(g⁴ δ^(3/4)) or O(g⁵ δ) in the respective branches. This choice avoids any rounding loss at very small δ.

The induced 1-norm of P is at most [63(C/δ)²]^k, by the coefficient sum bound and degree ≤k. Combining (4) with |tr(E P)|≤nf ‖P‖₁→₁ and f=O(n^(−3/8)) gives (1).

## 3. Which large entries matter?

The proof also gives a check on the covariance powers. In either branch there exists 0≤j≤k with

    |tr(E N^j)| > n/(8·7^k),      |N^j|₁ > n/(8 f·7^k).          (5)

Indeed the absolute coefficient sum of H_k/k is at most 7^k. At the logarithmic lower order with δ=o(1), the first branch gives k=o(log n), so j must be positive and |N^j|₁≥n^(3/2−o(1)). This nearly saturates the exponent of the elementary upper bound n^(3/2) for a Euclidean contraction. Large residual entry mass alone does not imply (5). The power must correlate with the specific wide error E on the retained coordinates.

## 4. Removing exceptional rows and columns

In (1) and (2), C may even be replaced by

    C_trim = 1 + min |(V−H)_{Rᶜ,Jᶜ}|₁/(nA),

where the minimum deletes up to floor(m) rows and floor(n/16) columns of the full stack. The sign error δ is still measured before deletion. In particular the large mass cannot be placed entirely on a small set of rows or columns.

To prove it, use the minimizing sets in either branch. Delete the exceptional columns on both axes before the probability and column-sum trimming, and move the D rows in R with their left factors to F'. This adds at most m to its rank. The sign norm on the remaining rectangle cannot increase, by extending inputs by zero and dropping output coordinates. Use the residual mass on that rectangle in the row weights. The retained dimension is at least 11n/16, the new tail rank is at most 3m, and its error charge is at most nf√(3m)≤n/8. The trace lower bound is now 11n/16−n/4−3m, still greater than 3n/8, so (4) and the rest of the proof survive.

## Verification and limits

[Exact examples and numerical checks](../experiments/approx_mass.py) cover four Hadamard systems and 64 planted weighted factorizations. They test the inflated row weights, the two matrix norms, polynomial response and the moment comparison. They do not realize a hypothetical extremal decomposition. [Lean](../Neo/ApproxMass.lean) checks the scalar row bound, two budget branches, trace comparison and moment arithmetic. The matrix and asymptotic arguments are paper proofs. The probability factorization is the classical [Grothendieck theorem](https://arxiv.org/pdf/1101.4195). Priority of these bounds has not been established.

[The quadratic comparison theorem](FRAME_RIGIDITY.md) tests whether the residual can become sparse after changing its weighted row basis.

[Product averages](HAMMING_COMPARISON.md#every-comparably-accurate-low-rank-fit-has-large-entry-mass) exhibit an actual separation between sign error and entry cost for general column-stochastic matrices at the same rank scale. Realizability as a low-cost middle stack is a separate constraint.
