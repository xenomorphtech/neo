# 12. What can an observer learn with a limited number of reads?

We reuse the binary decision trees of [Section 4](04-discoverability.md). The next coordinate can depend on previous answers. Each query costs one, including repeated queries. The input bits are independent and fair. All decisions between reads are free. These conventions matter whenever we compare coordinates.

## An exact curve for a nonlinear task

Use n ordinary bits x and two control bits u and v. Let $F(x,u,v)$ be the XOR of their ordinary-bit parity with $u ∧ v$. For **every** nonnegative integer read limit k, the optimal accuracy on the raw bits is

| Hard limit | Best accuracy | Attaining rule |
|---|---:|---|
| k < n | 50% | Give a constant answer. |
| k = n or n + 1 | 75% | Read the n ordinary bits and give their parity. |
| k ≥ n + 2 | 100% | Read the entire input and evaluate F. |

For n = 3 the budgets 0 through 5 give 16, 16, 16, 24, 24 and 32 correct answers out of 32. In particular, the fourth query cannot improve on the third.

**Why the first bound survives adaptation.** On each short path choose a missing ordinary coordinate using only the path. Flip that bit. The path and prediction stay identical. The chosen coordinate stays identical too, so flipping a second time returns to the starting input. Exactly one of the two predictions is right.

**Why even one unread bit imposes a ceiling.** Compare F with the complement of parity on all n + 2 bits. They agree on three of the four control settings. A tree missing any bit gets exactly half right on this comparison task. Its accuracy on F can increase only on the quarter of the inputs where the two targets differ. That proves the 75% upper bound. These arguments allow repeated queries.

[Lean proofs of the complete optimum](../Neo/Geometry/Reencoding.lean) are in `frontier`, `three_fourths_upper` and `three_fourths_attained`. Independent randomization over trees respecting the hard cap cannot improve this maximum, since it averages their scores.

## The price of changing representation

When n is positive, choose any ordinary coordinate i. Replace its value by F and leave every other coordinate untouched. This map is a nonlinear involution. For fixed other bits the rule at i either preserves or toggles the original bit, so applying it twice restores the input. On the two-control square three equal outputs and one opposite output at i violate the affine relation.

An observer handed this representation can now answer exactly with **one read**. There is no loss of input information. If the observer must produce that coordinate from the original bits, the worst case still needs n + 2 reads. A formula producing it must also satisfy $2^d ≥ n+2$. The location of the computation has changed.

This is a change of how the input is stored for a fixed target. [Section 6](06-coordinates.md) studies a different operation, renaming both ends of a dynamical rule. The two questions should be kept separate.

Lean checks `reversible`, `nonaffine`, `single_read`, `raw_exact_cost` and `preparation_depth` in the same module.

## An average budget behaves differently

For parity on n positive bits let p be accuracy under the uniform input law and C the mean number of reads. Then

$$
C ≥ n(2p-1).
$$

Pair every path shorter than n with its flipped partner. Those paths give no advantage over chance. A longer path can be fully correct, but costs at least n. Summing the pair inequalities proves the result. The inequality remains true for any finite random choice of tree independent of the input, represented in Lean by integer weights.

This bound is attained by using a full scan with probability q and a constant answer otherwise. The mean cost is nq and accuracy is $(1+q)/2$. At a mean budget of half the input size, this gives 75% accuracy. A hard limit of half the input size would still give only 50%. The formal mixture statement uses integer weights and hence covers rational q exactly.

[Lean proofs of adaptive bounds](../Neo/Geometry/Queries.lean) include `unchanged`, `partner_involutive`, `hard_budget`, `cost_accuracy`, `randomized`, `parity_sharp` and `mixed_budget`. For query-model background see [Buhrman and de Wolf's survey](https://doi.org/10.1016/S0304-3975(01)00144-X).


## Related results

[Section 7.1](07-distortion.md#71-which-coordinate-changes-preserve-the-cost-of-reading-bits) locates the distance threshold where the separation becomes possible. [Section 11.1](11-composition.md#111-matching-the-two-budgets-for-the-mixed-feature) converts the read budget into exact formula depths. [Section 12.1](12-sampling.md) changes the experiment to repeated random observations of an unknown map.

[Overview](../information-and-geometry.md)
