# A uniform power gain from the second moment of overlap

Use the [independent binary graph model](PROBE_BALANCE.md) with d measurements, L₀ initial labels, equal initial sizes q, the prescribed width-d correction, arbitrary depth and optional pruning of subsequent zero atoms. Write g_l(i,j) for the probability that the maps at initial label l agree on a uniform input. Include zero and diagonal pairs. Set

    x = 1/2100,     w = 7/2+x = 7351/2100,      P = 2w/(1+w) = 14702/9451.

**Theorem.** Suppose on at least a fixed positive fraction θ of initial labels,

    d⁻² Σ_{i,j} g_l(i,j)² ≤ H/q²                                      (1)

for fixed H. Then W ≳_{H,θ} d²μ + L₀² q^w. In particular W ≳_{H,θ} d^P. An average bound on the left side over labels suffices by Markov.

**Corollary.** For every fixed agreement limit J per pair of distinct indices per initial label,

    W ≳_J d^(14702/9451),          14702/9451 = 1.5556025817… > 14/9.

The exponent is independent of J. Constants and the size at which it improves the baseline can depend on J. Take the maximum with the [J-dependent exponent](FIXED_AGREEMENT.md) and the earlier small-J estimates. For example the uniform estimate improves that formula at J=2¹⁰⁰. The new argument also applies to families with some identical maps when (1) holds. It does not cover an arbitrary bound on the first moment of overlap alone.

The proof tests how much of an initial eigenspace survives two compressions. After the first restriction a modest cutoff ensures enough occupied sites for the next charge. A higher cutoff, tracked from the start, gives the final rank estimate. Neither cutoff counts heavy output sites.

## 1. A fixed projection on every rectangle

Normalize each single-label Gram to trace one throughout this proof. On the original axes let

    s(z,y)_i = (−1)^⟨y,F_i z⟩ / √d,        G = mean_{z,y} s(z,y)s(z,y)ᵀ.

Orthogonality gives G_ij=g_l(i,j)/d. On surviving axes A,B the current Gram G' is the same average on A×B. This holds in either orientation by averaging over the character axis. Equal fibers of the effective maps give uniform measures on the surviving subspaces, as in [Probe balance](PROBE_BALANCE.md#the-two-effective-sizes-along-a-label-history). In particular for N=|A||B|,

    N G' ⪯ q² G.                                                       (2)

For λ>0 let E_λ be the orthogonal projection onto eigenvalues of G above q^λ/q² and f_λ(z,y)=‖E_λ s(z,y)‖². Its values lie in [0,1]. At a root satisfying (1),

    mean f_λ = tr(E_λ G) ≤ H q^(−λ).

