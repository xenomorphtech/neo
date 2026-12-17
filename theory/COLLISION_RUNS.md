# Bounded collision averages and runs of small compressions

Use the [scattered probe model](SCATTERED_ENERGY.md), including its masking convention, with two changes. Keep the arbitrary sets X,Y of sizes at most q^.14 and relax the bound on the remaining rectangle from O(q^.75) to **O(q^.94)**. Allow **any fixed constant C** in the two strip bounds

    Σ_{z∈X,w} M(z,w) ≤ Cq,          Σ_{z,w∈Y} M(z,w) ≤ Cq.           (1)

Write p for the Walsh exponent, x=2−p, L₀ for the initial label count and μ for the initial overlap. The initial correction has width d. The conclusions allow independent scaling and removal of subsequent zero atoms.

* For every ε>0, W ≳_ε d²μ + L₀² q^(p/x−ε). In particular W ≳_ε d^(p−ε).
* Suppose also that distinct indices agree on at most J inputs at each initial label, for **any fixed J**. Then

      inf W = Θ(d²μ + L₀² q^(p/x)).                                  (2)

  Here (1) is automatic. The total of the unmasked squared signs is at most q(J+q/d) by averaging pair agreements. When d<q, the core assumption and the two small sets force d≳_J q as shown in §4.

Constants may depend on the fixed hypotheses. The second conclusion still requires the core estimate. The new issue is that the output laws can initially be far from uniform on most probes.

## 1. Counting levels of the running maximum

At a fixed label start with axes of sizes a,b. At a B probe z let P_z be the law of the output on the dual of A for the uniform measurement index. Write

    c_B(z)=a Σ_y P_z(y)² = 1 + Σ_{w∈A∖{0}} R(z,w)

using the current subspaces, with the analogous c_A. Suppose on each side the mean of c outside a set of density o(1), counting that set as zero, is at most H≥1. For now H is a fixed constant. A drop touches a measurement at a probe when its output merges with a distinct occupied site. Write h,k for the cumulative indices on A,B since the start.

**Run lemma.** Put m=⌊16H⌋+1, K=2^m and δ=1/(32mK). A run of drops each touching less than δ of all probe-index pairs cannot reach max(h,k)≥K, for large q.

Stop at the first such crossing. There are at most 2m drops through it since each proper drop at least doubles one index. For every j=1,…,m assign level j to the step first reaching max(h,k)≥2^j. A step may receive several levels. If A crosses this level, the current B probes form a subspace of index k≤2^(j−1) in the starting B. On these probes the union of indices touched on the A drops through the crossing has mean fraction at most 2mKδ≤1/16, since each earlier input space contains the current one. B drops leave the successive output quotients on those probes unchanged up to isomorphism.

At least half the current probes are outside the starting exception and have at least half their measurement mass untouched. On each such probe at most a/h starting classes can carry that untouched mass, by injectivity on untouched classes. Cauchy–Schwarz gives c_B(z)≥h/4≥2^j/4. Mark those good probes for level j. Their fraction in the **starting** space is at least 1/(2k). Thus the mean contribution of 2^(j−1) times their indicator is at least 1/2.

At a starting probe the sum of the marked weights is bounded by four times its starting c, since the weights are geometric and the last marked level already forces that much concentration. The same argument applies in the opposite orientation. Adding both means gives m/2≤8H, a contradiction. The proof uses the bound on the mean only at run entry. It does not require a large constant fraction of good probes on every subspace.

We will also use a simpler variant. If c≤H pointwise outside o(1) of the probes, choose K a power of two above 8H and use the same δ with m=log₂ K. The final crossing alone contradicts the pointwise cap.

## 2. Charging a step after a bounded run

Number the principal steps by counting drops with touched fraction at least δ and live termination. At the end of a preceding run the starting collision functions bound the current ones on surviving probes, since R is nonnegative. Hence the means outside o(1) are at most KH. By Markov, at least half the probes have collision at most 4KH divided by the output size. Trimming sites above 16KH divided by that size retains at least 3/4 mass there.

