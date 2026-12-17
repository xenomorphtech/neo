# Predicting two outputs from short lists

**Subsequent result.** The [joint trace bound](LIST_SPECTRUM.md) excludes the hypothetical cheaper binary chains for arbitrary initial sizes and proves the lower exponent 4376/2813 in that model.

Use the binary model and notation of [Surviving inputs](SURVIVING_INPUTS.md). Thus Q=d^(1250/2813), w=3.5008, P=4376/2813 and a large step has branching at least Q^.21, with termination also counted as large. Follow the physical axes through transposes. Write U₀ for the original input space in the orientation of the first large merger, U₁ for its surviving effective input space just before that merger, and D=[U₀:U₁].

**Theorem.** If W=o(d^P), then D/Q^.18 tends to infinity in probability on uniform label histories. In particular W ≳ d^P for chains where D≤C Q^.18 on at least a fixed positive fraction of histories, with constants allowed to depend on C and that fraction. Histories terminating at the first large step already have vanishing probability under the cheapness assumption.

This covers arbitrarily large initial axes when the input of the first large merger has been left intact. Earlier output compressions can have arbitrary cumulative index. Together with the three-merger result, a cheaper sequence would have to shrink one axis substantially by small-branching steps before making three large mergers on the other axis.

[Using the next active width](ACTIVE_LISTS.md) strengthens the necessary loss to beyond Q^.443 b^(−.72) and gives lower bounds on the number of pairs with small rank differences.

## 1. Counting joint predictions

Let i be uniform on d indices, x uniform on a finite set independently, and F_i(x) an output. Suppose each distinct pair agrees on at most a fraction ρ of inputs. Assign labels Y_i and retain only labels z of probability at most p. At each x list at most N pairs (z,a) with retained labels. Then the chance s that (Y_i,F_i(x)) is listed satisfies

    s² ≤ N (1/d + pρ).                                               (1)

At fixed x apply Cauchy to the probabilities of the listed pairs, then average using Jensen. The sum of squares over all pairs with retained labels is the chance two independent indices have the same retained label and agree at x. Equal indices cost at most 1/d. Distinct indices with equal retained labels have total probability at most p before testing agreement. This proves (1) even if the lists are designed using all the maps.

## 2. Bounds at the first two mergers

