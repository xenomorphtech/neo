# A limiting exponent for bounded-curvature designs

Write B_d for the [optimal unit-range deletion margin](SMOOTH.md). There is a number β in [5/2,2.55659583745) such that

    B_d = d^(−β + o(1)).

The theorem leaves open the numerical value of β and the exact subpower factors. The [polynomial trace test](TRACE_FILTER.md) rules out a constant prefactor at the lower endpoint, giving W_d ≳ d^(3/2) (log d)^(1/4) and B_d ≲ d^(−5/2) (log d)^(−1/4). A finite matrix optimization characterizes β. A second result below determines the optimum exponent for two blocks in that optimization.

## A matrix cost

In dimension d ≥ 1 consider any finite decomposition over the reals

    I_d = Σ_j U_j V_j,     U_j of size d × N_j,    |(U_j)_{ab}| ≤ 1.

Write a_j for the maximum absolute column sum of V_j and omit zero blocks. Define

    W = (Σ_j (N_j² a_j)^(1/3))³,      W_d = inf W.

Equivalently W minimizes Σ N_j² a_j / w_j² over positive widths summing to one, by Hölder with equality at w_j = (N_j² a_j / W)^(1/3). Each entry of U_j V_j is bounded by a_j. Thus 1 ≤ Σ a_j ≤ W. Taking one identity block gives W_d ≤ d².

For absolute constants and d ≥ 3 we prove

    c/(d W_d) ≤ B_d ≤ C (1 + log d)³/(d W_d).                 (1)

### Implementing a matrix decomposition

Use the separator λ, projection P, two signed slots per column, reflection, and concavity bump of [the two-scale construction](TWO_SCALE.md). Partition [1/2,3/4] into intervals of lengths w_j/4. In interval j each signed slot has width w_j/(8N_j). For a column u use curvature 1 ± Pu/6 on the central half, returning linearly to 1 on each side. All the curvature and normalization bounds there apply since ‖Pu‖∞ ≤ 3. The projected columns span the hyperplane since the original matrix sum is the identity.

Splitting about the slot center with radius w_j/(32N_j), and reflecting, gives common gain s_j = w_j²/(2048N_j²). Use the target

    z = 1/4096 · 1 + δ λ/‖λ‖₂²,      δ = 2^(−21)/W.

For deletion i set b = −δ/λᵢ. For each coefficient v in column i of V_j choose the sign of bv and use mass 6|bv|/s_j. The total mass is at most 12·2048 δ W < 1/16. The common gain is at most 12 δ Σ a_j < 1/4096. Top up with the neutral split of gain 1/512 and a singleton. The result is exactly

    1/4096 · 1 + b P eᵢ = z + b eᵢ.

The separating score is δ and ‖λ‖₁ ≤ d. Unit normalization only expands distance. Taking the supremum over decompositions proves the first inequality.

### Extracting matrices from arbitrary witnesses

Take a target at positive distance ρ from the feasible set and witnesses z − tᵢ eᵢ. Mixture with weights proportional to 1/|tᵢ| gives Σ 1/|tᵢ| ≤ 1/ρ. Select n = ceil(d/2) indices J with 1/|tᵢ| ≤ 2/(ρ d). Restrict to those coordinates. Write Lᵢ f = Eᵢ[f(X) − f(Y)] for the signed expectation in witness i. Then

    eᵢ = z_J/tᵢ − Lᵢ F_J/tᵢ,      i ∈ J.

The first term is a single column with entries bounded by one since every coordinate is observed in another deletion. The affine interpolant through the endpoints contributes zero to Lᵢ.

Refine the endpoint interpolant dyadically until there are D = 2^ceil(log₂ d) subintervals. At each refinement with N old intervals, the change is a sum of N triangular hats multiplied by the midpoint discrepancies from the previous interpolant. Each discrepancy vector has sup norm at most K/N² with K = 12·(3/2)²/8 by interpolation. Use these vectors divided by K/N² as columns. The coefficient of hat h for witness i is −K Lᵢ h/(N² tᵢ). Nonnegative hats sum pointwise to at most one, so Σ_h |Lᵢ h| ≤ 2. Consequently N² a ≤ 4K/(ρ d) for this block.

For the remaining interpolation error R use n columns −D² Lᵢ R_J/(2K), bounded by one. The coefficient matrix is diagonal with entries 2K/(D² tᵢ), giving the same cost bound since n ≤ D. This last block makes the decomposition exact even for witnesses with off-grid support.

There are ceil(log₂ d)+2 blocks. Hence W_n ≤ C (1+log d)³/(ρ d). Duplicate each block diagonally to obtain I_{2n}, doubling column counts and preserving the mass bounds. Restricting to d coordinates gives W_d ≤ 4 W_n. Taking the supremum over ρ proves (1).

## Why the exponent exists

