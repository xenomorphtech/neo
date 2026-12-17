# A lower bound from the mass on occupied outputs

The shape of the exceptional Fourier frequencies need not be known. A compression is expensive if it merges a substantial fraction of the measurements. A succession of other compressions can remove only a bounded factor from either axis before such a merger occurs.

## Theorem

Use the [independently scaled graph model](PROBE_BALANCE.md), allowing all zero atoms to be deleted after the initial width-d correction. The two original axis sizes need not coincide. Fix one probability law π on the d measurement indices. At any initial label and either orientation, call a probe u good if the output law P of the measurement at u satisfies

    Σ_y min(P(y),s/V) ≥ 1/2,                                       (1)

where V is the output cardinality in that orientation and s≥1. Assume **at least one quarter of the probes in every binary subspace of size ≥2 are good**, separately at each label and in each orientation. Then for fixed s,

    W ≥ c_s d^p,          p = 1.556595837442… .

For s=d^o(1) the conclusion is W≥d^(p−o(1)). Arbitrary changes of orientation, arbitrary depth and label-dependent linear compressions are allowed. The proof does not use a degree bound on the initial maps beyond binary linearity, any Fourier energy estimate, or even closeness to uniform. For instance (1) holds when the output collision probability is at most s/(2V), since the mass of atoms above s/V is at most (V/s)Σ P(y)².

## A fixed submeasure follows each probe

At every good original probe keep weights on the measurements dominated by π, trimming each output class proportionally to cap its mass at s/V. Use zero weights for other probes. Fix these choices once for each original label and orientation. As in [the path argument](PROBE_BALANCE.md), the maps on a label history are S F_i T, with F_i the original map or its transpose. A current input produces a uniform probe in im T when the input is uniform. A compression restricts the other probe space im Sᵀ, and a transpose exchanges the axes.

On a given surviving probe the weights are unchanged throughout. Quotienting the original output to effective size v=|im S| preserves the cap s/v since all fibers have the same size. Whenever the current input probe subspace has size at least two, the average retained mass is at least 1/8. At each step use the weights appropriate to its orientation.

Choose K a power of two with 16s≤K<32s and put δ=1/(64K²). A drop is a strict decrease in an effective axis size. For a sampled child call a measurement touched at a probe if its current output merges with any other distinct occupied output. Call a drop large if its average touched weight over current probes is at least δ. This classification is by mass, independently of how many dimensions are removed.

## How far can a run of small drops go?

Start with both sides larger than K. In a segment containing no large drops neither side can shrink by a factor K or more. Suppose one side first reaches this threshold. There have been at most 2 log₂ K drops including this last one. The other side has shrunk by less than K.

Consider only the steps compressing the crossing side, and average over the final surviving probes on the other side. These probes form a subspace of index less than K in each of the earlier input spaces for these steps. Thus restricting the average can multiply any of their nonnegative touched weights by at most K. The union of all touched measurements on these steps has average weight at most

    2(log₂ K) K δ ≤ 1/32.

Yet at each such probe, an untouched initial output class stays distinct from all other classes throughout the segment. In the crossing orientation the outputs are successive quotients of the same values, even if the other axis has also been compressed. If the starting size was v, at most v/K original classes remain untouched, carrying at most s/K≤1/16 of the retained mass. The surviving probes still average at least 1/8 in total, forcing touched weight at least 1/16. This contradiction proves the claim. Non-drops do not change any equality class.

## Charging large drops

At a given label let a be the mean over uniform input and i drawn from π of the maximum fraction of children merging the measurement output with any one distinct occupied partner. The label average of a is at most the independent mass α. If any child gives a large drop, then a≥δ/C where C is the number of children. Also at least δ v/s occupied coordinates per input on average are active by the cap, so the label contributes at least (δ/s) times the product of effective sizes to the pruned width.

For a child with new effective size b, at each probe distribute the retained weights on the old outputs as p_y. The weighted sum of off-diagonal collisions against an independent retained partner is

    Σ_bins (Σ_{y in bin} p_y)² − Σ_y p_y².

