# A sharp bound from the initial measurements in both directions

**Theorem.** Take the [binary graph chains](GRAPH_COMPOSITION.md) with d≥16. Suppose there is a single probability distribution π on the measurement indices such that for every initial label l,

* at every nonzero input u, the distribution of f_li(u) for i drawn from π is within ε of uniform on the output space in total variation,
* at every nonzero dual input z, the distribution of f_liᵀ(z) is within ε of uniform on the dual of the input space.

For ε≤1/8, even with independent atom normalization and removal of every zero atom, the cost satisfies

    W > d^p,        p = 1.556595837442… .

More generally for ε<1/2 the lower bound is

    W > min(1, (4(1−2ε)/3)³) d^p.

Use the prescribed corrections and the initial width d. Each later width need only count coordinates where both factors are nonzero. The conclusion allows arbitrary label-dependent linear compressions, any common schedule of side choices, and arbitrary depth. No subsequent collision or rank hypothesis is needed. It does not cover changing the factorization of a correction or merging duplicate atoms.

## Application to the Walsh construction

Take the [initial triples](WALSH.md) over the field of size q, using at least one complete set of q triples with fixed b,c and varying a. Use π uniform on this set alone. For nonzero u, the map a ↦ au+bu²+cu⁴ is bijective. For nonzero z, two distinct a's give distinct transposed outputs because the difference of the two multiplication maps is invertible and so is its transpose. Thus ε=0 in any binary bases.

The ordering in [the existing examples](../experiments/walsh_graph.py) includes such a set. Taking complete sets first is also possible at every sufficiently large d in the asymptotic construction. Together with its upper bound this proves sharp order Θ(d^p) for this class. Arbitrary subsets of triples need not include a complete set. The proof uses even a small balanced subset because the charge takes a maximum over measurements.

## The two effective sizes along a label history

At a current label write the maps as S F_i T where F_i is the original map or its transpose. Initially S,T are identities. A compression P replaces S by PS. Transposition replaces the triple by Tᵀ,F_iᵀ,Sᵀ. Track a=|im T| and v=|im S|. The transpose swaps these cardinalities. The output of a compression has effective size b=|im PS|≤v, possibly much smaller than the ambient output size. Call b<v a drop.

For a uniform input u, Tu is nonzero with probability 1−1/a. For every such input the distribution of the current outputs is within ε of uniform on im S. Indeed total variation contracts under S, and equal fiber sizes send uniform measure to uniform measure on the image. This explains why the condition is needed only at the start and why both orientations matter.

Follow a uniform random initial label and choose one of C children uniformly at each compression. Thus at each layer the label is uniform among the L current labels. Stop tracking a path immediately after a drop to size one. Up to that time both sizes are at least two, assuming both initial sizes are at least two as justified below.

## Local accounting at a live label

Write γ=(1−2ε)/2. On any input with Tu nonzero, let D be the occupied set, including all measurements, and t=|D|/v≥1−ε. Let c(y,y′) be the fraction of children merging those outputs, set to zero on the diagonal. Define

    M(y) = max_{y′ in D} c(y,y′).

The actual mass α is the maximum over measurements of the average M across all labels and inputs. Thus it dominates the same average using π. An occupied coordinate contributes to the pruned width precisely when M(y)>0.

For any child causing a drop, its fibers within im S all have size v/b≥2. Each occupied point alone in its fiber can be matched with a distinct missing point. At least (1−2ε)v points are therefore active. The π-probability of an isolated point is at most 2ε, since at most εv such points exist. Hence the mean of M under π is at least (1−2ε)/C whenever any child drops.

A second estimate charges the size b of the sampled child. For a fixed child average its off-diagonal collision indicator over a uniform partner in D, obtaining a function g(y) on im S. Its uniform mean is h=1/b−1/v, and it is bounded by h/t since at most v/b−1 partners qualify. By total variation its π-output mean is at least

    h(1−ε/t) ≥ (1−2ε)h.

Averaging over children gives a lower bound on the mean of M, since the partner is chosen independently of the child. For a drop h≥1/(2b). Including the probability of Tu nonzero, at least 1/2, the mean charge at this label is therefore at least both

    γ 1{some child drops}/C,       (γ/2) E_child[1{drop}/b].

## From pruned widths to one path

For each sampled drop assign proxy width H=L a v and proxy mass s=max(1/C,1/b). At a live terminal state assign H=L a v and s=1. Set both quantities to zero at all other steps, including after stopping. At each layer with actual pruned width N and mass α,

    E H ≤ N/γ,        E s ≤ 3α/γ.

For the width, each live label admitting a drop has at least γ a v active coordinates by the input fraction and the active count above. At termination every occupied coordinate is active. Uniform sampling cancels L. For the mass, bound the maximum by the sum and use the two estimates. These arguments allow different children to lose different amounts of rank.

Hölder now gives

    E Σ (H² s)^(1/3) ≤ (3^(1/3)/γ) Σ (N² α)^(1/3),

where the sums exclude the initial identity correction. Thus at least one path has this bound. Taking the expectation of cube roots is essential here because the active labels may be rare.

