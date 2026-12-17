# Surviving inputs and the orientation of three mergers

**Subsequent result.** The [joint trace bound](LIST_SPECTRUM.md) excludes the hypothetical cheaper binary chains for arbitrary initial sizes and proves the lower exponent 4376/2813 in that model.

Use the [independently scaled graph model](PROBE_BALANCE.md) with the prescribed initial correction of width d and removal of later zero atoms allowed. Put

    Q=d^(1250/2813),     w=3.5008,     P=4376/2813=1.555634553857092…

so d²/Q=Q^w=d^P. Counts of axis elements include zero.

**Theorem.** For binary linear graph chains with both initial axis sizes at most d^(2000/2813)=Q^1.6,

    W ≳ d^P.

The axes can have different sizes and the initial maps are arbitrary. This strengthens the [general two-transfer endpoint](TRANSFER_FRONTIER.md) in this range, including the sizes used in the Walsh construction. The sharper special results for Walsh families still apply. The result does not assume a collision tail, a pair agreement limit or an initial second moment bound.

**Necessary conditions beyond this range.** Suppose W=o(d^P). Write b for the initial label count. Call a step large if its branching count is at least Q^.21 and include termination in this convention. On a uniform label history, with probability tending to one the first three large steps are genuine mergers. Write m_j for the input count at the parent of the j-th such step. Then

    b<Q^.2,     m₁<Q^1.058/b,     m₂<Q^.558/b,     Q^.0002 ≲ m₃ < Q^.288/b.       (1)

The comparisons with absolute implicit constants hold for all sufficiently large members of the sequence on the indicated good histories. These input statements also apply to the [more general partition model](ACTIVE_TRANSFER.md) with any allowed free changes of representation. For binary graphs we can use the effective inputs. Moreover all three large mergers must restrict the same physical axis, following its identity through transpositions. That axis must initially have size at least a constant times Q^1.6022. Smaller intervening steps are allowed on either axis.

The lower bound on m₃ comes from the discreteness of individual pair agreements. The upper bound comes from a third transfer that would become affordable if m₃ were larger. The theorem on initial sizes uses the upper bound and the product of the first two group sizes. It does not require the lower bound on m₃.

## 1. Measuring the survival of pairs

Normalize label Grams G to trace one. At a given initial label form any maximal matching on the measurement indices, joining distinct indices with positive Gram entry. Let H be its symmetric adjacency matrix and s the fraction of matched indices. Each matched vertex has one neighbor, so ‖H‖op≤1. For any rank-k projector the captured trace is at most

    2s + 2k/d.                                                         (2)

Indeed split the graph columns into matched and unmatched sets, setting the complementary columns to zero in each part. The former has squared Frobenius norm s. The latter has mutually orthogonal nonzero columns of squared norm 1/d by maximality, so projecting it on the right costs at most k/d. Apply the squared triangle inequality.

Use this same H throughout the path. Under a merger the increment of tr(HG) is nonnegative and has child expectation at most the mean maximum partner charge a. Each measurement contributes only its fixed partner's merger probability divided by d, averaged over inputs on which their outputs were distinct. A free change preserves the statistic. Also, a change of nuclear norm ε alters it by at most ε. At every state with m uniform inputs,

    s/m ≤ tr(HG).                                                       (3)

In fact every matched pair still agrees with positive probability, hence on at least one input. This uses only uniformity and monotonicity of the individual Gram entries. It holds for any current representation, even if the underlying input set changed. A representation on effective inputs in the binary model has the same Gram by equal fibers.

## 2. Path selection and tests

Assume W=o(Q^w). Use [Transfer frontier §§1–3](TRANSFER_FRONTIER.md) with x=.0008, w=7/2+x and r=1.56155, just below the exact suffix exponent. Here we use a high-probability form. At the root the average squared Frobenius norm is ≤1/d+bμ²=o(b/Q²), so tr G₀²≤b/Q² with probability tending to one. Also each off-diagonal entry is at most b/(dQ) eventually. Include the matching increment in the step mass h in addition to a and the tests below. At termination use h=1.

There is a deterministic δ→0 for which, outside a set of histories of probability o(1), simultaneously

    (Ln)²h ≤ δ ω³ Q^w,          L² M^r ≤ δ Q^w,          Σ ω=1.         (4)

