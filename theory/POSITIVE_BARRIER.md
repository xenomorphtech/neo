# Nonnegative projections have a sharp exponent without frame assumptions

Let p=(√17−1)/2. For any finite chain of **nonnegative real matrices with unit Euclidean columns**, the Gram corrections below satisfy

    W ≥ Σ_j N_j² a_j ≥ d^p / 16384.                             (1)

The [cascade upper bound](CASCADE.md) gives W ≤ C d^p log d for some such chains. This identifies the exponent. Depth is arbitrary, widths can increase, rows may vanish, and every atom may be scaled separately. Neither integrality nor the energy and column mass hypotheses of the [signed result](SIGNED_BARRIER.md) are required.

The restriction is on the factorization. The theorem charges the displayed Gram corrections in their given coordinates. Refactoring a correction, or using an arbitrary [identity decomposition](FACTORIZATION.md), is outside the lower bound.

## Cost model

Start at X₀=I_d. A step takes X of size N × d to Y=GX of size M × d. Set

    U = Xᵀ(GᵀG−I),          YᵀY − XᵀX = U X.

Since G has nonnegative unit columns, GᵀG−I is entrywise nonnegative. Use −U X as a width-N block. Normalize each column h of U separately by its maximum c_h and absorb that scalar in row h of X. Its mass is

    a = max_i Σ_h c_h X_hi.

Zero columns contribute nothing. Keep N as the layer width, including unused coordinates. At the last layer use XᵀX with the same normalization. Telescoping gives I_d. The maximum entry of each increment is at most a. Write B=Σ N²a over all blocks including the terminal one. The [cube-root cost](FACTORIZATION.md) is at least B. The unsigned incidence construction fits by dividing each step matrix by the square root of its degree. Separate scaling can only reduce its cost.

## Two path estimates

Choose an input i uniformly. At a step move from row h to row k with probability G_kh². Define a path's amplitude b as the product of its entries of G, starting at 1. Each partial path has probability b²/d. At a given layer X_hi is the sum of amplitudes of all paths from i to h.

**Concentration on a set of rows.** Write S for the sum of masses of the preceding corrections. Then

    ‖X 1‖₂² = 1ᵀ XᵀX 1 ≤ d + d² S.

For any collection of partial paths of amplitude at most b ending in a set D of rows, their probability is at most

    b Σ_{h∈D} (X 1)_h/d ≤ b √(|D| (1/d + S)).                  (2)

Indeed each path's squared amplitude is at most b times its amplitude. The collection can be selected using the entire past.

**Unique heavy predecessor.** Fix a threshold r>0. At each step discard paths at source rows h for which

    c_h ≥ r² max_i X_hi.

This discards probability at most a/r², even when counted over all paths. For each i the sum of squared amplitudes at h is at most X_hi². On discarded rows r² X_hi² ≤ c_h X_hi, and summing proves the claim.

Each destination row has at most one remaining incoming entry larger than r. Indeed two such entries in columns h,l would give (GᵀG)_lh > r². Hence c_h ≥ r² max_i X_li and conversely, contradicting both rows surviving. This is the step where positivity matters.

Over a segment of consecutive steps, surviving paths using only entries greater than r can therefore originate in at most as many rows as the ending width. Trace each destination backwards along its unique heavy predecessor. The same statement holds for an empty segment. For paths using at least one entry at most r, the amplitude contracts by a factor at most r since all entries are at most one.

## Width thresholds and proof of (1)

Use the [critical schedule](CASCADE.md)

    n₀=1,      s₀=0,          τ_j=2n_j−p,
    n_{j+1}=s_j+2τ_j,         s_{j+1}=s_j+τ_j.

The n_j decrease to p/2. Write c=1/16 and suppose B < c² d^p/64. The terminal width is below c d^(p/2) because XᵀX has diagonal at least one throughout, so the terminal mass is at least one.

Beginning at the input, end segment j at the first layer of width strictly below c d^n_j. Start it where the preceding segment ended. A width drop can cross several thresholds at once, producing empty segments. The terminal width ensures all thresholds are reached. For this segment set

    b_j = 2^(−j) d^(−s_j/2),           r_j = d^(−τ_j/2)/2.

