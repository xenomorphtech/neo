# Charging a site on its first touch

**Theorem.** In the [collision-tail model](TAIL_WINDOW.md), with a common measurement law, bounded mean normalized collision rate and at most H q^s probes above the fixed cap H per initial label in each orientation, the prescribed initial correction, independent scaling and pruning of subsequent zero atoms give

    inf W = Θ_{H,s}(d²μ + L₀² q^(p/x))       for s ≤ .9771.

Consequently .9771 ≤ s* ≤ 2r₁ = .978884869… . The remaining interval has length below .001785. The upper bound is unchanged.

The key change from [Untouched weights](RETAINED_CAPS.md) is to measure newly touched mass in units of the **entry** input count. A site carrying any such mass still obeys the entry cap. Together these facts let us charge the entry width directly, even when both axes have shrunk before a principal drop.

## 1. First touches and width

Use integer exponents in millionths, [u]=q^(u/1000000). Fix one interval with A and B probe caps [a],[b], respectively. Suppose the fractions above these caps are o([−b]), o([−a]). As before, for each good probe retain mass ≥3/4 by deleting sites above four times the cap divided by the entry output size. Give bad probes zero weights. Keep these weights fixed within the interval.

Consider an A drop. Let V,N be the entry sizes of A,B, respectively, and v,n the parent sizes. On the n surviving B inputs sum the retained mass touched for the **first time** on this A drop. Touch means that the current output merges with a distinct occupied output, including partners of zero retained mass. Call the sum T. Declare the drop principal if

    T ≥ N [−a] / (log q)².                                          (1)

Exchange A and B and a and b for a B drop. Termination is principal. The definition is made separately for each child. Reset the weights and touch history at the next interval.

Until a principal drop the indices on A,B are at most 64[b],64[a]. Indeed, at a proposed first A crossing during an ignored drop, the surviving B inputs still have size ≥N/(64[a]). The sum of all A first touches on them is bounded by 2 log₂(q) times the right side of (1), since these inputs were present at each earlier A drop. The average is o(1). The initially bad B probes have surviving fraction o(1), so mean untouched mass is ≥3/4−o(1). Yet untouched entry classes stay distinct and each has mass ≤4[b]/V. At the crossing at most V/(64[b]) classes can survive untouched per input, a contradiction. The B crossing follows by symmetry. The same calculation before any principal step gives the untouched mass bound in both orientations.