Assume W=o(Q^w). Work on the good histories of [Surviving inputs §§2–5](SURVIVING_INPUTS.md#2-path-selection-and-tests), adding one predictable second-stage transfer test below. Write b for the initial label count, r=1.56155 and C₁,C₂ for the first two large branching counts. We have b<Q^.2, m₁=|U₁|≳Q/b and the second parent has input space U₂⊆U₁ in the same orientation. Write F_i for the original maps in this orientation. At the first parent they are R F_i restricted to U₁, at the first child P₁ R F_i, and at the second parent S P₁ R F_i restricted to U₂. These descriptions follow by composing the linear maps on each side, including intervening transpositions. Use effective inputs throughout. Repeated copies of an effective input have equal multiplicity, so the normalized graph, active widths as lower bounds on charged widths, and transfer tests can all use this convention.

The active count n₁ at the first parent satisfies

    n₁ ≲ Q^2.022 b^(−1.105).                                         (2)

Indeed at the second child M≳Q^.9152/b and L≥b C₁ C₂ with C₂≥Q^.4928. Hence C₁² ≲ Q^(w−.9856−.9152r) b^(r−2). At the first merger h≥ω/(32 C₁) by the touched fraction, so n₁² ≲ Q^w C₁/b² by the proxy budget.

We also have

    m₂=|U₂| < Q^.558 b^(−1.25).                                      (3)

Otherwise use the first ordinary high comparison with cutoff ⌈Q^.5264⌉, followed by a second test with p_trim=0 in the exponent convention of that proof and cutoff ⌈Q^.448 b^.25⌉. For B=log_Q b the input exponent i=.558−.25B gives z−i−g=.4468+.25B and z−i−e≤2g since z=1.4976, g=.4928, e=.0128 and B≤.2. Thus the residual trace is o(1). The product of cutoffs is below Q^.975 b^.25 eventually. The .0528 root cutoff now gives M≳Q^.9722/b^1.25 at the second child, impossible since

    2(.992+B)+r(.9722−1.25B)>w.

## 3. Lists and a diffuse label

At the first child a projector of rank at most k=⌈Q^1.603/b^1.27⌉ captures 1−o(1) of the trace. Indeed L≥b Q^.4992 and 2(.4992+B)+r(1.603−1.27B)>w. To see the stronger trace statement, run the [rank schedule](LABEL_SPECTRUM.md#the-rank-schedule) starting with m=k. The path cost V divided by L² k^r tends to zero. Replacing the fixed budget coefficient there by this ratio makes the total increase in captured fraction O(V/(L² k^r)+√(V/(L² k^r))). If the starting trace at rank k stayed below 1−ε on a subsequence, the tracked fraction would stay below one until termination, a contradiction.

At each x count occupied first-parent outputs in each first-child bin. Almost all mass lies in bins of size between

    H=Q^.395 b^.27     and     K=⌈Q^.5008⌉.

Indeed the first low [transfer](ACTIVE_TRANSFER.md#transfer-through-one-child) approximates the child graph by ZT with Frobenius error o(1), deleting bins larger than K. On the rows with original bin size below H the approximant has squared operator norm at most H b Q^(−2+.0016) by row Cauchy. Its squared norm after right projection onto the preceding k dimensions is at most k times this bound, which tends to zero. The actual graph has o(1) squared norm outside that projection, proving the assertion.

Each such bin uses at least H active sites. By (2) their mean number at uniform x in U₁ is at most n₁/(m₁H) ≲ Q^.627 b^(−.375). Empty the lists at inputs where the count exceeds J=Q^.629 b^(−.375). By Markov the remaining lists A_x still contain P₁ R F_i(x) with probability 1−o(1).

At the second parent, sites of probability above p=Q^(−.939) b^(−.25) at their input number at most m₂/p ≤ Q^1.497/b by (3). Project onto the span of their graph rows. The first low comparison and intervening nuclear estimate bound the captured trace by O((m₂/p)b Q^(−1.4976))+o(1)=o(1). Thus there is a fixed y in U₂ for which the label

    Y_i = S P₁ R F_i(y)

has mass o(1) on values of probability above p.

## 4. Lifting through earlier output drops

Suppose D≤C Q^.18. For uniform x in U₁ and uniform i, with probability 1−o(1) the first-parent value R F_i(x) determines the original value F_i(x) at this x uniquely among all indices.

To prove this, consider only earlier steps compressing the output axis in this orientation. Every failure of uniqueness requires some such merger touching i's site at x, since all earlier input spaces contain U₁. Split these steps at n=ω Q^1.96/b. Below this threshold, the total number of active sites is at most Q^1.96/b. Each such site with input in U₁ maps into a single first-parent site. The span of those parent rows captures at most

    √((Q^1.96/b) tr G₀²) + ‖G_parent−G₀‖* = o(1)

by the root and first-stage nuclear bounds. This counts the mass after restricting inputs. At or above the threshold, the total touched fraction in the respective current spaces is at most Σ C_step h ≲ δ Q^(w−3.92+.21) = o(Q^(−.2092)). Restriction to U₁ multiplies each fraction by at most D. Zero-cost steps touch nothing. This proves uniqueness in the claimed probabilistic sense.

## 5. Contradiction

For each x take all pairs a in A_x and a′ in A_(x+y). Predict the label S(a+a′) by binary linearity. Discard labels of probability above p. For the output prediction take all occupied first-parent values in bin a, keeping only those with unique original lift at x and listing that lift. This lists at most

    N = J² K ≲ Q^1.759 b^(−.75)

joint predictions. Success tends to one by §§3–4 since x+y is uniform in U₁. On U₀ the original pair agreement is at most bμ=o(b/Q), also in the transposed orientation by rank equality. Restriction to U₁ gives ρ≤D bμ. But N/d=o(1) and

    N p ρ ≲ Q^(.820) b^(−1) D bμ = o(1).

This contradicts (1) for every fixed C and proves the theorem.

[Exact checks](../experiments/conditional_lists.py) cover the affine margins and 600 finite binary families. [Lean](../Neo/ConditionalLists.lean) checks five scalar implications including the endpoint cancellation. The graph argument is a paper proof. The later joint trace argument handles larger early input losses. No priority claim is made.
