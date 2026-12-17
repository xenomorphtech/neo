# Keeping untouched weights through a run

**Theorem.** Under [Tail window (1)](TAIL_WINDOW.md), with a common law, the prescribed initial correction, independent scaling and pruning of later zero atoms, the fixed-q order

    inf W = Θ_{H,s}(d²μ + L₀² q^(p/x))

holds for s ≤ .9755. Thus .9755 ≤ s* ≤ 2r₁ = .978884869… . The upper bound uses the same deterministic counterexamples. This leaves an interval shorter than .00339.

The useful observation is local. If an output shrinks during a run, the untouched sites still obey the original absolute weight bound. The resulting improvement in the smoothed restriction estimate cancels the increase in density from shrinking the axis. This lets us carry a tail estimate through several intervals with one cap factor per interval.

## 1. A single multiplier

Use the notation and stopped selection of [Variable caps §§1,3](VARIABLE_CAPS.md). Integer exponents are in millionths, [u]=q^(u/1000000), R_i=1000000 r_i and W₀=4·1000000−R₁. The symbol ≲ allows the same subpolynomial factors. All power comparisons used to absorb these factors have strict slack.

At entry use caps [a],[b] on A,B probes respectively. Assume the fractions above them are o([−b]), o([−a]). Use the same fixed trimmed weights, thresholds and charges as in Variable caps. In particular an ignored A drop touches mean retained weight below [−a]/(log q)² on B inputs. Before a principal step the A and B indices are at most 64[b] and 64[a]. These assertions use the original weights throughout.

For the **test** at an A restriction, discard all retained weight touched on any ignored A drop in this interval. On the current B inputs the mean discarded is at most

    2 log₂(q) · 64[a] · [−a]/(log q)² = o(1).

The fraction originally bad is still o(1) by the B index bound. Thus at least a quarter of inputs have untouched mass ≥1/2, since its mean is ≥3/4−o(1) and mass is at most one. Untouched sites remain distinct under every intervening quotient. If A had size V at entry and now has size v, the untouched weight at each site is still ≤4[b]/V.

