# Transferring the coarse part through a merger

The [deletion obstruction](COARSE_TAIL.md) comes from a small component spread across many fine sites. We can leave the component in the graph and charge its cross terms to actual merger probabilities. This gives a lower bound for a class of partition chains where the earlier upper spectral tail hypothesis can fail even after deleting half the graph.

## 1. Statement and scope

Put

    r=(√17−1)/2,   x=(r−1.5)/(13+16r)=.001620457127…,
    w=3.5+x,       p=10x,       P=2w/(1+w)=1.555715543092…

Use one initial label with q uniform inputs and at most q occupied outputs per input, d≥q^2.2 measurements and pair agreement at most J/q for distinct indices. Write X for its graph normalized to squared Frobenius norm one. Each row indexed by a site y at input u has squared norm μ_uy, the uniform mass of that site including the input weight 1/q.

Use the [active-site model](ACTIVE_TRANSFER.md). Call a step large if it has at least q^.21 children, counting termination as large. Up to and including the first large merger, use successive groupings of the original occupied sites at each fixed input. Relabeling is harmless. After that merger allow arbitrary changes preserving each individual Gram and arbitrary partition chains. The restriction before the merger matters because the argument follows the actual original rows.

**Theorem.** Suppose X=Z+R, where only occupied rows are used and

    ‖Z‖op² ≤ H/q²,         ‖R‖F² ≤ H q^(−p),
    Σ_z |⟨R_uy,R_uz⟩| ≤ H μ_uy                 for every site (u,y).    (1)

The sum is at the same input. The matrices may have signed entries. For fixed H,J the prescribed cost satisfies

    W ≳ q^w + d²/q ≳ d^P.

Indeed μ≥(d/q−1)/(d−1) by counting pairs, so the initial correction gives the second term. Balance the two terms at q=d^(2/(1+w)). The first term holds even for the continuation from X alone. For d=q^(9/4) that term is d^1.556275758723… . The bound is conditional. It leaves the general partition exponent unchanged.

## 2. Charging the remainder at the first large step

