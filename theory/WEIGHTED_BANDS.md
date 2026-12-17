# Matching the degree bound near the endpoint

Use the [degree surplus model](DEGREE_SURPLUS.md). There are d unit-range convex scores with x curvature at most 12, each of degree ≤d+m. We allow a different design at each dimension. Let P(d,m) be the optimal hidden margin, L=1+log d, and

    x = 2/(R−2/R) = .443404162557…,
    R³−5R²+2=0,       4.9<R<5,       p=2−x.

**Theorem.** Uniformly for 1≤m≤d and d sufficiently large,

    m min(√m,d^x) / (d⁴ L⁹) ≲ P(d,m) ≲ min(B_d,m^(3/2)/d⁴).

Here B_d is the smooth optimum. In particular for m=d^(γ+o(1)) and 0≤γ≤2x=.8868083251…,

    P(d,m) = d^(−4+3γ/2+o(1)).

For larger γ the construction gives exponent at most 4−x−γ for decay. The [previous lower estimate](DEGREE_SURPLUS.md) can be stronger near γ=1 if the unrestricted smooth exponent improves. These statements leave the question at γ=.99 open.

The [overlapping construction](SHIFTED_GRID.md) extends the matching range through γ=.94000891697… by changing the shared width budget.

The upper estimate uses the earlier [simultaneous endpoint tests](DEGREE_SURPLUS.md#1-testing-many-directions-at-the-endpoint). The lower construction assigns each residual its own radius and scales the separating functional according to what each deletion costs. Only the small set of measurements closest to the ends pays the full endpoint price.

## 1. Radii and groups

The [minimal degree theorem](FINAL_SCORE.md) suffices for m≤L⁶, since m^(3/2)≤L⁹. Otherwise set

    Q=min(√m/L²,d^x),       w=p/x>3,       Q^(w+1)≤d²,       m≤Q⁶.

The last inequality uses m≥L⁶ and x>1/6. In particular Q grows. In the [triangular average construction](DEGREE_SURPLUS.md#3-a-polynomial-interpolating-triangular-averages) use the same grid of degree n=d+m−2 and the same central reservation. Choose d fine indices as there. At fine index j with angle θ_j use

    h_j = c₁ sin(θ_j)/(d L²).

The angular change remains O(c₁/(d L²)): on an angular interval of this order the sine is comparable to its central value since the distance to either end is ≳m/d. Thus the derivative estimate and the fine block bounds are unchanged.

Group fine indices by dyadic t=1,2,4,… according to

    t ≤ max(1,d sin(θ_j)/m) < 2t.

There are at most Cmt indices in a group by the angular grid spacing and the chord bound for sine. Their radii are comparable to mt/(d² L²). Empty groups are omitted. The groups use disjoint sets of measurement coordinates, one per fine site.

For the shared directions allow O(L²) blocks of widths N_b≤Q², plus a neutral site. Use coarse runs of length ⌊c₀ m/(L² N_b)⌋ grid points per site, two sites per column for the two signs. These fit the central reservation for small c₀. The minimum length is at least a constant times L², larger than the required C₀ L for large d. The same alternating-sum estimate therefore gives the same interpolation bound O(L²), with physical radii

    h_b ≍ m/(d L² N_b).

Use N_b=1 for the neutral site. Its gain s₀=h₀²/2 dominates all site gains up to a universal factor, including the fine ones. Each curvature request below has sup norm at most two.

## 2. A different graph size for each group

If t≥Q use the identity directly, one residual column e_i per deletion and no shared columns. For t<Q take the largest power of two q≤Q/√t. We need the following decomposition on the group's coordinates:

    I = E + Σ_b U_b V_b,
    ‖E‖max ≲ 1/q,       ‖U_b‖max ≤ 1,
    N_b ≤ q²,           Σ_b N_b² a_b ≲ q^w,

where a_b is the largest absolute column sum of V_b. Each group uses O(L) blocks.

For this purpose use the [Walsh graph construction](WALSH.md) starting from a field of order q. We give the details of the change in the number of columns. Since q≥√Q/2 and the group size is at most CmQ≤C Q⁷, there is room for distinct tuples of 16 field elements for all large d. Use the binary linear maps

    u ↦ Σ_{r=0}^{15} a_r u^(2^r).

The difference of two distinct tuples gives a nonzero formal polynomial of degree at most 2¹⁵. Thus the initial normalized graph X has E=I−XᵀX with the stated entry bound. The constant can be large and this argument is asymptotic.

Only XᵀX needs shared sites. For its decomposition use the [rounded Walsh schedule](WALSH.md#rounding-without-a-growing-cost-factor) with scale parameter u=(log₂ q)/x in place of log₂ d. This parameter fixes field sizes, independently of the actual number of measurements. The first field has exactly log₂ q bits. The compression identities use only binary linearity and one occupied answer per input. The bound on the sum of costs after the initial correction is O(2^(pu))=O(q^w). Each ideal width exponent is at most 2x because 2n_j=p+t_j and t_j≤x by the positive recurrence. Rounding only reduces widths, including the terminal one. The number of executed steps is O(L) by the stopping rule. Padding by zeros outside a group preserves these estimates. This proves the decomposition and gives O(L²) blocks in total.

## 3. Matching the separating weights to the costs

Write E for the block diagonal residual over all groups. Define the weight

    a(t) = t^(−3/2)   for t<Q,
           Q t^(−2)  for t≥Q.

The direct groups require a separate formula. At t near Q the first formula would underpay their cost. Both parts have bounded total after counting multiplicities:

    Σ_i a(t_i) ≲ m [Σ_{t<Q} t^(−1/2) + Σ_{t≥Q} Q/t] ≲ m,

where both sums are dyadic. Choose a vector λ with sum zero and |λ_i| comparable to a(t_i). Indeed assign signs successively opposite to the current signed sum. The final imbalance is at most one, and total weight tends to infinity because the chosen grid indices include order m sites within O(m) indices of the ends. To see the latter, at most m−1 of the n+1 grid indices go unused by the fine sites. Among the first 2m indices when 2m≤n+1, at least m are chosen and there t is bounded. When 2m>n+1 all d sites have bounded t. Scale down the heavier side to equalize the totals.

Let s_i=sign λ_i, H=‖λ‖₁. Use the projection

    P v = v − s (λ·v)/H.

It fixes the constant vector, has image λ perpendicular and sup operator norm at most two. In particular a large ratio of separating weights is harmless. At the shared sites request ±P U_b[:,l]. At fine site i request

    −s_i P E[:,i] / r_i,        r_i=‖E[:,i]‖∞,

using the zero request and no mass if r_i=0. The neutral site requests zero. Interpolate componentwise using the same linear map. With S=C₂ L², take the curvature vector to be the constant one vector plus the interpolated directions divided by S. As in [the realization proof](DEGREE_SURPLUS.md#4-realization-and-normalization), curvature is between 3/4 and 5/4 and the λ combination is identically zero modulo affine functions.

### Cost of a unit correction

To produce the directional part −s_i P e_i, use shared coefficients −s_i V_b[:,i] with their indicated signs and fine coefficient r_i. An absolute coefficient v at radius h uses mass 2S v/h². Set

    T = L⁶ d⁴/(m² Q).

For t<Q the shared mass is bounded by

    C L⁶ (d/m)² q^w ≤ C T t^(−w/2) ≤ C T a(t),

since Q^(w+1)≤d². The fine contribution is at most

    C L⁶ d⁴/(m² t² q) ≤ C T t^(−3/2).

For t≥Q only the fine contribution remains. It is at most C L⁶ d⁴/(m² t²)=C T a(t). This is why a single worst-case radius would lose a power.

### Target and normalization

Choose δ=c/T for small absolute c. Scaling each unit correction by δ/|λ_i| uses total mass O(c). Its common gain is at most O(c)s₀ by the gain comparison. Top up to common gain s₀/32 with the neutral site. Choose c so that total used mass is below 1/16. A singleton restores mean one as in the earlier construction. Deletion i now realizes

    (s₀/32) 1 − (δ/λ_i) P e_i = z − (δ/λ_i)e_i,
    z = (s₀/32) 1 + δ s/H.

The target has λ score δ. Every feasible loss has score zero. Unit-range normalization satisfies the prescribed curvature bound and only increases distance. If independence is required, the [small polynomial perturbation](DEGREE_SURPLUS.md#4-realization-and-normalization) applies because the coarse runs use only a fraction of the extra grid indices. The margin is at least a constant times

    δ/H ≳ m Q/(d⁴ L⁶) ≥ m min(√m,d^x)/(d⁴ L⁸).

Together with the small-m case this proves the stated uniform bound.

## 4. Where the construction itself stops improving

For the particular implementation above, the transition at 2x is forced at the level of exponents. This conclusion concerns targets with the prescribed witnesses. It gives no upper bound on other targets for the same generators.

More precisely, keep a group of at least c m coordinates with fine radii at most C m/d², as supplied by one of the bounded-t groups in §3. Allow any square initial binary graph of side q on that group and any finite [common-normalization graph chain](GRAPH_COMPOSITION.md#which-costs-are-charged). Use the full-width factors as prescribed there, normalized before applying P. Each shared block j uses two signs per column at radius h_j with

    Σ_j N_j h_j ≤ C m/d.

Use the single-column residual directions normalized by r_i as above. Require the stated mass rule with curvature divisor S≥1, including the coefficients of the full graph factors. There is no freedom here to omit unused coordinates in the charge, renormalize individual atoms or find other representations for a witness. For these targets the distance to feasibility is at most

    C' d^x m/d⁴.

This holds for any choice of q and does not require the coefficient tuples from §2. For a direct group the same conclusion follows from r_i=1 alone.

First, the shared suffix cost W=(Σ_j (N_j² a_j)^(1/3))³ is at least q^w/4. Indeed in the [graph induction](GRAPH_COMPOSITION.md#lower-bound-at-every-dimension) use the real size parameter D=q^(1/x) and omit the initial correction. The first width is D^(2x). If W<D^p/4, every width at least D^(n_j) forces a_j<D^(−t_j)/4. Termination has charge one, so a compression must follow, with branching and new side both at least 2D^(t_j). Starting with equal sides D^x, the sorted sides before each subsequent step are at least D^(t_{j−1}) and D^(t_{j−2}) respectively, and labels number at least D^(Σ_{l<j} t_l). These follow by sorting the surviving and new sides since the schedule is decreasing. Thus the width bound persists and no finite chain can end.

For each deletion in this group write b_i for the signed discrepancy of its unscaled witness from the target at i. Every right column in a shared block has the same absolute sum a_j by graph normalization. The fine residual column has r_i≥1/q because at least two measurements agree at zero. The prescribed mass is at most one, forcing

    1/|b_i| ≳ d⁴/(m² q) + Σ_j a_j/h_j²
            ≳ d⁴/(m² q) + (d/m)² q^w.

The second inequality is Hölder applied to the width budget. For q≤d^x use the first term and for q≥d^x use the second, recalling xw=2−x. Either way 1/|b_i| ≳ d^(4−x)/m². Mixing just the witnesses in this group with weights proportional to 1/|b_i| gives the claimed distance bound, since unit normalization changes errors by at most an absolute factor. In particular for γ>2x the specific construction has exponent 4−x−γ, strictly worse than the endpoint upper estimate would permit. Improving this branch requires changing a feature of the implementation.

## Checks and limitations

[Lean](../Neo/WeightedBands.lean) verifies the projection bound, correction identity, fine scaling and schedule algebra. [Finite tests](../experiments/weighted_bands.py) check dyadic budgets exactly on a subsample and test 316 deletions numerically on small grids. They use affine graph maps with one or two different field sizes, a direct final group, unequal radii and weighted projection. They test the signed reconstruction with a single shared Gram block per field. The asymptotic schedule uses additional compressions covered by the [separate Walsh tests](../experiments/walsh_graph.py). The full estimates are paper proofs. The finite examples do not establish practical crossovers. No claim of literature priority is made. The [cost barrier](#4-where-the-construction-itself-stops-improving) is a paper argument in the common-normalization model.
