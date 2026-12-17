# A square-root bound for every exceptional count

Use the [binary graph model](PROBE_BALANCE.md) with equal initial axis sizes q, the prescribed width-d correction, independent scaling and optional deletion of later zero atoms. Suppose one common measurement law gives bounded mean normalized collision rate c at every initial label in both orientations, with bound H≥1. Let K be the maximum count of probes above H. Write r₁=4−p/x for the first Walsh exponent and set

    B(K) = max(q^r₁, √K).

**Theorem.** For every 0≤K≤q,

    W ≳_H d²μ + L₀² q⁴ / B(K).                                      (1)

There is no tail exponent hypothesis. In particular the bound interpolates between the full fixed-size Walsh order and the bounded-mean lower bound q^(7/2) on the continuation. The lower bound can use the counts of individual labels as in §3.

[The endpoint examples](TAIL_LOSS.md) attain the square-root dependence for arbitrarily slow excess over q^(2r₁). Section 4 gives further matching sequences with K comparable to q^(1−1/n) for every odd n from 49 to 77 inclusive. The [size-weighted estimate](SQUARED_RESTRICTION.md) improves the continuation bound by a diverging factor whenever K(log log q)⁴/q→∞. At bounded W/(L₀² q^(7/2)), [Reciprocal runs](RECIPROCAL_RUNS.md) excludes first principal output sizes O(√q) on any fixed positive fraction of histories.

## 1. Where the two earlier bounds apply

For K≤q^.979 use [Tail loss (1)](TAIL_LOSS.md) since q^(p/x)/√max(1,K/q^(2r₁)) equals q⁴/B(K). For K≥q^(48/49) use the [first restriction theorem](FIRST_RESTRICTION.md). At any fixed truncation T the function

    H + T · 1{c>H}

majorizes min(c,T). Its mean is at most H+TK/q. For K=o(q), the displayed majorant has mean ≤H+1 eventually for each fixed T and Fourier absolute sum ≤H+T√K. For a sequence with K/q bounded below by a positive constant, use min(c,T) itself with mean ≤H and Fourier norm ≤T√q. The first restriction theorem then gives Ω_H(L₀²q^(7/2)) on this second sequence. This suffices by a subsequence argument for a uniform constant in (1). Indeed along a hypothetical sequence with the ratio tending to zero, pass to a subsequence on which K/q converges. When the limit is zero, its bound is

    L₀² q^(7/2) min(q^(1/98), √(q/K)) = L₀² q⁴/√K,

since √(q/K)≤q^(1/98). The factor L₀² follows from the normalized budget in §1 of that proof. In the positive-limit case the two desired bounds are comparable along the subsequence. The initial charge already pays d²μ.

## 2. Closing the interval between .979 and 48/49

