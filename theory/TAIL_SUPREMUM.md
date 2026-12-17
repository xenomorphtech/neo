# The supremum of collision-tail exponents

In the [pruned binary graph model](TAIL_WINDOW.md), use equal initial axis sizes q, the prescribed width-d initial correction, independent scaling and optional deletion of subsequent zero atoms. At every initial label and in both orientations suppose one common measurement law has normalized output collision rate c satisfying

    mean c ≤ H,                   |{z : c(z)>H}| ≤ H q^s

for fixed H. Let s* be the supremum of the exponents for which this hypothesis guarantees the fixed-q order uniformly in the initial maps and sizes.

**Theorem.** With p the Walsh exponent and x=2−p,

    s* = 2r₁ = 2(4−p/x) = .978884869… .

For every fixed s < 2r₁ the order is Θ_{H,s}(d²μ + L₀² q^(p/x)). For every s > 2r₁ the [single-label deterministic examples](TAIL_WINDOW.md#2-deterministic-counterexamples) violate it by a power of q. The subsequent [endpoint argument](TAIL_ENDPOINT.md) also proves the bound at equality.

The new part is the strict lower range. After three principal restrictions there can be a small power loss in one strip mean. The first-touch budget forces the surplus in the label count to grow geometrically. The cap and moment costs needed to keep the argument going grow polynomially in the number of further restrictions. We compare them only up to the last step that the label count permits. This removes the fixed limit on the number of steps in [Ranked rows](RANKED_ROWS.md).

## 1. Reduction to a small positive size surplus

Use [Ranked rows §§1–4](RANKED_ROWS.md) and the same stopped selection as in [First touches §1](FIRST_TOUCHES.md#1-first-touches-and-width). Exponents in this note are in millionths, [v]=q^(v/1000000), R_i=1000000 r_i, W₀=4000000−R₁. We suppress fixed and subpolynomial factors by ≲. All profiles and horizons in the finite branches depend only on the fixed s. Include all required tests before seeing the relevant child, using the same common selection and stopping on a failed hypothesis with its crossing step retained.

It suffices to treat .97862 < s < 2r₁. Put Δ=R₁−500000s>0 and choose 0<δ<min(100,Δ). Use the [Tail window](TAIL_WINDOW.md#1-improving-the-lower-bound) small branch for F₂≤[δ]. In the growing horizon proof choose the coefficient of r_i in [Strip moments §2](STRIP_MOMENTS.md#2-the-horizon-and-the-first-two-factors) smaller than δ/1000000. Adjust the constant 8000 to eight divided by this coefficient and choose η anew below the finitely many early thresholds and δ/1000000. The geometric comparison is unchanged. The original exceptional density savings Δ and 1000000(1−s) then cover the moment costs. The restoration in Tail window (4) has strict slack.

For F₂>[4331] use the large branch since R₁/2−8662<R₃. Earlier repeats and a repeat on A at step three have the same shortcuts as in Ranked rows. In an interval [l]≤F₂≤[u] with δ≤l≤u≤4331, if F₁≥[u/2], restoration again has strict slack since G₂ dominates F₁ and R₂+4331<R₁. This leaves the alternating prefix B,A,B with F₁≤[u/2].

For 225≤l≤u≤4331 the [large-surplus certificate](../experiments/tail_supremum.py) applies Ranked rows with the following conservative changes.

* Use l=225,250,…,4325, u=min(l+25,4331), and split the first factor as before with Δ replaced by zero. Use h=u−2f in the bound on the P mean.
* Use 21114 for the initial A density saving since 2R₁<978886. This rounding is only for the A moments. The strict B saving Δ is retained in the prefix argument.
* Split the third excess ξ in widths 500 up to 24000 with the same unbounded final bin. The head count option now uses ⌈(t+g)/2⌉+e+500 on bounded bins.

The same integer comparisons pass for all 373,919 profiles and 3,179,904 combinations with axis words. Thus it remains to cover δ≤l≤225. Cover this compact range by finitely many intervals with u≤1.02l, clipping the last one. In particular F₁≤[.51l]. In what follows l can be arbitrarily small and positive.

## 2. Paying for a variable number of intervals

Number intervals n=1,2,… starting at principal step j=n+3. Use the following coefficients, multiplying each cap exponent by l. Start A₀=D₀=p₀=0.

    a_n=.03n²,   A_n=A_{n−1}+a_n,    b_n=1.05+A_n,
    D_n=D_{n−1}+b_n,                 p_n=a_n+b_n.

The caps on A and B probes are [a_n l] and [b_n l]. The required fractions above them at entry are o([−b_n l]) and o([−a_n l]), respectively. A test mean on A can grow by O([b_n l]) over the interval, and on B by O([a_n l]), in addition to the Fourier error, by [the single multiplier](RETAINED_CAPS.md#1-a-single-multiplier).

Use lower bounds G_n l and Λ_n l for the log-width and log-label surpluses over the Walsh schedule at interval entry, with label count normalized by L₀. Initialize and update by

    G₁=5,   Λ₁=2,    z_n=2G_n−3p_n,
    G_{n+1}=2z_n+Λ_n,                Λ_{n+1}=Λ_n+z_n.                 (1)

Indeed step three gains at least 2l in both child count and size while the other axis retains l. Write g for the actual entry width surplus exponent. [First touches (2)](FIRST_TOUCHES.md#1-first-touches-and-width) gives a mass proxy ≲[−R_j−Z] where

    Z=2g−3p_n l ≥ z_n l,             Z≥g.

Thus the new size and child count each gain at least Z. Termination is impossible. Assign the replaced side role j and the survivor role j−1. The survivor still meets its scheduled size. On alternation the newest side had gain ≥z_{n−1}l>p_n l, or 2l at n=1. On a repeat the older side has the gap R_{j−2}−R_{j−1} before paying the run loss. Both sizes are large enough for the run bounds. This proves (1) and g dominates the sum of the current size surpluses.

Let N be the first n with

    Σ_{i=1}^{n+3} R_i + Λ_{n+1} l > W₀/2.

It exists by (1) and the growth bounds below. This step contradicts the terminal label bound. Each n≤N satisfies

    l ≤ U_n = min(225, (W₀/2−Σ_{i=1}^{n+2} R_i)/Λ_n).

The following margins apply at every such n, with j=n+3 and m_n=⌊D_n/a_n⌋+1.

    G_n ≥ 3p_n,   Λ_n ≥ p_{n−1},   z_n > p_{n+1},
    D_n l < min(1550,.017R_{j−2}),          A_n l < 320,
    (p_n+p_{n−1})l < .015R_{j−2},
    m_n(D_n+1.08)l < min(21114,R_j),       (D_n+.56)l < 110000.      (2)

For j≥17 also (D_n+p_n+p_{n−1})l < .0001R_j. The [rational checks](../experiments/tail_supremum.py) use U_n through n=24, evaluating R_i by the stable two-term recurrence. For n≥24, G_n≥4^(n−1), Λ_n≥4^(n−2) by induction since Λ_n≥6p_n, so G_{n+1}≥4G_n and z_n≥G_n. Indeed 4^(n−2)>100n⁴ and the polynomial bounds persist by the ratio (25/24)^4<4. Summing the squares gives D_n=1.05n+.0025n(n+1)²(n+2)≤.004n⁴. Hence D_n+p_n+p_{n−1}≤.01n⁴ and m_n(D_n+1.08)≤.001n⁶. Use l≤2000000/4^(n−2). The bounds 20000n⁴/4^(n−2)<.0001R_j and 2000n⁶/4^(n−2)<R_j hold at 24 and persist since (25/24)^8<4·.65 and R_{j+1}≥.65R_j there. These bounds imply (2) in the tail.

## 3. Counts and core energy with the two cap losses

Use the initial top [220000] B strip and the adaptive A strip P of size at most ⌈[130000]⌉ from [Tail window §1](TAIL_WINDOW.md#first-restriction-and-second-parent), including the truncation at [60000]. Keep the same rounded nonzero matrix M and mark zeros separately. After two steps the weighted core masses obey E₁≲[890000], E₂≲[471000]. The mean of the P sum on B is ≲[1.02l] by restoration. These estimates use constant run bounds through step three.

We detail why the [joint product argument](JOINT_PROBE.md#backwards-along-the-rectangles) still works. Until the first repeat, attach a factor F to each side at its creation, its size divided by its nominal size. **Freeze** that factor through the intervening run and until replacement. In core counts give each surviving point weight 1/F. The actual entry size on the older side is at least its creation size times [−p_{n−1}l] up to constants. The newest side has its creation size. Consequently the product of the two frozen factors is ≲[g], since Λ_n≥p_{n−1}. Runs only delete entries in these weights.

At an alternating step j let K=k/F be a group's entry count in those weights on the older side. Its new weighted count K′ satisfies

    K′ ≲ [R_j−R_{j−2}+(p_n+p_{n−1})l] K + [−Z]√k
       ≲ min(K,√K).                                                 (3)

The first term uses the single multiplier on the entry indicator, including any intervening deletions. Use K≤[R_{j−2}], R_j≤.48R_{j−2} and (2). For the second term use F≲[g], Z≥g and k≥1 for nonempty groups. This argument applies also to active sets.

Partition at entry into dyadic groups by weighted degree as in Joint probe. With degrees in [d,2d) a group of parent mass X≥dK has surviving mass Y≤2dK′. At the following step k=j+1 test the full sum of the surviving rows. In the notation of [Scattered energy §3](SCATTERED_ENERGY.md#3-joint-estimates-with-new-rectangles) a descendant mass is at most

    ≲ [R_k−R_{k−2}+(p_{k−3}+p_{k−4})l] E_{k−1} + K′.                (4)

Indeed the old mean uses the frozen denominator with at most one previous run loss, and smoothing costs at most the current cap loss. Multiplying by [R_k] divided by the new-side factor from j cancels the row weight. The additive Fourier cost of the full rows contributes ≲K′. The active opposite set contributes at most the first multiplier times K′[.34R_{k−2}], absorbed by K′. The rows tested were already inactive before j and hence miss any fresh release at j. As usual incorporate the adaptive split into the step-two partition before sampling. The first three steps have no power losses in (3) or (4).

Thus either (4)'s background term dominates or the product of Y and the descendant mass is ≲X by (3). With P₀=P₁=1 and Fibonacci sums thereafter, set E_j≲[e_j] through 17 using

    e₁=890000,  e₂=471000,
    e_j=max(1000000/P_j, max_{2≤k≤j}(e_{k−1}+R_k−c_k R_{k−2})/P_{j−k}),
    c₂=c₃=1,   c_k=.985 thereafter.

This follows by the same backwards argument along each rectangle, using the pre-removal E₁ at k=2. The checks give e₁₇<.44R₁₆ and e_{j−1}/2+min(1550,.017R_{j−2})<R_j for 4≤j≤17. Through step 16 the weighted active counts at their own restrictions are ≲[.34R_i] by (3) and the initial counts. The treatment from 17 onward is given in §5.

## 4. Propagating the tails

For each target n≤N we need to keep the A and B density savings D_n l and A_n l after step three, allowing losses b_i l and a_i l, respectively, in each interval i<n. For sums split into pieces use a fixed fraction of the target threshold for each piece, depending on N. This does not change power estimates. Tests of full sums use the true squared signs including zero, whose single rows have Fourier absolute sum one. Changes on the unchanged side are by deletion.

**Active B rows on A.** Split off the first ⌈[2t]⌉ rows of the original ranked B strip where t=(D_n+.55)l. At step one test their count, leaving ≲[t+.51l] rows. At step two and each subsequent A restriction test the m_n-th power of their surviving full sum. The original mean at the second parent is bounded by

    H^m_n + O(1)^m_n [m_n(t+.51l)−21114],

since the original A exceptional fraction is O([−21114]) and earlier runs are bounded. By (2) this is bounded, and the Fourier cost ≲[m_n(t+.51l)] fits every restriction before target n. Markov works since m_n a_n>D_n. For the remaining active rows test their original sums divided by q at step one. Ranking gives norm ≲[−t], so their surviving normalized sum is ≲[.51l]([R₁−1000000]+[−t])≲[−(D_n+.04)l]. Test their full sum at every A restriction. At step two the cost is ≲[110000+.51l]. Later it is at most the active count, ≲[g+.34R_{j−2}] on the alternating prefix. Thus the additive errors save more than D_n l by (2) and Z≥g. The old mean incurs only the allotted multipliers.

**Active A columns on B.** Test the full P sum at step three and at B restrictions thereafter. The initial count ≲[65000+u] fits step three, and later the same active-count estimate applies. Its mean at entry n is ≲[(1.02+A_{n−1})l], so b_n=1.05+A_n pays the required current saving a_n l. Equivalently for a future target the mean after step three gives saving (b_n−1.02)l>A_n l before the allotted losses.

**Core and active indicators.** At step two on A test the indicator of the initial core contribution above H+1, before removal of P. Its old density is O([−21114]) up to bounded runs. The additive exponent is at most (890000+.51l)/2−R₂<−1550. At step three on B test the remaining core contribution above H+1. Its old density is ≲[471000+u−R₁], its additive exponent at most (471000+u+.51l)/2−R₃−2l<−320. This avoids carrying the arbitrarily small original B saving Δ through the later intervals. The active sets themselves and zeros have larger savings by their count tests.

For each later alternating restriction j test the corresponding core bad indicators. Before step j the count per old core piece is ≲[g]E_{j−1}, using the frozen factors. The additive cost after the proxy bound thus saves at least R_j−e_{j−1}/2, enough for every future target by §3 and (2). The active and zero indicators fit by (3) and their counts. The same tests through a shortcut step suffice, with the direct estimate below on a repeat. This proves the required little-oh fractions by subtraction of the cumulative losses. In particular for A the remaining saving is strictly greater than (D_n−D_{n−1})l=b_n l, and for B it is strictly greater than a_n l.

## 5. Long prefixes and shortcuts

**Releases from step 17.** Use [Scattered energy §§2–3](SCATTERED_ENERGY.md#2-shrinking-the-sets-and-releasing-rows) with the frozen weights. Here are the margins including the changes to that argument. At an alternating step i≥17, .65≤R_i/R_{i−1}≤.71 and .45≤R_i/R_{i−2}≤.47. Rank the active rows on the side being restricted by decreasing mean on the entire opposite entry space. Include a test of the full active sum at opposite restrictions throughout the prefix. The sum of ranked means is ≲[D_{i−4}l] for the B strip or ≲[(1.02+A_{i−4})l] for the A strip, by the same counts and multipliers as in §4, starting with a bounded B-strip mean on A. Either exponent is below .0001R_i by (2).

Keep active only survivors of the leading ⌈F[R_i·.68]⌉ positions, with F the old creation factor. By (3) their weighted count is ≲[.34R_i]. The entire active set leaves weighted count ≲[.38R_i], since .17/.45<.38. Release the remaining survivors against the inactive opposite points in a separate rectangle. Each released row had entry mean ≲[−.6799R_i]/F by ranking. The opposite run index costs at most [.0001R_i]. Thus their full sum after the step has mean ≲F_i[−.2998R_i], where F_i is the new factor. If F_i≥[.20R_i] keep all survivors active for this one step and switch to direct tests. Otherwise the new mean saves .0998R_i in exponent. Their own support has density ≲[−.62R_i]. Both savings suffice for future targets by (2).

At the next alternating step the full released sum costs ≲F_i[.38R_i] in Fourier norm. Since [Z] dominates F_i, the new mean is bounded by

    ≲ F_i[−.2997R_i] + [.38R_i−R_{i+1}].

This still gives the required density saving. Multiply by [R_{i+1}]/F_i to bound the weighted mass by ≲[.411R_i], using R_{i+1}≤.71R_i. The frozen factor on the surviving side only reduces the resulting bound. Start its dyadic partition then. The fresh rectangle was omitted from E_i and incurs no background cost in (4) for older rectangles.

Restart the other partitions after step 17. For k≥17 the bound E_k≲[.80R_{k−1}] follows by the backwards product argument. The initial restart, each fresh rectangle and each background restart have exponent ≤.44R_{k−1}. For the latter use .80−.985+.47=.285<.44·.65. At distance d from a restart, P_d R_{k+d−1}≥.65R_{k−1} by checking d=0,1,2 and using P_{d+2}/P_d≥2.5 for d≥1 and the two-step lower ratio .45. Hence .44/.65<.80 suffices. There are only finitely many rectangles of origin for fixed s and the dyadic costs are subpolynomial. The old core indicator error at step j≥18 now saves at least R_j−.40R_{j−2}≥.05R_{j−2}. This covers all residual savings by (2).

**Direct tests.** At a first repeat test the whole current above-cap indicators for every future target, using the estimates through the preceding entry. On the repeated side the count is at most [R_{j−1}+g]. Since R_j>.55R_{j−1}, R_{j−1}≥.527R_{j−2} and Z≥g, the additive errors save more than .017R_{j−2}. The survivor provides the next surplus at least R_{j−2}−R_{j−1}−p_n l≥.125R_{j−2}. After a large new factor F_i≥[.20R_i] instead, the next surplus is at least .20R_i. This includes i=3. Either way g≥.10R_{j−2} at the next step. This condition persists since Z≥g and the next width has both new gains.

On such a direct step either count is at most [R_{j−2}+g] in the assigned schedule roles. The difference

    R_j+2g−3p_n l − (R_{j−2}+g)/2 > .017R_{j−2}

follows from R_j≥.45R_{j−2} and (2). The old indicators only decrease on unchanged probes and their means have the single multipliers of §2. No further partition estimates are required.

These bounds prove the entry hypotheses up to and including the first potential failure. Hence every interval through N has the stated gains, contradicting terminal width by the definition of N. Together with the prescribed initial charge and the [matching upper construction](BLOCK_ENERGY.md#3-transfer-at-fixed-q), this proves the strict lower range and the claimed supremum.

## Verification and scope

Run `python3 experiments/tail_supremum.py` for the exact exponent comparisons, or `python3 theory/verify.py` for the integrated checks. The [Lean lemmas](../Neo/TailSupremum.lean) check the gain step, count slack, direct test inequality and geometric comparison. The stopped path, rectangle induction, asymptotics and theorem as a whole are paper arguments. The constants can deteriorate as s increases to 2r₁. In particular δ must be positive here. The [endpoint argument](TAIL_ENDPOINT.md) handles equality separately. Fixed agreement without a tail hypothesis and the unrestricted optimum remain open. No priority claim is made.