Apply [smoothed restriction (1)](PROBE_REACH.md#a-smoothed-restriction-inequality) with parameter max(1,4[b]v/V)=O([b]v/V). The proof only uses domination by the original law, mass and site cap. For a nonnegative test decreasing under opposite restrictions the parent mean is at most V/v times its entry mean. Hence the new mean is bounded by

    O([b]) · entry mean + Fourier norm · selected mass proxy.          (1)

For B restrictions exchange a,b. An unchanged axis uses just the index bound. The tests may depend on the parent, provided their values there are bounded by the corresponding entry tests. The excess over the smoothed parent term is divided by the norm in the proxy. Its expected cost is unchanged since v≤V. In particular use all retained weights for the width and partner charges. Only smoothing discards touches.

## 2. Which prefixes need this estimate?

Take s=.9755. Use [Tail window §1](TAIL_WINDOW.md#1-improving-the-lower-bound) through the third parent, with the same repeat and direct shortcuts as [Variable caps §1](VARIABLE_CAPS.md). The initial B indicator has surviving count ≲F₁[487750], with R₁−487750>1690. The moment costs .001R_i at creation still fit this saving and the initial A saving 24500. For F₂≤[1690] both terms of Tail window (4) vanish. For F₂>[3908] use its large branch since 243875−2·3908<R₃. The small branch retains the original adaptive strip and horizon argument.

In between, use [l]≤F₂≤[u] from the table, h=u−1690 and g=h/2. If F₁≥[g], use the small branch again since G₂ dominates F₁, u−2g=1690 and R₂+u<R₁. Otherwise F₁≤[g]. A third repeat on A uses R₂/2<R₃ and the finite shortcut as before. This leaves B,A,B. Through the third parent the original strip and core tests give constant run bounds, including on A after step two. No estimate with the larger caps is needed until after step three.

| l | u | (a₄,b₄,m₄) | (a₅,b₅,m₅) | (a₆,b₆,m₆) |
|---:|---:|---|---|---|
|1690|2600|77,991,13|284,1275,8|886,2161,5|
|2600|3200|217,1731,8|974,2705,5|4319,7024,3|
|3200|3650|393,2357,6|2323,4680,4|14600,19280,2|
|3650|3908|556,2778,5|2779,5557,3|21641,27198,2|

For j=4,5,6 put D_j=Σ_{i=4}^j b_i and L_j=Σ_{i=4}^j a_i. Here L_j denotes a density exponent. After step three we need fractions above [a_j],[b_j] bounded by [−D_j−ε],[−L_j−ε] for some ε>0. Include every required profile and orientation test at the relevant parent before choosing a child. The extra list has fixed length.

## 3. A tails and their continuation at step four

Fix j and abbreviate a=a_j, D=D_j, m=m_j. Rank nonzero B rows as in [Adaptive strip §2](ADAPTIVE_STRIP.md), using its rounded matrix for ranking. For the tests below use the true squared signs including zero. Restoring the zero column adds one per row, preserving the ranking bounds up to constants. The zero B row contributes one separately. Set t=D−a+g+10. Split the nonzero rows at ranks ⌈[2t]⌉ and ⌈[330000]⌉. Test both prefix counts at step one, leaving ≲[t+g] and ≲[165000+g] members respectively.

**First group.** Let f be the sum of its surviving rows on A. At the second parent f≤H outside an O([−24500]) fraction by the original A hypothesis and bounded runs. Thus

    mean f^m ≲ 1 + [m(t+g)−24500].

Positivity of each row transform and convolution bound the Fourier absolute sum by ≲[m(t+g)]<[33000] for large q. Test this power at step two. The mean bound persists because R₂>33000. Markov at f>[a]/4 suffices since

    ma > D + max(0,m(t+g)−24500).

**Middle group.** At step one test its row sums divided by q. Total is O(1), maximum O([−2t]), hence norm O([−t]). The surviving total is ≲[g]([R₁−1000000]+[−t])≲[a−D−10]. This bounds the mean of the middle contribution at the second parent up to constants. Test that contribution on A with Fourier absolute sum ≲[165000+g]. Since R₂>165000+g+D−a, Markov at [a]/4 again gives the required saving.

**Last group.** Test the remaining row sums at step one. Maximum O([670000]) and total O(q) give norm O([835000]). Thus the number of A probes with contribution above [a]/4 is ≲[835000+g−a]. Test their indicator at step two. Its old density and additive error are bounded respectively by

    ≲ [835000+g−a−1000000],       ≲ [(835000+g−a)/2−R₂].

Both exponents are strictly below −D. All three contributions decrease on surviving A probes through step three.

For a future target at step four repeat the first two function tests and the last indicator on the remaining rows. A sharper count for this indicator follows by running the [original product tests](ADAPTIVE_STRIP.md) in parallel, keeping all columns in that calculation. With only the initial top [220000] B rows removed, E₁≲[890000], E₂≲[500000] and

    E₃ ≲ [max(1000000/3,890000+R₂−1000000,500000+R₃−R₁)] ≲ [338000].

All last-group rows lie in this core. Writing F₃=[y], the indicator therefore has count ≲[338000+u+y] including the possible zero A probe. The separate column set below never enters this calculation.

## 4. B tails

In parallel use a wider version of the column selection in Tail window. At step one test c truncated to zero above [180000] and the complementary indicator. Their counting norms are O([590000]) and O([410000]) by the initial mean. Surviving truncated mass and complementary count are ≲F₁ times these bounds.

On A take P to be the top ⌈[380000]⌉ nonzero columns by the sum over surviving inactive truncated rows. Test this sum off P. Ranking gives norm ≲F₁[590000−190000]. After step two the weighted mass there is ≲[590000+R₂−1000000]+[400000]. For the higher inactive rows test the full sum with Fourier norm ≲F₁[410000] and old total ≲F₁[890000] by E₁ and the zero column. Their weighted mass is ≲[890000+R₂−1000000]+[410000]. Hence off P the weighted core mass is ≲[410000].

The P count test leaves ≲[190000+u] columns. Their contribution has mean ≲[h] on B by Tail window (4) and the ordinary bound H. Test their full sum at step three, preserving that mean since 190000+u<R₃. Markov at [b_j]/2 suffices since b_j>h+L_j.

Test the initial active B strip and zero separately. Their combined count before step three is ≲1+[110000+g], sufficient by the square-root estimate. Among remaining B probes test the indicator of core contribution above one. Its old density is ≲[410000+u−R₁] and the additive error is ≲[(410000+u+g)/2−R₃−2l] since G₃ dominates F₂. Both exponents are below −L_j. This proves the B claim.

## 5. Accounting for the actual axis order

Use exponents λ for label count divided by L₀ and A,B for axis sizes in this calculation. Start with lower bounds

    λ=R₁+R₂+R₃+2l,      A=R₂+l,       B=R₃+2l.

Indeed G₃ dominates F₂, giving the gain 2l in both child count and size. At interval i set

    T_i=2(λ+A+B)−W₀−5(a_i+b_i).

By [Variable caps (2)](VARIABLE_CAPS.md) this bounds the selected mass proxy by ≲[−T_i]. Two losses arise from the run in squared width and three from scaling the width and mass proxies. Thus termination is impossible when T_i>0. Subtract b_i from A and a_i from B for the run, replace the restricted axis by T_i and add T_i to λ. These are lower bounds up to subpolynomial factors.

At step four T₄=R₄+10l−5(a₄+b₄). For each future target the checks give

    T₄ > max(33000,165000+g+D_j−a_j,
             (338000+u+2l)/2+D_j−b₄, (R₃+2l)/2+L_j−a₄).

The first two terms pay for the power and middle tests of §3, the third for the last indicator and the fourth for a direct B indicator. Increasing y above 2l adds twice the excess to the available T₄ and at most half the excess to either indicator cost. By (1) the A and B density exponents therefore lose at most b₄ and a₄ respectively with strict slack. For A apply Markov separately as in §3, then take the union.

At step five test the current above-cap indicator for target six on the restricted axis of entry exponent X. For every word T₅>X/2+max(D₆,L₆). Any increase in actual X raises the available T₅ twice as fast as X, and all other increases help. Formula (1) now costs at most b₅ or a₅ in density. Thus every interval starts with the required little-oh fractions by the cumulative definitions of D_j,L_j. No indicator is needed at step six.

For all eight axis words the three T_i are positive and the final 2λ exceeds W₀, contradicting terminal width. This finishes the intermediate branch. The remaining lower bound from the prescribed correction and the matching upper bound are unchanged.

[Exact rational checks](../experiments/retained_caps.py) evaluate the comparisons at both endpoints of the Walsh root bracket. All schedule expressions are affine in R₁ for each fixed word and R₁ decreases with the root. [Lean](../Neo/RetainedCaps.lean) verifies the multiplier cancellation, untouched mass inequality and moment arithmetic. The path selection and asymptotic estimates remain paper arguments. The [first touch proof](FIRST_TOUCHES.md) subsequently reaches .9771. The separate fixed-agreement question remains open. No priority claim is made.
