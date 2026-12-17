# Renewing the output cap after a compression

[Counting heavy sites](HEAVY_SITES.md) extends the following bound to sixteen agreements and gives weaker improvements through 1024.

**Theorem.** Suppose the initial axes both have size q, and at each initial label any two distinct measurement maps agree at at most four inputs, including zero. In the [independently scaled binary graph model](PROBE_BALANCE.md) with the prescribed width-d initial correction and pruning of later zero atoms,

    W ≥ c d^P,          P = 1.55611,

for an absolute c>0. Arbitrary depth, label-dependent compressions and either orientation are allowed. The [Walsh upper exponent](WALSH.md) is 1.556595837442… . The remaining gap in this class is about .000486. No matrix-code completion is assumed.

The [first four-agreement proof](FOUR_AGREEMENT.md) lost a factor at every step by using the initial output cap through all later quotients. We track a second cap on the mass at any one site, expressed in absolute units. An inexpensive compression creates few additional collisions. Removing crowded sites after the compression then recovers a useful absolute cap. The final estimate only needs the collision bound itself.

## 1. Setup and exponents

Use the uniform measurement law. We rule out W≤d^P for sufficiently large d. Let r=(√17−1)/2>1.56155. We use the [label spectrum bound](LABEL_SPECTRUM.md), including its deterministic version on suffixes of a sampled path. The initial correction implies q≥d^(2−P), hence

    W ≤ q^w,       w=3.50563 > P/(2−P).

The cases before the main argument follow [Sections 1–3 of the earlier proof](FOUR_AGREEMENT.md). For d≤256q² the spectral bound gives Ω(d^r). Otherwise in either orientation define g(0)=0 and for nonzero probes x let

    p_x = Σ_y P_x(y)²,          g(x)=q p_x−1,

where P_x is the output law. Adjoint conditioning gives Σ_{x≠0} p_x<1.51 and mean total variation from uniform below .37 for large q. If d<q^2.24 then W≤q^3.486. Use the earlier variation test with cost √q at each of the first three drops. The three widths are at least q², q^(1+2t₀), q^(4t₀) respectively for t₀=.513, forcing proxy masses below q^(−t₀). The test increases are o(1), and at the fourth step 10t₀−3.486>1 excludes any drop or termination. Thus assume d≥q^2.24.

In the main argument set

    σ=.01132,    s=q^σ,    t=.49435,    u=.449,    v=.2676,    f=.349.

We use the following strict inequalities.

    4−w>t,                    2t+σ>1,
    2(2t+1−σ)−w>u,           4(t+u)−w>v,
    2(t+2u+2v)−w>f,          2(t+u+v+f)+rv>w.                     (1)

## 2. A stronger second moment for the probe degrees

For distinct nonzero probes x,y, every atom of the joint evaluation law has mass ≤q/d. Extend x,y to an independent triple. Its evaluations identify the index by four agreements. The one-probe maximum atom is likewise ≤M=q²/d. Write D=Σ_{x≠0} p_x² and let I be a uniform index. The variable

    Y = Σ_{x≠0} p_x P_x(F_I x)

has mean D. In its second moment, the diagonal contributions are bounded by Σ p_x² M². For the off-diagonal terms the expectation of P_x(F_I x)P_y(F_I y) is at most q/d by the joint atom bound, summing against two probability laws. Consequently

    D² ≤ E Y² ≤ M² D + (q/d)(Σ p_x)²,
    D ≤ M² + √(q/d) Σ p_x = O(q^−.48).

It follows that the normalized Fourier absolute sum of g is at most

    √(Σ_x g(x)²) ≤ q√D = O(q^.76).                               (2)

This is the estimate needed to keep control of the opposite probes after the first drop.

## 3. What is charged to a history

Sample an initial label and successive children uniformly. At a label let L be the label count, C its number of children and a₀ the mean over inputs and measurements of the largest fraction of children merging the measurement output with any one distinct occupied partner. The label mean of a₀ is at most the actual mass α. We assign width H and mass h on charged steps only. At live termination use h=1. The first drop uses [the mean variation rule](FOUR_AGREEMENT.md), with H=Lq² and h starting at max(1/C,1/new size). For any fixed test on the restricted axis add its positive increase of mean divided by the square root of its sum of squares, omitting zero tests. The same rule applies on later drops of the first restricted axis when the opposite inputs have mean variation ≤.45. It gives conditional expected h=O(a₀) and expected H=O(N) after averaging labels, with N the actual width.

