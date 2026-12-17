# Every proper subset can be feasible

## Statement

For each integer d ≥ 3 consider the **same interval** [1/2,2] and the **first d power scores** of orders 2 through d+1. There is a target vector of losses such that every proper subset of its coordinates is attainable by deterministic grouping, but no grouping attains the full vector. In fact the obstruction holds in an open set of targets.

This rules out a universal test that checks all subsets of at most a fixed size. It does not rule out full-dimensional tests such as the [joint support criterion](JOINT_LOSS.md). The domain is all finite alphabets with positive reference probabilities. The witnesses may use different laws and different groupings for different omitted coordinates.

Write X = P/Q and Y = E[X | group] under Q. The coordinates are

    Δₖ = E[Xᵏ] − E[Yᵏ],     k = 2,…,d+1.

These are losses of the f-divergences with generators xᵏ−1. Dividing each coordinate by k(k−1) gives the corresponding normalized power-divergence statement. The first coordinate is Pearson χ² loss. This theorem concerns power moments. Taking logs of the losses would not give Rényi losses.

## A three-coordinate example with exact arithmetic

Target (Δ₂, Δ₃, Δ₄) = (321/1024, 35/32, 715/256). Every grouping satisfies

    (71/8) Δ₂ − 5 Δ₃ + Δ₄ ≤ 25/256.

Indeed G(x) = [(x−3/4)(x−7/4)]² lies between 0 and 25/256 on [1/2,2]. Expand E[G(X)−G(Y)]. The constant and linear terms vanish because both means equal one. The proposed target exceeds the bound by **71/8192**.

For each projection use output ratios (23,25,55,57)/32. The corresponding reference masses in that order are

| Omitted order | First | Second | Third | Fourth |
|---|---:|---:|---:|---:|
| 2 | 652891/1797376 | 204793/528640 | 9551/75520 | 220875/1797376 |
| 3 | 112189/348160 | 132931/307200 | 30269/307200 | 51011/348160 |
| 4 | 319/1088 | 149/320 | 21/320 | 191/1088 |

An output of ratio y and mass w receives two inputs with ratios 1/2 and 2 and Q-masses w(2−y)/(3/2) and w(y−1/2)/(3/2). Set P=xQ on each input. The conditional mean is y. In particular all three witnesses have exactly the same marginal law of X. The target can fail globally even when the input ratio histogram is fixed in advance.

[Lean](Neo/LossHierarchy.lean) checks the inequality and exclusion for arbitrary finite real laws. It checks the three rational constructions separately, including the split probabilities, normalization and retained moments. The general theorem below is a paper proof.

## Proof for every d

Put n=d+1 and m=floor(n/2). We construct a degree-n polynomial G with all coefficients nonzero, output ratios y₁,…,yₘ at interior double roots of G−min G, and input ratios at maxima of G. The baseline attains the bound

    Σ_{k=2}^n [xᵏ]G · Δₖ ≤ max G − min G.                 (1)

Here [xᵏ]G denotes a coefficient. We will show that deleting any coordinate puts this baseline in the **interior** of the corresponding projected region. Moving slightly out through (1) then proves the claim.

### Even n (odd d)

Use m equally spaced roots from 3/4 to 7/4 inclusive and set G(x)=∏(x−yᵢ)². Its two endpoint values at L=1/2 and U=2 agree and are maximal. To see this, pair roots symmetric about C=5/4. Each pair contributes a squared factor [(x−C)²−r²]² with r≤1/2. The maximum occurs at |x−C|=3/4 since 2r² < (3/4)². A central unpaired root gives a factor (x−C)². All roots are positive, so the coefficients alternate strictly in sign.

Give the roots positive masses of mean one, for example half uniform and half concentrated at 3/4. Split each output between L and U as above. This attains (1).

### Odd n (even d)