## Deterministic budget on that path

Put K=max(1,3/(8γ)), and suppose K³ W ≤ d^p. Let μ be the initial maximum off-diagonal overlap and r=(d²μ/d^p)^(1/3). Then 0<r<1. By the [initial counting bounds](GRAPH_COMPOSITION.md), the starting sizes obey

    A ≥ d^x/r³,     V ≥ d^x/(r³+1/4),       x=2−p,

since d^(x−1)≤1/4 for d≥16. In particular both are at least two (x>0.4), as required. Because 3^(1/3)/γ ≤ 4K, the selected path satisfies

    Σ (H² s)^(1/3) ≤ 4K (1/K−r) d^(p/3) ≤ 4(1−r) d^(p/3).

Index only the drops and the live terminal block, if reached. Between them effective cardinalities can only swap and L cannot decrease. Recall the [Walsh recurrence](WALSH.md)

    t₋₁=t₀=x,     t_j=(5−R)t_{j−1}+(2/R)t_{j−2},
    n_j=Σ_{1≤i<j} t_i + t_{j−1} + t_{j−2},     2n_j=p+t_j,

where R³−5R²+2=0 and 4.9<R<5. The t's are positive and nonincreasing.

At the first indexed step H≥AV, so

    s ≤ 64 r⁶ (1−r)³ (r³+1/4)² d^(−t₁) ≤ d^(−t₁)/8.

For the scalar bound use (a+b)²≤2a²+2b² and the maxima of r⁴(1−r) and r²(1−r) on [0,1], namely 256/3125 and 4/27. The step can neither terminate nor drop to one. It forces C,b≥8d^t₁.

At step two the survivor has size at least (4/5)d^x and the new side at least 8d^t₁. Hence H≥8d^n₂. The budget implies s≤d^(−t₂)<1, forcing C,b≥d^t₂. Both old sides before this drop were at least d^t₁ since (4/5)d^(x−t₁)≥1 for d≥16 (x−t₁>0.2).

From step three onward, before step j the label count is at least 8 d^(Σ_{1≤i<j}t_i) and the sorted sizes are at least d^t_{j−1}, d^t_{j−2}. Thus H≥8d^n_j, forcing s≤d^(−t_j)<1 and C,b≥d^t_j. Either surviving side preserves the induction. No path satisfying this budget can end, contradicting finiteness. This proves the theorem.

## Exceptional probes

Fix an integer M≥1 with M≤d^(1−x)/4. Call a nonzero probe good if it passes the TV test for π. It suffices that for each initial label and orientation, **at least half the elements of every binary subspace of size greater than M are good**, counting zero in the denominator. Then

    W > d^p / (M K³).

Indeed assume the reverse, set r=(M d²μ/d^p)^(1/3), and use the initial bounds with numerators multiplied by M, since M d^(x−1)≤1/4. Both sizes start above M. Track paths until either a drop to b≤M or termination. The good-input fraction is still at least half because Tu is uniform on a subspace larger than M. The selected path budget gains the factor M^(−1/3), so each displayed upper bound for s gains a factor 1/M. Thus a drop to b≤M is impossible and the same induction applies. In particular a bounded number of exceptional probes costs only a constant factor.

**Example outside the original hypothesis.** For q≥8 take a binary hyperplane J in the field and use all q²/2 maps

    u ↦ w u + b(u²+u),       w in J, b arbitrary.

One may add any distinct Walsh triples satisfying f(1) in J, up to q³/2 measurements. Every weighting fails the original test at 1 since the support lies in J. Give uniform weight to the displayed maps. At u outside {0,1}, varying b gives a uniform output. For a nonzero dual probe z the b-term gives a uniform vector in the annihilator of 1. Indeed b ↦ multiplication-by-b transposed against z is bijective, and the adjoint of u ↦ u²+u has image that annihilator. Varying w fills both cosets equally unless z annihilates J. Thus in either orientation there is at most one exceptional nonzero probe. Every subspace of size at least four passes the half-good test. For d≥64 this gives W>d^p/2 with M=2. At q from the Walsh schedule, q²/2≤d≤q³/2 for all sufficiently large d, so this is also an asymptotic family.

## What remains

The [unconditional bound](FIBER_CHARGE.md) for full widths remains 14/9 in the exponent. A cheaper finite graph design at d≥16 must exclude **every** common weighting π with the stated 1/8 property. For a given family this is a linear feasibility problem using auxiliary variables for absolute deviations. The theorem imposes no bound on unrestricted decompositions.

[Exact checks](../experiments/probe_balance.py) cover 448 local cases and two four-stage examples with 81 histories each, tracking effective dimensions, charges and active widths. They also enumerate the exceptional probes in both orientations at q=8 and 16. [Lean](../Neo/ProbeBalance.lean) checks total variation transfer, active counting algebra and the initial budget polynomial. The path theorem is a paper proof. Priority has not been assessed.

[Tracking changes in exceptional density](PROBE_DRIFT.md) extends the sharp exponent to exceptional hyperplanes and gives a quantitative bound for arbitrary subsets of Walsh triples in a specified size range.
