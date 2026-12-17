# Exponential decay depends on which coordinate is omitted

## Result

Take finite likelihood ratios in [1/2,2]. Let n=d+1. The measurement space is all polynomials of degree ≤ n modulo affine functions. In both experiments divide each convex score by its **own maximum possible loss**, so its range is exactly [0,1]. Write M for the largest sup-norm distance from joint feasibility among targets passing all single-coordinate deletion tests.

| Fixed nested basis, first d members | Asymptotic bound |
|---|---|
| Powers of orders 2 through n | Θ(((13+√160)/3)⁻ᵈ) |
| Convex polynomials constructed below | [Θ(1/(d⁵ log d))](EXTREMAL_BASIS.md) |

Thus the exponential rate from [the power calculation](../LOSS_MARGIN.md) is not intrinsic to the span. Deleting one coordinate in another basis changes the family of projections. The two unit cubes defining experimental tolerance also differ when pulled back to the same coordinates. An invertible change that transports both tests and error sets unchanged cannot affect feasibility. This comparison concerns genuinely different measurement designs.

At d=32 the new basis admits a target with distance at least 9.57 × 10⁻¹³. Every target passing the power deletion tests lies within 3.62 × 10⁻²⁹ of power feasibility. These are absolute errors in unit-range coordinates. The finite bounds are verified with fractions in [basis_margin.py](../experiments/basis_margin.py).

## Measurement design

Write X=P/Q and Y=E[X | group] under Q, with E X=1. Denote the loss of a generator F by E[F(X)−F(Y)]. Its maximum for a convex F is

    m(F) = (2F(1/2)+F(2))/3 − F(1).

The chord upper bound on X and Jensen's lower bound on Y hold with equality together by grouping the two endpoints into a single class. An affine term has zero loss. Each generator can therefore be normalized to vanish with its derivative at 1.

For the powers, 2ᵏ/12 ≤ m(xᵏ) ≤ 2ᵏ/3 for k≥2. The unit-range norm differs by constant factors from the r=2 norm of the earlier theorem.

Use s=(4x−5)/3 and abbreviate Tⱼ(s) by Tⱼ. With derivatives taken in s, define

    F₂ = T₂,           Fⱼ = T₂ + (Tⱼ − Tⱼ₋₁)/j⁴,    j≥3.

