# Using the next active width to count predictions

**Subsequent result.** The [joint trace bound](LIST_SPECTRUM.md) excludes the hypothetical cheaper binary chains for arbitrary initial sizes and proves the lower exponent 4376/2813 in that model.

Use the binary graph model, effective inputs and notation of [Conditional lists](CONDITIONAL_LISTS.md). Write Q=d^(1250/2813), w=3.5008, P=4376/2813, b for the initial label count, D for the input index before the first large merger, and r=1.56155. A large merger branches at least Q^.21 ways. Include termination as a large step.

**Theorem.** If W=o(d^P), then on uniform label histories

    D / (Q^.443 b^(−.72)) → ∞ in probability.

In particular D/Q^.299 tends to infinity since b<Q^.2. Thus W ≳ d^P whenever a fixed positive fraction of histories have D≤C Q^.299, or satisfy the stronger label-dependent criterion D≤C Q^.443 b^(−.72). The implicit constant can depend on C and the fraction. Early termination was already excluded by [Surviving inputs](SURVIVING_INPUTS.md).

**Pair structure.** On histories of probability 1−o(1), for each fixed ε>0, all but an ε fraction of indices have the following numbers of distinct other indices agreeing with them. Agreement means the fraction of effective inputs giving equal outputs.

| State | Minimum number up to a factor depending on ε | Minimum agreement up to a factor depending on ε |
|---|---:|---:|
| First large parent | Q^.729 | Q^(−.557) b^.28 |
| First large child | Q^1.208 | Q^(−.079) b^.28 |

The two neighbor sets can differ. For binary linear maps the negative binary logarithm of agreement is the rank of the difference. For example the second row requires many differences of rank at most .079 log₂ Q − .28 log₂ b + O_ε(1). This is a test on the maps themselves, even if the original input space was arbitrarily padded.

## 1. Two widths and one adaptive cutoff

