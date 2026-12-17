# 12.1. How many random observations reveal a change?

A read in [Section 12](12-queries.md) costs one bit of a single input. A sample here is a whole labeled example. The distinction matters because the sample supplies a random index and its response, while a query algorithm chooses the next bit.

## Optimal two-candidate test

Let f and g be known deterministic candidates on m possible sample indices, with equal prior probabilities. Suppose they agree at a indices. Draw k independent uniform indices **with replacement**, revealing both the indices and the responses. There are $m^k$ possible index sequences. Exactly $a^k$ give identical records under the two candidates, since each index must lie in the agreement set.

On each identical record a deterministic decision must be wrong under one candidate. Decide for f unless some response disagrees with f. This makes no false alarms under f and achieves the lower bound on total errors. When m is positive the two resulting probabilities are

| Quantity | Exact value |
|---|---:|
| Chance of detecting the change when g is true | $1-(a/m)^k$ |
| Smallest average error with equal prior probabilities | $(a/m)^k/2$ |

These quantities differ by the prior weighting. The 95% threshold below is about **detection when the changed map is true**. It is unrelated to a confidence interval.

### Uniform edges of the three-bit cube

The baseline sends every unit edge to a pair of distance one. Select an edge uniformly, record which edge it was, and observe its output length. The ordered edge set has 24 elements. Each undirected edge occurs twice.

| Changed map | Edges unchanged in length | Detection one sample earlier | First sample count at 95% or more | Detection at that count |
|---|---:|---:|---:|---:|
| Twist T | 16/24 | 94.15% | 8 | 96.10% |
| Conjugated swap B | 14/24 | 93.25% | 6 | 96.06% |

The thresholds are exact. The percentages are rounded evaluations of the displayed formula. Observing an edge length carries information that independent unlabeled outputs in [Section 3](03-identifiability.md) omit. Choosing a known separating edge also differs from sampling edges at random.

[Lean proofs](../Neo/Geometry/Sampling.lean) include `coincident`, `optimal`, `no_false_alarm`, `twist_threshold` and `bent_threshold`.

## A change affecting only two vertices

Take n controls x and a distinguished bit b. Toggle b exactly when every control is true. At n = 2 this is the original twist up to the order of the coordinates. For n ≥ 2 it is a nonlinear involution. Every pair distance changes by at most one.

Three observations about the same map highlight different costs.

1. **Approximate prediction.** Reading just the original bit b predicts its recoded value on every input except the two where all controls are true. Accuracy is $1-2^{-n}$ for uniform inputs.
2. **Exact prediction.** On the all-true input, flipping any one bit changes the desired recoded value. An exact raw-input tree must query all n + 1 bits on that path. A single read suffices if the recoded word is supplied.
3. **Random detection.** Compare this map with the identity by sampling uniform vertices and their complete output words. The miss probability after k independent labeled examples is $(1-2^{-n})^k$. A detection probability of at least one half requires $2k ≥ 2^n$. Taking $k=2^n$ suffices.

The third statement uses whole vertex responses. The uniform edge experiment above has a different sample space. Neither statement bounds a procedure that chooses a particular all-true input.

For example, at n = 10 the one-bit prediction is correct on 2,046 of 2,048 inputs. An exact raw answer still needs 11 reads in the worst case. The proved half-detection bounds are 512 and 1,024 random labeled vertices. Evaluating the exact miss probability gives a first crossing at 710 samples.

[Lean proofs of the sparse example](../Neo/Geometry/Sparse.lean) include `nonaffine`, `moved`, `near`, `one_read`, `worst_case`, `encoded`, `samples_needed`, `samples_suffice` and `ten_controls`. The numerical crossing at 710 is independently checked with integer powers in [crosscheck.py](crosscheck.py).

[Overview](../information-and-geometry.md)