Here L is label count, n active width at the sampled parent, M the quarter-trace rank threshold, and ω the normalized cube-root path shares. Indeed the expected sum of proxy and spectral cube roots is O(W^(1/3)), uniformly in the trimming parameters. Apply Markov with δ a sufficiently large constant times (W/Q^w)^(1/2), using the pathwise spectral suffix estimate at every state. No union over depth is needed. Zero-cost transitions have zero weight and preserve the Gram. Count their label growth. A zero-cost large step in any of these stages is itself excluded by the child spectral comparison in §3, since the parent rank threshold is unchanged. All choices of tests are made before the child is drawn, and ω is used only after sampling. We work on these good paths. As before b≤Q^.9 by (4) at the root and the root squared norm bound.

Use the transfer inequality (2) of [Transfer frontier](TRANSFER_FRONTIER.md#2-exact-transfers) with τ=δ^(1/4) Q^(−p), K=⌈Q^k⌉. Write A_λ for the part of G₀ on eigenvalues ≤b Q^(−2+λ). The following table lists references and bounds on η, the squared approximation error in the transfer. Tests marked with a condition are only used in the proof under that condition, but can be included unconditionally.

| Stage | Reference | e with η≲Q^(−e) | p | k | Condition |
|---|---|---:|---:|---:|---|
| 1 | A_.0016 | .0016 | 0 | .5008 | |
| 1 | A_.0528 | .0528 | .0128 | .5264 | |
| 1 | A_.0528 | .0528 | .0128 | .469 | m₁≥Q^1.058/b |
| 1 | A_.057 | .057 | .0137 | .5282 | |
| 2 | first high comparison | .0128 | 0 | .5056 | |
| 2 | first high comparison | .0128 | 0 | .448 | m₂≥Q^.558/b |
| 2 | first additional comparison | .0137 | .0002 | .506 | |
| 3 | second additional comparison | .0002 | 0 | .3136 | m₃≥Q^.288/b |

A comparison as reference means the dominating matrix excluding the positive error. For example the first additional comparison uses 2⌈Q^.5282⌉ A_.057. The first high comparison uses the .0528 cutoff, and the last row uses the pair of tests with cutoffs .5282 and .506, hence 4⌈Q^.5282⌉⌈Q^.506⌉ A_.057. For the two possible first high coefficients include the ordinary second test for each. These are finitely many tests.

For the binary conclusion use the following refinement on the first two ordinary high transfers. If the chosen quotient has effective kernel size D, the bound 2K A in the transfer can be replaced by 2 min(K,D) A. The retained groups already have size at most K, and each lies in a fiber of size D. The error estimate is unchanged. The second test can use the resulting first coefficient, known after the first large step. This is predictable because the branching count identifies the first large step without path shares. Before that information exists the extra test is unnecessary.

## 3. Three stages

Use the following exponents. At a large parent we will have L≥b Q^l and n≳ω Q^z/b. Before it, the small-width cutoff is ω Q^j/b. Put g=2(l+z)−w. The ordinary input exponent i means m≳Q^i/b. At stage three we use the listed i only in the indicated conditional test.

| Stage | l | j | z | i | g |
|---|---:|---:|---:|---:|---:|
| 1 | 0 | 1.885 | 2 | 1 | .4992 |
| 2 | .4992 | 1.39 | 1.4976 | .4992 | .4928 |
| 3 | .992 | .88 | .9152 | .288 | .3136 |

For each test, using its conditional input exponent when appropriate,

    z−i−g+2p ≤ k,       z−i−e+4p ≤ 2g,      e>p.                     (5)

Thus (4) and the transfer give an error of trace o(Q^(−p)). The two amplified terms are O(δ^(3/4) Q^(−p)) and trimming costs δ^(1/4) Q^(−p). In particular exact equality of exponents is permitted.

Here are the induction details. The nuclear distance from the stage entry to any state before its large step is bounded by twice the entry trace at rank ⌊Q^j/b⌋ plus O(δ Q^(w−2(l+j)+.21)), using the traceless rank and nuclear split in [Active transfer §4](ACTIVE_TRANSFER.md#before-a-large-step). The second term is o(Q^(−e_*)) for e_*=.057,.0137,.0002 respectively. For the first term use, in order,

* root Cauchy, giving O(Q^(−.0575)),
* the first additional comparison, giving O(Q^(1.39+.5282+.057−2))+o(Q^(−.0137)),
* the second additional comparison, giving O(Q^(.88+.5282+.506+.057−2))+o(Q^(−.0002)).

Each distance is therefore o(Q^(−e_*)). This verifies the η bounds, using tr(G₀−A_λ)≤Q^(−λ) at the root. Only comparisons already obtained at earlier stages are used here.

For stages one and two the [input count argument](ACTIVE_TRANSFER.md#3-two-input-size-estimates) applies with ranks ⌈Q^2.245/b⌉ and ⌈Q^1.65/b⌉ respectively, using the first low comparison at stage two. Indeed 2l+rs>w for the corresponding rank exponent s and s plus the previous group exponent (0 or .5008) is less than (1+w)/2. This yields i in the table. At the root the same first rank captures at least a quarter, so (2) also gives s_matched≥3/32 for large Q.

At each parent the trace at rank ⌊2c Q^z/b⌋ is below 1/8 for small fixed c. Use root Cauchy, then the first low comparison, then the two ordinary high comparisons, respectively, together with the nuclear distances. The latter two operator exponents are verified by

    2−.0016−.5008=1.4976,        2−.0528−.5264−.5056=.9152.

All three z exceed .9. Since 2(l+.21)+rz>w, a large child with n<cω Q^z/b or touched fraction below ω/32 contradicts the spectral inequality (4), by enlarging a projector by the range of the Gram difference or using its nuclear norm as in [Transfer frontier §3](TRANSFER_FRONTIER.md#3-why-both-stages-are-reached). At termination rank alone gives the width lower bound and h=1 contradicts (4). Thus a merger occurs with h≲δ ω Q^(−g) and C≥Q^g eventually by the touched fraction. This supplies the next l and verifies each stage before applying (5).

## 4. Consequences for the input counts

The matching statistic starts at most b/Q, since each vertex has at most one matched partner. Across the first two large steps it increases by at most their respective h. Across each ignored interval use its entire nuclear distance from §3. By the third large parent,

    tr(HG) ≤ b/Q + O(δ(Q^(−.4992)+Q^(−.4928))) + o(Q^(−.0002))
            = o(Q^(−.0002)).

Together with (3) this even gives m₃/Q^.0002→∞. The estimate persists through the third large child, since its h is also smaller.

At the second large child M≳Q^.9152/b. Thus b<Q^.2 by (4), since 2(.992)+.9152r+.2(2−r)>w. Moreover the product of the two ordinary high group bounds must exceed Q^.975. Otherwise M≳Q^(.9722)/b, contradicting 2(.992)+.9722r>w. This last comparison applies to any valid replacements of those two bounds with the same error estimates, including the effective kernel bounds.

If m₁≥Q^1.058/b, the conditional first test and its continuation give product at most O(Q^(.469+.5056)), whose exponent is below .975. If m₂≥Q^.558/b the second conditional test gives the same contradiction with .5264+.448. Finally, if m₃≥Q^.288/b, the third transfer yields M≳Q^(.9088−.3136)/b from the additional comparisons. Here .9088=2−.057−.5282−.506. With l+g=1.3056 this contradicts

    2(1.3056)+(.9088−.3136)r > w.

This finishes (1). The conditional third estimate uses polynomially small residual trace to control the third transfer. It is independent of the matching statistic that gives the lower bound.

## 5. Following the physical axes

In the binary graph model transposition swaps the roles of two original axes. Each compression restricts one by a subspace index equal to its effective kernel size. Track the output axis of the third large parent backwards and call its size there v. The parent rank is at least c Q^.9152/b by §3. Since its Gram is realized by at most m₃v rows and m₃<Q^.288/b,

    v ≳ Q^.6272.

This exceeds the upper bound on m₂. Thus this same axis was the output at the second large step. Write D₁,D₂ for the first two effective kernel sizes. We have

    min(D₁,⌈Q^.5264⌉) min(D₂,⌈Q^.5056⌉) > Q^.975.

In particular D₂≳Q^.4486. Before the second large step the tracked axis was at least vD₂≳Q^1.0758. This exceeds the upper bound on m₁. Hence all three large steps restrict the same physical axis. Its original size is at least vD₂D₁≳Q^1.6022, even if other drops intervened. This proves the stated contradiction for initial axes at most Q^1.6. The strict slack absorbs fixed constants.

There is a second consequence without any bound on the initial sizes. If the branching schedule has fewer than three large compressions or the first three restrict different physical axes (at least one change of axis), the same lower bound W ≳ d^P holds for that class of binary chains. In particular this covers an alternating schedule when its first three compressions all meet the branching threshold. Alternating individual steps alone need not alternate the large ones.

[Conditional lists](CONDITIONAL_LISTS.md) further force the index of the first surviving input space in its original axis to grow faster than Q^.18 in probability.

## Verification and limits

[Lean](../Neo/SurvivingInputs.lean) checks scalar matching and quantization implications, the third transfer balance and the two axis exclusions. [The certificate](../experiments/surviving_inputs.py) checks the three stages and eight transfer rows by rational arithmetic, and tests 250 finite matchings and 1,750 children numerically. The full graph argument remains a paper proof. The later joint trace argument excludes this axis pattern under the cheapness hypothesis. No priority claim is made.
