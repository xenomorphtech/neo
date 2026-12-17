# Three more restrictions with variable collision bounds

**Theorem.** In the [collision-tail problem](TAIL_WINDOW.md), the exact fixed-size order holds at s=.973. In particular the supremum s* satisfies

    .973 ≤ s* ≤ 2r₁ = .978884869000… .

This concerns the prescribed initial correction, independent scaling and pruning of later zero atoms. The assumption is a bounded mean normalized collision rate and at most O(q^.973) probes above a fixed cap in each orientation at each initial label, under a common law. The upper bound is the deterministic counterexample of Tail window.

The intermediate case in the earlier proof spends the entire second size surplus to make the mean collision rate bounded after three restrictions. We allow a small power loss in that mean. The same surplus has already forced growth in both the third child count and the third size. Three more restrictions suffice to make the label count alone too large.

## 1. Conventions and the intermediate case

All **integer exponents** below are in millionths. Write [u]=q^(u/1000000), and R_j=1000000 r_j, W₀=1000000 p/x. Thus [R_j] is the nominal size at step j. The notation ≲ allows fixed constants and powers of log q, or the subpolynomial test allowance of [Strip moments](STRIP_MOMENTS.md). All comparisons used to absorb these losses are strict. Write F_j for the new size divided by its nominal value, up to the fixed schedule constants of that proof, and G_j for the width surplus at the principal parent.

