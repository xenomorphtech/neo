# How large can the hidden inconsistency be?

**Result.** On the likelihood-ratio interval [1/2,2], the worst distance to joint feasibility among targets that pass every deletion test has a sharp exponential rate. For raw power losses the rate is (3+√8)⁻ᵈ. Dividing each order-k coordinate by 2ᵏ gives the faster rate ((13+√160)/3)⁻ᵈ. Both are two-sided bounds up to constants independent of dimension.

![Bounds on the maximum hidden discrepancy](loss-margin.svg)

These are distances in the specified coordinate systems. A separating polynomial's unnormalized violation can be made arbitrarily large just by multiplying its coefficients. It is not a distance.

## 1. Definition and theorem

As in [the hierarchy theorem](LOSS_HIERARCHY.md), X=P/Q, Y is its conditional mean under Q after grouping, and EX=EY=1. Let n=d+1. Let K be the attainable set of vectors Δₖ = E(Xᵏ−Yᵏ), k=2,…,n, on arbitrary finite alphabets. K is compact and convex by the [joint range argument](JOINT_LOSS.md). A target z passes every deletion if, for each i, a witness wⁱ in K agrees with z except possibly at i.

For fixed r>0 define

    ‖z‖ᵣ = max_{2≤k≤n} |zₖ|/rᵏ
    M_d(r) = max over targets passing every deletion of min_{w∈K} ‖z−w‖ᵣ.

The maximum exists because all deletion projections are compact and each coordinate is constrained by some projection. We use r=1 for raw errors and r=2 for errors relative to the simple upper scale 2ᵏ. Neither is a pointwise percentage error.