At a parent admitting a principal A child, each site carrying a first touch comes from a unique untouched entry class at that input. It carries ≤4[b]/V of fresh weight. All these sites are active for the [occupied-output width bound](PROBE_OCCUPANCY.md#charging-large-drops). Thus this label contributes at least

    T V / (4[b]) ≥ N V [−a−b] / (4(log q)²)

to the width. For a B child the bound is identical. At termination, use the untouched occupied sites on the n inputs, with n≥N/(64[a]) and mean untouched mass ≥1/2. This gives the same order up to constants. In particular no extra index factors are needed to compare this width to NV.

For mass we can keep the old bound. On a principal A child the mean touched retained weight is at least [−a]/(log q)² since n≤N. The full retained weights satisfy the current relative cap 4[b]/v by equal fibers. The [large and small reduction estimates](PROBE_OCCUPANCY.md#charging-large-drops) therefore bound the conditional expected reciprocal size and reciprocal child count proxies by O([a+b](log q)²) times the partner charge. For smoothing alone use the untouched weights as in [Untouched weights §1](RETAINED_CAPS.md#1-a-single-multiplier). Their mean is ≥3/4−o(1), so the estimate and the single multiplier O([b]) on A or O([a]) on B still apply. All these arguments hold up to the first failed entry, including its crossing step.

Use width proxy LNV on principal children, where L is current label count. At a given parent the actual width counts the union of active sites, so a single qualifying child suffices to bound the proxy in expectation. Normalize both proxies by their respective losses before the common stopped Hölder selection. Writing λ for the exponent of L/L₀, A,B for the entry size exponents and W₀=1000000 p/x, the selected mass proxy is at most ≲[−T_i] with

    T_i = 2(λ+A+B) − W₀ − 3(a_i+b_i).                              (2)

Here ≲ permits the same subpolynomial allowances as in Untouched weights. Two powers come from width and one from mass. In tracking the next entry, the surviving axis still pays its run index.

## 2. Prefix and size profiles

We give the changes to [Untouched weights §§2–5](RETAINED_CAPS.md). Write R_i=1000000 r_i. At s=.9771 we have

    R₁−488550 > 890,       244275−2·4110 < R₃,       R₂+4110 < R₁.

Thus use [Tail window §1](TAIL_WINDOW.md#1-improving-the-lower-bound) for F₂≤[890] and F₂>[4110], respectively. The large branch only needs the second inequality and the finite shortcut. The moment costs .001R_i still fit the exceptional savings 890 and 22900. Repeats and earlier shortcuts are unchanged. The remaining prefix is B,A,B with constant run bounds up to the third restriction.

Divide the F₂ exponents from 890 to 4110 into intervals [l,u] of length 25, clipping the last interval. If F₁≥[(u−890)/2], use the small branch since G₂ dominates F₁ and Tail window (4) then restores the omitted rows with a power saving. Otherwise split the F₁ exponent from zero to ⌈(u−890)/2⌉ into intervals [f,g] of length at most 25. Fixed schedule constants can be absorbed at zero since F₁ is bounded below by a positive constant. Set

    h = u−890−2f.

In particular the new P mean is ≲[h] using Tail window (4) with the lower bound on F₁, while all count tests use its upper bound [g]. Include the finite union of tests before seeing the pertinent children. Uniformity in q only requires this number to be fixed.

## 3. The tail estimates

For each profile start D=L=0, now using L for the cumulative B density exponent. For i=4,5,6 set z=D+L+h+1 and t=z+g+10. Among integers 2≤m<150 with m(t+g)<60000, choose the pair (a,m) lexicographically least with

    a = 1 + floor((z + max(0,m(t+g)−22900))/(m−1)).

Update L by adding a, set b=L+h+1 and update D by adding b. Save a_i,b_i,D_i,L_i at this point. This gives t=D_i−a_i+g+10 and

    m a_i > D_i + max(0,m(t+g)−22900),        b_i > L_i+h.

The [integer certificate](../experiments/first_touches.py) checks existence and the margins below for every profile. No optimization property of these choices is needed.

For A use the three groups of [Untouched weights §3](RETAINED_CAPS.md#3-a-tails-and-their-continuation-at-step-four) with cuts [2t] and [400000]. The original exceptional fraction is O([−22900]), so the head moment inequality above suffices. The middle group has surviving normalized sum ≲[a_i−D_i−10] by its rank bound, and Fourier cost ≲[200000+g] at subsequent A tests. The far group has original maximum row sum O([600000]) and total O(q), hence counting norm O([800000]). Its above-threshold indicator at step two has old density ≲[800000+g−a_i−1000000] and additive error ≲[(800000+g−a_i)/2−R₂]. Both exponents are strictly below −D_i. Keep the original product tests in parallel for the step-four far count ≲[338000+u+y], F₃=[y].

For B truncate c at [200000] by zeroing higher values. The two step-one norms are O([600000]) for the truncated mass and O([400000]) for the higher indicator. Choose P of size ⌈[400000]⌉ by truncated inactive column sums. Ranking saves [200000] in the off-P norm. The weighted core mass after step two is therefore

    ≲ [max(600000+R₂−1000000,400000,890000+R₂−1000000)] = [400000] up to constants.

The P count ≲[200000+u] fits the step-three test, preserving mean ≲[h]. The core indicator density and additive error are ≲[400000+u−R₁] and ≲[(400000+u+g)/2−R₃−2l], respectively. Both beat [−L_i], as do the initial active strip and zero tests. Markov on P completes the B estimate. This proves the same entry density savings D_i,L_i as before, with strict slack.

## 4. Verification across all suffixes

For a conservative lower bound start with

    A=447212+l,    B=236060+2l,    λ=489442+447212+236060+2l.

These use downward rounding of R₁,R₂,R₃. In (2) take W₀ rounded up to 3510558. At step four check for every target i

    T₄ > max(60000, 200000+g+D_i−a_i,
             (338000+u+2l)/2+D_i−b₄, (236060+2l)/2+L_i−a₄).

These are the head, middle, far and B tests in order. Any excess in the actual B size exponent, including the omitted fractional part of R₃, increases the available T₄ by twice that excess and either indicator cost by at most half the excess.

For each of the eight axis orders use (2), subtract b_i,a_i from A,B for the run, replace the restricted axis by T_i and add T_i to λ. At step five check T₅>X/2+max(D₆,L₆) for restricted entry exponent X. Again a larger actual size only helps. The single multipliers of §1 leave the required little-oh fractions at each entry. Both axes survive the run bounds, every T_i is positive, and 2λ>3510558 after step six. This contradicts terminal width and completes the proof as in Untouched weights.

The certificate covers 4,225 profiles and 33,800 profile and word combinations. [Lean](../Neo/FirstTouches.lean) checks the input index cancellation, site count and budget algebra. The stopped selection and asymptotic argument are paper proofs. No priority claim is made. The [second count argument](RANKED_ROWS.md) subsequently reaches .97862. The implication from fixed pair agreement alone remains open.

## Diagnostic beyond the certificate

At s=.9772, change DELTA to 840 and END to 4125 in the certificate. For (l,u,f,g)=(4090,4115,0,25) the same rule gives (a₄,b₄)=(639,3915), D₆=59109 and L₆=43652. The step-three B indicator requires 200588>202070. Changing the B truncation to [210000] and P size to [420000] would improve the weighted core exponent to 395000 and reduce the right side to 199570. However, the far A test at step four independently requires 228652>230341.5. A better B split alone therefore cannot certify this profile with the same caps. These are failures of sufficient inequalities. They give no counterexample to the theorem at a larger exponent.
