# Sharp graph costs with scattered high-energy probes

**Theorem.** In the [independently scaled graph model](PROBE_BALANCE.md), use the prescribed initial correction, equal binary axis sizes q, d≥16 indices and L₀ initial labels. Allow deletion of later zero atoms. At each initial label let

    R(z,w) = (E_i (−1)^⟨w,F_i z⟩)²

under the uniform index. On the two axes A,B choose exceptional sets Z_A,Z_B containing zero, each a union of a bounded number of subspaces of density O(q^−ε) for fixed ε>0. Zero alone suffices if no exceptions are needed. Set M to zero on the two zero axes and on Z_A × Z_B, and to R everywhere else. In particular an exceptional column still counts at every nonexceptional row. Suppose there are **arbitrary sets** X⊂A∖{0} and Y⊂B∖{0}, each of size at most q^.14, with

    Σ_{z∉X,w∉Y} M(z,w) = O(q^.75),
    Σ_{z∈X,w} M(z,w) ≤ q/128,         Σ_{z,w∈Y} M(z,w) ≤ q/128.       (1)

Then with initial overlap μ and [Walsh parameters](WALSH.md) p and x=2−p,

    inf W = Θ(d²μ + L₀² q^(p/x)).

All bounds in the assumptions are uniform over labels. In particular one can take X,Y after computing row and column sums, with no requirement on their span or their Fourier coefficients. For example, if the total nonzero energy is at most q/128 and all except O(q^.75) of it is incident to these sets, (1) holds with only zero exceptional. The [subspace theorem](STRIP_ENERGY.md) allows larger structured sets.

## 1. Path estimates