Its average over children and probes is at most a, by taking the maximum over partners after averaging over children. When v≥4sb this sum at a good probe is at least 1/(8b), since the total retained mass m is at least 1/2 and the sum is at least m²/b−ms/v. Thus the mean contribution to 1/b from such children is at most 32a. For v<4sb use a uniform partner from all v effective output sites, with missing sites contributing zero. Every touched output has at least one partner, so the average of touched weight divided by v is at most a. Hence

    E_child 1{large}/b ≤ (32+4s/δ)a.

As usual follow a uniform random history. At a large drop assign proxy width H=L times the product of effective sizes and proxy mass h=max(1/C,1/b). Use the same width with mass one at live termination and zero proxies elsewhere. Stop tracking immediately after either side becomes one, including the crossing step. The terminal width bound follows from the cap and retained mass. At each layer with actual width N and mass α,

    E H ≤ (s/δ)N,      E h ≤ (32+(4s+1)/δ)α.

Consequently some path has

    (Σ (H² h)^(1/3))³ ≤ B W,       B=(s/δ)² (32+(4s+1)/δ),

by Hölder. The sum omits the initial correction. All choices of weights may depend on the probe, because they are dominated by the same π before averaging.

## The deterministic schedule

Use x=2−p and the [Walsh exponents](WALSH.md) t₋₁=t₀=x, decreasing to zero, with

    n_j=Σ_{1≤i<j}t_i + t_{j−1}+t_{j−2},     2 n_j=p+t_j,
    t_j≥.4 t_{j−2}.

First suppose W<d^p/(B K⁸), with s fixed and d sufficiently large. Both starting sizes are at least B K⁸ d^x since the initial maximum overlap is at least the reciprocal of each axis size, by transposing the maps. Index large drops and live termination only. Before index j assign the most recently replaced side role j−1 and the survivor role j−2, tracking replacements only at large drops. Both effective sizes are at least d^t_i/K^j in their respective roles. Indeed each intervening run loses at most a factor K on either side, and a new side at a large drop will be at least d^t_j.

At j=1, H≥d^n₁ even after the first run. At subsequent indices put

    G_j = L / (K^(2j) d^(Σ_{1≤i<j} t_i)).

Then H≥G_j d^n_j. For the first step use G₁=1 in this inequality. The proxy budget forces h<K⁻⁸ G_j⁻² d^(−t_j), excluding termination and giving C,b>K⁸ G_j² d^t_j. Thus G₂≥K⁴ and G_{j+1}≥K⁶ G_j³ for j≥2. This proves the asserted side and label induction.

To verify that the run argument stays applicable, let J=ceil(log₃ log₂ d)+3. There cannot be J large drops, since L is at most √W throughout by the actual terminal width and the label growth would exceed this. Up to index J, d^t_J/K^(J+1) tends to infinity because t_J≥x·.4^ceil(J/2). Every run therefore starts with both sides greater than K. Neither a run nor a large drop can reach size one. No finite path can end. This proves the fixed-s result, with bounded d covered by W≥1.

If s=d^o(1), assume instead W≤d^(p−ε) along an unbounded sequence for fixed ε>0. The same proxy estimate now forces C,b>d^(ε/2) K⁸ G_j² d^t_j. Hence G₂≥d^(ε/2) and the label count exceeds √W after a bounded number of large steps depending only on ε. For that fixed number of steps all t_i stay positive and every required power of K is d^o(1). This proves the exponent statement.

## A necessary concentration test for an exponent improvement

Fix 0<ε≤1 and take d sufficiently large in terms of ε. Put σ=ε²/1000. If W≤d^(p−ε), then for **every** choice of π there is an initial label, an orientation and a probe subspace of size at least d^σ on which more than three quarters of the probes have the following property. Some set of fewer than V/(2d^σ) output sites carries more than half the mass. These sets may differ by probe.