Here n≥5. Map [1/2,2] affinely and increasingly onto [−1+4/n²,1] by z. Use G(x)=Tₙ(z(x)), where [Tₙ(cos θ)=cos(nθ)](https://dlmf.nist.gov/18.5.E1). The extrema at angles jπ/n for j=0,…,n−1 lie in the interval. Indeed 1−cos(π/n)>4/n² by the chord bound for sine on [0,π/4]. The point z=−1 lies strictly to the left, at a **positive** x since z(0)<−1. Hence all polynomial roots are positive and every coefficient is nonzero.

The odd j give m interior minima yᵢ. They strictly straddle one. At x=1 we have z(1)=−1/3+8/(3n²). For n=5 the lowest minimum has z=−cos(2π/5)<z(1), and for n≥7 use cos(2π/n)>1/2. The highest minimum has positive z. The even j give m+1 maxima. Write A and B for the outermost maxima, enclosing all minima strictly. Choose a third maximum M between A and B.

Choose positive output masses of mean one. For every output y put a common small reference fraction β>0 at M and divide the rest between A and B to maintain conditional mean y. Explicitly the fraction at A is

    (B−y−β(B−M))/(B−A).

All fractions stay positive under small perturbations of β and of the output locations. Again (1) is attained. The third maximum supplies the extra free variable in even dimension.

### Why every projection is interior

Fix one omitted order j. Vary the m positive output masses wᵢ and their m interior locations yᵢ independently, and vary β in the odd-n case. Use as output coordinates total mass, first moment and the n−2 retained losses. This is a square system of n variables. For convenience replace the losses by the following coordinates, which differ by signs and linear combinations of the first two coordinates on the normalized slice.

Let Eₖ(y) be the affine interpolant of xᵏ at the two outer input points. For odd n let Jₖ=Mᵏ−Eₖ(M). On the slice Σwᵢ=Σwᵢyᵢ=1 the input moment is Eₖ(1)+βJₖ. Thus take coordinates

    Σ wᵢ,   Σ wᵢyᵢ,   Σ wᵢ yᵢᵏ − βJₖ   (2 ≤ k ≤ n, k ≠ j),

omitting the β term for even n. It suffices to show the Jacobian is invertible at the baseline.

A linear dependence among its rows defines a polynomial F of degree at most n with the j-th coefficient zero. Differentiation in wᵢ and yᵢ gives F(yᵢ)=F′(yᵢ)=0 since every mass is positive. Put R=∏(x−yᵢ)².

* For even n, F is a multiple of R=G. Its missing coefficient forces F=0.
* For odd n, F=(a x+b)R. Differentiation in β says F(M) agrees with the line interpolating F(A),F(B). Write x₀ for the point z=−1. The factorization G+1=c(x−x₀)R follows from the m double roots and the simple root at x₀. Hence at A,M,B the values of F equal 2(a x+b)/(c(x−x₀)). A function of this form can agree with a line at three distinct points only if constant there. Multiplying by x−x₀ gives a quadratic identity, forcing the slope to vanish and a x+b to be proportional to x−x₀. Thus F is proportional to G+1. The missing coefficient at j≥2 again forces F=0.

The inverse function theorem now gives a neighborhood of attainable retained moments with mass and mean held at one. Positivity and all interval conditions persist. There are only finitely many deletions. A sufficiently small change of Δ₂ in the sign of the quadratic coefficient of G violates (1) while every deletion stays interior. Strict separation and the open projections also give an open set of such examples. Every smaller subset is contained in a deletion. This proves the statement.

## Reproduction and limitations

Run `python3 experiments/loss_hierarchy.py`. It generates 63 projected witnesses in dimensions 3 through 11. For each target the code checks the strict separating inequality and solves for positive masses using exact fractions. For even dimensions cosine only suggests trial nodes. All feasibility, interval, moment and separation checks use rational arithmetic and the Chebyshev recurrence. The finite search range is a numerical choice. The general proof does not rely on this search succeeding at arbitrary dimensions.

For d=3 the program prints the witnesses. For larger dimensions call `odd_example(d)` or `even_example(d)` to retrieve the exact target, witnesses and gap. In the odd case the witnesses are (output ratio, mass) pairs to split at the endpoints. In the even case they are (mass, input ratio, output ratio) rows. The gaps can be small and the supporting polynomials have different scales. The proof makes no dimension-independent robustness claim.

No priority claim is made. The result extends the specific [three-metric example](JOINT_LOSS.md) in the sense of the number of simultaneous constraints. It uses a different family of divergences.

[Quantitative continuation](LOSS_MARGIN.md) establishes the sharp exponential rate of the largest possible hidden discrepancy, measured in a specified scaled sup norm.
