# One stack of genuine hats across successive cuts

A common collection of interpolation hats crosses a long sequence of prefix spaces at the **same absolute threshold** as the [single-cut theorem](HAT_REFINEMENT.md). The final interpolation error is excluded. The proof uses convexity and unit-range normalization in addition to the matrix budgets. There is no counting loss for the number of cuts.

## 1. Setup and theorem

Use the [direct smooth extraction](FACTORIZATION.md#extracting-matrices-from-arbitrary-witnesses), with n=⌈d/2⌉ selected coordinates, Z=C₀/(ρd), g=Z/n^(3/2)≥1, L=log n, and original dyadic mesh D=2^⌈log₂ d⌉. Use the same constants as in [hat refinement](HAT_REFINEMENT.md):

    0<ε≤1/2,    g≤c ε³ L,     H=C(Z/(ε L))^(2/3) ≤ J=ε n/64,
    a=4Z/J²,    τ=ε/(16a),    K=12(3/2)²/8=27/8.

Work for sufficiently large n. Each normalized left column u of a triangular hat at scale N is the vector of midpoint values minus the endpoint averages on the corresponding cell, multiplied by N²/K. Let b be the negative of the first such column, at N=1.

Take a final orthogonal projector Q of rank r≤(1−ε)n whose range contains b and the column space of the partial sum through H. Let P=I−Q. Choose any dyadic T≥D with T²≥32 Z√r/ε. Define

    σ = ε² √n / (1152 a² r).

**Theorem.** Take just the genuine hats at scales J<N<T for which

    ‖proj_span(b) u‖₂ > σ,           ‖P u‖₂ > τ.                    (1)

Let V consist of their original coefficient rows. For every real matrix A of the same shape with rank ≤n−r−ε n/2,

    Σ_i ‖(V−A)[i,:]‖₂ > ε^(3/2) √n / 128.                         (2)

For **every** subspace S with span(b)⊆S⊆ran Q those same columns have projection onto S longer than σ and projection off S longer than τ. This follows from monotonicity of projection lengths. There is no nesting requirement among the intermediate spaces. If

    r ≤ r₀ = ε √n/(72a) = ε³ n/(72·16384 g),                     (3)

then σ≥τ. Both sides therefore meet the original crossing threshold. The result controls the rank of coefficient rows. The early projections can all lie along a single direction.

## 2. The first midpoint controls later columns

For each selected generator let h be its endpoint chord minus the generator. It is concave and nonnegative, vanishes at the two endpoints 1/2 and 2, and satisfies h(1)=1 by [unit-range normalization](BASIS.md#measurement-design). Since 5/4=(3/4)·1+(1/4)·2, concavity gives h(5/4)≥3/4. Thus

    2/9 ≤ b_i ≤ 1,           −1 ≤ u_i ≤ 0.

The other bounds use convexity and the curvature ceiling. Consequently every normalized hat column satisfies

    ‖proj_span(b) u‖₂ = |⟨b,u⟩|/‖b‖₂
        ≥ 2‖u‖₁/(9√n) ≥ 2‖u‖₂²/(9√n).                          (4)

In particular the columns failing the first test in (1) have norm at most M=√((9/2)σ√n). This is the step missing from a calculation that uses only the number of hats. The cancellation between coordinates permitted for arbitrary signed columns would invalidate (4).

## 3. Filtering only the common rows

Suppose (2) fails. Apply the [prefix filter construction](PREFIX_MIXING.md#2-a-filter-that-sees-only-the-crossing-rows-at-the-wide-end) to the intermediate hats H<N≤J and the rows in (1), using the proposed A. The derivation of the trace deficit uses only the rank and row error of A, the wide column charge ≤a and the intermediate width bound. It applies to this choice of rows and gives a positive contraction R with

    tr(P R) ≥ 27εn/64,             ‖R‖₁→₁ ≤ n^(1/8).

Test the identity by tr(P · R). There are six bounds, in units of εn/64.

| Contribution | Upper bound |
|---|---:|
| Intermediate hats | 4 |
| Filtered common rows | 6 |
| Short perpendicular projections of the remaining hats | 4 |
| Full pairings of the weak first projections | 4 |
| Correction for those weak first projections | 4 |
| Final interpolation error | 4 |

Here are the details. The terms through H vanish. The first two estimates are the intermediate and crossing estimates of [the prefix calculation](PREFIX_MIXING.md#3-the-four-trace-charges), using √2≤3/2. For hats with ‖P u‖₂≤τ the third bound is τ n a=εn/16. The remaining hats have first projection ≤σ. Let B denote their summed product. The fourth bound is

    |tr(B R)| ≤ n^(1/8) n a ≤ εn/16

eventually by the budget hypothesis. To estimate tr(P B R)=tr(B R)−tr(Q B R), each column of B has norm at most M a by the triangle inequality and the absolute column charge. Thus

    |tr(Q B R)| ≤ √r ‖B‖F ≤ √(rn) a M = εn/16,                  (5)

where the equality uses the chosen σ. This proves the fifth bound without requiring Q to commute with R. Finally the error E_T has maximum entry ≤Z/T². As in [the residual estimate](HAT_REFINEMENT.md#2-what-failure-on-a-coarser-mesh-costs), |tr(E_T R)| and |tr(Q E_T R)| each cost at most εn/32, the second by the choice of T. The six bounds total 26 units, contradicting the 27-unit lower bound. This proves (2).

## 4. Consequences for dyadic prefixes

Take S_x to be the span of the shared target column and all genuine left columns through dyadic scale x. Its dimension is at most 2x. For Q projecting onto S_x with H≤x≤r₀/2, all columns in (1) cross every S_y for dyadic 1≤y≤x with both lengths above τ. The refinement needed at r≤r₀ satisfies

    T/D ≲ 1 + (ε g)^(1/4)

when using the smallest admissible T. This follows by substituting (3) into T²≥32Z√r/ε. For fixed ε and g=O(L^(1/4)) at most (log₂ L)/16+O(1) extra levels suffice.

The ratio of the available scale endpoints satisfies

    r₀/H ≍ ε^(11/3) L^(2/3) g^(−5/3).

Hence at fixed ε, for every fixed 0<δ<2/5 and g≤L^(2/5−δ), there are at least (5δ/3) log₂ L−O(1) consecutive dyadic scales **above H** with a common stack of rank Ω(n) and error bound (2). Constants in the count may depend on ε. This conclusion is conditional on that budget range being attainable.

**Nearly full rank at the fourth-root order.** Suppose g=O(L^(1/4)). For any fixed 0<γ<3/44 choose ε=L^(−γ). The premise g≤c ε³ L holds eventually. The ratio above is at least a constant times L^(1/4−11γ/3), so the largest dyadic x≤r₀/2 still gives Ω_γ(log log n) consecutive cuts from H through x. The stack has rank

    > n−O(n/L^γ),

and both projection lengths exceed a constant times √n/L^(1/4+3γ). This permits shrinking the rank deficit at the cost of a smaller crossing threshold. For fixed ε the original threshold is of order √n/g.

**Relative lengths for larger final spaces.** For every eligible Q, including those of rank proportional to n, the columns in (1) have both projection lengths at least (2τ/(9√n))‖u‖₂ throughout the interval of subspaces. This follows from (4), ‖u‖₂>τ and ‖u‖₂≤√n. At fixed ε the relative lower bound is of order 1/g. In absolute units the first-side guarantee in (1) can fall to order √n/g² at proportional rank. Under a uniform positive lower curvature bound, every entry of −u is bounded below by a positive constant by the midpoint estimate, so (4) gives a constant times √n on the first side at every rank.

## 5. Independence beyond the first direction at the final cut

The common stack can be required to carry additional directions at the last cut. Let Q₀ and P₀ be any orthogonal subprojections of Q and P, respectively, each of rank at most

    s=floor((ε/(256a))²)=floor(τ²/256).

In (1) impose the additional requirements

    ‖(Q−Q₀)u‖₂>τ,       ‖(P−P₀)u‖₂>τ.                            (6)

Then (2) still holds for this smaller stack, with the same constants.

**Proof.** In section 3 use only the new stack in the comparison. Partition the remaining wide hats in this order.

* If the second norm in (6) is ≤τ, charge the short part and the P₀ part of P u.
* Among the rest, if the first norm in (6) is ≤τ, use P u=u−(Q−Q₀)u−Q₀u. Charge the full pairing, the short part and the Q₀ part.
* All remaining hats fail the first projection bound of (1). Use the weak-column argument of (5).

The two short charges together are ≤τ n a because they come from disjoint rows. The full pairings in the second and third cases together still cost ≤n^(1/8) n a. For either removed projection the corresponding partial product has Frobenius norm ≤n a by its entry bound. The two extra trace charges together are ≤2√s n a≤εn/128. The previous 26 units out of 27 leave room for this half unit. This proves the strengthened bound.

**Simultaneous selection.** Choose s hats in succession. At each step take Q₀ to project onto the span of b and the previous Q u columns, and P₀ onto the previous P u columns. The ranks are at most s. The previous coefficient rows span a space of dimension at most s≤n−r−εn/2 eventually. Project the current stack of coefficient rows onto this space. By (2) and the fact there are fewer than T hats, some row v has distance greater than ε^(3/2)√n/(128 T) from the space. Choose that row and its column. Both projected column distances exceed τ by (6).

Thus the same s hats are linearly independent as coefficient rows, as P projections and as Q projections after removing span(b). At fixed ε these are Ω(n/g²) hats. These are successive distance bounds. They do not imply uniform lower singular bounds for the entire selected matrices.

## 6. Scope and checks

The theorem supplies one common stack without counting the terminal block, after the rank-dependent refinement specified above. Whether the original mesh always suffices remains open. The positive first projection follows partly from the common normalization direction. Section 5 gives independence after removing that direction at the final cut. It leaves independence at earlier cuts and the unrestricted exponent open.

[Lean](../Neo/HatPersistence.lean) checks midpoint normalization, the coordinate inequality, the rank-charge calculation and the final trace arithmetic. [Tests](../experiments/hat_persistence.py) check 99 rational chord gaps and 96 synthetic systems of nested projections, including noncommuting trace tests and 192 checks with removed subspaces. They do not exhibit a near-optimal design. The functional and matrix arguments are analytic. No priority claim is made.
