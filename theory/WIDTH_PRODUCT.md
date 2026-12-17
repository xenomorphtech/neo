# A product block at the actual middle width

The [product averaging example](HAMMING_COMPARISON.md) used n/16 rows. At that width the available column mass in the identity problem is much smaller than A. Here we place the separation at a dyadic width N=64m and give matching bounds on the **entry mass of the approximant itself**.

**Result.** Along an infinite sequence with g≍(log n)^(1/4), there are nonnegative N-by-n column-stochastic matrices V and t≍√(log log n / log n) such that

    inf_{rank H ≤ m} ‖V−H‖∞→₁/n ≍ t,
    min_{rank H ≤ m, ‖V−H‖∞→₁ ≤ Knt} |H|₁/n = exp(Θ_K(1/t))

for each fixed K≥1. Here |·|₁ sums absolute entries. The upper bound uses rank o(m). After multiplying V by a fixed positive multiple of A it fits either middle block budget. Thus even the width and column mass restrictions together allow exponential entry cost. This is a single admissible block. We show below that its row span alone cannot supply the middle of a low-cost identity decomposition.

## Budget calibration

Take r→∞ through integers and put

    d=2^r,    s=⌈(3r+log₂ r)/2⌉,    q=2^s,    n=q^d,
    p=d/q,    N=np,    m=N/64,    t=1/√d.

