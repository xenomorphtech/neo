# Information, nonlinear geometry and the cost of observation

**How much does a reversible transformation preserve?** It preserves exact information when the transformation is known. On a Boolean cube, preserving every Hamming distance also preserves the cost of any bit-by-bit decision. Allowing a distance change of just **one step** already permits an arbitrarily large difference in that cost.

## What if the question arrives after compression?

Suppose the input is four fair, independent bits. Store just one bit, then ask for the XOR of any nonempty subset of the original bits. Those 15 questions compete for the same representation. The decoder knows which question was asked and can copy or complement the stored value.

**The sharp guarantee is 10 correct answers out of 16 inputs for every question.** One rule attaining it stores the XOR of two pairwise products. It splits the 16 inputs into groups of 10 and 6. Every balanced 8–8 split has a question at chance, even though it retains more output entropy.

This has a geometric explanation. For any fixed nonzero pattern of bit flips, apply that same pattern to every input. An optimal summary changes its value on exactly half the inputs in every direction. In all positive even dimensions this condition characterizes both the best mean accuracy over nonempty parities and the best worst-question accuracy.

**What does it take to detect a single change?** Give equal odds to a known optimal table and the same table with one fixed, uniformly located edit. At 75% average success the [sharp minimum counts](geometry/26-comparison.md) are 8 chosen labels, 11 random labeled examples, 52 pair changes, 192 plain outputs or 465 agreement flags. A pair uses two labels. A flag compares two independent pairs. With $N$ states the cost of keeping each pair result grows as $N^2$. Keeping only their agreements raises the cost to order $N^4$.

A different edit [exchanges two opposite labels](geometry/23-output-law.md). The output distribution is then exactly unchanged. Even an unlimited supply of independent outputs cannot detect the difference. Start with [the one-bit construction](geometry/18-one-bit.md), [the geometric criterion](geometry/19-translations.md), [the mean-accuracy proof](geometry/20-mean.md) and [what a four-probe trial observes](geometry/24-probes.md).

For reversible representations there is a complementary result. If every input parity must be answered exactly, the mean read cost over all questions at any one stored word is at least half the number of input bits. [Equality at even one word forces the whole encoding to be affine](geometry/16-exact-cost.md). A nonlinear encoding can still [improve approximate accuracy](geometry/17-three-bits.md).

## How many labels reveal the transformation?

There are [896 optimal one-bit rules on four input bits](geometry/27-quadratics.md). Now the unknown object is the rule itself. A label request chooses one of its sixteen inputs and obtains its stored bit. The answer depends on what the learner knows about the rule.

| Goal | Minimum labels in the worst case |
|---|---:|
| Identify a promised optimum, choosing each location using prior answers | [10](geometry/28-learning.md) |
| Identify a promised optimum, choosing all locations in advance | [11](geometry/29-fixed-sets.md) |
| Recover a promised optimum with one possible persistent error, even adaptively | [15](geometry/33-noisy-learning.md) |
| Certify whether an arbitrary table is optimal | [16](geometry/22-discovery.md) |

The adaptive strategy sometimes finishes at nine labels. Its [optimal mean](geometry/31-stopping.md) under a uniform prior is $69/7$. With one possible error, an [explicit fifteen-label decoder](geometry/32-errors.md) uses four parity checks to locate the error.

In every positive even dimension, let $N$ denote the number of inputs. All patterns of $t$ wrong labels and $u$ known erasures are correctable precisely when $2t+u<\sqrt N$. **At equality the erased locations matter.** A pattern can hide two different optima exactly when the missing inputs [fit in an affine subspace of size $\sqrt N$](geometry/35-boundary.md).

For example, erase four locations uniformly on the four-bit cube. One set in thirteen could hide some pair. For any particular optimal table, only three sets in ninety-one leave it ambiguous. With an independent uniform prior on the table, the [best average success rate](geometry/38-erased-records.md) is $179/182$. All three statements concern the same twelve visible labels.

## When the target is known before encoding