Let η_λ be the current rectangular mean. It grows by at most the index of any restriction by nonnegativity. For any rank-k orthogonal projector Q,

    tr(Q G') ≤ 2η_λ + 2k q^λ/N.                                       (3)

Indeed split each s into its E_λ and complementary components and apply the squared triangle bound after Q. The first contribution is bounded by η_λ before the factor two. For the complementary part compress (2) on both sides by I−E_λ and use its operator bound q^λ/N. No commutation with Q or G' is required.

When an axis of size v is restricted, test the function F on that axis obtained by averaging f_λ over the current opposite axis. Its restricted mean is exactly the new η_λ. Its normalized Fourier absolute sum is bounded by √(vη_λ), since 0≤F≤1 and Parseval bounds this sum by the Euclidean norm. In particular the bound **decreases with the mass still visible at the parent**.

## 2. Reaching a charge while preserving trace

For a run starting at product N₀ and parameter λ define R=⌊N₀ q^(−λ)/256⌋. Start only if R≥1 and every rank ≤2R projector captures at most 1/16 of the trace. This holds by (3) when η_λ≤1/64. At the initial root instead use R=⌊q²/(1024H)⌋, since Cauchy bounds the captured trace by √(2RH/q²). Assume q large. Let ℓ=log₂ q.

At a parent write n for the number of active input and output site pairs on its label, counting an occupied site if any child merges it with a different occupied site. At termination count all occupied sites. We may use effective coordinates since they only reduce the count. A proper drop is principal when

    n ≥ R/(4ℓ)   and   its touched fraction is at least ℓ⁻²

under uniform input and index. Termination always counts as principal. Non-drops preserve the Gram. There are at most 2ℓ proper drops along any path.

Up to the next principal parent, all ignored transitions together change the Gram by a matrix of rank at most R plus a matrix of nuclear norm at most 4/ℓ. Indeed a step with too few active sites changes rank by at most n in the sense that the **difference** has rank ≤n, from its active equality classes. For each other ignored step use nuclear norm ≤ twice the touched fraction, by restricting the two positive equality matrices to the touched square. These are the [label spectrum transition estimates](LABEL_SPECTRUM.md#the-cost-of-one-sampled-transition) at trace one.

Thus any current rank ≤R projector captures at most 1/8 of the trace for large q. Enlarge its range by the range of the low-rank difference. Positivity of the current Gram allows enlargement, the enlarged projector pairs to zero with the low-rank difference since each Gram change is traceless, and the nuclear error is ≤4/ℓ. Consequently the product N exceeds R, since the occupied rows span the Gram. This also gives n>R at termination.

At any such parent with v output sites per input, the sites of probability above S/v, for S=N₀/R, number at most N/S≤R. Their total mass averaged over inputs is at most 1/8. In fact the span of their graph rows has dimension ≤R and its projector captures at least their total mass. This holds separately in either orientation. At least a quarter of inputs therefore retain at least half their mass after trimming at S/v.

## 3. Cost and restriction tests on one history

Write l=L/L₀. Use proxy width lR/(4ℓ) at principal steps. The drop proxy mass ρ starts at max(1/C,1/b), where C is the child count and b the new size. For each test of §1 add

    (η_new − 2S η_old)₊ / √(vη_old),

using zero for a zero denominator, since then the function vanishes. At termination use mass one alone. Other children receive zero proxies.

At a parent the conditional mean mass is O(S ℓ² a), where a is the mean maximum partner charge of [Probe reach](PROBE_REACH.md#a-smoothed-restriction-inequality). Indeed its smoothing inequality applies by §2 and gives ≤16S a per test. For 1/C the touched fraction gives a≥ℓ⁻²/C if any child is principal. For 1/b use the [occupancy estimate](PROBE_OCCUPANCY.md#charging-large-drops) with the current trim. When v≥4Sb the retained collision increase is at least 1/(8b) on good inputs. Otherwise 1/b≤4S/v and a uniform partner detects each touched site with probability at least 1/v. Only the large reduction case uses the trim. The expected width is bounded by actual layer width divided by L₀ since the label marginal is uniform and n dominates the proxy site count on principal outcomes.

Assume W≤L₀² q^w along an unbounded sequence. Use the first two principal steps with the tests below. Stop the principal accounting outside the good roots or before any failed run entry or parent check, including any preceding crossing step. Divide mass by a sufficiently large constant times Sℓ² before applying Hölder. Also include the entire [spectral path cost](LABEL_SPECTRUM.md) V divided by L₀². The expected sum of cube roots is O((W/L₀²)^(1/3)). Since the good roots have probability ≥θ, some history starting there has simultaneously

    (lR)²ρ ≤ S q^(w+o(1)),              V/L₀² ≲_θ q^w.                 (4)

Only constants and logarithms were absorbed in the first inequality. The estimates use the parent-dependent R,S before choosing its child. No conditioning on later successful checks is used.

## 4. Two cutoffs

Set

    β=2.02x,     γ=51x,     t=.5−x,     u=.5−11.06x.

At the first parent S=O_H(1) and R≳_H q². By (4) the mass is ≤q^(−t+o(1)), so termination is impossible and C₁,b₁≥q^(t−o(1)). The product has fallen only by a bounded factor before this step by §2, so both parent means are O_H(q^(−λ)) for λ=β,γ. Test both. After the step,

    η_λ ≤ q^(x−λ/2+o(1)).

This uses the mean term and √(vη_old)≤O_H(q^(.5−λ/2)). In particular x−β/2=−.01x<0. The product N₁ after this step is at least q^(1+t−o(1)), since the unchanged size is Ω_H(q).

Start the second run at N₁ using λ=β. The entry check holds by (3). Then R≳N₁ q^(−β) and S=O(q^β). Through the ignored interval the product drops by at most S. At the second parent the γ mean therefore satisfies

    η_γ ≤ q^(e+o(1)),      e=x−γ/2+β=−22.48x.

Also l≥q^(t−o(1)). By (4) the second mass is at most q^(−u+o(1)) since

    2(t+1+t−β)−w−β = u.

Termination is impossible and C₂,b₂≥q^(u−o(1)). Repeat just the γ test. Its new mean is at most

    q^(β+e+o(1)) + q^(.5−u+e/2+o(1)) = o(1).

The exponents are −20.46x and −.18x respectively. Both sizes before the second step are ≥q^(t−β−o(1)), so either choice of axis gives N₂≥q^(t−β+u−o(1)) after it.

By (3) the quarter-trace rank threshold at this child is at least a constant times N₂ q^(−γ), hence ≥q^(1−65.08x−o(1)). Label growth is ≥q^(t+u−o(1)). The spectral suffix lower bound with exponent (√17−1)/2>1.561 yields

    V/L₀² ≥ q^(2(t+u)+1.561(1−65.08x)−o(1)).

The exponent exceeds w by 34753/52500000. This contradicts (4). The initial charge pays d²μ and μ≥1/q. Balancing d²/q and q^w proves the dimension estimate.

## 5. Scope of the hypothesis

For fixed agreement and d≥q², (1) holds with H=1+J². For d<q², the same calculation gives tr(G²)≤(1+J²)/d. The initial [label spectrum bound](LABEL_SPECTRUM.md#general-spectral-theorem) alone then gives W≳_J d^((√17−1)/2), proving the corollary. The constants may depend on J even though the new exponent does not.

**Growing parameters.** Along a sequence with q tending to infinity one can even allow H=q^o(1) and θ≥q^(−o(1)) in (1). The initial R is then q^(2−o(1)), the first trim S is q^o(1), and conditioning on good roots costs at most θ⁻³ in the cubed path bound. Every extra factor has exponent o(1), including the loss of the original means before step one. The strict negative exponents in §4 and the final positive slack survive unchanged. In particular W≤L₀² q^w is impossible eventually. Thus the same dimension exponent holds along sequences with J=q^o(1). In the d<q² case use tr(G²)≤1/d+q^(−2+o(1))≤d^(−1+o(1)) as d grows and the strict spectral exponent gap. This is a sequence statement, with no uniform starting size over all subpolynomial growth rates.

The result also follows if the left side of (1) averaged over labels is ≤H/q², by using θ=1/2 and 2H. For example, for independent uniform binary linear maps at one label, each distinct pair has expected squared agreement probability

    [1+3(q−1)/q+(q−1)(q−2)/q²]/q² < 5/q².

This counts the ordered pair of zero inputs, the three ways to have rank one, and ordered distinct nonzero inputs. Hence for d≥q² some list has second moment at most 6/q² including the diagonal. Duplicating each index preserves that second moment exactly while producing pairs agreeing everywhere. This example separates the hypotheses. Its initial maximum overlap is one, so it does not witness a sharp dimension bound.

## Checks and limits

[Finite checks](../experiments/spectral_restriction.py) compare sign averages to both graph orientations, test projection bounds on 13,467 subspace pairs, and verify the exponents by exact arithmetic. [Lean](../Neo/SpectralRestriction.lean) checks scalar projection and rank budgets, both cutoff margins, suffix slack positivity and the dimension conversion. The spectral and stopped-history arguments remain paper proofs. No external priority claim is made.
