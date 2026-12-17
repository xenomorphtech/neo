# Joint predictions rule out the three-merger pattern

**Theorem.** In the [independently scaled binary linear graph model](PROBE_BALANCE.md), with the prescribed initial correction of width d and removal of later zero atoms allowed,

    W ≳ d^(4376/2813) = d^1.555634553857092…

for arbitrary initial maps, initial axis sizes, label counts and finite depths. The implicit constant is absolute. The result includes arbitrary early reductions of either axis.

This extends [Surviving inputs](SURVIVING_INPUTS.md) to all initial sizes. The key is that the short lists at the first child predict a label from the second parent. Their success forces a lower bound on a weighted trace of the first child. A second transfer using the actual active width makes this lower bound large enough to contradict the first child's spectral comparison.

## 1. A finite prediction inequality

Let i be uniform on d indices and x independent and uniform on a finite input set. Write f_i(x) for the observed value, G for the trace-one graph Gram, so d G_ij is the fraction of inputs where i,j agree. Give each i a fixed label Y_i. Call a label light if its probability is at most p>0. For each x list at most N pairs (a,z) with light z. Let s be the probability of listing (f_i(x),Y_i). Define

    T_ij = 1{Y_i=Y_j and Y_i light} / (d p).

This matrix is positive semidefinite, has operator norm at most one and trace at most 1/p. Indeed its nonzero blocks are all-ones matrices of size at most dp divided by dp. If G ⪯ λ I + E with E positive semidefinite, then

    s² ≤ N p tr(TG) ≤ N p (λ/p + tr E).                              (1)

For fixed x the square of the listed mass is at most N times the sum of squares of all light joint probabilities. Average over x and apply Jensen. The averaged sum of squares counts two independent indices with a common light label and matching output, hence equals p tr(TG). The upper bound follows from the two norm estimates on T. This argument allows labels chosen after observing the maps. It uses the entire label classes, so a mere count of neighbors without their common labels would not justify (1).

## 2. Inputs to the proof