We give the proof by contradiction for the cost after initialization. Assume this cost is o(q^w). Use the [path budget](TRANSFER_FRONTIER.md#1-budget-with-a-vanishing-coefficient) with the exact spectral exponent r and scale q. For a sampled step L denotes label count, n active width at the parent label and h the sum of the mean maximum partner charge and the predictable tests described below. At termination take h=1. On a selected history,

    (L n)² h ≲ δ ω³ q^w,          L² M^r ≲ δ q^w,          Σω=1,

with δ→0, M the quarter-trace rank at any state, ω the cube-root shares. The budget follows by including the spectral path cost and using Hölder as in [Active transfer §2](ACTIVE_TRANSFER.md#2-normalized-budget). Each added test has conditional expectation bounded by a constant times the parent mean charge. They can be specified before selecting the path.

Call an original site fresh if it has never merged with another occupied site on this history. Such a site still has its own row. By (1), μ_uy≤2H/q²+2‖R_uy‖². Before the first large step the total mass of sites losing freshness is O(q^(−p)). Indeed:

* Steps of width below ω q^1.9 touch at most q^1.9 fresh sites in total. Sum the preceding row bound, counting each site only on its first touch.
* At wider steps the touched mass sums to O(δ q^(w−3.8+.21))=o(q^(−p)), since at a step with C children a touched site has partner charge at least 1/C.

The Gram at the first large parent is therefore at nuclear distance O(q^(−p)) from G₀=XᵀX. Only nonfresh rows have changed, and their two contributions have equal trace bounded by their mass. Moreover tr G₀²≤1/d+J²/q². At rank ⌊2c q²⌋ with c small, root Cauchy and this distance bound give captured trace below 1/8. Since 2·.21+2r>w, the [large-step argument](TRANSFER_FRONTIER.md#3-why-both-stages-are-reached) gives n≳ω q² and touched fraction at least ω/32. Termination and a zero-cost large step are impossible. Hence h≲δ ω q^(−i) with i=.5−x, and the branching is at least q^i eventually.

For each of two cutoffs K, discard nonfresh parent sites and all bins of the sampled child containing more than K occupied parent sites. Write B_K for the total removed fresh mass. A fresh site in such a bin has at least K partners. It has at most q possible partners, each merged with probability bounded by its maximum partner charge. Thus KB_K/q is a valid path proxy.

Let D be the sum of |⟨R_uy,R_uz⟩| over ordered distinct fresh sites merged in the sampled child. By (1) its conditional expectation is at most H times the mean charge. Include D/H as another proxy. If S adds the retained original rows in their sampled bins, then

    ‖S R‖F² ≤ ‖R‖F²+D ≲ q^(−p)+h,       (S Z)ᵀ S Z ⪯ H K q^(−2) I.

Disjoint groups give the second bound by row Cauchy. The true child graph Y has ‖Y−S X‖F² at most the lost freshness mass plus B_K because deleted entries occupy distinct measurement and input positions. Consequently, for G₁=YᵀY,

    G₁ ⪯ 2 H K q^(−2) I + E_K,     tr E_K ≲ q^(−p)+h+qh/K.          (2)

All comparison errors here and below are positive semidefinite. Directly approximating Y by S X also gives G₁ ⪯ 2K G₀ + E'_K with the same trace bound. The coarse term is controlled by D even when its norm would grow too much under the worst possible grouping.

Take K₁=⌈q^(.5+x)⌉ and K₂=⌈q^(.5+11x)⌉. The respective errors are o(1) and O(q^(−p)). The second bound needs only a big-O constant. The first merger uses neither an initial spectral cutoff nor a power loss for trimming high-charge sites.

## 3. After a free change of representation

Start from the first child. The second stage may change graph coordinates arbitrarily while preserving each label Gram. Until the next large step, split widths at ω q^1.4. The [traceless rank split](ACTIVE_TRANSFER.md#before-a-large-step) and (2) with K₂ bound the nuclear distance to G₁ by

    O(q^(1.4+.5+11x−2)+q^(−p)) + O(δ q^(w−2(i+1.4)+.21)) = O(q^(−p)).

A rank ⌈q^1.65⌉ projection captures a quarter at the next large parent by 2i+1.65r>w. Since K₁ q^1.65=o(d), use the comparison with G₀ at K₁ and the [input count argument](ACTIVE_TRANSFER.md#3-two-input-size-estimates) with pair bound J/q to get m≳q^i at that parent. From (2) at K₁ the trace at rank ⌊2c q^z⌋ is below 1/8 for small c, where z=1.5−x. As 2(i+.21)+rz>w the same large-step argument yields

    n≳ω q^z,       h≲δ ω q^(−g),        C≥q^g,        g=2(i+z)−w=.5−5x.

At this merger use the ordinary [active transfer](ACTIVE_TRANSFER.md#transfer-through-one-child) with reference 2H K₂ q^(−2) I, η≲q^(−p), τ=δ^(1/4) and K₃=⌈q^(.5+5x)⌉. Include its two proxies in path selection. The identities

    z−i−g=.5+5x,           z−i−2g=p

ensure both amplified errors vanish by the budget. The second child has Gram bounded by 4H K₂ K₃ q^(−2) I plus vanishing trace. Its quarter-trace rank is therefore ≳q^(1−16x) and its label count is at least q^(1−6x). This contradicts the suffix bound at equality since

    2(1−6x)+r(1−16x)=w.

## 4. A family beyond the deletion approach

Use the [two-block construction](COARSE_TAIL.md#2-a-family-for-all-cutoffs-in-the-upper-tail-theorem) with q=2^(100n), d=q^(9/4), a=q^.02, b=q^.98. Use binary linear field enumerations for coefficient digits. Change the coupling by applying a uniformly random invertible binary linear transformation to the 225n index bits before taking the small-block digits. Fix the large-block enumeration. The bounded agreement proof is unchanged because every block still has distinct tuples. The deletion certificate also holds unchanged, since the coarse answer still depends only on the large input. We prove that with probability 1−o(1) over the coupling, (1) holds with absolute H.

At each block, for nonzero input u and nonzero output character α, the evaluation sign is a character on the measurement index bits. All these frequencies within that block are nonzero and distinct. For distinct nonzero inputs this follows from pairwise uniformity supplied by the first two full coefficients, and for equal inputs from uniformity. Let A,B be the two sets of frequencies before scrambling, of sizes (a−1)² and (b−1)². After scrambling the small set becomes L A for a uniform invertible linear L on the frequency space.

The mixed frequencies Ls+t with s in A, t in B are nonzero with probability 1−O(q²/d) simultaneously by a union bound. On this event every input with both coordinates nonzero has uniform joint output, since all its nonconstant Fourier averages vanish.

Also, with probability 1−o(1) no mixed frequency has more than 512 representations. Otherwise for some frequency w there are more than 2⁹ distinct s with Ls in w+B. They contain ten linearly independent vectors. Their images are sequentially uniform outside the span of the preceding images. For any fixed independent tuple the probability all ten images are in w+B is at most (|B|/(d−512))^10. Union over w and ordered tuples bounds the failure probability by

    d (|A||B|/(d−512))^10 = O(q^(−.25)).

Fix a coupling satisfying both properties. At inputs where a coordinate vanishes set R=X and Z=0. Else, on the output array let P_a and P_b average along the respective coordinates. Define

    Z=(I−P_a)(I−P_b) X,        R=P_a X+P_b X−P_a P_b X.

Here each formula is local to that input. All output rows there are occupied. Applying the orthogonal Walsh transform on the output to Z leaves just the mixed frequencies. Each nonzero transformed row is a unit measurement character divided by q. Orthogonality and the multiplicity bound give ‖Z‖op²≤512/q².

For a mixed input and one column, omit the common factor 1/√(qd). The absolute sum of R over output sites is at most three, and its squared norm is 1/a+1/b−1/q by commuting orthogonal projections. Including pure inputs gives ‖R‖F²≤2/a+2/b=O(q^(−p)). At each mixed site, uniform outputs imply the mean absolute value of the unscaled remainder entry is at most 3/q by the triangle inequality. Multiplying by the column absolute sum bound gives

    Σ_z |⟨R_uy,R_uz⟩| ≤ 9/q² = 9 μ_uy.

At pure inputs the rows are disjoint indicators, so the same inequality holds. This verifies (1). Swapping to the transposed initial family exchanges the input and output character arguments in each block, leaving the sets of frequencies unchanged. Either initial orientation thus works.

The [binary coupled block theorem](BLOCK_ENERGY.md) already gives a stronger bound for binary continuations of these families. The new application allows input-dependent groupings in the initial coordinates and then arbitrary individual Gram-preserving representations after the first large merger. The randomized coupling is an existence proof and does not assert the frequency bound for the original deterministic enumeration.

## Verification

[Finite checks](../experiments/coarse_transfer.py) test the exponent ledger, frequency multiplicities, covariance bounds, and 4,860 sampled children with some sites omitted. The small examples test the identities and do not instantiate the asymptotic degree bounds. [Lean](../Neo/CoarseTransfer.lean) checks the cross-term summation, oversized-bin algebra, schedule, endpoint and counting exponent. The graph theorem is a paper proof. No external priority claim is made.