Then p≍1/√log n since log n=d s log 2 and q≍d^(3/2)√r. Both N and m are powers of two eventually. With the [usual constants](TRACE_FILTER.md#applying-the-inequality) choose

    f=1/(16√m),    g=f√n/C₁,    Z=g n^(3/2),    A=Z/m².

Use aV with a=Z/(8N²)=A/(8·64²). In the matrix problem its budget weight is (N²a/Z)^(1/3)=1/2, so the effective scale is 2N, between m and n/8 eventually. In the dyadic budget N lies between m/4 and n/32 and N²a≤Z. These checks concern block parameters. They do not produce a smooth witness or allocate the remaining blocks. Normalizing error and entry sum by nA instead of na changes only fixed constants.

## A polynomial fit with bounded entry cost

Use the line matrix V of the [product construction](HAMMING_COMPARISON.md#product-construction). Each row sums to b=q/d=1/p. For X=V/√b, M=XᵀX is the average of the coordinate projections. It is a positive contraction with induced 1-norm one. Level j has eigenvalue j/d and relative dimension p_j given by the binomial law with parameters d and 1/q. In particular

    p₁=p(1−1/q)^(d−1) ∼ p,       Σ_{j≥2} p_j ≤ p²/2.

The second inequality follows by counting pairs of constant coordinates. Hence levels j≥2 together have dimension o(m).

Choose the smallest odd integer k≥π/(2t) and c=sin(π/(2k))/t≤1. Define a polynomial h by

    z h(z²) = t sin(k arcsin(cz)).

For odd k the sine on the right is a signed first-kind Chebyshev polynomial at cz. Its absolute coefficient sum is ≤3^k by the Chebyshev recurrence, and removing z preserves that bound. We have h(t²)=1 and √x |h(x)|≤t on [0,1]. Put

    H=V(I−h(M)).

Level zero is killed by V and level one by the interpolation condition. Consequently rank H=o(m). The residual X h(M) has operator norm t. Testing on signs and taking the output 1-norm costs at most √n √N √b t=nt. Finally |H|₁/n≤1+3^k by the induced column norms. This is the matching upper estimate. The polynomial only needs to interpolate one positive level, which is why the change of width matters.

## Lower bounds for arbitrary fits

Here are the changes to the [masked level argument](HAMMING_COMPARISON.md#every-comparably-accurate-low-rank-fit-has-large-entry-mass). Write D=V−H, δ=‖D‖∞→₁/n, B=|D|₁/n and ε=1/64. From the Grothendieck probabilities discard columns of weight above 1/(εn), and rows of weight above 1/(εN) or absolute sum above bB/ε. Denote retained coordinate projections by Q and R. For L=RDQ/√b,

    ‖L‖op ≤ K_G δ/ε,       |LᵀL|₁ ≤ n B²/ε.

Indeed √(Nn b)=n in the probability bound, and the sum of squared retained row masses is at most (bB/ε)nB.

Let P project onto level one and write u=n p₁. Intersect its image with ker(RHQ) to get P' of rank ≥u−m. Row transitivity bounds the lost squared Frobenius energy of XP by 2ε t²u. The column loss ‖X(I−Q)P‖F² is ≤ε t²u since M and P have nonnegative entry products on distances zero and one (q>d), and MP has constant diagonal t²p₁. Hence

    ‖L P'‖F ≥ t√u (√(1−m/u) − √(2ε) − √ε) ≥ t√u/2,

as m/u→1/64. This gives δ≥εt/(2K_G).

For δ≤Kt put a₀=K_G K/ε and C=LᵀL/(a₀t)². This positive contraction has rank ≤N=o(n). Its normalized trace on level zero is o(1) because p₀→1, whereas its normalized trace on level one is at least 1/(4a₀²). Apply the [distance-shell polynomial bound](HAMMING_COMPARISON.md#distance-shells-turn-entry-mass-into-a-degree-bound) with J=1 and truncation error 1/(32a₀²). The shell bound uses only 1/(q−1)+1/4≤1/3. Thus

    1/t ≲_K log(2+|C|₁/n) ≤ log(2+B²/(ε a₀² t²)).

Absorb log(1/t)=o(1/t) and use |H|₁/n≥B−1. This proves the claimed exponential lower bound.

## What the identity equation adds

Let P₀ be the projection onto level zero. Its tensor factors are I−11ᵀ/q. Thus

    tr P₀=n(1−1/q)^d ∼ n,       ‖P₀‖₁→₁=(2−2/q)^d=n^o(1).

Consider any completion

    I=E+F+Y+W,      ‖E‖max≤f,     rank F≤m,     Y P₀=0.

Here Y may combine arbitrary left factors with any rows in the line span. W is all remaining middle work. Let Q₀ be the orthogonal projector onto the row space of FP₀. Then T=P₀−Q₀ is an orthogonal projection with FT=YT=0. We have

    |tr(E T)| ≤ nf ((2−2/q)^d + √m) ≤ n/8

eventually, since f√m=1/16 and log n=d log q. Hence tr(W T)>n/2. In particular

    ‖W P₀‖_* > n/2,

where the star denotes nuclear norm. This excludes every completion confined to the line span, even with arbitrary mixing or a change of basis.

There is a stronger rank consequence when W has the usual middle entry bound ‖W‖max≲A. Then |tr(W P₀)|≤O(nA)(2−2/q)^d=o(n). Thus −tr(W Q₀)>n/3. Since Q₀ has rank ≤m, at least one singular value of W restricted to the product kernel exceeds n/(3m). More generally the sum of its largest floor(m) singular values exceeds n/3 by trace duality. If W P₀ has zero interaction with the tail row space, completion is impossible. This condition leaves open completions by other middle blocks.

## Verification

[Tests](../experiments/width_product.py) cover 121 dyadic scales, polynomial interpolation and three explicit kernels and 32 noncommuting projection tests. [Lean](../Neo/WidthProduct.lean) checks scalar budget, tail, loss and trace estimates. Matrix arguments and limits remain paper proofs. No priority claim is made.

## Extension to noncommuting row projections

The kernel argument gives a power bound for a class of smooth extractions. In the [dyadic split](TRACE_FILTER.md#smooth-witnesses-without-a-logarithmic-transfer-loss), suppose each middle V_i has an orthogonal row-space projector P_i with induced 1-norm ≤1. This includes row spaces spanned by disjoint signed cell indicators of constant magnitude on each cell. If the P_i commute pairwise, then

    g ≳ n^(1/6),       ρ ≲ d₀^(−8/3),

where d₀ is the original smooth witness dimension, n=⌈d₀/2⌉ and Z=C₀/(ρ d₀). More generally, without commutation, let η=max_i Σ_{j<i} ‖P_i P_j−P_j P_i‖op in any ordering. Then

    1 ≲ g³/√n + g⁴ η.                                             (4)

Thus at g=O((log n)^(1/4)) each ordering accumulates at least Ω(1/log n) commutator norm at some step. This is a condition on the right factors across scales. No symmetry of the middle summands is assumed.

**Proof.** In either split use s middle blocks with widths N_i, column bounds a_i and total width ≤n/8. Allow arbitrary orthogonal projections with V_i P_i=V_i and rank ≤N_i. Define

    R=(I−P₁)⋯(I−P_s),     B=∏ ‖I−P_i‖₁→₁.

This is a contraction fixing the common kernel of codimension ≤n/8. Hence tr R≥3n/4 by completing an orthonormal basis of that kernel. Let Q project onto the row space of FR and T=R(I−Q). Then FT=0, tr T≥3n/4−m and |tr(E T)|≤nf(B+√m).

Commuting P_i to the right through the earlier factors of R costs at most η in operator norm by telescoping. The remaining term vanishes against I−P_i. Therefore ‖V_i T‖F≤η ‖V_i‖F≤η √n a_i and |tr(U_i V_i T)|≤n η a_i √N_i. Comparing traces gives

    1/2 ≤ f B + η Σ a_i √N_i.

Here m≤n/256 and f√m=1/16. In both splits Σ a_i √N_i≲g⁴ by the [trace budget](TRACE_FILTER.md#applying-the-inequality). For the dyadic case 2^s≤max(1,n/(4m)) since widths range from m/4 to n/32. With the induced norm hypothesis B≤2^s≲g². This proves (4). For commuting projectors with induced norms ≤L for fixed L≥1, the same proof gives g≳_L n^(1/(2+4 log₂(1+L))).

For an unrestricted matrix decomposition at the logarithmic lower order the number of blocks is not controlled by the dyadic count. With commuting projectors of induced norm ≤1 the finite inequality instead gives s≥(1/2−o(1)) log₂ n. In both versions the induced norm assumption is essential to this estimate.

[Two entries per column](SPARSE_LOCALIZATION.md) gives a stronger bound for two overlapping families without commutation and a bound for commuting groups of such families.