Use the [fixed-size transfer](BLOCK_ENERGY.md#3-transfer-at-fixed-q) and [joint probe path](JOINT_PROBE.md#2-choosing-a-path-with-simultaneous-estimates). The Walsh upper bound and initial cost are unchanged. For the continuation lower bound write D=(q/2²⁵)^(1/x), divide label counts by L₀ and assume W/L₀² < 2⁻²⁴ D^p for large q. Raise M to at least q⁻⁴ outside the zero axes and Z_A × Z_B only. This adds at most q⁻² to the total. Every row and column on any restriction has Fourier absolute sum O(1) by the bounded product of subspace complement masks and the O(q⁻³) rounding cost. We will **never** use a Fourier bound for M multiplied by the complement of X or Y.

An exceptional probe is bad. Otherwise call a probe bad when its true sum of R over nonzero surviving opposite probes exceeds 1/16. A good probe has total variation at most 1/8 by Parseval. For a nonexceptional probe M dominates every required entry. The true bad set on the unchanged axis can only shrink.

Follow a uniform history until termination, a bad fraction above 3/4 or J=ceil(log₄ log₂ D)+3 drops, retaining the crossing step. Use all tests below, including the entire current bad indicator and each exceptional subspace indicator. All tests are specified at the parent. Their count and the harmless factors from repeated dyadic subdivision fit within T=exp(O((log log D)²)). Below ≲ suppresses such factors. The estimates used on the selected history are as follows.

* At drop j the positive increase in the mean of a test of Fourier absolute sum N is ≲ N G_j⁻² D^−t_j. Here t₋₁=t₀=x, t_j are the Walsh exponents. Each axis in role i has size F_i D^t_i with F_i≥1. G_j is the width divided by its scheduled value, dominates the product of the current two factors and satisfies G_{j+1}≥G_j⁴. Live termination and reaching J are impossible by the path budget.
* Before the first repeat of the newest axis, drop j replaces the axis in role j−2. Throughout, .489≤t_j/t_{j−1}≤.916 and .44≤t_j/t_{j−2}≤.49. All fixed powers of T and J are negligible compared with D^(c t_J) for any fixed c>0.
* For a tested subset of k points on the replaced axis let K=k/F_{j−2}, and let K′ be its surviving count divided by F_j. Then K′ ≲ min(K,√K) by [the indicator calculation](JOINT_PROBE.md#first-drop-of-a-pair). The inequality for K<1 uses k≥1 and F_{j−2}≤G_j. In particular there is no need for a subspace indicator here.

The exceptional densities are o(1) by the norm-one tests. After the first repeat we need only the true bad indicator, by the [post-repeat estimate](JOINT_PROBE.md#3-uniform-slack-and-the-easy-schedules). There is one more shortcut. If F_i≥D^(.20 t_i) at an alternating drop, use only that indicator from the next step on. Its density increase at j>i is

    ≲ G_j^(−3/2) D^(.06 t_{j−2}).

This follows by bounding the current axis size by G_j D^t_{j−2}, also when repeating. The penalty dominates since 1.5·.20·.489>.06 and G_{i+1}≥F_i. Thus we only need to bound the bad density through the shortcut step or the first repeat, whichever comes first.

## 2. Shrinking the sets and releasing rows

Call X,Y the active sets initially. They only decrease. At any state, the **core** consists of the rectangle outside the two current active sets. Keep its entries partitioned by the time they entered the core, starting with the original rectangle. All masses of rectangles below use weight 1/F on each point of an axis with factor F.

On an alternating drop i, test the entire active set on the replaced axis. For i≤19 simply keep its survivors. Its weighted count after that drop is

    ≲ q^(.14/2^ceil(i/2)) ≲ D^(.34 t_i).

The exponent comparison is checked [exactly](../experiments/scattered_energy.py). For i≥20 use the tighter bounds

    .65 ≤ t_i/t_{i−1} ≤ .71,          .45 ≤ t_i/t_{i−2} ≤ .47,       (2)

which also hold at 19. The one-step interval is invariant under the Walsh ratio recurrence and the two-step bounds follow by substitution.

Suppose the old weighted count is ≲ D^(.34 t_{i−2}). Before sampling, rank the active probes by decreasing mean M over the entire current opposite space. Test the indicator of the first

    ceil(F_{i−2} D^(.68 t_i))

points, or all of them if fewer. Only survivors of this leading group remain active. The weighted count is ≲ D^(.34 t_i), closing the induction. The weighted count surviving from the entire set is ≲ D^(.38 t_i) since .17/.45<.38. Call the other survivors P_i and release them into the core, adding the rectangle of P_i against all currently inactive opposite points. The new rectangle stays fixed except for restriction. Thus no old rectangle needs to expand.

For any active set S, track the function on the opposite side given by the sum of the M rows indexed by S. Its Fourier norm is O(|S|). Its mean can only decrease when S shrinks. When the opposite axis is restricted at j, the factor and count of S give a norm ≲ G_j D^(.34 t_{j−2}), even on the first repeat since either role is at most t_{j−2} in exponent. Thus the increase is ≲ D^(−.10 t_{j−2}). By (1) the mean always stays ≤1/128+o(1). Each active set itself has negligible density. On a first repeat, simply restrict it without release, using the indicator test with cost at most the square root of its count. In particular the active contribution exceeds 1/32 on at most 1/4+o(1) of the opposite probes.

### The first restriction after release

The mean just proved bounds the sum of the ranked scores by one. Hence each released row has mean at most D^(−.68 t_i)/F_{i−2}. For the sum of the P_i rows on the opposite side the mean is therefore

    ≲ F_i D^(−.30 t_i),                                              (3)

and the Fourier norm is ≲ F_i D^(.38 t_i). If the shortcut triggers at i, keep P_i active for the density argument on this step and stop the detailed analysis. Otherwise (3) is ≲ D^(−.10 t_i). At the next alternating drop use this full sum as a test. Its increase is ≲ F_i D^(.38 t_i−t_{i+1}), negligible by (2) and the shortcut rule. Multiplying the resulting mean by D^t_{i+1}/F_i shows that the new rectangle has weighted mass

    ≲ D^(t_{i+1}−.30 t_i) + D^(.38 t_i) ≲ D^(.41 t_i).               (4)

This is where we can start using the joint energy recurrence on the new rectangle. At birth and through the next step its own row side has negligible affected fraction because it is supported on P_i. If the next step is a repeat on that side, test the P_i indicator using its square-root bound. Its density increase is negligible since .38/2<.44. Its contribution on the other side only decreases in that case.

## 3. Joint estimates with new rectangles

Write E_j for the weighted core mass after j alternating drops, **excluding the rectangle just released at j**. At birth process that rectangle only by §2. After the first opposite restriction start a fresh dyadic partition with bound (4). All other rectangles use the [degree grouping and full-row tests](JOINT_PROBE.md#energy-along-an-alternating-prefix). At each step the dyadic partitions create only O(log D) children per group, since positive entries and point weights have polynomial lower bounds. The J possible starting times change the test count by at most a factor J.

We check the background term carefully. For a pair of consecutive drops j−1,j within a partition, a group surviving j−1 has weighted count K′. Test the sum of its full M rows at j. These rows are disjoint from P_{j−1}, since the group was already in the core before j−1. Their mass against inactive opposite points is thus bounded by E_{j−1}. The other points have weighted count ≲ D^(.34 t_{j−2}). Hence the mass Z of any descendant after j obeys

    Z ≲ D^(t_j−t_{j−2}) E_{j−1}
        + K′ (1 + D^(t_j−t_{j−2}+.34 t_{j−2})).

The extra power is negative. Thus the original product dichotomy holds. For ancestral masses m_j either

    m_j ≲ D^(t_j−t_{j−2}) E_{j−1}       or       m_j m_{j−1} ≲ m_{j−2}.

Indeed a group of weighted size K and degree in [h,2h) starts with mass at least hK, contributes at most 2hK′ after one step and satisfies (K′)² ≲ K. Also m_j ≲ m_{j−1} by the single-step count bound. All these inequalities have the same uniform test factors as in the joint proof.

Through step 19 there are no releases and [the original Fibonacci estimate](JOINT_PROBE.md#backwards-along-the-rectangles) gives E_j ≲ D^(.334/P_j^*), with P₀^*=P₁^*=1 and subsequent P_j^* the Fibonacci sums. In particular E₁₉ ≲ D^(.44 t₁₈). Restart the partitions at 19. For j≥19 we claim

    E_j ≲ D^(.80 t_{j−1}).                                          (5)

Every restart at k has mass ≲ D^(.44 t_{k−1}). This holds at 19 and by (4) for a new rectangle. For a background term it follows inductively since

    .80 t_{k−2} + t_k − t_{k−2} ≤ .27 t_{k−2} < .44 t_{k−1}.

After the last restart the backwards product argument bounds a descendant at distance n by ≲ D^(.44 t_{k−1}/P_n^*). Indeed subtracting a common logarithmic error from the log masses gives the Fibonacci inequality, and the last two adjusted log masses each dominate the last one up to that error. Here P_n^* t_{k+n−1} ≥ .65 t_{k−1}: check n=0,1,2, then use P_{n+2}^*≥2.5 P_n^* for n≥1 and (2). Since .44/.65<.80, summing the descendants proves (5). To make the suppressed constants uniform, take one bound exp(C(log log D)²) for the tests and total rectangle count. Use its tenth power for the induction in (5). At a background restart the strict exponent gap absorbs this entire induction factor, and the backwards argument costs at most two factors of the product-inequality constant as in Joint probe. Equivalently enlarge the fixed power to cover those factors. This does not iterate a growing loss at every step.

## 4. Checking the stopping rule

Allow 1/32 total energy from the core by allocating 1/(32(J+1)) to each starting rectangle, including the initial one. There are at most J+1. Each rectangle's bad indicator can only shrink on the unchanged side. At creation and the first opposite drop its bad densities are negligible by (3), the following test and the P_i count. For older rectangles test the bad indicators on the replaced axis. The count per indicator before step j is at most

    32(J+1) G_j E_{j−1}.

Through j=20 the joint proof gives negligible density increases using .334/P_{j−1}^* ≤ 1.9 t_j. Subsequently the square-root indicator bound and (5) give an increase ≲ D^(.40 t_{j−2}−t_j), negligible also on a first repeat. All sums over steps and starting rectangles remain o(1). The original core starts with negligible bad density by (1).

Outside the exceptional sets, the active sets, the high active contributions and these core bad indicators, the true nonzero row sum is at most 1/16. Thus the total bad fraction is at most 1/4+o(1) through the prefix. The shortcuts in §1 finish the argument. The path cannot stop or terminate, proving the theorem.

## 5. A full-span example

Here is a separation of the energy hypotheses. Take a=2^(2n), q=a⁸ and eight copies of the field of order a with trace duality. Use block diagonal multiplication by eight scalars. Choose a uniform block j. Conditional on j draw the scalars independently, all uniform except the jth which has law

    (1−δ) Uniform + δ PointMass(0),         δ=1/(4√a).

All probabilities are rational, so a finite uniform index list with repetitions realizes the law. Take both exceptional sets to be the vectors with at least one zero component. Take X,Y to be the nonzero vectors supported on a single component. Their sizes are 8(a−1)≤q^.14 for large n, and they each span the entire space.

On a full-support input any nonzero frequency supported on one component has squared sign mean (δ/8)²=1/(1024a). Every frequency supported on at least two components gives zero since at least one nontrivial sign uses a uniform scalar. The same holds in reverse. All remaining nonzero pairs with neither probe of full support are masked. Thus the core is zero and each strip sum is (a−1)⁸·8(a−1)/(1024a) ≤ q/128.

Even if one can erase a product of two vanishing-density exceptional sets, no two single subspaces of sizes ≤q^.43 can reduce the remaining core to O(q^.75). On the frequency side the eight intersections with the individual blocks form a direct sum, so one intersection has size at most a^.43. At least a−a^.43 nonzero frequencies in that block remain. On the input side q−o(q) full-support probes remain outside both the proposed subspace and the input exceptional set. Their product contributes Ω(q).

This example separates sufficient hypotheses. It makes no claim that the graph family eludes other methods. The argument for arbitrary scattered sets also covers arrangements with no fixed bound on the number of components.

The [collision run theorem](COLLISION_RUNS.md) permits arbitrary fixed strip energy constants with an arbitrarily small exponent loss. Under bounded agreement it needs only the core hypothesis for the sharp bound and permits core energy O(q^.94).

## Verification and limitations

[Exact checks](../experiments/scattered_energy.py) cover the early exponents, the invariant interval, the late restart margins and 53,868 restricted rectangles. [Lean](../Neo/ScatteredEnergy.lean) verifies the tail comparison, two exponent bounds and a Fibonacci growth step. The dynamic partition and asymptotic theorem are paper proofs. The theorem requires both the energy budget and the sparse cover in (1). A fixed pair agreement bound by itself has not been shown to imply them. No priority claim is made.