Call the first restricted axis B and the opposite axis A. Their current sizes are b and a. After the first drop track, for each surviving B probe, a subset of the measurement indices with their original weights 1/d. The mean discarded mass over B is called the deficit. These weights are used with B as input even when the current graph is displayed transposed. Maintain the following bounds on the retained mass per current output site at every B probe:

    cap ≤ s/a,          cap ≤ q^(−z).

The first follows from the initial choice and equal quotient fibers. The second starts with z=1−σ and will be renewed. Use

    T = max(q^z, a/s).

As long as the deficit is ≤1/8, a≥(7/8)T. Also maintain an exceptional set Z_A fixed just after the first drop, with current density ≤1/4. Each other A probe has variation ≤1/8 on the effective output, so the mean is ≤3/8. Stop at a failed condition, including the crossing step, or immediately after four charged drops. We show below that neither condition fails before the fourth charged drop on the selected history.

### Restricting B

Charge every drop with H=Lab. Use the mean variation rule, testing the per-probe discarded mass function on B, with divisor √b. Its values lie in [0,1]. The retained subsets just restrict, since their outputs are viewed on A. Thus the deficit increases by at most √b h. The new B size and C are both at least 1/h.

### Restricting A

For a child call a retained measurement touched if its current output merges with another distinct occupied output at the same B probe. Use all occupied partners. Put δ=(log₂ q)⁻². If the average retained weight touched is less than δ, delete those touched measurements at each probe and charge nothing. Surviving classes cannot merge with one another, so the absolute cap persists. Across the whole history there are at most log₂ q strict A drops. All these deletions together contribute at most δ log₂ q to the sum of the individual deficit increases.

Otherwise charge the drop with H=LbT. At a label admitting any such child, at least δ bT sites are active by the cap and a₀≥δ/C. Here individual sites count in the effective input picture, which only undercounts if the actual graph has repeated input fibers. Set

    h = 1/C + J + (mean_new 1_{Z_A} − 2s mean_old 1_{Z_A})₊/(s M_A),
    M_A = min(√|Z_A|, √a).

Here J is the increase of the retained collision sum under this child, averaged over B probes, before new deletions. Its conditional expectation over all children is at most a₀. Indeed for an output y with retained weight p_y the increase counts its ordered collisions with distinct retained outputs. Averaging over children bounds this contribution by p_y times the maximum partner probability, since the retained partner weights sum to at most one. The test term has conditional expectation ≤16a₀ by [smoothed restriction](PROBE_REACH.md), since at least a quarter of B probes have retained mass ≥1/2 with cap s/a. We obtain conditional expected h=O(a₀/δ).

The new average retained collision is at most q^(−z)+h. To set a new exponent z′, delete every retained output class with mass above q^(−z′). The additional deficit is bounded by

    q^z′ (q^(−z)+h).                                               (3)

This uses only that mass above a threshold is bounded by the sum of squares divided by that threshold. We renew to z′=u at charged step two and z′=v at charged step three if these steps restrict A. No renewal is needed at step four. A B drop never changes z.

Between charged steps only A can shrink. Across such a run its size decreases by a factor at most 2s, provided the retained mass at the end is at least half. Indeed untouched sites have the starting cap s/a and at most the final number of sites remain. The bound also applies through a possible first crossing of the density condition. The deficit cannot jump from ≤1/8 to ≥1/2 in one uncharged step for large q. Thus a run can amplify the density on A by at most 2s.

### Selecting one history

Use H=LbT at live termination after the first drop. With B as input this is supported up to a constant by the retained mass. In the reverse orientation use the mean variation bound and a≥(7/8)T. For termination before the first drop use H=Lq². Non-drops preserve all effective tests and contribute zero. Apply the [history averaging argument](FOUR_AGREEMENT.md) with proxies scaled by δ in both coordinates. At each layer E(δH)=O(N) and E(δh)=O(α), including labels stopped earlier with proxies zero. Simultaneously include the full spectral path cost V. Hölder and averaging give one history with

    H²h ≤ q^(w+o(1)) at every charged step,      V=O(q^w).          (4)

In particular every suffix starting with label count L and one-label Gram G has V≥2⁻¹⁶ L² m(G)^r where m is the rank threshold for capturing a quarter of the trace. All retained sets and tests above are defined from the past before choosing the next child, except for the deletions and J which are evaluated on the selected child.

## 4. Initialization on the selected path