Take n ordinary bits and two control bits, all independent and fair. The target is the parity of the n bits, toggled when both controls are true. With a hard cap on raw bit reads, even an adaptive observer has the following optimal accuracy.

| Reads allowed | Best accuracy | One optimal rule |
|---|---:|---|
| Fewer than n | 50% | Answer with a constant. |
| n or n + 1 | 75% | Return the parity of the ordinary bits. |
| At least n + 2 | 100% | Evaluate the complete rule. |

For n ≥ 1 we can replace one ordinary bit with the target itself. All other bits stay unchanged. This nonlinear encoding is its own inverse. It changes every pair distance by **at most one**, and one read now suffices. Computing the stored bit from scratch still takes n + 2 reads in the worst case.

The threshold is sharp. Any bijection whose maximum forward expansion is strictly below two is an exact isometry of the Boolean cube. It only renames or complements individual bits. Each adaptive query can be simulated at the original cost. The example achieves forward expansion two and inverse expansion two. These factors are distinct from their product, the conventional bi-Lipschitz distortion.

The example separates three questions. What can be represented? What comes with the input? What must the observer compute? Start with [the sharp geometric threshold](geometry/07-distortion.md#71-which-coordinate-changes-preserve-the-cost-of-reading-bits), [the complete prediction curve](geometry/12-queries.md) and [the parallel computation bound](geometry/11-composition.md#111-matching-the-two-budgets-for-the-mixed-feature).

## Four further conclusions

- **Some nonlinear rules cannot be made affine by changing coordinates.** A cube permutation moving only two of eight points supplies a fixed-point obstruction. Another nonlinear permutation is a relabeled coordinate swap. [Section 6](geometry/06-coordinates.md)
- **A very strong kind of collective dependence forces near-linearity.** For uniform Boolean inputs, if even the best predictors missing one bit barely beat chance, the target is close to parity or its complement. The guarantee depends on the sum of the separate advantages. [Section 8.1](geometry/08-interactions.md#81-what-if-each-predictor-can-barely-beat-chance)
- **Approximate preservation has a sharp test.** The largest accuracy drop across all classification tasks equals the minimum reconstruction error for the original observation. Under deterministic merging, restricting to all binary questions estimates this loss to within a factor of two. Three equally likely outcomes attain the factor. [Section 9](geometry/09-approximation.md)
- **A rare change can control worst-case complexity.** A second map changes only two vertices in any dimension. With n control bits an observer needs on the order of $2^n$ random labeled examples for even odds of observing a change. A deliberately chosen changed vertex reveals it at once. [Section 12.1](geometry/12-sampling.md)

These are finite mathematical results for specified observations. The examples do not infer properties of an external algorithm from unsuccessful measurements. No novelty claim is made. Literature links in each chapter give context for the definitions and established results.

## Reading guide

| Question | Result | Formalization |
|---|---|---|
| [1. Existence](geometry/01-existence.md) | A reversible nonlinear cube map stretches four of twelve edges. | [Lean](Neo/Geometry/Existence.lean) |
| [2. Retention](geometry/02-retention.md) | A feature is exactly recoverable iff it is constant on each occupied fiber. | [Lean](Neo/Geometry/Retention.lean) |
| [3. Identifiability](geometry/03-identifiability.md) | All finite uniform output tests agree, yet one labeled edge separates two candidates. | [Lean](Neo/Geometry/Identifiability.lean) |
| [4. Discoverability](geometry/04-discoverability.md) | Detecting any stretch among N independently configurable squares requires exactly N inspections in the worst case. | [Lean](Neo/Geometry/Discoverability.lean) |
| [5. Partial recovery](geometry/05-accuracy.md) | Merging observations preserves optimal accuracy exactly when each group shares an optimal label. | [Lean](Neo/Geometry/Accuracy.lean) |
| [6. Coordinates and conjugacy](geometry/06-coordinates.md) | Classify permutation relabelings and distinguish two opposite linearization cases. | [Coordinates](Neo/Geometry/Coordinates.lean) |
| [7. Distance and neighborhoods](geometry/07-distortion.md) | Edge bounds extend globally. Exact preservation makes bit queries interchangeable. | [Distortion](Neo/Geometry/Distortion.lean), [Rigidity](Neo/Geometry/Rigidity.lean) |
| [8. Higher-order dependence](geometry/08-interactions.md) | Only parity and its complement hide from every proper subset. Small advantages imply closeness to parity. | [Interactions](Neo/Geometry/Interactions.lean), [Stability](Neo/Geometry/Stability.lean) |
| [9. Approximate sufficiency](geometry/09-approximation.md) | Bound every classification loss by reconstruction error and prove the binary factor. | [Approximation](Neo/Geometry/Approximation.lean) |
| [10. Multiscale geometry](geometry/10-scales.md) | Single-linkage heights are stable while a whole cube can merge in one step. | [Scales](Neo/Geometry/Scales.lean) |
| [11. Composition](geometry/11-composition.md) | Determine exact binary formula depths and match the mixed task to read budgets. | [Formulas](Neo/Geometry/Formulas.lean), [Budgets](Neo/Geometry/Budgets.lean) |
| [12. Adaptive queries](geometry/12-queries.md) | Prove the sharp parity cost tradeoff and the nonlinear example's complete accuracy curve. | [Queries](Neo/Geometry/Queries.lean), [Reencoding](Neo/Geometry/Reencoding.lean) |
| [12.1. Random sampling](geometry/12-sampling.md) | Compute optimal error for two candidate maps and bound samples for a rare change. | [Sampling](Neo/Geometry/Sampling.lean), [Sparse](Neo/Geometry/Sparse.lean) |

### A fixed code for later questions

| Question | Result | Formalization |
|---|---|---|
| [13. Shared representation](geometry/13-sharing.md) | The largest joint fiber sets the space needed for one read per question. | [Joint](Neo/Geometry/Joint.lean) |
| [14. Whole-vector accuracy](geometry/14-allocation.md) | Match as many states as possible under a fixed decoder, including unused codewords. | [Allocation](Neo/Geometry/Allocation.lean), [JointExample](Neo/Geometry/JointExample.lean) |
| [15. Parity capacity](geometry/15-capacity.md) | Bound the sum of squared biases for arbitrary compression and adaptive queries. | [ParityBasis](Neo/Geometry/ParityBasis.lean), [Projection](Neo/Geometry/Projection.lean), [Capacity](Neo/Geometry/Capacity.lean) |
| [15.1. Nonuniform inputs](geometry/15-capacity.md#151-what-if-the-source-is-biased) | Account for predictability before any read and for unused codewords. | [Priors](Neo/Geometry/Priors.lean) |
| [16. Exact read cost](geometry/16-exact-cost.md) | Identify all reversible codes attaining the pointwise mean bound. | [ExactReads](Neo/Geometry/ExactReads.lean) |
| [17. Three-bit tradeoffs](geometry/17-three-bits.md) | A cycle of three words attains both sharp one-read accuracy optima. | [ThreeBits](Neo/Geometry/ThreeBits.lean) |
| [18. One-bit compression](geometry/18-one-bit.md) | A quadratic Boolean summary protects every parity in even dimension. | [OneBit](Neo/Geometry/OneBit.lean) |
| [19. Translation geometry](geometry/19-translations.md) | Characterize optimal summaries and show the cost of forcing balance. | [Translations](Neo/Geometry/Translations.lean) |
| [20. Mean accuracy](geometry/20-mean.md) | The mean and worst-question objectives have identical one-bit maximizers. | [AverageBit](Neo/Geometry/AverageBit.lean) |
| [21. One changed label](geometry/21-defects.md) | Compute the exact change in accuracy and in every nonzero direction. | [Defects](Neo/Geometry/Defects.lean) |
| [22. Labeled inspections](geometry/22-discovery.md) | Certify optimality or find one unknown change to a known reference. | [Testing](Neo/Geometry/Testing.lean) |
| [23. Identical output laws](geometry/23-output-law.md) | Prove a sharp separation of optima and construct a hidden two-label exchange. | [Separation](Neo/Geometry/Separation.lean), [SameLaw](Neo/Geometry/SameLaw.lean) |
| [24. Four related probes](geometry/24-probes.md) | Relate a population agreement rate to the variation in squared parity coefficients. | [FourProbes](Neo/Geometry/FourProbes.lean) |
| [25. Statistical resolution](geometry/25-trials.md) | Bound the number of independent flags and prove the exact cutoff on 16 states. | [TrialBounds](Neo/Geometry/TrialBounds.lean), [TrialThreshold](Neo/Geometry/TrialThreshold.lean) |
| [26. Comparing records](geometry/26-comparison.md) | Prove all five sample thresholds under the same prior and quantify what is lost by recording agreements. | [Experiment](Neo/Geometry/Experiment.lean), [Comparison](Neo/Geometry/Comparison.lean), [OutputSamples](Neo/Geometry/OutputSamples.lean), [PairSamples](Neo/Geometry/PairSamples.lean), [PairRate](Neo/Geometry/PairRate.lean) |

### Learning and correcting an unknown rule

| Question | Result | Formalization |
|---|---|---|
| [27. Classification](geometry/27-quadratics.md) | Five parity checks determine quadraticity. One more equation selects the 896 optima. | [FourSpace](Neo/Geometry/FourSpace.lean), [Faces](Neo/Geometry/Faces.lean), [Interpolation](Neo/Geometry/Interpolation.lean) |
| [28. Learning](geometry/28-learning.md) | Ten adaptive or eleven fixed labels are necessary and sufficient to identify a promised optimum. | [Learning](Neo/Geometry/Learning.lean) |
| [29. Choosing the locations](geometry/29-fixed-sets.md) | Exactly 2,688 of the 4,368 eleven-label sets distinguish all optima. | [FixedSets](Neo/Geometry/FixedSets.lean), [PlaneCount](Neo/Geometry/PlaneCount.lean) |
| [30. Fixed-query accuracy](geometry/30-fixed-accuracy.md) | Compute the optimal success probability at every budget for a uniform prior. | [Collisions](Neo/Geometry/Collisions.lean), [FixedAccuracy](Neo/Geometry/FixedAccuracy.lean) |
| [31. Early stopping](geometry/31-stopping.md) | An optimal two-round strategy uses nine labels on 128 tables and ten on the other 768. | [PathCost](Neo/Geometry/PathCost.lean), [Stopping](Neo/Geometry/Stopping.lean) |
| [32. Errors and erasures](geometry/32-errors.md) | Determine the exact correction radius and implement a four-bit decoder. | [Erasure](Neo/Geometry/Erasure.lean), [Correction](Neo/Geometry/Correction.lean), [Repair](Neo/Geometry/Repair.lean) |
| [33. Adaptive learning with an error](geometry/33-noisy-learning.md) | A single persistent error raises the sharp adaptive worst-case cost from ten to fifteen. | [PairGame](Neo/Geometry/PairGame.lean), [PlaneEdit](Neo/Geometry/PlaneEdit.lean), [Triangles](Neo/Geometry/Triangles.lean), [NoisyLower](Neo/Geometry/NoisyLower.lean) |
| [34. Nearest optima](geometry/34-nearest.md) | Classify minimum edits by their locations and the original labels there. | [AffineSets](Neo/Geometry/AffineSets.lean), [Nearest](Neo/Geometry/Nearest.lean) |
| [35. The correction boundary](geometry/35-boundary.md) | Realize every affine set of the minimum size and characterize ambiguous erasure patterns. | [BinarySpaces](Neo/Geometry/BinarySpaces.lean), [Realization](Neo/Geometry/Realization.lean), [CriticalErasures](Neo/Geometry/CriticalErasures.lean) |
| [36. Critical erasures](geometry/36-counts.md) | Count ambiguous sets at the first erasure size where a universal guarantee fails. | [SubspaceCount](Neo/Geometry/SubspaceCount.lean), [BoundaryCount](Neo/Geometry/BoundaryCount.lean) |
| [37. Mixed damage](geometry/37-mixed.md) | Use the smallest affine span to count the patterns admitting ambiguity at each boundary budget. | [Hull](Neo/Geometry/Hull.lean), [SpanCount](Neo/Geometry/SpanCount.lean), [MixedCount](Neo/Geometry/MixedCount.lean) |
| [38. Random erasures](geometry/38-erased-records.md) | Separate possible ambiguity, ambiguity for the true table and the best average recovery rate. | [LocalPlanes](Neo/Geometry/LocalPlanes.lean), [ErasedRecords](Neo/Geometry/ErasedRecords.lean) |

## Verification

[Neo.Geometry](Neo/Geometry.lean) is a standalone Lean library entry point. It imports 71 study modules. The sources contain 740 explicitly written theorem declarations, including intermediate lemmas. The audit covers all imported geometry declarations, including those generated by Lean.

From the repository root, run the default checks with Python 3 and the project's pinned Lean toolchain.

```sh
python3 geometry/verify.py
```

This builds the library, checks transitive axiom dependencies, replays the compiled modules in the kernel and runs independent finite examples. For the full verification used here, including a portable export to Lean4Lean and a fresh kernel replay, run the following command.

```sh
python3 geometry/verify.py --export --fresh
```

See the [verification record](geometry/verification.md) for exact coverage, dependencies, and the distinction between kernel proofs and numerical checks.

## What survives compression

Let X be a finite random variable and Y = f(X). Entropies are in bits. Since H(Y | X) = 0, the [entropy chain rule](https://web.stanford.edu/class/ee376a/files/scribes/lecture3.pdf) gives

    I(X ; Y) = H(Y)
    H(X) = H(Y) + H(X | Y).

The remaining uncertainty H(X | Y) vanishes exactly when f is injective on the support of X. Lossless compression permits exact reconstruction. A many-to-one map on that support discards information.

For a feature Z = g(X), exact recovery is possible precisely when g is constant on every set of possible inputs sharing an output. A decoder must give one answer per output. Conversely, if each set agrees on the answer, that answer defines a decoder. For example, retaining two of three independent fair bits preserves their parity perfectly and erases all information about the third bit.

## Identical information, different geometry

Draw a uniform vertex (a,b,c) of the three-dimensional binary cube. Define distance as the number of differing bits. Compare

    F(a,b,c) = (a,b,c)
    G(a,b,c) = (a,b,c XOR (a AND b)).

G is nonlinear over the binary field because its third coordinate includes a product. Applying G twice restores the input. Both maps therefore retain all three bits and produce exactly uniform outputs.

| Property | F | G |
|---|---:|---:|
| Retained information in bits | 3 | 3 |
| Edges mapped to distance 1 | 12 | 8 |
| Edges mapped to distance 2 | 0 | 4 |

For G, changing a also changes the last output bit when b = 1. This stretches two edges, one for each c. Changing b stretches two more when a = 1. Changing c alone always preserves distance.

## What an observer can infer

Every ordered sequence of n independent outputs has probability 8^(-n) under either map. Every statistic computed solely from those outputs therefore has the same distribution in both cases. With equal prior probabilities, any choice between the maps based on those outputs succeeds with probability exactly one half. This includes decisions made after transforming the sample.

Knowing which inputs were neighbors changes the observation model. The edge from (0,1,0) to (1,1,0) has output length one under F and two under G. A single labeled edge distinguishes these two specified alternatives.

More generally, for a uniform input on a known finite set, each output probability equals the fraction of inputs mapped to that output. The output distribution reveals the sizes of those sets. It need not reveal which vertices belong to each set or how they are arranged.

## Implication for transform studies

Specify the feature to be recovered, the geometric property being asserted, and the relationships available to the observer. A null measurement alone cannot distinguish information loss, observational equivalence, and limited statistical power. The example proves an impossibility for independent unlabeled outputs only. It establishes no such limit for paired observations or any particular real-world system.