Take the good paths of [Surviving inputs §§2–4](SURVIVING_INPUTS.md#2-path-selection-and-tests), with one extra predictable second-stage transfer test. At the two large mergers write n₁,n₂ for active counts, m₁,m₂ for input sizes and C₁,C₂ for branching. Normalize the counts by

    U=b n₁,    V=b n₂,    M=b m₂.

We have m₁≳Q/b, C₁≥Q^.4992 and C₂≥Q^.4928. The touched fractions and path budget give

    U² ≲ Q^w C₁,          V² C₁² ≲ Q^w C₂.

Indeed h≥ω/(32 C) and the label counts are at least b and b C₁. At the second child the quarter-trace rank is ≳Q^.9152/b. If F counts all branching factors before that child other than C₁,C₂, the suffix bound gives

    F C₁ C₂ ≲ Q^1.03583472 b^(−.219225).

Consequently F≤Q^.044 eventually, and substitution for C₂ gives

    V ≲ Q^1.51952,          U² V ≲ Q^5.51952.                         (1)

For the extra test use the ordinary first high reference with coefficient 2⌈Q^.5264⌉ and the second ordinary trimming parameter τ=δ^(1/4). At the second parent take

    K = ⌈Q^w / (L² n₂ m₂)⌉,

using K=1 for zero width, which cannot occur here. This depends only on the parent and the fixed chain. The [transfer error](TRANSFER_FRONTIER.md#2-exact-transfers) term h n₂/(τ m₂ K) is at most δ^(3/4) by the path budget. The other terms are unchanged from the ordinary second transfer, so the residual trace is o(1).

If K≤Q^.4494 b^.28, the two coefficients and the .0528 spectral cutoff at the root would give quarter-trace rank ≳Q^.9714/b^1.28 at the second child. This contradicts the suffix bound since

    2(.992+B)+r(.9714−1.28B)>w,       B=log_Q b≥0.

Therefore the unrounded expression for K exceeds half that threshold eventually. Using L≥b C₁ gives

    V M ≲ Q^(w−.4494) C₁^(−2) b^(−.28).                               (2)

Keeping both factors in (2) is important. Separate upper bounds on V and M would lose a power.

## 2. The next active rows capture the first child

All Grams have trace one. At the second child a rank ⌈Q^.972/b⌉ projector captures 1−o(1) of the trace by the [full-trace version of the rank schedule](CONDITIONAL_LISTS.md#3-lists-and-a-diffuse-label), since 1.984+.972r>w. The second ordinary transfer approximates that child graph in Frobenius norm to o(1) by the trimmed graph times a contraction. On the singleton bins the squared operator norm of this approximant is at most

    O(b Q^(−2+.0528+.5264)).

In fact on these rows there is no grouping multiplier, by the [row argument](ACTIVE_TRANSFER.md#transfer-through-one-child). Multiplying by the projector rank gives o(1). The child therefore has o(1) mass on singleton bins. Every inactive site at the second parent passes into a singleton, so its active rows carry 1−o(1) of its mass.

Their span in measurement space has dimension at most n₂. The nuclear distance from first child to second parent is o(1) by the ignored-step estimate. Hence a projector of rank at most n₂ captures 1−o(1) of the first child. This uses no identification of the two input spaces.

## 3. Two lists from the same observations

Allow a small fixed failure probability γ>0. Constants below may depend on γ. At the first child keep bins having at least

    H = c Q^1.9984 / V

occupied first-parent sites, with c sufficiently small. This tends to infinity by (1). On the smaller bins the first low transfer approximant has squared operator norm at most H b Q^(−1.9984). Multiplying by n₂ gives c. Projecting as in §2 shows that the discarded mass is at most c+o(1). This estimate uses the original bin sizes before trimming.

For x uniform in the first effective input space, the mean number of occupied parent values in retained bins is at most n₁/m₁ ≲ U/Q, since every such value is active. Empty the lists on inputs with more than A=C U/Q such values for C sufficiently large. By Markov, the retained parent values and their child bins now cover all but a small fraction of (x,i), and there are at most J=A/H child bins per x.

At the second parent choose a fixed input y for which all but a small fraction of measurements have output labels Y_i of probability at most

    p = C' M Q^(−1.4976).

Indeed the heavy sites over all inputs number at most m₂/p. Their row span captures at most O((m₂/p)b Q^(−1.4976))+o(1) by the first low comparison and the nuclear estimate. Take C' large and average over y.

Write S for the output map from first child to second parent. For each child bin a at x and a′ at x+y predict Y=S(a+a′). This uses the same physical orientation and y in the surviving subspace, as proved in [Surviving inputs §5](SURVIVING_INPUTS.md#5-following-the-physical-axes). Discard heavy labels. List either the parent value in a together with Y, enumerating its possible lifts, or a itself together with Y. By translation invariance and a union bound both predictions succeed with probability at least 1−γ for suitable choices of constants. Their respective list lengths satisfy

    N₀ ≤ A J ≲ (U/Q)² V Q^(−1.9984) ≲ Q^1.52112,
    N₁ ≤ J² ≲ Q^1.04224.

Here (1) was used twice. By (2), U² ≲ Q^w C₁ and C₁≥Q^.4992,

    N₀ p ≲ Q^.557 b^(−.28),          N₁ p ≲ Q^.079 b^(−.28).            (3)

For the second bound multiply the first estimate for A J p by 1/H. All list lengths can be taken as integer upper bounds, absorbing rounding in fixed factors.

## 4. Counting neighbors and lifting to the original maps

For either list of size at most N, the probability that a listed joint value has fewer than γd/N indices realizing it at x is at most γ, by counting. Thus except for at most 4γ of the indices, at least half the inputs give a listed value with at least γd/N indices. For each such index the sum of its agreements with indices of the same label, including itself, is at least γd/(2N). The class has size at most pd. Terms below γ/(4Np) contribute at most half that lower bound. Each remaining term is at most one, so at least γd/(4N) indices remain. Removing the index itself and taking 8γ≤ε proves the table by (3) and d=Q^2.2504.

Finally suppose D≤C Q^.443 b^(−.72). As in [Conditional lists §4](CONDITIONAL_LISTS.md#4-lifting-through-earlier-output-drops), split earlier output drops at n=ω Q^1.996/b. The narrow steps map into at most Q^1.996/b first-parent sites, carrying o(1) mass by root Cauchy and the nuclear distance. The other steps have total touched fraction at most O(δ Q^(w−3.992+.044)) since each earlier branching factor is at most F≤Q^.044. Even after multiplication by D this tends to zero. Thus outside o(1) mass the parent value at x lifts uniquely to the original value there.

Replace each parent prediction by that unique original lift when possible. Its success remains at least 1−γ−o(1). Yet distinct original maps on the restricted inputs agree at most D bμ, where μ=o(1/Q) is the initial charge parameter. The [joint prediction inequality](CONDITIONAL_LISTS.md#1-counting-joint-predictions) gives squared success at most

    N₀/d + N₀ p D bμ = o(1)

by (3). This contradiction holds for every fixed C and proves the theorem.

## Checks and limits

[Exact checks](../experiments/active_lists.py) cover the exponent margins and finite conditional neighbor counts. [Lean](../Neo/ActiveLists.lean) verifies five scalar implications. The graph proof remains on paper. The later joint trace argument uses the shared labels in the predictions to exclude a cheaper sequence. No priority claim is made.
