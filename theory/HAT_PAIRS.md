# Quantitative independence across cuts using pairs of hats

Work with the original smooth design, without a general position assumption. Use the [persistent hat setup](HAT_PERSISTENCE.md), including the normalized first direction b. Take two eligible nested endpoint spaces S₁⊆S₂ containing b and the partial sum through H, both of dimension at most (1−ε)n. Use a common mesh T satisfying the [refinement rule](HAT_REFINEMENT.md#1-a-rank-dependent-stopping-rule) at the larger dimension. Define

    s=floor((ε/(256a))²),     τ=ε/(16a),     d₀=ε^(3/2)√n/(128 T).

**Result.** For sufficiently large n, one can choose Ω(s) disjoint pairs of genuine hats above J and form one convex combination y of the two left columns per pair. Write v' for its matching coefficient row transposed under the exact change of basis below. For every S₁⊆S⊆S₂ and every real coefficient vector z on these pairs,

    ‖proj_{S∩b^⊥} Σ z_i y_i‖₂ ≥ c √n (τ/(16√n))⁴ ‖z‖₂,
    ‖proj_{S^⊥} Σ z_i y_i‖₂   ≥ c √n (τ/(16√n))⁴ ‖z‖₂,
    ‖Σ z_i v'_i‖₂              ≥ c a (ε d₀/(16a))⁴ ‖z‖₂.               (1)

The represented matrix is unchanged. Per-level column charges increase by a factor at most four. The new columns are combinations of two actual discrepancies, and generally are not individual midpoint discrepancies. No final interpolation column is used.

At fixed ε and g=O((log n)^(1/4)), use S₁ and S₂ as the natural dyadic prefixes just above H and through n/8, rounding the upper scale down. Then s≍n/g² and T can be O(n√g). The lower bounds are of orders at least √n/g⁴ for both left projections and 1/(√n g⁵) for the coefficient rows, across Ω(log log n) successive cuts.

## 1. Choosing the two columns

Let E and F project onto S₁∩b^⊥ and S₂^⊥. Use [the strengthened endpoint selection](HAT_PERSISTENCE.md#5-independence-beyond-the-first-direction-at-the-final-cut) for each space. Throughout the selection avoid the span of all raw rows of Euclidean norm greater than 8a/ε. There are at most εn/8 such rows since the sum of row norms is at most the total absolute mass na. At step j≤s, first remove from S₁ the span of b and the earlier projections of y onto S₁. This costs rank at most j. The resulting stack contains a column whose E projection has distance >τ from the earlier E y columns and whose coefficient row has distance >d₀ from the span of the excluded rows and all previously used raw rows. Indeed that span has dimension at most εn/8+2s≤n−dim S₁−εn/2 eventually, so apply the row error bound to orthogonal projection onto it. There are fewer than T rows.

Next use S₂, removing the span of the earlier F y columns from S₂^⊥. Include the first new raw coefficient row among those to avoid. The same argument gives a second hat, now with the F distance >τ. This ensures disjointness and successive coefficient distances >d₀ for all 2s raw rows.

Call the finer hat (u,v) and the coarser one (w,h), breaking ties arbitrarily. For t in {1/3,2/3,1} set

    y=(u+t w)/(1+t),          v'=(1+t)v.

Project E u and E w off the previously selected E y columns, giving vectors A and B. At least one has norm >τ. At most one of the three slopes can have ‖A+t B‖≤τ/8. Otherwise subtracting two observations at slopes i<j bounds (j−i)‖B‖ by τ/4. Eliminating B bounds (j−i)‖A‖ by (i+j)τ/8≤τ/4, contradicting j−i≥1/3. The same argument excludes at most one slope at the F endpoint. One remaining choice gives both successive distances >τ/16 after dividing by 1+t. The retained v' have successive distances >d₀ as a rescaled subsequence of the raw rows.

## 2. Exact recombination and scale costs

For each pair,

    u vᵀ + w hᵀ = y ((1+t)v)ᵀ + w (h−t v)ᵀ.

Keep y at the finer scale and w at the coarser. The left bound one is preserved. At any level N the fine members increase their charge by at most the original level charge. The coarse members receive added charge at most Σ_{M≥N} Z/M²≤4Z/(3N²), since each donating row is used once. Together with the original bound Z/N² this costs at most 4Z/N². Only selected pairs need be changed.

## 3. Upgrading successive distances to singular bounds

Here is the selection lemma used for (1). Suppose three matrices have s columns each of norm at most one, with successive distances at least δ_j>0 in matrix j. Their singular value products are at least δ_j^s by Gram–Schmidt. Fewer than s/4 singular values can be below δ_j⁴/16. Otherwise the small values contribute at most (δ_j⁴/16)^(s/4) to the product, and the rest contribute at most exp(s/2) since log x≤x²/2 and the squared Frobenius norm is at most s. This contradicts the product bound since √e<2.

The three good right singular spaces therefore intersect in dimension >s/4. Write Π for the projector onto the intersection. Every matrix j acts on every z with norm at least (δ_j⁴/16)‖Πz‖₂. Apply [Spielman and Srivastava, Theorem 2](https://arxiv.org/pdf/0911.1114) to Π with the standard coordinate basis and parameter 1/2. Its squared Frobenius norm is >s/4 and operator norm one. This selects Ω(s) common coordinates on which Π has smallest singular value ≥1/4. Restriction to these coordinates gives all three bounds at once.

Apply the lemma to the E and F projections of the y columns divided by √n and the v' columns divided by 16a/ε. The latter norm bound follows from the initial row exclusion. Projection lengths for every linear combination increase when passing from either endpoint space E or F to the corresponding intermediate projection space. This proves (1).

## 4. When individual hats suffice without perturbation

If dim S₂−dim S₁≤s/2, the same estimates hold for Ω(s) **individual** hats with their unchanged rows. For the first floor(s/2) steps at S₂, include S₂∩S₁^⊥ in the removed space together with b and the previous projections onto S₁. Its total dimension is at most s. Remove the earlier F projections on the other side. Both successive distances now exceed τ for the same hat, and the row selection and singular value lemma apply unchanged. This includes arbitrary chains of intermediate spaces with that total dimension increment.

For larger rank gaps an abstract obstruction to simply intersecting endpoint selections is given by three mutually orthogonal d-dimensional spaces A,B,C. With coordinate vectors a_i,b_i,c_i, take the two families a_i+b_i and b_i+c_i. For the cut A the first family is independent on both sides. For A+B the second has that property. No single column projects nontrivially onto both A and C. This is only a linear algebra example. It does not realize the smooth budgets. [General position](GENERIC_HATS.md) gives exact individual independence over long sequences for arbitrarily close designs, with no uniform lower singular estimate.

## Checks and limits

[Lean](../Neo/HatPairs.lean) checks the scalar elimination and recombination calculations. [Tests](../experiments/hat_pairs.py) include 2401 exact cases, 960 paired selections and 768 comparisons with intermediate projections. The selection lemma and matrix proofs are analytic. The restricted invertibility input is classical and no priority claim is made for this application.
