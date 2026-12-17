# 14. How close can a reversible code get?

Suppose the entire vector of answers must be right at once. A separate one-bit read is available for each component. Accuracy here counts states with a completely correct vector. A single component mistake loses the state.

## An exact assignment formula

Let $F:X\to B$ be the desired answer and $G:Z\to B$ a fixed decoder of stored words. Write $n_b=|F^{-1}(b)|$ and $m_b=|G^{-1}(b)|$. If $|X|\le |Z|$, the best number of agreements over all injective encoders $e:X\to Z$ is

$$
\max_e |\{x:F(x)=G(e(x))\}|=\sum_{b\in B}\min(n_b,m_b).
$$

At most the smaller population in each label can be paired. Conversely, suppose an assignment has an unmatched state requiring $b$ and a codeword yielding $b$ that is unused or assigned incorrectly. Exchange that codeword with the one assigned to the state. This gains at least one agreement and loses none. A maximizer must saturate every label.

The exact error count is $\sum_b(n_b-m_b)_+$, with $(t)_+=\max(t,0)$. If both populations have size $N$, the errors are half the sum of the absolute count differences. Under uniform sampling the error probability is the total variation distance between the two label laws. The finite construction realizes that optimum with a bijection of the individual states. For the general coupling interpretation see [Levin, Peres and Wilmer, *Markov Chains and Mixing Times*, Section 4.2](https://www.stat.berkeley.edu/~aldous/260-FMIE/Levin-Peres-Wilmer.pdf#page=65).

## One-read decoders

For $j$ distinct signed coordinates and $r$ free bits, $m_b=2^r$. Hence the achievable number of fully correct vectors is

$$
C=\sum_b\min(n_b,2^r).
$$

In the full cube case the fraction equals one minus the distance from the joint answer law to a uniform vector. This formula optimizes for distinct answer bits. Allowing constants, duplicates or complemented duplicates changes the decoder histogram.

There is a useful safeguard when each target is fair and each distinct pair is independent. A constant decoder output imposes one fixed answer. Repeated use of a bit imposes one fixed XOR of two answers. Either relation holds on only half the states. Now even an unrestricted collection of one-read decoders has a joint score between $C$ and $\max(C,N/2)$. When $C\ge N/2$ this gives the exact optimum.

For $(a,b,a\oplus b)$ stored on three bits, $C=4$ out of 8. The upper bound still holds if the decoders coordinate their choices of bits. Simply storing $(a,b,c)$ and returning those three bits is optimal. It gets two components right on every input, and the third on exactly half.

## Evidence and limits

[Allocation.lean](../Neo/Geometry/Allocation.lean) proves `saturated_of_optimal`, `overlap_bound`, `overlap_attained`, `overlap_bijection`, `overlap_add_excess`, `overlap_twice` and `lookup_overlap`. [JointExample.lean](../Neo/Geometry/JointExample.lean) handles degenerate decoders and proves both bounds for the triple. [Independent checks](question_checks.py) compare 11,011 small labeled assignment problems with all injections. They also evaluate all 512 decoder triples. Exactly 372 of those decoder triples can achieve four correct vectors with a suitable assignment.

The optimization permits an arbitrary finite codebook and a known uniform state law. Marginal accuracy, worst-question accuracy and whole-vector accuracy are different objectives.

[Overview](../information-and-geometry.md) · [Next, capacity across parities](15-capacity.md)