Assume W/L₀² is below a sufficiently small constant times [W₀]. Use [Tail window §1](TAIL_WINDOW.md#1-improving-the-lower-bound) with s=.973 until step three. Here R₁−486500>2940 and 243250−7200<R₃. The first two entries, the weighted core bound E₂≲[471000] off the adaptive columns P, and the second-parent exceptional sum test (4) there still apply. Only the choice of a single cutoff in its (3) fails.

* If F₂>[3600], the large-size branch there applies with f=.0036. Repeats and earlier direct shortcuts keep their original rules.
* For F₂≤[3600], if F₂≤[2940] or F₁≥[330], both terms in (4) there vanish. Indeed G₂ dominates F₁ up to constants and 3600−2·330=2940. The small-size argument there applies, including its separate finite branch for early factors exceeding q^η. In the growing-horizon branch the exceptional density exponents at creation still dominate .001r_i.
* This leaves an alternating prefix with F₁≤[330] and [2940]≤F₂≤[3600]. If step three repeats A, its whole-axis indicator cost is negligible since R₂/2<R₃ and G₃ dominates F₂. For this repeat one may leave P in the core and use the direct shortcut after step three. Before the repeat the fixed entry mean on A comes from the ordinary first B strip and the core indicator at step two. B still has its original cap off a power-small fraction. Thus truncated means transfer as in [Collision runs §3](COLLISION_RUNS.md#closing-the-finite-prefix). The surplus forces a contradiction after a fixed number of steps.

For the remaining B,A,B prefix use the following two profiles, writing [l]≤F₂≤[u]. Use either at equality. The cap powers a_j,b_j are on A and B probes respectively, so a_j controls the output of size B and b_j the output of size A. The integer m_j is a moment order.

| l | u | h=u−2940 | j | a_j | b_j | m_j |
|---:|---:|---:|---:|---:|---:|---:|
|2940|3300|360|4|20|384|24|
| | | |5|104|508|13|
| | | |6|405|1017|7|
|3300|3600|660|4|45|709|18|
| | | |5|316|1070|8|
| | | |6|2477|3863|3|

For each target j define

    D_j = 2 Σ_{4≤i<j} b_i + b_j,        L_j = 2 Σ_{4≤i<j} a_i + a_j.

Here L_j is a density exponent, not a label count. We use L without a subscript for current label count. The [rational checks](../experiments/variable_caps.py) give

    m_j a_j > D_j,      b_j−h > L_j,      m_j(D_j+680)<27000,
    D_j≤7421,           L_j≤3199.                                      (1)

All tests below that depend on a profile or future axis choice are included for both possibilities before sampling. There are only finitely many extra tests. All interval estimates use the same stopped path selection, with scaled proxies as specified in §3.

## 2. Collision tails just after step three

For each j=4,5,6, the fractions above [a_j] on A and [b_j] on B are at most [−D_j−ε] and [−L_j−ε] respectively for some fixed ε>0 in the integer exponent units. We prove both estimates. In particular the cap on the second strip need not have a bounded mean after step three.

### A probes

Use additional tests at steps one and two. Order the initial nonzero B rows by their full original sum of squared signs. Work with the true squared signs, including the zero frequency. The top ⌈[300000]⌉ rows and all smaller initial segments used below have their counts tested at step one. The survivors of an initial segment of size [v] number ≲F₁[v/2] by the indicator estimate.

Beyond the top [300000], row sums have maximum O([700000]) and total O(q). Test those row sums at step one. Their Euclidean norm is O([850000]), so the surviving total is ≲F₁[850000]. At step two the A probes with contribution above one from these rows have count at most this total. Their density starts ≲[850000+330−1000000]. The indicator test adds at most ≲[(850000+330)/2−R₂]. Both are smaller than [−D_j] by a fixed power.

For the target j set v=2(D_j+340). Between ranks ⌈[v]⌉ and ⌈[300000]⌉, excluding the first segment, test the row sums divided by q at step one. Their total is bounded and their maximum is O([−v]), so their Euclidean norm is O([−v/2]). The surviving sum is ≲F₁([R₁−1000000]+[−v/2])≲[−D_j−10]. This bounds their mean on the current A up to a fixed multiplier. At step two test the sum of their surviving full rows. Its Fourier norm is ≲F₁[150000], making the additive error negligible at the required power. Markov bounds the fraction contributing above one.

For the first ⌈[v]⌉ rows, the surviving count is ≲[D_j+670]. Let f be their sum on A. Outside the original A exceptional set f≤H. The exceptional fraction at this parent is O([−27000]) since A has lost only bounded factors. Thus f^m_j has bounded mean by (1). Its Fourier absolute sum is at most the surviving count to power m_j by row positivity and convolution. Test this power at step two. Its new mean is O(1) since 27000<R₂. The zero B row contributes one separately. Markov at [a_j]−3 and (1) now give the asserted density. Runs between these steps cost constant factors. At step three A is unchanged and its collision function can only decrease.

### B probes

At step two retain the adaptive split of Tail window. The mean over B of the P contribution is ≲[h] by its equation (4) and the bounded ordinary contribution. The P count is ≲[65000+u]. At step three test the sum of these full columns on B. Its new mean is ≲[h] since 65000+u<R₃. Thus the fraction contributing more than half of [b_j] is small enough by (1).

Omit the active B strip and zero by their own count tests. Before step three the fraction of the remaining B probes with core contribution above one is ≲[471000+u−R₁] by the weighted mass bound. Their count is ≲[471000+u+330], so testing the indicator adds at most

    ≲ [(471000+u+330)/2−R₃−2l].

Both exponents are below −3200. This proves the B estimate with room for the zero frequency. None of these tests assumes the exceptional B probes are independent of the chosen columns.

## 3. Charging an interval with unequal caps

At entry to interval j use its own caps [a_j],[b_j]. We will have fractions o([−b_j]) on A and o([−a_j]) on B above those caps. Fix retained measurement weights at entry separately at each good probe by removing sites of probability above four times the cap divided by the output size. The retained mass is at least 3/4 by the collision bound. Use zero weights on the bad probes. Quotients preserve the relative cap by equal fibers.

On a drop of A call it principal if the mean touched retained weight on B is at least [−a_j]/(log q)². For a B drop use [−b_j]/(log q)². Termination is principal. Until the next principal step the cumulative shrinkage factors are at most 64[b_j] on A and 64[a_j] on B. Indeed at a first A crossing the B index is still at most 64[a_j]. Pulling every earlier A touch back to those B probes costs at most this factor, so the union of touches has mean o(1) over at most 2 log₂ q drops. The surviving B probes retain mean mass at least 3/4−o(1) by the entry density. Yet untouched classes at a probe can carry at most 4/64 by injectivity and the starting cap. The B crossing works identically with the roles exchanged. This is the [occupied-output run argument](PROBE_OCCUPANCY.md#how-far-can-a-run-of-small-drops-go).

Write p_j=a_j+b_j. At a parent with axis product V, the width proxy LV costs O([p_j](log q)²) times actual width in expectation. Indeed in either orientation the touched weight divided by the corresponding retained cap gives that many active sites after this loss. At termination use occupied sites. For the mass proxy use max(1/child count,1/new size), plus the normalized smoothed excess tests for future bad indicators. Its conditional expectation costs O([p_j](log q)²) times the parent partner charge. This follows from [occupied-output charging](PROBE_OCCUPANCY.md#charging-large-drops), with cap O([b_j]) and threshold [−a_j]/(log q)² on an A drop, and the two exchanged on B. For the indicator tests the smoothed multiplier on A is O([b_j]), on B it is O([a_j]). At least half of the input probes retain mass at least 1/2 throughout the run. Use mass one at termination.

Divide each proxy by its stated loss before the common Hölder selection. Stop on a failed entry condition, retaining the crossing step. If the normalized width at interval entry is [n_j+g] where 2n_j=W₀+R_j, the run loses at most [p_j] up to constants. The two width losses and one mass loss in charging give the selected bound

    mass proxy ≲ [−R_j−2g+5p_j].                                      (2)

Consequently both child count and new size are at least [R_j+2g−5p_j] up to the suppressed factors. If a current indicator count is k, its additive density error at the principal restriction is at most the right side of (2) times √k up to the same factors.

## 4. Paying for all three intervals

Use the following conservative entry surplus exponents and reset gains,

    g₄=5l,        z_j=2g_j−5p_j,           g_{j+1}=2z_j.

Indeed step three starts with surplus at least F₂ up to constants. Both its child count and new B size gain [2l], while A retains [l]. This gives g₄. At the next entries the new label and size factors alone give g_{j+1}. The older factors still dominate their scheduled sizes to the extent needed here. In detail, at entry four the two size surpluses are at least l,2l, and even the larger p₄ is below l. At entry five the survivor has at least l−p₄ surplus over the larger scheduled size R₃, and the new side has z₄ over R₄. Both exceed p₅. Thus the sixth entry has the required surplus even on repeats.

For a future target k>j carry the indicators of current c above [a_k] or [b_k]. On A the density may be multiplied by O([2b_j]) in interval j, once from the run and once from smoothing. The B multiplier is O([2a_j]). On the unchanged side use monotonicity. It remains to check that additive errors fit these allowances. At step four the A size has exponent at most R₂+u. The inequality

    R₄+z₄ > (R₂+u+max D_k)/2

pays even for preserving the original density power using √count, since a fraction [−D_k] saves [D_k/2] in that norm. For B the actual size may be larger, but it is at most [R₃+g] up to constants for actual entry surplus g, since the other factors are at least nominal. Use

    R₄+1.5g₄−5p₄ > (R₃+max L_k)/2.

At step five either axis has size at most [R₃+g] with actual entry surplus g. Now

    R₅+1.5g₅−5p₅ > (R₃+max(D₆,L₆))/2.

These strict comparisons are [checked exactly](../experiments/variable_caps.py). They suffice also for a density already multiplied by an earlier allowance, since then the required density exponent decreases. Thus each target reaches its entry with the required little-oh fraction by the definitions of D_k,L_k. No further density estimate is needed after step six.

All R_j+z_j are positive, excluding termination. The normalized label count after step six has exponent at least

    R₁+R₂+R₃+2l + Σ_{j=4}^6 (R_j+z_j) > W₀/2.

This contradicts terminal width, completing the proof. The upper bound and conversion to d are unchanged.

## Scope

[Lean](../Neo/VariableCaps.lean) checks the entry moment bound and the charge, density and surplus algebra. The [rational checks](../experiments/variable_caps.py) cover both profiles, both endpoints of the root bracket and all eight suffix words. The asymptotic path argument is a paper proof. The [untouched weight argument](RETAINED_CAPS.md) subsequently reaches .9755. The separate fixed-agreement problem remains open. No priority claim is made.
