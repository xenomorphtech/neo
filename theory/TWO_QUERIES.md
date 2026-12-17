# Predicting a later output with two queries

**Result.** The [joint trace lower bound](LIST_SPECTRUM.md)

    W ≳ d^(4376/2813)

holds for chains of homomorphisms of arbitrary finite abelian groups, uniformly in the groups, with character duality as the free transpose. In particular it holds across all finite fields. The proof below also gives a necessary condition on cheap chains in the broader [partition model](ACTIVE_TRANSFER.md). It allows an adaptive second query and polynomially many guesses.

## 1. The prediction experiment

Use Q=d^(1250/2813), w=3.5008 and the uniform history of [Surviving inputs](SURVIVING_INPUTS.md). A step with at least Q^.21 children is large, as is termination. In the partition model suppose W=o(Q^w). With probability tending to one the first two large steps are genuine mergers. For a fixed such history write f_i(x) for the first large child's output and g_i(y) for the second large parent's output. Use their respective graph representations at those transitions. The two input sets need have no common structure.

Choose i and y independently and uniformly. A procedure knows the history, the two families of maps and y. Its random seed is independent of i,y. It observes f_i(x), then f_i(x') where x' may depend on the first answer, and returns a list of possible values for g_i(y). The first query uses only y and the seed. With m₁ first inputs, require for a fixed constant B≥1

    Pr[x=u | y] ≤ B/m₁,          Pr[x'=u | i] ≤ B/m₁                 (1)

for each value of the conditioning variable and u. The second probability averages over y and the seed. The proof also works if the joint law of (i,x') gives vanishing mass to every sequence of sets of vanishing uniform mass. Uniformity of x' alone would not justify this step, since an adaptive address can be correlated with i.

**Prediction theorem.** For any fixed B and R, the maximum success probability with list size at most R Q^.03632 tends to zero in probability over histories. Equivalently, if along a class of chains a fixed positive fraction of histories admit such predictors with success bounded below by a fixed positive constant, then W ≳ d^(4376/2813) in that class. Histories terminating in the first two large steps can also be counted toward this fraction since their probability vanishes in a cheap sequence.

As an information consequence, under the cheapness hypothesis, conditional on a good history the Shannon entropy of g_i(y) given y, the seed and both answers is at least

    (.03632 − o(1)) log₂ Q

uniformly over the allowed query strategies. Indeed at most ⌊Q^.03632⌋ posterior atoms have probability at least Q^(−.03632). The total expected mass of those atoms tends to zero by listing them. The rest contribute at least .03632 log₂ Q per unit mass. Here the good histories have probability tending to one, by taking a slowly vanishing upper threshold on optimal success.

## 2. What the argument needs from the two mergers

Use [Joint predictions §§2–3](LIST_SPECTRUM.md#2-inputs-to-the-proof) and [Active lists §§1–3](ACTIVE_LISTS.md#1-two-widths-and-one-adaptive-cutoff). The axis conclusion and the effective kernel refinement in the binary proof are unnecessary here. In detail, the path selection, ordinary comparisons and three stages in [Surviving inputs §§1–4](SURVIVING_INPUTS.md#1-measuring-the-survival-of-pairs) use uniform inputs, graph partitions, individual Gram preservation and the prescribed charges. The bounds on the active widths, the first child's small bins and the second parent's heavy sites precede the use of any relation between the two sets of inputs.

Retain the notation U=b n₁, V=b n₂, M=b m₂, with b initial labels, C first large branching and n₁,n₂ active counts. Let F be the product of all branching factors **before** the first large step. We have

    b<Q^.2,     F≤Q^.044,     M≳Q^.4992,     b m₁≳Q,
    U²≲Q^w C,   C≥Q^.4992,    V≳Q^1.4976,    C⁴ V³ M < Q^(2w).

For F use the second child quarter-trace rank ≳Q^.9152/b, the two large branching lower bounds and the spectral suffix estimate. For the last bound use the extra second test of Joint predictions §3.

Fix an arbitrarily small constant γ>0. For each first input u there is a list A_u of size at most J≲(U/Q)V Q^(−1.9984) covering f_i(u) with failure at most γ averaged over uniform i,u. For the second parent set p=c M Q^(−1.4976) for sufficiently large fixed c. For each y call an output light if its probability under uniform i is at most p. The probability that g_i(y) is heavy is at most γ averaged over i,y. These follow by keeping large first bins and counting second heavy rows, as in [Joint predictions §4](LIST_SPECTRUM.md#4-the-two-bounds-on-the-same-trace). In particular

    J² p ≲ Q^.0128.                                                   (2)

Constants may depend on γ. The lists are for analysis and need not be known to the procedure.

## 3. Retaining the graph after deletions

We need a smaller spectral error than the one for the whole first child. Instead of charging all deleted mass to the spectral error, keep the first child graph with the deleted entries set to zero. Its normalization is unchanged. We can count the deleted mass directly as a failure probability in the prediction experiment.

Include one more [first transfer test](ACTIVE_TRANSFER.md#transfer-through-one-child) with reference A_.09984, the part of the root Gram with eigenvalues ≤ b Q^(−2+.09984), trimming τ=δ^(1/4) and K=⌈Q^.5008⌉. Here δ→0 is the deterministic path budget parameter of Surviving inputs. The two additional proxies satisfy the usual conditional expectation bounds. All tests, including this one, are chosen before path selection.

The squared approximation error η at the first parent satisfies

    η ≲ F Q^(−.09984).

Indeed split earlier steps at width ω Q^1.80032/b. The narrow steps have total rank at most Q^1.80032/b. Root Cauchy bounds captured trace there by Q^(−.09984). The other steps have total nuclear change O(δ F Q^(w−2·1.80032)), since each branching factor is at most F. Apply the [traceless rank split](ACTIVE_TRANSFER.md#before-a-large-step) and add the root spectral tail ≤Q^(−.09984). The split is for analysis only.

Write Z for the trimmed child graph and T for the parent contraction in this transfer. At the first parent L=bF, n₁≳ω Q²/b, and (Ln₁)²h≤δ ω³ Q^w. Consequently

    h n₁/m₁ ≲ δ F^(−2) Q^.5008,
    h √(n₁/m₁) ≲ δ F^(−2) Q^.0008.

The deleted mass is at most τ+h n₁/(τ m₁ K)=o(1). On the surviving entries the diagonal and off-diagonal estimates in Active transfer give

    ‖Z−ZT‖F² ≤ η + 2h√(η n₁/m₁)/τ
             ≲ F Q^(−.09984) + δ^(3/4) F^(−3/2) Q^(−.04912)
             = o(Q^(−.04912)).

The first term uses F≤Q^.044. Since (ZT)ᵀZT ⪯ K A_.09984, the squared triangle inequality gives

    ZᵀZ ⪯ λ I + E,    λ ≲ b Q^(−1.39936),    E ⪰ 0,
    tr E=o(Q^(−.04912)).                                               (3)

This comparison applies to Z. Extending it to the whole child with the same error would require a further estimate.

## 4. Adaptive queries and the trace

For fixed y and first input x, condition on the random seed given y,x. It remains independent of i. For each a in A_x compute the possible second address x'(a) for that seed. For each a' in A_(x'(a)) enumerate the output list on answers a,a'. Keep pairs (a,z) for light predictions z. There are at most

    N=J² R Q^.03632

such pairs. This enumeration works even if the address changes with a. If the original procedure succeeds, its pair occurs unless one of the two answers is outside its respective list or the label is heavy. Also discard cases where the entry at (i,x) was deleted in Z. By (1) these four exceptions cost at most (2B+1)γ+o(1) in total.

For fixed y define H_ij=1{g_i(y)=g_j(y) light}/(dp). Then 0⪯H⪯I and tr H≤1/p. At each x the sum of squared joint frequencies of the first answer and a light label, counting only surviving entries with denominator d, is independent of the seed. Its uniform average over x equals p tr(H ZᵀZ) by counting ordered pairs. Thus Cauchy on the enumerated list and Jensen bound the squared probability of a surviving hit given y by

    B N p tr(H ZᵀZ) ≤ B N p (λ/p + tr E).

The factor B accounts for the first query's possible nonuniformity given y. By (2), Np≲Q^.04912. Also λ/p≲Q^(.2−1.39936+1.4976−.4992)=Q^(−.20096). By (3) the bound tends to zero uniformly in y and the procedure. Let γ decrease after taking the limit. This proves the prediction theorem.

## 5. Finite abelian groups

Take arbitrary finite abelian input and output groups A,D at a label, written additively. Measurements are homomorphisms f_i:A→D. Group outputs by a common homomorphism on that child, and allow the free transpose f_i^*:D̂→Â given by composing characters with f_i. Keep the independent scaling, active width and root charges of the graph model. The graphs and all Gram corrections are real indicator matrices. Complex characters index the transposed inputs and outputs.

Here are the duality details. A character of a subgroup H extends across an added generator t by choosing a k-th root of its value at kt, where k is the order of t modulo H. The rule χ(h+jt)=χ(h)ζ^j is then well-defined and there are exactly k extensions. Iterating shows that a finite group of this kind has as many characters as elements and that restriction of characters to any subgroup is onto. Characters separate points by first specifying a nontrivial value on a cyclic subgroup. Hence evaluation identifies each group with its double dual.

For h=f_i−f_j the original agreement is 1/|im h|. The dual agreement is the fraction of characters trivial on im h, also 1/|im h| by restriction. This proves individual Gram preservation. Further, a map and its dual have the same image size. Thus for effective maps S f_i T the two sizes |im T|, |im S| swap under transposition. Repeated input copies can be removed by equal fibers, preserving the Gram and partner averages and only decreasing the width. Compressing the effective output restricts its dual to a subgroup with index equal to the effective kernel size. Every merged bin has at most that many occupied sites.

These facts give precisely the size and fiber assumptions of [Surviving inputs §5](SURVIVING_INPUTS.md#5-following-the-physical-axes). In a cheap sequence the first two large steps must therefore have the same orientation with probability tending to one. Along such a path the second input group is a subgroup of the first after identifying effective coordinates, and g_i(y)=S f_i(y) for a common homomorphism S on first child outputs. Choose uniform x and query x and x+y. Both are uniform for every y, and

    S(f_i(x+y)−f_i(x)) = g_i(y).

This succeeds with a single guess, contradicting §1. The proof allows nonsurjective maps and groups of growing exponent. For vector spaces over a finite field one can also use the ordinary linear transpose, since the difference of two linear maps and its transpose have equal rank and equally sized images.

## Verification, comparison and limits

[Equal Grams can hide a later output](GRAM_QUERIES.md) shows that the prediction rule in §5 needs more than individual Gram preservation. The [Walsh prefix](WALSH_PREFIX.md) also satisfies both local cost budgets while defeating prediction.

[Exact tests](../experiments/two_queries.py) check mixed cyclic groups, quotient agreements, adaptive list enumeration and the masked trace identity. [Lean](../Neo/TwoQueries.lean) checks translated recovery, adaptive list cardinality and three exponent implications. The path argument is a paper proof. No claim is made for arbitrary nonabelian transposes.

The smooth code definition in [Kerenidis and de Wolf, Definition 3](https://arxiv.org/pdf/quant-ph/0208062#page=15) also controls how often a coordinate is queried. It concerns nonadaptive recovery of a prescribed message bit for every message and bit position. Here the target is a later graph output under a uniform index, and the restriction comes from the cost of a chain. The comparison identifies related terminology and does not establish novelty.