At step one test g and the indicator of the set consisting of zero and probes with g>s/log₂ q. Their divisors can be taken as O(q^.76) by (2) and O(√(q log q/s)) by the initial sum bound. Equation (4) gives h=o(q^−t), excluding termination and forcing both C and the first surviving size b₁ above q^t. The exceptional fraction on B is o(1) by 2t+σ>1. The mean g there is O(1+q^(.76−t)). Discard all exceptional probes' weights and at all other probes delete sites with mass above s/q. Their lost mass per probe is at most (1+s/log₂ q)/s=o(1). This initializes both caps with deficit o(1).

For the spectral cutoff, omit just the exceptional probes from the one-label Gram, without renormalizing. The omitted positive part has trace o(d). As in the [trimmed Gram estimate](FOUR_AGREEMENT.md), each distinct pair contributes at most three nonzero agreements and the remaining Gram has squared Frobenius norm divided by d² at most

    1/d + 3(1+s/log₂ q)/(b₁ q).

Thus m(G)≥c b₁ q/s. If b₁≥q^.63, the suffix bound contradicts 2t+1.56155(1.63−σ)>w. Write b₁=q^(t+β) with β≥0 and t+β<.63.

The sum of joint energies R over nonzero B and nonzero A probes is therefore O(q^(.76+β)) by the mean g estimate. Let Z_A consist of zero and the A probes whose sum over these B probes exceeds 1/16. Its size is O(q^(.76+β))≤q^.90 for large q. Other probes have variation ≤1/8 by Parseval, a property that persists on every further restriction of B. This verifies the initial density condition.

## 5. The remaining charges

The following induction uses (4) and (1). At any live step H is at least a constant times LbT, even on a B drop.

* At step two this gives H≳q^(2t+β+1−σ), so h=o(q^(−u−2β)). Termination is impossible and C>q^u. If A drops, (3) with z′=u loses o(1). Its density error beyond the factor 2s is at most O(q^(.38+β/2+σ−u−2β)). If B drops, its new size exceeds q^u and the deficit increase is at most q^(.63/2−u).
* At step three L≥q^(t+u). The sizes b and T in increasing order dominate q^u and q^t. Set R₃=bT/q^(t+u)≥1. Then h=o(q^−v R₃⁻²) and C>q^v. A B drop leaves size above q^v and increases the deficit by at most q^(t/2−v), since b≤q^t R₃. On an A drop, (3) with z′=v loses o(1). Its density error is at most q^((u+σ)/2+σ−v) if b≥q^t, since a≤sT≤s q^u R₃. If b<q^t, step two restricted B, T≥q^(1−σ) and R₃≥q^(1−σ−t). Even the bound M_A≤√q then gives error at most q^(.5+σ−v−2(1−σ−t)).
* These bounds justify continuing through the intervening small drops. The deficit remains o(1) by addition. The initial A density ≤q^−.10 is amplified at most five times by 2s (three runs and two charged steps). The step-two error has at most three later factors and the step-three error at most one. The strict inequalities 5σ<.10, .38+4σ<u and (u+σ)/2+2σ<v make the resulting densities o(1).
* Before step four L≥q^(t+u+v) and the sorted b,T dominate q^v,q^u. Hence h=o(q^−f), excluding termination and forcing C>q^f. If B drops, the deficit increases by at most q^(.63/2−f)=o(1). If A drops, keep its weights without any further deletion. In both cases the average retained collision on the resulting B probes is O(q^−v), by the unchanged cap on a B drop or the increment bound on an A drop. No post-step density test is needed.

### The final spectral estimate

In the orientation with the surviving B probes as input, let X be the normalized one-label graph with Gram G and let Y be obtained by zeroing discarded entries. Its squared Frobenius distance from X is o(d), by the deficit. Entries of YᵀY lie in [0,1] and their mean equals the average retained collision. Hence

    ‖YᵀY‖F²/d² ≤ O(q^−v).

For a rank-j orthogonal projector D on measurement coordinates,

    ‖XD‖F ≤ ‖YD‖F + ‖X−Y‖F,         ‖YD‖F² ≤ √j ‖YᵀY‖F.

For j≤c q^v with c small, the captured trace is less than d/4. This argument allows individual entries to be removed, since no positivity of G−YᵀY is needed. Thus m(G)≥c q^v, and the suffix bound now gives V≳q^(2(t+u+v+f)+rv), contradicting (1) and (4). A finite path has no way to terminate. This proves the theorem.

## Verification and scope

[Exact checks](../experiments/renewal.py) cover all eight choices of the last three axes, the exponent margins, two-input counts, second moments and 200 weighted compression families. [Lean](../Neo/Renewal.lean) verifies five component inequalities. The graph theorem is a paper proof. It does not establish the Walsh exponent under four agreements or improve the unrestricted smooth-margin bound. No priority claim is made.