Keep paths initially of amplitude at most b_j, apply the source-row discards with r_j, then discard the survivors using only heavy entries in the segment. All remaining paths have amplitude at most b_j r_j = b_{j+1} at its end.

* **Source-row losses.** Every step in segment j starts at width N ≥ c d^n_j. Its discarded probability is at most 4 d^τ_j a ≤ 4 N²a/(c² d^p). Across all segments the loss is below 1/16.
* **Heavy-path losses.** In segment zero these paths start in fewer than cd input rows, costing at most c. For j≥1 all corrections before the start had width at least c d^n_{j−1}. Thus S ≤ B/(c² d^(2n_{j−1})) ≤ d^(−τ_{j−1})/64. Since τ_{j−1}≤1, (2) bounds the loss by

      b_j √(2c d^(n_j−τ_{j−1})) = 2^(−j) √(2c),

  using n_j−τ_{j−1}=s_j. The bound counts the probability of qualifying prefixes, which also bounds every subset of their continuations.

The sum of all losses is at most 1/16+c+√(2c)<1. But a finite chain must have an empty segment eventually, where every remaining path is heavy by vacuity. This contradiction proves (1).

At fixed depth k the same argument uses q_k instead of p with 2n_k=q_k, provided the schedule decreases and 0≤τ_j≤1 up to k. Include segment k. Since k transitions cannot fill k+1 segments, some segment is empty. For k=1,2,3 the matching exponents are 8/5, 36/23 and 164/105 by the [fixed schedules](CASCADE.md).

## Two different nonnegative maps

The same bound (1) holds for paired states Z,X starting at I,I and advancing to AZ,BX. Here A,B are nonnegative and each corresponding pair of columns has inner product one. Use corrections −U X for U=Zᵀ(AᵀB−I) and terminal ZᵀX. Keep the same column normalization.

For the path probabilities use G_kh²=A_kh B_kh. Let Y be the product of these geometric-mean maps up to the current layer. Cauchy–Schwarz over paths gives Y_hi² ≤ Z_hi X_hi and, summing amplitudes over inputs as well, (Y 1)_h² ≤ (Z 1)_h (X 1)_h. Thus (2) still holds for path amplitudes, since the sum of the latter products is the entry sum of ZᵀX.

Put z_h=max_i Z_hi. Discard rows with c_h ≥ r² z_h. The squared path mass at h for input i is at most Y_hi² ≤ z_h X_hi, giving the same charge. Two surviving heavy predecessors h,l at k would satisfy

    r² z_h > c_h ≥ z_l A_kl B_kh,      r² z_l > c_l ≥ z_h A_kh B_kl.

Both z values are positive on surviving rows. Multiplying and cancelling contradicts G_kh² G_kl² > r⁴. The rest of the proof is unchanged. In particular neither side needs unit columns on its own.

## Consequence for signs

For signed unit-column maps take entrywise absolute values of every map and rebuild the chain from scratch. Call its correction masses a⁺, and use absolute column maxima and absolute coefficient sums for the original signed masses a. If a⁺ ≤ H a in every block, including the terminal one, (1) yields W ≥ d^p/(16384 H). Equivalently a chain with W ≤ d^(p−δ) must have some block where a⁺ ≥ d^δ a/16384 with a⁺ positive. This also covers complete cancellation in a block. The comparison concerns absolute values taken **before** matrix multiplication.

The [Walsh construction](WALSH.md) realizes a strict exponent separation by applying orthogonal changes of coordinates between nonnegative compressions. The intermediate state matrices are still nonnegative. The maps themselves must be allowed to have signs.

## Verification boundary

[Exact experiments](../experiments/positive_barrier.py) enumerate rational paths for 90 chains, including expansions and isolated paths. Another 20 chains use unequal maps. The tests check the entry charges, Gram identity, row-sum estimate and heavy path uniqueness. [Lean](../Neo/PositiveBarrier.lean) checks the scalar contradiction, the discarded-row sum and the light-edge contraction. The probability argument and the width-threshold proof are on paper. No priority claim is made.