Set C=5/4, R=3/4, T(x)=Tₙ((x−C)/R)=Σ cₖ xᵏ and Sₙ(r)=Σ_{k=2}ⁿ |cₖ|rᵏ. Here Tₙ is the [Chebyshev polynomial](https://dlmf.nist.gov/18.5.E1). For n≥10,

    5·10⁻¹¹ / Sₙ(r) ≤ M_d(r) ≤ 4 / Sₙ₋₁(r).                         (1)

The small lower constant is deliberately conservative. The examples in §5 improve it at the tested dimensions.

All roots are positive, so the absolute coefficient sum including orders zero and one is |T(−r)|. With a=(5+4r)/3 and ρ=a+√(a²−1), the recurrence gives |T(−r)|=(ρⁿ+ρ⁻ⁿ)/2. The removed terms are Oᵣ(n 3ⁿ) by evaluating and differentiating at x=0, since 5/3+√((5/3)²−1)=3. Thus Sₙ(r) is asymptotic to ρⁿ/2 for fixed r>0. In particular (1) yields

    M_d(r) = Θᵣ(ρ⁻ᵈ),      lim M_d(r)^(1/d) = 1/ρ.

This determines the exponential rate, without claiming an optimal leading constant or a fixed ratio between adjacent dimensions.

## 2. Upper bound by mixing witnesses

Use the degree n−1 Chebyshev polynomial and its coefficient vector a on orders 2 through n, with aₙ=0. For each feasible w, a·w lies in [−2,2], since the polynomial is bounded by one, total mass is preserved and both means are one. The target itself has the same score as wⁿ. Hence

    |aᵢ| |zᵢ−wⁱᵢ| = |a·wⁿ − a·wⁱ| ≤ 4.

Mix the feasible witnesses using weights |aᵢ|rⁱ/Sₙ₋₁(r). At coordinate i only witness i can disagree, so every scaled coordinate error is at most 4/Sₙ₋₁(r). The proof also gives a noisy version. If every deletion has scaled error at most η, then |a·z−a·wⁿ|≤ηS and the other-coordinate error of wⁱ costs at most another ηS, where S=Sₙ₋₁(r). Mixing gives distance at most 4/S + 3η.

[Neo/LossMargin.lean](Neo/LossMargin.lean) formalizes the exact mixing lemma for any convex set and any bounded-width score with one zero coefficient, and the dual separation bound used below.

## 3. Matching lower bound

The goal is a **fixed positive violation** of the degree n Chebyshev inequality, uniformly in n. Start with inputs at maxima of T. Place outputs just off the minima, on one common level set. The slight offset makes interpolation possible without sacrificing the fixed violation.

Use the rescaled coordinate s=(x−C)/R, h=10⁻⁵ and ε=h². Let xᵢ run over the n distinct zeros of P(x)=T(x)+cos h, ordered from the left, indexing from zero. Their angular coordinates in [0,π] solve cos(nθ)=−cos h. Use the following input support:

* For even n use the two extrema A,B with s-coordinates −1,1. Keep every output node.
* For odd n use the maxima A,B with s-coordinates −cos(π/n),1. Also use a maximum M with |s(M)|≤1/2, available by choosing the even multiple of π/n nearest π/2. Discard x₀, whose s-coordinate is −cos(h/n). Retain it as an interpolation node only.

All used input nodes have T=1. Each retained output lies strictly between A and B. Its distance to either endpoint is at least R/n². Indeed the closest right gap in s is 1−cos((π−h)/n), and for odd n the closest left gap is cos(π/n)−cos((2π−h)/n). The bounds follow from the cosine difference formula and sin t ≥ 2t/π for 0≤t≤π/2. For n≥10 the smallest retained x is below 0.7 and the largest above 1.8.

Give retained nodes baseline weights wᵢ≥1/(10n) of mean one. Put 1/10 uniformly on them and allocate the remainder at the two outermost retained nodes. The residual mean required is between 8/9 and 19/18. Set w₀=0 in the odd case. In every class y, give M conditional mass β=1/(8n²) for odd n, or β=0 for even n. Give A mass (B−y−β(B−M))/(B−A) and B the remainder. These splits stay positive at A,B for 0≤β≤1/(4n²) by the endpoint gaps. In even degree ignore M altogether.

Let b be the resulting loss vector. Set z=b except zₙ=bₙ+ε/cₙ. The linear score at z is 1+cos h+ε ≥ 2+ε/2. Every feasible vector has score at most 2, so distance is at least ε/(2Sₙ(r)). It remains to prove all deletions feasible.

### Interpolation repair

Fix an omitted coordinate k. Let Lᵢ(x)=P(x)/((x−xᵢ)P′(xᵢ)) be the cardinal polynomials and put bᵢ*=[xᵏ]Lᵢ/cₖ. Any polynomial F of degree ≤n missing coefficient k satisfies

    F = Σ F(xᵢ)Lᵢ + αP,       α = [xⁿ]F/cₙ = −Σ bᵢ* F(xᵢ).

Define J(F) as F(M) minus the linear interpolation of F(A),F(B) at M in odd degree, and zero in even degree. Increasing β by t increases the input expectation of F by tJ(F) when output mean and mass are unchanged. Because P has the same value at all chosen maxima, J(P)=0.

Choose t=0 in even degree and t=−ε b₀*/J(L₀) in odd degree. Make the changes

    β′ = β+t,         wᵢ′ = wᵢ + ε bᵢ* + t J(Lᵢ).

This keeps the discarded weight zero. Testing F=1,x proves the weights still have mass and mean one. For every F missing order k the loss changes by

    tJ(F) − Σ(wᵢ′−wᵢ)F(xᵢ) = εα.

Taking individual monomials proves that all required target coordinates match. The argument includes k=n, which makes the correction zero.

### Uniform positivity estimates

1. Since every root of P is positive, the two contributions to coefficient k of (x−xᵢ)Lᵢ have the same sign when nonzero. Therefore |bᵢ*| ≤ 1/(xᵢ |P′(xᵢ)|). From the cosine identity, |P′(xᵢ)|=n sin h/(R sin θᵢ). Thus |bᵢ*|≤3/(nh), and for the discarded node |b₀*|≤3/n² since sin θ₀=sin(h/n).
2. The derivative of Tₙ on [−1,1] is bounded by n² from |sin(nθ)|≤n sin θ. The mean-value theorem gives |Lᵢ|≤2n/h throughout [A,B], hence |J(Lᵢ)|≤4n/h.
3. For odd n write a=s(A), m=s(M), r₀=s(x₀). At each maximum L₀ equals (1+cos h)/((s−r₀)Tₙ′(r₀)). The chord error for 1/(s−r₀) gives

       |J(L₀)| = (1+cos h)(m−a)(1−m) /
                   (|Tₙ′(r₀)|(a−r₀)(1−r₀)(m−r₀)) > 1/256.

   Indeed a≤−0.95, |m|≤1/2, a−r₀≤5/n², the remaining two gaps are at most 2 and the derivative at most n². The numerator exceeds 0.45·0.5.

Consequently |t|≤768ε/n², and each weight moves by at most 3075h/n < 1/(10n). The chosen β′ remains allowed. All deletion witnesses are genuine laws. This proves (1) for both parities.

## 4. Precision implications

At d=20 the upper bound for r=2 is below 1.84·10⁻¹⁸. If every deletion is exactly feasible, an absolute tolerance of 2·10⁻¹⁸ in every scaled coordinate already admits a jointly feasible vector. This is a geometric statement about the observation model, not a sampling or floating-point error analysis. Conversely, the constructive lower bounds certify that some targets remain excluded at finer tolerances.

## 5. Exact finite checks

Run `python3 experiments/loss_margin.py` to regenerate the numbers in [the table](experiments/results/loss_margin.csv), and `python3 experiments/margin_plot.py` to regenerate the figure from that CSV. The table is rounded for presentation. The script returns exact fractions before formatting. Example values:

| d | Raw lower | Raw upper | Scaled lower | Scaled upper |
|---:|---:|---:|---:|---:|
| 9 | 4.21e−9 | 1.06e−6 | 9.01e−11 | 3.28e−8 |
| 16 | 1.82e−14 | 4.51e−12 | 2.70e−17 | 9.81e−15 |
| 24 | 1.36e−20 | 3.39e−18 | 9.44e−25 | 3.44e−22 |
| 32 | 1.02e−26 | 2.54e−24 | 3.31e−32 | 1.20e−29 |

For the finite run h=1/4, ε=1/8 and a larger interior mass improve the constants. Cosine proposes dyadic points only. The script recomputes the nodal polynomial, handles its nonzero chord error, and checks positivity, means, all retained moments and strict separation in exact rational arithmetic. Across d=9,…,32 this checks 492 witnesses. These settings are not required for the asymptotic proof. The script's default finite parameters are tested on this range only.

The sharp-rate proof is analytic. The two general norm lemmas are machine-checked. No priority claim is made.
