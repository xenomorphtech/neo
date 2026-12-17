# 9. When does approximate prediction imply approximate reconstruction?

Let f be the original observation and g the proposed replacement. Measure accuracy on the same finite weighted inputs as in [Section 5](05-accuracy.md). Write $B(f,h)$ for the maximum weight correctly labeled on task h, and W for the total weight. Define the directional reconstruction loss

$$
D(f,g)=W-B(g,f).
$$

A decoder sees g and tries to reproduce f. The order matters. A full observation can recover a constant with zero error, while a constant usually cannot recover the full observation. All statements below hold in integer weights. Divide by W for probabilities when W is positive. This includes rational distributions after a common rescaling.

## The worst classification loss is exact

For any two deterministic observations, even when neither determines the other,

$$
D(f,g)=\max_h \{B(f,h)-B(g,h)\}.
$$

To prove the upper bound, first reconstruct f from g, then apply an optimal decoder for the task. Each additional mistake requires a reconstruction error. For equality choose the task h = f. Knowing f solves that task perfectly. This also explains why approximate recovery of **the observation** need not give approximate recovery of the input.

Two consequences are useful. Composing reconstructions gives $D(f,k) ≤ D(f,g)+D(g,k)$. For any decision policy using f with reward in the integer interval from 0 to K, some policy using g loses at most $K D(f,g)$ in total weighted reward. The action space need not be finite.

## What if we only ask binary questions?

Assume g is a deterministic coarsening of f, so g = t ∘ f. Let L be the largest drop in optimal correct weight over all yes/no questions about f. Then

$$
L ≤ D(f,g) ≤ 2L.
$$

Here is why the factor two suffices. In each merged group, collect one weight per distinct original observation. Let m be the largest and S the sum. The best reconstruction loses S − m in that group. Put each observation into the lighter of two bins, in any order. The imbalance stays at most m, since neither the previous imbalance nor the next weight exceeds m. Thus the lighter bin weighs at least half of S − m.

Now ask which bin the original observation belongs to. This is a single binary question because each original observation belongs to just one merged group. Before merging the answer is exact. After merging the best prediction loses the lighter bin's weight in each group. Summing proves the bound.

**Sharp example.** Erase the identity of one of three equally likely symbols. Reconstruction loses two out of three. Any yes/no labeling still has a majority with at least two symbols, so the largest binary loss is one out of three. The factor two cannot be reduced.

The upper bound for any one task also follows from the first result. Measurements on a few selected tasks cannot substitute for a bound on the maximum over all binary tasks.

## Scope and verification

[Lean proofs](../Neo/Geometry/Approximation.lean) include `all_tasks`, `bounded_reward`, `triangle`, `balanced`, `binary_witness`, `binary_bound` and `factor_two_sharp`. The formal statement of the maximum uses an equivalent family of bounds for every threshold. No decoder runtime is imposed.

The decision-theoretic viewpoint relates to [Rauh et al., *Coarse-graining and the Blackwell order*](https://arxiv.org/abs/1701.07602). This chapter uses a fixed distribution on a finite input set and deterministic observations. The comparisons proved here do not assert the general theory for stochastic experiments or all priors.

[Overview](../information-and-geometry.md)
