# 5. How much can a decoder recover?

[Exact recovery](02-retention.md) asks whether the decoder can always be right. Here we allow mistakes and count the best possible number of correct predictions. The distinction matters when comparing transforms. Two observations can be equally useful for one question while carrying different information.

## A three-bit example

Draw three independent fair bits a, b, c. A decoder sees some of them and predicts either the majority of all three or the value of b.

| Visible bits | Best majority prediction | Best prediction of b |
|---|---:|---:|
| a, b, c | 8/8 | 8/8 |
| a, b | 6/8 | 8/8 |
| a | 6/8 | 4/8 |
| None | 4/8 | 4/8 |

With two bits visible, matching bits settle the majority in four cases. When they disagree, c decides the outcome and either guess wins two of the remaining four cases. Always predicting a therefore attains the optimum even after b is hidden. Predicting b itself becomes a fair guess.

The kernel checks the entire majority column and the two middle entries for b in [Accuracy.lean](../Neo/Geometry/Accuracy.lean). The other two entries follow directly from observing b or guessing a fair bit.

## The optimal score

Let X be a finite input set, f the observation, and g the feature to predict. Give each input a nonnegative integer weight w(x). Integer weights include finite rational distributions after clearing denominators. Take the label set to be finite and nonempty.

Write M(y,z) for the sum of weights of inputs with observation y and label z. Then the greatest achievable correct weight is

$$
B(f,g) = \sum_y \max_z M(y,z).
$$

A decoder d earns M(y,d(y)) at y. Summing these contributions counts each correct input once. No contribution exceeds its local maximum, and choosing a maximizing label independently at each y attains the sum. Divide by total weight when positive to get accuracy. At total weight zero the score is zero and the ratio is undefined.

Theorems `split_score`, `score_le`, `optimal_iff` and `attainable` establish the formula. Theorems `full_iff` and `uniform_full_iff` connect full score to exact recovery on the positive-weight support.

## When can observations be merged?

A deterministic transformation t merges the observations y having the same t(y). Any decoder using t(f(x)) can be run from f(x), so the optimum cannot increase. Equality holds exactly when every merged group has a label that maximizes M(y,z) simultaneously for every y in that group.

To see necessity, take an optimal decoder after merging. If the scores agree, this decoder is also optimal before merging. It must maximize each local contribution, and it gives one answer throughout each group. Conversely, choosing a shared maximizer for each group attains the original score. Ties matter. In the majority example, the two-bit observations 00 and 01 can share prediction zero because 01 is tied.

Theorems `coarsening_le` and `coarsening_eq_iff` cover both statements.

## One question versus all questions

For uniform inputs and a nonempty observation alphabet, the following are equivalent.

1. A decoder can reconstruct f(x) from t(f(x)) for every x.
2. Every finite classification task with a nonempty label set retains its optimal score.
3. Every binary classification task retains its optimal score.

Reconstruction lets us run any original decoder. Conversely, suppose the transform merges two distinct observed values u and v. Consider the question “Was the observation u?” The original observation answers perfectly. The merged observation must give the same answer on both values and makes at least one error. This proves the binary condition suffices.

Theorems `all_tasks_iff` and `binary_tasks_iff` formalize these equivalences. The reconstructed object is the observation f(x). Recovering x itself additionally requires f to be injective.

## Interpretation for the transform studies

An unchanged score on one feature is consistent with real information loss. A score increase for a particular trained model is also compatible with the theorem because it compares optimal decoders without computational restrictions. The proof does not estimate the data, time or queries required to find one. [Discoverability](04-discoverability.md) studies that separate issue in a specific query model.

[Overview](../information-and-geometry.md)
