# Independent scaling with symmetric corrections on groups of rows

**Result.** For the [graph chains](GRAPH_COMPOSITION.md) with independent atom normalization, at arbitrary depth and without a collision hypothesis,

    W ≥ 2^(−100) d^(14/9).

The later [label spectrum corollary](LABEL_SPECTRUM.md) removes the rank requirement below for graph chains. In the standalone proof here each charged width covers the rank of the current Gram matrix. In particular the theorem covers full widths and deletion of all unoccupied coordinates. Even this rank requirement can be dropped once the chain reaches rank ≤ d/16. Thus if the initial graph has at most d/16 rows, one may delete both unoccupied and inactive coordinates throughout. The first correction from the identity still uses width d. The constant is deliberately loose.

This leaves the exponent between 1.555555… and 1.556595837442… for full widths. The [stronger graph induction](GRAPH_COMPOSITION.md) reaches the upper endpoint under an occupancy condition. Here the key property is symmetry of each local correction before summing over inputs and labels. Symmetry only of the final sum would not suffice for this proof.

## A local estimate

At a graph state X write R=LA for the number of pairs g=(l,u), called fibers. A column of X has absolute sum √R. Each Gram difference is the average of R symmetric matrices D_g. For a compression, take the equality matrix of the d outputs at g and subtract the average equality matrix after applying the C compressions there. At termination use just the first equality matrix. Each equality matrix is positive semidefinite with trace d, so ‖D_g‖* ≤ 2d where * denotes the nuclear norm.

Let m_gi be the maximum absolute entry in column i of D_g. By the [independent mass formula](GRAPH_COMPOSITION.md), including the terminal case,

    α = max_i (1/R) Σ_g m_gi.

Let n_g count distinct occupied outputs with a nonzero column in D_g. Equal outputs have identical columns. Thus rank D_g ≤ n_g and N=Σ n_g is the width after deleting all zero atoms from this correction. Any larger charged width works too. In particular if all active sets are empty the difference vanishes.

For b_g = Σ_i m_gi/d and z_g = ‖D_g‖*/d, symmetry gives

    |D_g[i,j]|² ≤ m_gi m_gj,      z_g² ≤ n_g ‖D_g‖F²/d² ≤ n_g b_g².

Multiplying by z_g ≤ 2, then applying Hölder to the average, gives

    (‖XᵀX−YᵀY‖*/d)³ ≤ (average z_g)³ ≤ 2 (N/R) α².             (1)

The cubic power handles concentration. For example, take four measurements with outputs 0,0,1,1 in each of R fibers. Merge the two outputs in one fiber and keep them distinct elsewhere. Then N=2 after pruning, α=1/R and the normalized nuclear norm is 1/R by the two nonzero eigenvalues ±2 of the changing matrix. This local example rules out a uniform bound by a constant times √(N/R) α. It need only satisfy the local hypotheses. No global chain with improved cost follows.

The argument extends to any sequence of unit-column states satisfying (1) with max column absolute sum ≤√R, difference entries bounded by α and difference rank at most N. For instance each D_g may be any symmetric matrix of nuclear norm ≤2d with the same column and rank accounting. No binary arithmetic is needed.

## Keeping track of small ranks

Use W=(Σ (N_j² α_j)^(1/3))³ including the first and terminal blocks. Assume W<2^(−100)d^(14/9). Since the diagonal telescopes, W≥1 and we can take d≥512. Put f=d^(−4/9). Stop at the first state of Gram rank ≤d/16, counting the final zero. Before this stop each charged width is at least d/16, so the Gram matrix A at the stop obeys

    ‖I−A‖max ≤ 256 W/d² ≤ f.

Consequently A is nonzero, tr A=d and ‖A‖F≤2df. The rest of the proof only needs this starting point and (1). In particular, a low-rank initial graph provides it immediately.

Let w_j=(N_j² α_j/W)^(1/3), omitting zero differences. These shares sum to at most one on the remaining segment. Set

    m=2^(−40)/f²,        δ=2^(−18).

Take Q the orthogonal projector onto the span of the ranges of all remaining differences with N_j < w_j m, and P=I−Q. Then rank Q≤m and tr(QA)≤√m ‖A‖F≤2^(−19)d. All these small differences vanish upon compression by P. The same P works across every prefix.

Suppose a nonterminal Gram matrix B=XᵀX satisfies ‖P(B−A)P‖* ≤ δd. Since tr B=tr A=d, we have tr(QB)≤2^(−17)d. For T=A,B the factorization through √T gives

    ‖PTQ‖* ≤ √(tr(PT) tr(QT)).

Thus ‖B−A‖*/d ≤ δ + 2(2^(−17/2)+2^(−19/2)) + 2^(−17)+2^(−19) < 1/64 by the four projection blocks. The [Gram stability lemma](GRAM_STABILITY.md) now forces √R ≥ 1/(8√f), even when the charged width counts only a few active coordinates.

For every remaining difference with N_j ≥ w_j m starting at such a B, write D_j=B−B_next. Equation (1) yields

    (‖P D_j P‖*/d)³ ≤ 128 f N_j α_j²
                      = 128 f W² w_j⁶ / N_j³
                      ≤ (128 f W² / m³) w_j³.

The coefficient is less than 2^(−73) since f⁷ d^(28/9)=1. Cube roots therefore sum to less than δ, including the step that would first leave the projected neighborhood. This is impossible at the zero endpoint where ‖PAP‖* ≥ (1−2^(−19))d. The lower bound follows.

## Limits and checks

The proof gives no bound of this strength for arbitrary independently scaled Gram chains without (1) or an equivalent estimate. If inactive atoms can be removed while the state still has high rank, the initial stopping argument can fail. The [label spectrum argument](LABEL_SPECTRUM.md) supplies a different starting point for graph chains in this case. The unrestricted smooth margin exponent is unchanged.

[Exact and numerical checks](../experiments/fiber_charge.py) cover 350 single fibers, 350 mixtures and three concentrated examples. Rank and nuclear norms use floating point. [Lean](../Neo/FiberCharge.lean) checks the symmetric square sum, interpolation and cost-share algebra. The projection and stability argument remains a paper proof. This is an internal extension of the stability method, with priority unaudited.

The [initial probe theorem](PROBE_BALANCE.md) gives the sharp exponent p under independent scaling for the standard Walsh ordering, even after deleting zero atoms. It only tests distributions before the first compression.