Principal restriction gives monotonicity. Take the Kronecker product of two decompositions, one block per pair. Column counts multiply and the maximum absolute column sums multiply, so the cube-root sums multiply exactly. Taking infima yields W_{de} ≤ W_d W_e.

Set γ = inf_{m≥2} log W_m / log m. Fix m and take k = ceil(log d / log m). Then

    γ ≤ log W_d / log d ≤ k log W_m / log d.

Taking the upper limit in d and then the infimum over m proves convergence to γ. By (1), β = 1 + γ. In particular any **single finite** decomposition with W < d^(8/5) improves the two-block exponent for smooth designs. Conversely β < 13/5 implies such a finite certificate exists.

## How much can a fixed number of blocks buy?

For at most r blocks every decomposition satisfies

    W ≥ (d/2)^[ (3/2)/(1−4^(−r)) ] / 4.                       (2)

To prove this, order blocks by increasing x_j = N_j/w_j for the optimal widths. Then a_j = W w_j/x_j². The first j blocks have rank at most Σ_{l≤j} w_l x_l ≤ x_j. After j−1 blocks the remainder has maximum entry at most W/x_j².

Here is the elementary rank estimate needed for that remainder. If A has rank m ≤ d/2, let Q project orthogonally onto its range. Then

    d−m = tr((I−Q)(I−A)) ≤ d(1+√m) ‖I−A‖max.

Indeed the entrywise absolute sum of Q is at most d times its Frobenius norm √m by Cauchy–Schwarz. For broader approximate-rank results see [Alon, Perturbed identity matrices have high rank](https://web.stanford.edu/class/cs114/readings/JL-Alon.pdf). The argument here needs only the displayed estimate.

Start at x₀ = 1. Up to and including the first x_j ≥ d/2, the preceding partial rank is at most x_{j−1} and at most d/2 (zero initially). Thus

    W/x_j² ≥ 1/(4√x_{j−1}),       x_j ≤ (4W)^(1/2) x_{j−1}^(1/4).

Such a crossing must occur since the final rank is d. Iteration gives d/2 ≤ (4W)^[(2/3)(1−4^(−r))], proving (2) for d ≥ 3. Smaller d follow from W ≥ 1.

| Maximum blocks | Necessary exponent of W | Matching upper bound |
|---|---|---|
| 1 | 2 | Identity |
| 2 | 8/5 | [Two scales](TWO_SCALE.md) with U₁=V, V₁=Vᵀ/m, U₂=q(I−A), V₂=I/q |
| 3 | 32/21 | [Upper exponent 36/23](CASCADE.md), gap open |
| Unrestricted | 3/2 | [Upper exponent ≈ 1.55659583744](WALSH.md), gap open |

In the second row W ≤ 4(m²+d²/q) by convexity. Thus the two-block optimum is Θ(d^(8/5)). This lower bound applies to the matrix cost. A general smooth design yields a logarithmic number of blocks, so the two-block restriction cannot be imposed on it. Taking r unrestricted gives γ ≥ 3/2, consistent with the independent [projection bound](SMOOTH.md). The [Walsh construction](WALSH.md) gives γ ≤ p < (√17−1)/2 < 36/23 < 73/46 < 8/5.

There is also a constant-free consequence for every finite dimension. Since γ is an infimum, W_d ≥ d^(3/2) exactly as an inequality. Equivalently every such identity decomposition satisfies

    Σ_j N_j^(2/3) a_j^(1/3) ≥ √d.

Any constant loss in the lower bound disappears on tensor powers. The three-block construction rules out raising the right side to d^(8/15) universally.

A [separate lower bound](GRAM_STABILITY.md) gives exponent 14/9 when each block uses a Gram state as its right factor and a single normalization for its left factor. The dyadic extraction above does not establish those properties.

The [coefficient concentration theorem](ROW_CONCENTRATION.md) applies without Gram assumptions. A cost W ≤ d^(3/2+ε) requires Ω(d^(1−2ε)) independent coefficient rows of effective support O(d^(10ε)) for fixed 0≤ε<1/2.

The [ordered remainder formulation](SUFFIX_LIFT.md) adds a charge for the span of the remaining coefficient rows at a loss of at most a factor sixteen. It also identifies the corresponding positive semidefinite problem with independent Gram scaling up to constants.

## Next test and verification boundary

For a three-block attempt, the recurrence suggests counts d^(16/21), d^(20/21), d and coefficient budgets 1, d^(−8/21), d^(−10/21), up to constants. The second block must approximate the first residual with that small absolute coefficient budget. An entrywise low-rank approximation alone misses this condition.

[Lean](../Neo/Dictionary.lean) checks tensor reconstruction and absolute mass multiplication. [The exact script](../experiments/dictionary_cost.py) extracts dyadic blocks for quadratic functions with disjoint C² bumps and tests a tensor product. These fixtures use unnormalized scores and test the algebraic step. The analytic comparison, limit and rank recurrence are paper proofs. No claim of novelty is made.