To see this, run the preceding proof with s=d^σ, requiring the quarter-good test only on subspaces of size at least s. Failure of (1) implies the claimed concentration by taking the sites with P(y)>s/V. If the quarter-good test holds, stop tracking on falling below s. Each run starting with both sizes above Ks retains both sizes at least s, by the very same first-crossing proof. The cost factor B K⁸ is O(s¹⁷), so (for large d) there is still a gain d^(ε/2) in the lower bounds on C,b. Take J=ceil(log₃(4/ε))+3. Then G_J≥d^((ε/2)·3^(J−2))>d, impossible. For j≤J we have

    t_j ≥ x·.4^ceil(J/2) > .01 ε,        (J+2)σ ≤ .008 ε.

Indeed x>.4, ceil(J/2)≤(log₃(4/ε)+5)/2 and J+2≤8/ε. These strict margins give d^t_J/K^J > Ks for large d, validating the run argument until that index. This proves the test. In particular one may ignore subspaces of size d^o(1) for the exponent-only conclusion.

The [smoothed restriction argument](PROBE_REACH.md) strengthens this existence statement to a high-probability statement about the actual history.

## A family with too many exceptional frequencies for the earlier mask

Let q=2^n with n a sufficiently large multiple of six. Use the [alternating trace family](MASKED_PROBE.md) over the subfield of eight elements. Before evaluating its form on u,z, apply the same binary linear permutation

    ψ_t(u)=u+t u⁴

to both arguments. Here t ranges over M=floor(q^(.1)) distinct noncubes in the field. Noncubes exist in abundance since the multiplicative group has order divisible by three, and the noncube condition makes the only root zero. Take equally many complete batches per twist, where one batch varies the first coefficient freely and fixes the other two. At every nonzero u the output in one batch is uniform on the annihilator of

    H_t(u)=ψ_t⁻¹(F₈ ψ_t(u)).

Indeed the first coefficient character vanishes exactly on this binary subspace, and all terms vanish there. The form is symmetric, so the same holds for the other orientation. Mixtures retain the pointwise cap 8/q. The theorem applies with s=8. Every weighting still misses at least half the outputs at every nonzero probe because u belongs to every H_t(u).

For fixed u≠0 and z outside {0,u}, membership requires z+t z⁴=ω(u+t u⁴) for one of the six elements ω of F₈ outside F₂. Each equation is linear in t and cannot be an identity since ω⁴≠ω. Thus each such z occurs in at most six twists. At least M distinct z occur per u, each with Fourier mean at least 1/M under the uniform measurement law. Even after deleting q^o(1) entries per row, energy at least (q−1)/(2M) remains for large q. This rules out every [earlier mask](MASKED_PROBE.md) with binary span size q^o(1) when d has order q^(1/x), because q³/d has exponent 3−1/x<.75 in q. This comparison uses the uniform law in that criterion. It does not preclude a different argument based on selected subfamilies.

For completeness the example can be made competitive in the graph cost itself. Take all q second coefficients and floor(q^(1/x−2)/M) third coefficients per twist, choosing the third coefficients so that a₃ t^512 is distinct for each pair (twist, third coefficient). This is possible since fewer than q keys are needed. Then d is asymptotic to q^(1/x). In the trace pairing the linearized map has binary Frobenius exponents from −11 to 11. Indeed the three original shifts are 3,6,9, either sign, and the substitutions shift these by 0 or ±2. Only the ninth shift acting on t u⁴ with z unchanged contributes to exponent 11, with coefficient a₃ t^512. Distinct keys therefore give differences with kernel size at most 2²², by raising to the eleventh Frobenius power and counting roots. For equal keys the twist is common and invertible, so the original alternating family bound applies. The initial overlap is O(1/q). The [Walsh upper schedule](WALSH.md) works with this q of order d^x, with bounded rounding changes to the first two polynomial degrees. Thus the example has cost Θ(d^p) at the optimum over subsequent compressions.

## Verification and scope

[Integer checks](../experiments/probe_occupancy.py) cover 7,360 weighted quotients, all 63 nonzero probes with 42 twists in the field of size 64, and 36 adjoint and leading-coefficient checks in the field of size 2²⁴. [Lean](../Neo/ProbeOccupancy.lean) checks the loss, conditioning, collision and label inequalities. The path and field arguments are paper proofs. No claim of priority is made. This result does not rule out general linear families with concentrated output laws on entire probe subspaces.