Let n,v be the current input and output sizes in the chosen orientation. A label admitting a principal drop has Ω_H(nv) active sites. Indeed outside the exceptions a touched mass at least δ/2 is spread over sites with summed squared probability at most KH/(nv) when each input is weighted by 1/n. Apply Cauchy–Schwarz. The same width bound holds for occupied sites at termination.

Use the [occupancy mass argument](PROBE_OCCUPANCY.md#charging-large-drops) with h₀=max(1/child count,1/new size) at principal drops, zero at other children. Its conditional expectation is O_H(a₀) for the parent mean partner charge a₀. For the large size reduction case use the trimmed mass on half the probes. For a smaller reduction the uniform-partner test detects every touched site with probability at least 1/v. For any required nonnegative test f on the restricted axis add its positive excess over B_H times the old mean divided by its Fourier norm bound and by the test count. The [smoothed restriction estimate](PROBE_REACH.md#a-smoothed-restriction-inequality) permits B_H=32KH and gives conditional expectation O_H(a₀). Use mass one at termination.

All constants in this paragraph can be fixed in advance given H. Stop on failure of the stated parent conditions and include a crossing step in the estimates. Thus the proxies are valid on all histories, with the proof of nonfailure needed only on the selected history. More explicitly, at run entry one may require the fixed mean bound outside a fraction at most 1/(16K), and in the pointwise variant require the pointwise bound outside the same fraction. At the parent require the width and trimming hypotheses above, allowing an exception of size at most δ/4 for the touched mass estimate. In imposing the entry condition use the smaller fraction δ/(4K) to ensure the latter throughout the run. These are constant tolerances, exceeded by none of the o(1) errors below.

## 3. Using a finite number of principal steps

First fix an arbitrary integer N. We prove the lower estimate through N principal steps. The constants may depend on N. Use the [scattered energy proof](SCATTERED_ENERGY.md) with these changes.

**Budget.** Take D=(q/Λ)^(1/x), with Λ a sufficiently large constant chosen after the run bounds. Suppose W/L₀² < c₀D^p. On the selected path, at step j let G_j be the actual normalized width (L/L₀)nv divided by D^n_j, where n_j=Σ_{i<j,i≥1}t_i+t_{j−1}+t_{j−2}. The same Hölder argument, reducing c₀ to absorb the proxy constants, gives

    h_j ≤ B⁻¹ G_j⁻² D^−t_j,        C_j, b_j ≥ B G_j² D^t_j,           (3)

where h_j includes the excess tests, C_j and b_j denote child count and new size, and B can be any prescribed fixed constant. The second inequalities apply at principal drops. Termination is impossible. Use the maximum K over the finitely many run types. Take Λ,B≥K⁴ times a sufficiently large absolute constant. Each step starts with both size factors at least one, and G_j dominates their product. Indeed a newly reset axis has factor at least B before the next run. An axis surviving two runs can spend K², and an older survivor reassigned to a smaller scheduled exponent gains at least D^(.084 t_{j−2}) when the newest axis is replaced again. This last gain exceeds K² for large q. The two new factors from (3), allowing the next run a loss K², give G_{j+1}≥G_j⁴, with the additional repeat gain as in [Joint probe](JOINT_PROBE.md#3-uniform-slack-and-the-easy-schedules).

**Restriction estimates.** Use the actual axis sizes at the principal parent. A run can raise any fixed nonnegative test mean by at most K by restriction. A principal step incurs the multiplier B_H before the additive test error. Both constants are absorbed in the ≲ notation of Scattered energy. In particular for a group of k points with weighted count k/F the surviving weighted count still satisfies

    K′ ≲ D^(t_j−t_{j−2}) k/F + G_j⁻² √k ≲ min(k/F,√(k/F)).

During runs carry all existing rectangles and sets by intersection. This costs at most K per axis in weighted counts or masses. The second-step full-row tests use the current surviving group, so restriction during a run can only reduce its unweighted count. In the background estimate the earlier mass is multiplied by at most a constant. Thus the dyadic product bound, the release and restart inequalities and the indicator density estimates in [Scattered energy §§2–4](SCATTERED_ENERGY.md#2-shrinking-the-sets-and-releasing-rows) retain their strict exponent margins. In particular the only use of the small constant in the ranked tail calculation was to bound the sum of the scores by one. Any fixed bound multiplies (3) and (4) of that proof by a fixed constant.

### A larger starting energy budget

The following calculation replaces the first 19 mass estimates and the first 20 indicator estimates of Scattered energy. Use q as the exponential base, writing r_j=t_j/x, so D^t_j is comparable to q^r_j. Before sampling any history, additionally mark the ⌈q^.14⌉ highest row sums of the original core, and likewise the highest column sums. Include them in X,Y. This changes the size bounds by a constant factor and raises the strip constants to at most 2C+o(1), since the newly included energy is either in the old opposite strip or in the old core. The comparisons for the count induction through 19 have strict slack. After this operation every remaining row and column of the core has sum O(q^.80). Use the enlarged sets throughout, including at the start of the entry-mean induction.

At the first principal step test the current core row sums on the axis to be restricted. Before this step restrictions have only removed entries. The total is O(q^.94) and the maximum O(q^.80), so the Fourier absolute sum of the test is at most the Euclidean norm O(q^.87). The smoothed estimate times the new axis size, divided by its new factor, gives

    E₁ ≲ q^(.94+r₁−1) + q^.87 ≲ q^.87.

Here E_j denotes the weighted core mass and the other axis factor is at least one. This cost bound holds in either orientation. Take e₀=.94, e₁=.87. Recursively set, for 2≤j≤19,

    e_j = max{ .94/P_j,  max_{2≤k≤j} (e_{k−1}+r_k−r_{k−2})/P_{j−k} },

where P₀=P₁=1 and P_j=P_{j−1}+P_{j−2}. Then E_j ≲ q^e_j. Indeed the backwards product estimate applies from time zero if there is no background term, and from the last such term k otherwise. The new e₁ tightens the first possible background contribution. The proof needs only finitely many iterations here. The [rational checks](../experiments/scattered_energy.py) bound r_j above and below using a bracket for the cubic root and give

    e_{j−1} < 1.998 r_j    (1≤j≤20),          e₁₉ < .44 r₁₈.

Thus the square-root indicator tests still have strictly vanishing errors, and the restart at 19 is valid with the original late bounds. The tightest relative gap is at step three, where e₂=.47. The term .94/P₂ alone would prevent this argument reaching exponent one.

### Closing the finite prefix

**Entry means.** Initially the true collision functions have bounded means outside the exceptional and active sets and the negligible bad fraction from the core, by (1). Inductively the test for the sum of the active rows has norm O(number of active rows). Its additive error is still ≲ D^(−.10 t_{j−2}) by the count bound. Its mean is multiplied by at most K B_H at an interval and can only decrease when rows leave the active set. The core and all the released rectangles have total contribution at most one outside o(1) of probes by the preceding paragraph. At the shortcut step one may keep the new releases active. Thus an entry mean bound H yields a fixed next bound, for example 10+10K B_H H, taking H initially at least 2C+5. The parent costs at this stage use only H. This recursion defines constants before selecting the path. One uses the geometric run lemma anew at each entry.

**After a shortcut.** A first repeat or a new size factor F_i≥D^(.20 t_i) gives the direct indicator estimate from Scattered energy for all subsequent steps. For bounded means use instead the function min(c,R₀) for any fixed truncation R₀. Its Fourier norm is at most R₀√v on an axis of size v. At the shortcut all such means are at most H+o(1), with H independent of R₀. The same strict surplus absorbs the factor R₀, and c on the unchanged side only decreases. Thus all fixed truncations have the next mean bound uniformly in the sense of limsup. To avoid an infinite list of tests one can take R₀=log q throughout. The initial exceptional fractions at the shortcut decay faster than any inverse power of log q for fixed N by the strict exponent margins, so the same argument applies. The set above log q has density o(1) by Markov, giving the required entry condition.

Finally L/L₀≥D^(Σ_{i=1}^N t_i) after N steps and W≥L² by terminal width. Since 2Σ_{i≥1}t_i=p by the Walsh width identities, choosing N sufficiently large proves the first assertion, including paths with fewer steps by the impossibility of termination. The d claim follows by splitting at q=d^x and using μ≥1/q.

## 4. Bounded agreements give the exact order

First, d≳_J q follows from the core hypothesis alone in this case. In the reverse orientation, summing output collision probabilities over Y costs at most J+|Y|/d by counting agreements. The transpose has the same bound by equality of ranks. For each of q−o(q) input probes outside X and Z_A the nonzero row energy is at least q/d−1 by Parseval. All of this energy is charged either to the core or to the Y strip. Therefore

    (q−o(q))(q/d−1) ≤ O(q^.94) + q(J+|Y|/d),

which implies the claim. This also proves (1) from the full energy bound.

### The first two principal restrictions

Put k=1+⌊log₂ J⌋ and λ=min(.05,1/(2k)). Split each original nonzero probe law in either orientation at site probability τ=q^−λ. By [heavy-site incidence](HEAVY_SITES.md#1-incidences-of-heavy-sites) the sum over probes of the masses on sites at least τ is ≤2J for large q, since τ d^(1/k) tends to infinity. Write L_z(w) for the unnormalized sign expectation of the remaining submeasure. For any subset S of nonzero probes and every opposite probe w,

    Σ_{z∈S} R(z,w) ≤ 4J + 2 Σ_{z∈S} L_z(w)².                         (4)

The full opposite mean of each light square is ≤τ by Parseval. The sum of these means is O_J(1) by agreement counting. Each light square has Fourier absolute sum at most one since its coefficients are the nonnegative difference law of a subprobability.

Run §3 for the first two principal steps with constant bounds. A repeat at step two gives a fixed positive power surplus, handled below. Otherwise each axis has undergone one principal restriction. The claim is that, unless one of the first two new size factors exceeds q^(λ/8), the mean of the light sum for **each** surviving strip on the opposite axis is O(q^(-λ/4)).

Here are the tests proving this assertion. They are fixed at their respective parents, and use the same selection.

* At the first principal restriction of an axis, let S be its surviving original strip and define p_z as the current opposite mean of L_z² for z∈S, zero elsewhere on the axis. At that time max p_z=O(τ) and Σ p_z=O(1). For the axis restricted first this follows from the bounded preceding run. For the axis restricted second, at step one test the light squares of its strip on the first axis. Charge the **sum of positive excesses** above the common smoothed multiplier by using norm budget |S_old|, where S_old is that strip at the first parent. Its expectation is bounded by linearity. The sum of excesses on the selected path is ≲ q^.14 D^−t₁=o(τ). This controls both the maximum and sum, and intervening runs cost only constant factors.
* Test p at the principal restriction of its own axis. Its Fourier norm is at most √(Σ p_z²)=O(√τ). For old size v≳q and new size b=F_i D^t_i, the sum over surviving probes is thus

      ≲ b/v + b D^−t_i √τ ≲ F_i (q^−.51 + q^(−λ/2)).

  For F_i≤q^(λ/8) this is O(q^(-λ/4)), absorbing the test factors. On the next restriction of the opposite side test the sum of these surviving squares with norm at most q^.14. The additive error ≲ q^.14 D^−t₂ is again smaller. Ignored steps multiply means by bounded factors.

### Continuing without growing constants

If either factor crossed q^(λ/8), or if step two was a repeat, the next width surplus is at least D^κ for a fixed κ>0 depending on J, up to fixed factors. For a crossing at step one keep the full analysis of §3 through step two, including its early shortcut if appropriate. The growth G_{j+1}≥G_j⁴ forces a contradiction after a bounded number N(J) of further steps, since a new size cannot exceed q. Use §3 with constants fixed for this many steps, taking the direct shortcut only at its stated threshold. No assumption that λ/8 alone suffices for the direct indicator estimate is needed.

On the remaining histories the light sums have vanishing means after step two. Now use the pointwise variant of §1 with a single fixed bound H=4J+10. In detail, at a run entry outside the exceptional, active and core bad sets and the probes with light sum above one, the true c is at most H by (4). Those sets have density o(1). At the first two steps the core bounds come from §3. Inductively use the pointwise run lemma, the parent estimates of §2, and the same scattered-energy partitions. Add tests for the sums of the light squares over the current active sets. Their norms are bounded by the active counts just as for the original strip sums. Deleting active rows can only reduce these functions. Thus their means remain o(1) all the way to the usual drop cutoff or a shortcut. Indeed each update multiplies the old mean by a fixed constant and adds ≲ D^(−.10 t_{j−2}), so even O(log log D) updates cost only a power of log D in the multiplier. The sum of the original active scores remains O(1) by (4). This validates the ranked release argument with a fixed score bound. After a shortcut track the indicator c>H instead, using its square-root cost and monotonicity on the unchanged side. Starting from the polynomial or D^(-Ω(t_j)) density estimates above, fixed multipliers at each remaining step preserve o(1).

For clarity on the cost constants, choose the finite prefix constants of §3 for the large-surplus branch and the first two steps, and the fixed pointwise constants for the other branch. Use their maximum in the proxy expectation bounds. The path selection needs one small fixed c₀ and one large fixed Λ. The choice is predictable from the observed factors and axis choices, with the crossing step charged under its old rule. Runs contribute at most fixed multiplicative losses. Over O(log log D) steps their products are absorbed by the test allowance, including in the backwards mass estimates. In (3) choose B large enough that G_{j+1}≥G_j⁴ still holds. Thus on the pointwise branch the usual cutoff ⌈log₄ log₂ D⌉+3 forces a size above q. This proves (2).

## 5. Arbitrarily large energy constants

Fix a power of two s≥2 and take q=s^(100n), a=q^.06, b=q^.94, d=q^2.25. Use a block diagonal family on the fields of sizes a and b, paired by binary traces. On the small block choose d distinct 38-tuples defining the alternating forms

    Tr(u S_i z) = Tr(Σ_{j=1}^{38} c_{ij}(z^(s^j)u + z u^(s^j))).

Use complete cycles of c₁ for each selected tail, possible since a³⁸>d and a divides d. For z≠0 the sign mean is one for u∈𝔽_s z and zero otherwise by averaging c₁. Differences have at most s⁷⁶ kernel points for large n by the [Frobenius polynomial argument](MASKED_PROBE.md#alternating-forms-with-arbitrary-coefficient-subsets). On the large block choose d distinct maps y↦c y+e y²+f y⁴ in complete cycles of (c,e), possible since b² divides d≤b³. Their differences have at most four kernel points and the two-input evaluations are uniform. Couple the lists by any bijection. The agreement bound is 4s⁷⁶, fixed as n grows.

Take X and Y to be the nonzero small-only probes and Z_A,Z_B to be the pure probes. The core costs at most a² by [the large-block Bessel estimate](BLOCK_ENERGY.md#2-separating-the-two-kinds-of-probes), summing also over zero small components. Each masked strip has energy exactly

    (a−1)(b−1)(s−1).

Indeed the opposite probe must be mixed and its small component can be any of the s−1 nonzero multiples over the subfield. The ratio to q approaches s−1, arbitrarily large across these fixed families. For one label the initial cost is O_s(q^3.5), so the complete-chain optimum is Θ_s(q^(p/x)). The example illustrates the relaxed bound for the displayed strips, without asserting uniqueness of that decomposition.

## Checks and limits

[Exact checks](../experiments/collision_runs.py) test level counting and untouched mass at 2,240 states, and the light test norm and subspace identity on 25 finite functions. [Lean](../Neo/CollisionRuns.lean) checks the finite sum interchange, the concentration step, the record count implication and the light second moment and the ranked score bound. The graph arguments and asymptotic family are paper proofs. The exponential dependence in the run lemma is an upper bound without a matching example. The [first restriction estimate](FIRST_RESTRICTION.md) gives a weaker exponent with a tail condition in place of the core bound. The sharp case of arbitrary fixed agreement with no sparse core hypothesis remains open. No priority claim is made.
