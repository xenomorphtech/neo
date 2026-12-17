# A power gain for independently scaled graph chains

In the [independent graph model](PROBE_BALANCE.md), with prescribed width-d initial correction and optional removal of subsequent zero atoms, arbitrary initial maps, axis sizes, label counts and finite depths, we obtain the following lower bound.

**Theorem.**

    W ≳ d^(388889/250000) = d^1.555556.

This raises the [general exponent](LABEL_SPECTRUM.md#corollary-for-arbitrary-linear-initial-maps-with-zero-atoms-removed) by 1/2250000. The [two-transfer endpoint](TRANSFER_FRONTIER.md) raises the exponent to 1.555588145596945… using the same local estimates. The argument uses neither bounded mean collision nor a second moment hypothesis on each label. It does not give a power gain over q^(7/2) for fixed q under bounded mean alone, where the initial correction can be negligible.

Only these features of the graph model enter the proof.

* Each label has a graph representation with uniform inputs, one output per measurement per input. A free change of representation preserves its individual Gram. Each charged child groups the occupied outputs separately at each input. Branching is uniform, so a uniform path has uniform label marginals.
* Width counts at least the active sites, summed over labels. A site is an occupied input-output pair that can merge with another occupied site at the same input in some child. At termination count every occupied site. Actual mass dominates the label average of the mean maximum partner charge defined below.
* The prescribed initial charge pays d²μ where μ is the largest off-diagonal entry of the averaged initial Gram with diagonal one.

Thus the estimate also applies to arbitrary partitions satisfying these rules and the same width and mass accounting. In particular it need not count all occupied coordinates of an intermediate label. It makes no claim for arbitrary signed decompositions, unrestricted changes of factorization or a free change preserving only the average Gram.

## 1. Main device

Normalize every individual graph X to squared Frobenius norm one. With m inputs it has an entry 1/√(dm) at each measurement's chosen output at each input. Its Gram G=XᵀX has trace one. Write ⪯ for positive semidefinite order. We propagate bounds of the form

    G ⪯ A+D,              A,D ⪰ 0,          tr D ≤ ε.

The small error D cannot simply be multiplied by the maximum number of merged sites. First replace X by XT with

    ‖T‖op≤1,        Tᵀ G T ⪯ A,         η=‖X(I−T)‖F² ≤ ε.             (1)

Indeed set T=(A+D)^(−1/2) A^(1/2), using the inverse on the support. The first bound follows from TTᵀ⪯I, and the second by domination. The error is at most ‖(A+D)^(1/2)−A^(1/2)‖F²≤tr D by the [trace square-root inequality](GRAM_STABILITY.md#stability-lemma). This construction works in any graph representation of G.

### Transfer through one child

Write n for the number of active sites. At a particular input, let p_y be the probability of output y under a uniform measurement, and a_y the maximum over different occupied partners of the fraction of children merging that partner with y (zero for an empty maximum). Let a be the mean over inputs of Σ_y p_y a_y. Fix 0<τ<1 and an integer K≥1 at the parent. Delete sites with a_y>a/τ, losing at most τ average mass. In the sampled child delete also every bin containing more than K occupied parent sites. Write B for the additional mass lost from the remaining sites. Then

    E_child B ≤ a n/(τ m K).                                          (2)

Indeed at an input with n_u active sites a remaining measurement has expected number of other merged sites at most n_u a/τ. An oversized bin requires at least K partners. Average over measurements and inputs.

Let Y be the child graph, and Z its version after these deletions, keeping the original normalization. Then ‖Y−Z‖F²≤τ+B and (ZT)ᵀZT⪯K A by row Cauchy, since disjoint groups of at most K rows are added. Put E=I−T. The diagonal terms in ‖ZE‖F² contribute at most η. Let U be the sum of absolute off-diagonal terms, counting both orders. We claim

    E_child U ≤ (2a/τ) √(η n/m).                                     (3)

At one input let v_y be the unit indicator of class y, so the corresponding graph row is √(p_y/m) v_yᵀ. On active classes write M_yz=v_yᵀ EEᵀ v_z. Then 0⪯M⪯4I by orthonormality, so Σ_z M_yz²≤4M_yy. At this input Cauchy gives

    Σ_{y,z active} √(p_y p_z) |M_yz|
       ≤ √[(Σ_y p_y Σ_z M_yz²)(Σ_{y,z active} p_z)]
       ≤ 2√(η_u n_u),

where η_u sums p_y v_yᵀ EEᵀv_y over all occupied classes, with mean η. Each surviving off-diagonal pair merges with probability at most a/τ. Deletion can only remove terms in the absolute sum. Average over inputs and apply Cauchy again. This proves (3) even when a is concentrated on a few inputs.

Consequently each test (A,D,τ,K) contributes two nonnegative proxies

    B τ m K/n,          U τ/(2√(η n/m)),

taken as zero when the denominator vanishes (then the corresponding loss is zero). Each has conditional mean ≤a. If h bounds both proxies, the child Gram obeys

    YᵀY ⪯ 2K A + D',        tr D' ≤ 4(τ + h n/(τ m K) + η + 2h√(η n/m)/τ).   (4)

Indeed take D'=2(Y−ZT)ᵀ(Y−ZT) and split Y−ZT=(Y−Z)+ZE. In particular η itself incurs no random multiplier. This is why (3) estimates only the off-diagonal terms.

## 2. Normalized budget

Put Q=d^(4/9), w=3.500001 and r=1.561. Suppose W≤Q^w along an unbounded sequence. Then μ≤f=Q^(−.999999). Write L₀=b. For each initial label write G₀ for its trace-one Gram. Off-diagonal entries are ≤bf/d by nonnegativity and the prescribed charge. Averaged over roots the squared Frobenius norm is ≤1/d+bf², by bounding one factor off the diagonal by bf/d and averaging the other. At least half the roots satisfy

    tr G₀² ≤ 4b Q^(−2+.000002).                                      (5)

At a parent with L labels include a and the proxies of §1 in h, summing the proxies for all tests. At termination set h=1. The tests are specified below and their number is bounded. They can all be defined at each parent using the initial label, current Gram and current graph alone. In particular for a reference A always use D=(G−A)₊, the positive spectral part, whose trace is bounded by that of any positive error witnessing the domination. No test depends on the future or on the sampled path budget.

Select a path from the roots satisfying (5), with

    Σ_j ((L_j n_j)² h_j)^(1/3) ≲ Q^(w/3),         V ≲ Q^w.              (6)

Here V is the entire [label spectrum path cost](LABEL_SPECTRUM.md#the-cost-of-one-sampled-transition). Indeed E L_j n_j≤N_j by uniform label marginals, and E h_j≲α_j by (2)–(3). Apply Hölder at each layer, adding the spectral cube root before selection. The restriction to at least half the roots costs a constant. The spectral proof uses just partition mergers and individual Gram preservation. It gives at every state

    L² M^r ≲ Q^w,                                                      (7)

where M is the largest integer rank at which all projectors capture at most 1/4 of the current trace, or one if none exists. We decreased the spectral exponent from (√17−1)/2. In particular b≲Q^(w/2), and (5) and projector Cauchy give M≳Q^(2−.000002)/b at the root. By (7), b≤Q^.9 eventually, since r·1.99999+.9(2−r)>w.

Assign weights ω_j proportional to the summands in (6), summing to one. Zero weights can be ignored since then no merger occurs. Suppressing j gives

    (L n)² h ≲ ω³ Q^w.                                               (8)

These weights are used only to analyze the selected history. Its depth is unrestricted.

## 3. Two input-size estimates

Suppose G⪯K₀G₀+D with tr D=o(1). If a rank-k projector captures at least 1/4 of G and kK₀=o(d), any current representation has

    m ≳ 1/(K₀ b f).                                                   (9)

Use (1) to get Z=XT within o(1) of X in Frobenius norm and ZᵀZ⪯K₀G₀. The leading k singular values of Z have sum of squares at least 1/4−o(1) by applying the given projector. Take the rank-k singular truncation Z_k, which satisfies Z_kᵀZ_k⪯ZᵀZ. Thus ⟨Z_k,X⟩≥1/4−o(1).

For each row of Z_k let p be the corresponding diagonal of its column-space projector, summing to at most k over rows. On columns S where that row has squared entries ≥2K₀bf/d, the restricted squared norm is at most p K₀(1+bf|S|)/d by (5)'s entry bounds and projection of the row coordinate. Hence it is at most 2pK₀/d, as in [Gram stability](GRAM_STABILITY.md#stability-lemma). All such entries contribute o(1) to the inner product by Cauchy. The others contribute at most √(2K₀bf/d) times the entrywise absolute sum √(dm) of X. This proves (9).

We use (9) twice. At the first parent L≥b, so a projector of rank ⌈Q^2.245/b⌉ captures at least a quarter by (7) since 2.245r>w and b^(2−r)≥1. At the second parent L≥b Q^.49998, and rank ⌈Q^1.65/b⌉ suffices since 2(.49998)+1.65r>w. Both ranks are within d for large Q. We will have K₀=1 and K₀=O(Q^.50008) respectively, so kK₀=o(d) in each case.

## 4. Locating the two children

Call a step large if its branching count C≥Q^.21, and include termination as large. Use the first two large steps. Here is the full ledger, with decimals exact.

| Stage | lower exponent l for L/b | small-width cutoff j | principal width exponent z | touched exponent t | required gain g in C |
|---|---:|---:|---:|---:|---:|
| first | 0 | 1.96 | 1.999995 | .000005 | .49998 |
| second | .49998 | 1.46 | 1.49970 | .00003 | .49930 |

At entry to stage one the Gram is G₀. The first large step will produce a Gram G₁ with the two bounds

    G₁ ⪯ O(Q^.50008) A₁ + D₁,     tr D₁=O(Q^(−.00003)),
    G₁ ⪯ O(Q^.509)   A₂ + D₂,     tr D₂=O(Q^(−.004)),                 (10)

where A₁,A₂ retain the part of G₀ with eigenvalues ≤ b Q^(−2+λ) for λ=.0002,.020 respectively. Thus A_i⪯G₀. We prove the stage argument assuming (10) only when entering stage two, and derive (10) in §5 at the first step.

### Before a large step

Within either stage let G_* be its entry Gram. Until the next large step, transitions with n<ω Q^j/b change the Gram by total rank ≤Q^j/b, since each difference has rank ≤n. For the others, (8) gives h≲ω Q^(w−2(l+j)). Their nuclear changes sum to O(Q^(w−2(l+j)+.21))=o(Q^(−.02)), by the touched bound 2Ca≤2Ch for a single child. The two rank and nuclear estimates are those of [Label spectrum](LABEL_SPECTRUM.md#the-cost-of-one-sampled-transition), divided by d for trace-one Grams.

In more detail write the net change as R+S, where R is the sum of the low-rank changes, S the rest. Both are traceless. The negative spectral projector of R has rank ≤Q^j/b. Positivity of the current Gram gives tr R₋≤Φ(G_*,⌊Q^j/b⌋)+‖S‖*, where Φ is the maximum trace captured at the indicated rank. Therefore

    ‖G−G_*‖* ≤ 2Φ(G_*,⌊Q^j/b⌋)+3‖S‖*.

In stage one (5) bounds Φ by O(Q^(−.019999)). In stage two use the second line of (10), giving O(Q^(1.46+.509+.020−2)+Q^(−.004))=O(Q^(−.004)). This controls every intervening state up to the parent of the large step.

### At a large step

We claim n≥ω Q^z/b and the touched fraction is at least ω Q^(−t) on a nonterminal large step. The parent has Φ(G,⌊2Q^z/b⌋)=o(1). Indeed use the preceding nuclear estimate and either (5), with z−2+.000002<0, or the first line of (10), with z+.50008+.0002−2<0. If n were smaller, a rank ≤⌊Q^z/b⌋ projector on the child could be enlarged by the range of the traceless difference, capturing at most that o(1) by positivity of the child. If the touched fraction were smaller, the difference would have nuclear norm ≤2ω Q^(−t) and the same conclusion holds. Either would contradict (7) at the child because

    2(l+.21)+rz > w.

At termination the width lower bound follows directly from the parent rank. But (8) would give h≲ω Q^(w−2(l+z))=o(1), impossible for h=1. Thus the step is a merger. Since its touched fraction is at most Ch, it follows that C≳Q^(2(l+z)−w−t)>Q^g eventually. This establishes the next label lower bound. The argument also shows that a large step must be encountered, since every finite history ends in termination.

## 5. Transferring the bounds

At each of the two parents the preceding nuclear estimates and (9) imply m≥Q^i/b eventually, with i=.999998 and .49990 respectively. Write a₀=w−2(l+z). Since (8) bounds h by a constant times n⁻² at fixed ω,L, the lower width bound gives

    h n/m ≲ Q^(a₀+z−i),            h √(n/m) ≲ Q^(a₀+(z−i)/2).

Here we dropped positive powers of ω≤1. Apply (4) with τ=Q^(−p), K=⌈Q^k⌉. The following three tests are defined at every parent. In the last one K₂=⌈Q^.509⌉. Its reference is fixed even before reaching the second stage.

| Stage using test | Reference A | upper bound on η | p | k |
|---|---|---|---:|---:|
| first | A₁ | Q^(−.00019) | .00003 | .50008 |
| first | A₂ | Q^(−.0199) | .004 | .509 |
| second | 2K₂ A₂ | Q^(−.0039) | .0002 | .502 |

The first two bounds on η follow from (1), (5) and the stage-one nuclear error, since tr(G₀−A_i)≤4Q^(.000002−λ). The last follows from the second bound of (10) with its explicit coefficient 2K₂ and the stage-two nuclear error. In all three rows with η≤Q^(−e),

    a₀+z−i+2p < k,            a₀+(z−i−e)/2+2p < 0,         p<e.

Hence (4) gives tr D'=O(Q^(−p)). This proves both lines of (10) at the first child and completes the induction. The second child satisfies

    G₂ ⪯ 4⌈Q^.502⌉⌈Q^.509⌉ A₂ + D',          tr D'=o(1).

Since A₂ has operator norm ≤b Q^(−2+.020), the quarter-trace rank M is at least a constant times Q^.969/b, which tends to infinity by the bound on b. Label growth now gives

    2(.49998+.49930)+.969r−w = 349/31250 > 0.

This contradicts (7). Finally Q^w=d^(388889/250000), proving the theorem.

## Verification boundary

[Exact arithmetic and numerical tests](../experiments/active_transfer.py) check the inequalities and 200 random partition families with 2,200 children, including singular references and inactive classes. [Lean](../Neo/ActiveTransfer.lean) checks the active Cauchy estimate, the low-rank perturbation algebra, six transfer margins and the final exponent comparison. The matrix transfer, adaptive path and overall theorem remain paper proofs. No external priority claim is made.