Suppose q^.979<K<q^(48/49) and W=o(L₀² q⁴/√K). In the notation of [Tail endpoint §1](TAIL_ENDPOINT.md#1-endpoint-selection) put ε=W/(L₀²q^(4−r₁)) and use [u]=q^(u/1000000), R_i=1000000 r_i. Since R₁<489443,

    ε√K/[R₁] = o(1),                ε=o([−57]).

The first exceptional indicator leaves a fraction O_H(K/q+ε√K/[R₁])=o(1). The bounded initial runs and the second entry proof therefore apply. The **two** first factors, new size F₁ and child count divided by [R₁], are each at least a fixed multiple of ε⁻¹. For the alternating second step their product enters the parent width surplus. Squaring the width in the budget gives

    F₁ ≥ [50],       Y=F₂ ≳ ε⁻⁵ > [225],       Y ≥ F₁²

eventually. This avoids the growing horizon, where the smaller initial A density saving would otherwise enter the moment estimates. A second or third repeat and Y>[4331] have the same finite shortcuts as in [Tail endpoint §2](TAIL_ENDPOINT.md#2-finite-branches). The fourth-step core indicator uses the same product estimate E₃≲[338000] as there.

For [225]≤Y≤[4331] use [Ranked rows](RANKED_ROWS.md) with the [large-surplus changes](TAIL_SUPREMUM.md#1-reduction-to-a-small-positive-size-surplus). The initial A exceptional fraction is at most [−20408] since 48/49<.979592. Use this saving in the head moment, h=u−2f for the restored B mean, and start the first-factor bins at f=50. As before F₁≤√Y covers the upper end of the first-factor range. The third excess bins have width 500 with the last one unbounded. The [integer certificate](../experiments/all_counts.py) checks all comparisons for 357,749 profiles and 3,023,104 combinations with axis orders. In particular every final label exponent exceeds half the target width exponent even when using the original Walsh budget after the second step. This is the desired contradiction.

## 3. Individual labels and weighted measurement laws

Let I be any subset of the initial labels. At each r in I allow its own measurement law π_r satisfying the mean bound in both orientations, with maximum exceptional count K_r across those orientations. Suppose a probability law π and numbers ρ_r≥0 satisfy ρ_r π_r(i)≤π(i) at every measurement i. Then

    W ≳_H d²μ + (q⁴/L₀) (Σ_{r∈I} (ρ_r/B(K_r))^(1/3))³.             (2)

For a common law take all ρ_r=1. A positive fraction of labels with K_r=O(q^(2r₁)) thus suffices for the full Walsh order under that law, regardless of the other labels. For a fraction θ the continuation coefficient supplied by this argument is proportional to θ³.

To prove (2), consider the descendants of one root r alone. At layer j after the prescribed initial correction let N_{jr} count their active coordinates. Let a_{jr} be the average occupied-partner charge under π_r and uniform descendant labels and inputs, with charge one at termination. Define

    V_r = Σ_j (N_{jr}² a_{jr})^(1/3).

The one-root proof above gives V_r³ ≳_H q⁴/B(K_r). Indeed the continuation proof omits the initial correction entirely. At each subsequent layer it uses exactly the average under the chosen law to bound the expected mass proxy, as in [the path argument](PROBE_BALANCE.md#from-pruned-widths-to-one-path). The maximum over measurements only appears when converting this average to the actual mass. Thus one may keep the average in the one-root inequality. The terminal width still counts every descendant. A root does not need to be a valid separate identity decomposition.

The actual width N_j dominates Σ_r N_{jr} because these coordinates have distinct label indices. The actual mass α_j dominates L₀⁻¹ Σ_r ρ_r a_{jr} by domination under π and the equal number of descendants of each root. Hölder gives

    Σ_r ρ_r^(1/3) (N_{jr}² a_{jr})^(1/3)
       ≤ (Σ_r N_{jr})^(2/3) (Σ_r ρ_r a_{jr})^(1/3)
       ≤ L₀^(1/3) (N_j² α_j)^(1/3).

Sum over j, cube, and include the prescribed charge. This proves (2). In particular there is no assumption that the π_r maximizing the separate estimates coincide. The domination coefficients account for the cost of combining them.

## 4. Matching examples farther above the threshold

Use the [projected quadratic construction](TAIL_WINDOW.md#2-deterministic-counterexamples) with odd n from 49 to 77, k=(n−1)/2, l=1 and Q=2^m growing. Put q=Q^n, B=Q^k, T=B/q^r₁=Q^γ. The same hypotheses on the field maps hold because they need only 1≤l<k. In this range

    0 < γ=k−nr₁ < 6/19.

The initial mean is ≤5 and with cap 5 the forward count is B(B−1)+BQ for sufficiently large Q. Every probe with x=0 is exceptional, as are the B(B−1) solutions with x≠0. The reverse count is at most BQ. Thus K is comparable to B²=q^(1−1/n).

Use B children at step one as in Tail window, costing O(q⁴/B). In the [rounded Walsh schedule](WALSH.md#rounding-without-a-growing-cost-factor) multiply the second size and child count by T^(−4/3) and the fourth by T⁻¹ up to binary rounding. Leave the remaining factors unchanged. Both reductions are proper and all bit ratios controlling polynomial degrees remain bounded by the positive gaps checked in the certificate. The second width is at most B²q/Q after pruning. Write w=4−r₁. Its cubed cost is

    O(q^w T^(16/3)/Q²) = O(q^w/T)

since (19/3)γ≤2. The fourth change permits the smaller reduction at step two while still paying for later widths.

For j≥3 put y₁=1, y₂=−4/3, y₄=−1 and all other y_i=0. The width ratio against the reference schedule is O(T^h_j), where h_j=Σ_{i<j}y_i+y_{j−1}+y_{j−2}. The cubed cost ratio is O(T^(2h_j−y_j)). The exponents at steps three and four are −4/3 and −7/3. At steps five and six they are −14/3, and thereafter −8/3 including termination for large q. The geometric summation of cube roots still gives total O(q^w/T). The initial cost is at most q⁴/B². Consequently

    inf W = Θ(q⁴/B) = Θ(q^(7/2+1/(2n))).

In particular n=77 gives exponent 270/77. These are sharp sequences for the count bound. They have unbounded pair agreement and do not settle optimality for all intermediate counts or the unrestricted dimension exponent.

## Verification

Run `python3 experiments/all_counts.py` for the interval and construction checks. [Lean](../Neo/AllCounts.lean) checks the second surplus, the joining exponent and the perturbation inequalities. The graph and path arguments are paper proofs. No priority claim is made.