Put Q=d^(1250/2813), w=3.5008 and r=1.56155. Suppose W=o(Q^w) along an unbounded sequence. Apply [Surviving inputs §§2–5](SURVIVING_INPUTS.md#2-path-selection-and-tests) with the one additional predictable test below. Its proxies have conditional expectations bounded by the same partner charge. Thus the same path selection holds with a changed absolute constant. Work on the resulting histories of probability 1−o(1).

The first two large steps are genuine mergers restricting the same physical axis. In particular the second input space is a subspace of the first in effective coordinates, and outputs from the first child are further projected by a common linear map S. Let b be the initial label count, C the first large branching factor, n₁,n₂ the active counts at the two parents and m₁,m₂ their effective input counts. Use

    U=b n₁,      V=b n₂,      M=b m₂.

The earlier estimates give

    b<Q^.2,     C≥Q^.4992,     b m₁≳Q,     M≳Q^.4992,     U² ≲ Q^w C. (2)

The last bound uses the first touched fraction at least ω/32, hence h≥ω/(32C) in the path budget. At the second parent L≥b C, V≳ω Q^1.4976 and (Ln₂)²h≤δ ω³ Q^w for the second share ω and δ→0. After the second merger the label count is at least b Q^.992.

Let G be the first child Gram and G' the second parent Gram. The first low and high comparisons and the nuclear distance between these states give

    G' ⪯ A + D,       ‖A‖op ≲ b Q^(−1.4976),       tr D=o(1),
    G  ⪯ λ I + E,     λ ≲ b Q^(−1.4208),           tr E=o(Q^(−.0128)). (3)

All error matrices are positive semidefinite. Here A is the first low reference after multiplication by 2⌈Q^.5008⌉, and 1.4208=2−.0528−.5264. We use both comparisons with their respective errors.

The n₂ active rows at the second parent capture 1−o(1) of its mass by [Active lists §2](ACTIVE_LISTS.md#2-the-next-active-rows-capture-the-first-child). In detail the ordinary high transfer at step two gives squared operator norm O(b Q^(−1.4208)) for the approximation on singleton bins. A rank ⌈Q^.972/b⌉ projection captures 1−o(1) of the second child because 1.984+.972r>w. Thus those bins have mass o(1), including every inactive site. Projecting G' onto the active row span and applying (3) now gives the actual width bound

    V ≳ Q^1.4976.                                                       (4)

There is no path share in (4). The same span captures 1−o(1) of G by nuclear proximity.

## 3. A second use of the low comparison

At the second large parent add a [transfer test](TRANSFER_FRONTIER.md#2-exact-transfers) with reference A from (3), τ=δ^(1/4), K=⌈Q^.5056⌉. Only the already known first low reference is used. The transfer error parameter η is bounded by tr D=o(1). No power rate for η is assumed.

We claim that on the selected histories, eventually

    C⁴ V³ M < Q^(2w).                                                  (5)

Otherwise (Ln₂)⁴ m₂/n₂ ≥ C⁴ V³ M ≥ Q^(2w). The budget gives

    h √(n₂/m₂) ≤ δ ω³,
    h n₂/m₂ ≤ δ ω³ Q^w/(C² V M) ≲ δ Q^.5056,

where the second line uses (2) and (4). Therefore both amplified errors h√(η n₂/m₂)/τ and h n₂/(τ m₂ K) vanish. The transfer gives a second child dominated by 2K A plus a positive error of trace o(1). Its quarter-trace rank is at least a constant times Q^(.992)/b, since 1.4976−.5056=.992. This contradicts the spectral suffix estimate because

    2(.992)+.992r = 3.5330576 > w,       b^(2−r)≥1.

This proves (5). The extra test is included whether or not the inequality fails. In particular no path share or future branching enters its definition.

## 4. The two bounds on the same trace

Use the first child lists of [Active lists §3](ACTIVE_LISTS.md#3-two-lists-from-the-same-observations). We recall the construction to specify exactly which widths it uses. Keep bins combining at least H=c Q^1.9984/V parent sites. Here H tends to infinity by the ordinary width bound V≲Q^1.51952 in [Active lists §1](ACTIVE_LISTS.md#1-two-widths-and-one-adaptive-cutoff), which uses only the first two branching bounds and the second child rank. On smaller bins the low transfer approximation has squared operator norm at most H b Q^(−1.9984). Projecting onto the n₂-dimensional span from §2 bounds the discarded mass by c+o(1).

Since retained bins use active sites, their mean count at uniform x is at most n₁/(m₁ H). By Markov, emptying the lists on a small fraction of inputs gives lists of size at most J≲(U/Q)V Q^(−1.9984). At the second parent choose a fixed input y with little mass on labels above

    p = c' M Q^(−1.4976).

Indeed across all second inputs there are at most m₂/p such sites. Their row span captures O(1/c')+o(1) by (3). Average over inputs and fix y. The constants c small and c' large, and the Markov threshold, can all be chosen independently of Q.

For first child outputs f_i, put Y_i=S f_i(y). For every pair of listed values a at x and a' at x+y list (a,S(a+a')) if its label is light. By linearity and translation invariance the success s in (1) is at least 1/2 for large Q. There are at most N=J² predictions. Crucially, (2), (4) and (5) give

    N p ≲ U² V² M Q^(−2−2·1.9984−1.4976)
        ≲ Q^(3w−2−2·1.9984−1.4976) / (C³ V)
        ≲ Q^.0128.                                                     (6)

On the other hand λ/p ≲ b Q^(.0768)/M ≲ Q^(−.2224) by (2)–(3). The high comparison therefore gives

    tr(TG) ≤ λ/p + tr E = o(Q^(−.0128)).

By (1) and (6), s²=o(1), a contradiction. The exact cancellation at .0128 works because the high comparison has a vanishing coefficient. No bound on the initial axes, early input loss, or individual agreements beyond the prescribed root charge is needed.

## Scope and checks

The [rational and finite checks](../experiments/list_spectrum.py) verify the endpoint arithmetic, the joint counting identity and the spectral inequality on 600 binary families. [Lean](../Neo/ListSpectrum.lean) verifies the finite list and block Cauchy bounds, the square-root budget implication, the endpoint and the strict margins. The full graph argument is a paper proof and depends on the earlier transfer, suffix and orientation results. It has not had independent review. No novelty claim is made.

The exponent remains about .00096128 below the Walsh upper exponent. The orientation result and prediction at x+y extend to [finite abelian groups](TWO_QUERIES.md). The conclusion does not cover arbitrary free Gram-preserving representations or general signed decompositions.