These are independent modulo affine terms by their degrees. Their definitions do not depend on where the list ends. Since |Tⱼ|≤1, two applications of [Markov's polynomial inequality](https://link.springer.com/article/10.1007/s00208-015-1294-9) give |Tⱼ″|≤j⁴. Consequently 2 ≤ Fⱼ″ ≤ 6. The endpoint law of s has variance 8/9, giving 8/9 ≤ m(Fⱼ) ≤ 8/3 by comparison with quadratics. This is uniform strong convexity at bounded curvature. The sequence is highly correlated and its triangular inverse is polynomially ill-conditioned.

## Original upper estimate

The [sharp proof](EXTREMAL_BASIS.md) improves both estimates below. We retain this argument for the original finite certificates and the deletion functionals.

For any loss vector write tⱼ for the Tⱼ losses and fⱼ for the unscaled Fⱼ losses. Then

    tⱼ = f₂ + Σ_{i=3}^j i⁴ (fᵢ−f₂).

As a functional on unit-range coordinates the coefficient norm of tⱼ is

    Bⱼ = (Σ_{i=3}^j i⁴−1)m(F₂) + Σ_{i=3}^j i⁴ m(Fᵢ) = Θ(j⁵),   j≥3.

Apply the [mixing lemma](../Neo/LossMargin.lean) to tₙ₋₁, which ignores coordinate n and lies in [−2,2]. This gives M ≤ 4/Bₙ₋₁.

## Constructive lower estimate

The proof uses the same extremal nodes and split as [the original margin proof, §3](../LOSS_MARGIN.md), with a different perturbation. Use n≥10, h=10⁻⁶/n, ε=h². Let xᵢ be the n roots of P=Tₙ+cos h. Start with reference weights at least 1/(10n) on the retained roots and mean one. In even degree the input is split between the two endpoint maxima. In odd degree discard the leftmost root x₀, use the two outermost maxima as endpoints and keep conditional fraction β=1/(8n²) at the intermediate maximum M. The baseline has tₙ=1+cos h.

Set the target by increasing fₙ alone by ε/n⁴, then apply the unit-range scaling. This violates tₙ≤2 by at least ε/2. Its distance is at least ε/(2Bₙ). The task is to repair each deletion exactly.

### Required changes in the Chebyshev coordinates

For a deletion k, prescribe a linear functional V on generators, representing a change relative to the **baseline**. Set V(1)=V(T₁)=V(Tₙ)=0. For k=n use zero everywhere. For 3≤k<n take V(Tⱼ)=−ε for k≤j<n and zero otherwise. For k=2 take

    b=ε/(Σ_{i=3}^n i⁴−1),       V(Tⱼ)=b(1−Σ_{i=3}^j i⁴) for 2≤j<n.

Direct substitution gives V(Fₙ)=ε/n⁴ for k≠n and zero on all other retained coordinates. In every case |V(Tⱼ)|≤ε.

### Moving the probabilities

Let Lᵢ be the Lagrange cardinals of the roots of P. For every degree ≤n polynomial H, subtracting its interpolant leaves a multiple of P. Since V(P)=0,

    V(H) = Σ H(xᵢ)V(Lᵢ).

Let J be evaluation at the intermediate maximum minus the chord through the outer input maxima in odd degree, and zero in even degree. In particular J(P)=0. Put τ=0 in even degree and τ=V(L₀)/J(L₀) in odd degree. Change

    β → β+τ,        wᵢ → wᵢ − V(Lᵢ) + τJ(Lᵢ).

This retains zero mass at the discarded node. Applying the interpolation identity to constants and x proves that mass and mean are unchanged. The input score changes by τJ(H) and the output score changes by τJ(H)−V(H). Thus the change in loss is exactly V(H).

### Bounds that keep these weights positive

For sᵢ=cos θᵢ the coefficient of Tⱼ in Lᵢ for 1≤j<n is

    2 sin((n−j)θᵢ) / (n sin(nθᵢ)).

The constant coefficient is 1/n. To verify, multiply the expansion by s−sᵢ and use 2sTⱼ=Tⱼ₋₁+Tⱼ₊₁ for j≥1. The result is (Tₙ(s)−Tₙ(sᵢ))/Tₙ′(sᵢ). Hence every coefficient has magnitude ≤4/(nh). At the discarded node θ₀=π−h/n, the bound improves to 4/n since the numerator sine is at most h in magnitude.

It follows that |V(Lᵢ)|≤4ε/h and |V(L₀)|≤4ε. Also |J(Lᵢ)|≤8/h by the coefficient sum. The original chord estimate |J(L₀)|>1/256 applies unchanged for this smaller h. Thus |τ|≤1024ε, below 1/(8n²). Any weight movement is at most 8196h < 1/(10n). All conditional input splits remain valid. This proves M ≥ ε/(2Bₙ) = Ω(n⁻⁷). The constants here are sufficient, with no claim that the exponent seven is optimal.

## Finite checks and scope

Run from the repository root with assertions enabled:

    python3 experiments/basis_margin.py

The script checks dimensions 9 through 32. It evaluates normalized width bounds and constructs 492 deletion witnesses using h=1/(4n). Cosines propose dyadic nodes. All subsequent tests use rational arithmetic, including positivity, mean constraints, every retained loss, and violation of the Chebyshev bound. The implementation interpolates directly in the F basis on rounded nodes, with the full chord correction. The analytic proof uses exact nodes. [Saved results](../experiments/results/basis_margin.csv) are rounded for display.

Related work uses modified or Chebyshev moments for distribution recovery, for example [Musco et al., Sharper Bounds for Chebyshev Moment Matching](https://arxiv.org/abs/2408.12385). Those results address different observation errors and objectives. No priority claim is made here. The construction and estimates above are paper proofs. Lean covers the general width and separation steps.
