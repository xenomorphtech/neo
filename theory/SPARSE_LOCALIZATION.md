# Localization of row projections with two entries per column

For a real r-by-n matrix A let P(A) be the orthogonal projector onto its row space. Write |P| for entrywise absolute value and L(P)=‖|P|‖₂→₂. All logarithms are natural.

**Two entries.** If every column of A has at most two nonzero entries, then

    L(P(A)) ≤ 6 log(2r+1).                                        (1)

There is no bound on the ratio of the two magnitudes, no sign condition and no independence assumption. In particular the sum of absolute entries is at most 6n log(2r+1). The logarithmic order is necessary already for ordinary incidence matrices, by the graph lower examples discussed in [Gurel-Gurevich, Nachmias and Sachdeva](https://arxiv.org/pdf/2605.24130).

**Three entries.** Even with r≤n/8 there are examples with three or fewer nonzeros per column and

    1ᵀ |P(A)| 1 / n ≳ √(n/log n).                               (2)

With entries restricted to 0,±1 we obtain Ω(√n/(log n)^(5/2)). In these latter examples the rows split into three families of disjoint signed cell indicators. Thus two such families always have logarithmic localization, whereas three can have polynomial growth.

**Application.** In the [identity split](TRACE_FILTER.md#applying-the-inequality), if the full middle row span is contained in the row span of such a two-entry A with r≤n/8, then

    Z ≳ n²/log n,        ρ ≲ (log d)/d³                          (3)

in the matrix and smooth settings respectively. This covers two overlapping families of disjointly supported rows with arbitrary real weights. It does not require commuting projections. The three-entry examples concern the projection inequality only. They do not construct a smooth design or demonstrate that (3) fails with three families.

## 1. From a signed graph to an ordinary graph

The external input is [Theorem 1.3 of A Tight Bound on Localization of Electrical Flows](https://arxiv.org/pdf/2605.24130). For a weighted graph on v vertices, let D have columns √w(e_u−e_v) for edges of conductance w. The symmetric transfer-current matrix is Dᵀ(DDᵀ)†D=P(D), and L(P(D))≤2 log v. Disconnected components can be handled separately. Parallel edges can be retained or merged by summing conductances. Splitting a merged coordinate uses an isometry with disjoint column supports and entries proportional to the square roots of the conductances, which preserves the absolute operator norm.

Suppose C has columns t(e_u−σe_v), σ=±1, or t e_u with t>0. Use vertices u⁺,u⁻ and one common ground. Lift each pair column to the edges from u⁺ to v^σ and u⁻ to v^(−σ), both of weight t². For singletons both targets are ground. Let J map each edge coordinate to the difference of its two copies divided by √2. The vertex analogue K uses the two copies at a vertex and zero at ground. For the lifted incidence D we have DJ=KC and DᵀK=JCᵀ, simply by subtracting the copies. Consequently the odd part of the lifted row space is J ran(Cᵀ), orthogonal to the even part, and

    P(C)=JᵀP(D)J,     L(P(C))≤2 log(2r+1).

Here |J| is still an isometry. This deals with signs and missing endpoints.

## 2. Unequal magnitudes via a stationary distribution

Ignore zero columns and orient each pair column as a e_u−σ b e_v with a,b>0 by a column sign change. Such changes preserve L. On the row indices form a continuous-time chain with rate a² from u to v and b² in reverse for each pair. Singletons contribute no rates. Each connected component has a positive stationary measure π since every transition has a reverse. Equivalently take a stationary vector of I+εG for the rate generator G and small ε>0, assigning positive mass on each component including isolated vertices.

Multiply row u by √π_u. This leaves its row span unchanged. In the scaled matrix B denote the two magnitudes by x,y, with x at u and y at v. Stationarity says at each vertex

    Σ incident x² = Σ incident y²,

where x always refers locally to the magnitude at that vertex. Replace each pair by three columns of a matrix C,

    √(xy)(e_u−σ e_v),      |x−y| e_u/√2,      |x−y| e_v/√2,

omitting zero columns. Keep each scaled singleton. Off-diagonal entries of BBᵀ and CCᵀ agree termwise. At u the new diagonal contribution is xy+(x−y)²/2=(x²+y²)/2, so stationarity gives **BBᵀ=CCᵀ** after summation.

Also B=CS with disjoint column supports in S. For a pair with x≠y take coefficients

    1,     √2 (x−√(xy))/|x−y|,     −σ √2 (y−√(xy))/|x−y|.

Their squared norm is at most three, since the sum of the two squared differences in the numerators before scaling is (√x−√y)²(x+y)≤(x−y)². Equal pairs and singletons need only coefficient one. Therefore ‖|S|‖₂→₂≤√3. Using both identities,

    P(A) up to column signs = P(B) = Sᵀ Cᵀ(CCᵀ)† C S = Sᵀ P(C) S.

Taking entrywise absolute values and using monotonicity of the operator norm on nonnegative matrices proves (1). The Gram equality matters here since B=CS alone would give no such projection formula.

## 3. A consequence for the identity and for smooth margins

Write I=E+Y+F with Y the full middle sum. Let P=P(A), R=I−P, so YR=0. Suppose rank F≤m≤n/256, ‖E‖max≤f and f√m≤1/16. Project by Q onto the row space of FR. Then Q≤R and T=R−Q kills Y and F on the right. Thus

    n−r−m ≤ tr T = tr(E T) ≤ nf (1+L(P)+√m).

Indeed 1ᵀ|P|1≤n L(P) and the entry sum of |Q| is at most n√m. For r≤n/8 this forces f(1+L(P))≥3/4. Substitute f=C₁Z/n² and (1) to obtain (3), using Z=C₀/(ρd) and n=⌈d/2⌉ in the smooth case.

### Most columns must meet at least three rows

Take any r-by-n A spanning the middle rows, including any larger row space containing them. Restrict to the h columns where A has at most two nonzero entries. Restrict the identity on both axes to these same coordinates. Even the rows of the restricted Y are still spanned by the restricted A. With L₀=6 log(2r+1), the argument in dimension h gives

    h (1 − f(1+L₀) − f√m) ≤ r+m.                               (4)

In fact if the restricted Y differs from such a matrix by a term of nuclear norm τ, the right side increases by at most τ, since the test is a contraction. In particular, at Z=o(n²/log n) and r≤n/8,

    h/n ≤ (1/8 + 1/256)/(15/16 − o(1)) = 11/80 + o(1).

Thus **at least (69/80−o(1))n columns** must meet three or more rows, for every choice of at most n/8 spanning rows. This is invariant under invertible row operations. The same bound survives nuclear error o(n). For example if all columns have at most two entries, any attempted approximation of the middle sum through those rows has nuclear error at least (207/256−o(1))n under the same budget hypothesis.

A related consequence allows commuting groups. If the middle is covered by h such row spaces of total generating row count ≤n/8, whose joint projectors P_i commute across groups, use R=∏(I−P_i). Then R is a projection and ‖|R|‖₂→₂≤(1+6 log(2n+1))^h by entrywise submultiplicativity. The trace proof forces

    f (1+6 log(2n+1))^h ≥ 3/4.

For example, if the dyadic middle consists of signed cell families whose noncommuting pairs form a matching, group each pair and leave singletons alone. The number of groups is O(log(2g)) by the [dyadic count](WIDTH_PRODUCT.md#extension-to-noncommuting-row-projections). This forces g≥exp(Ω(log n/log log n)). Here g=Z/n^(3/2).

## 4. Three entries can transmit an orthogonal transform

Let d=2^k. Take k orthogonal matrices U_i acting by the normalized two-by-two Walsh transform on bit i of a d-vector. Their product W has every entry of magnitude 1/√d. Use row variables x₀,…,x_k of dimension d. Specify a matrix by the map Aᵀx whose output coordinates are

* b copies of each endpoint vector x₀ and x_k,
* the vectors √c (x_i−U_i x_{i−1}) for i=1,…,k.

Each output uses at most three row variables. Set b=4(k+1), c=kb. There are n=(2b+k)d columns and r=(k+1)d≤n/8 rows. To compute the block of P(A) from one first endpoint copy to one last copy, project data supported on that first copy onto the range of Aᵀ by least squares. Set x_i=U_i⋯U₁ y_i. The interior energy becomes c Σ ‖y_i−y_{i−1}‖² and is minimized by linear interpolation for given endpoints. For input z the endpoint objective, up to constants, is

    b(‖y₀‖²+‖y_k‖²) − 2⟨z,y₀⟩ + (c/k)‖y_k−y₀‖².

Solving the two equations gives y_k=z/(2b+k b²/c)=z/(3b). The cross block is W/(3b). All b² such blocks contribute at least b d^(3/2)/3 to total absolute mass, proving (2). For comparison the elementary Frobenius bound gives L(P)≤√r for every projector of rank r.

### Three signed cell families

Let k be even. Use only one copy of each endpoint. For odd i take outputs x_i−√2 U_i x_{i−1}, and for even i take √2 U_iᵀ x_i−x_{i−1}. These have entries 0,±1 in the matrix. With x_i=U_i⋯U₁ y_i on even layers and √2 times that expression on odd layers, the interior energy becomes 2 Σ ‖y_i−y_{i−1}‖². Thus the cross block is W/(2+k/2). Give all odd-layer rows one color and even-layer rows two other colors according to parity of the bit count of their index. The two even coordinates in any gate differ in exactly one bit, so each color has disjoint supports. Repeat the whole column list eight times to ensure r≤n/8. The projection becomes the old one tensored, up to permutation, with the eight-coordinate averaging projection. Its absolute mass per column is unchanged, at least √d/((k+2)(2+k/2)), proving the signed claim.

## Verification and priority

[The experiments](../experiments/sparse_localization.py) check stationary scaling, Gram preservation, odd compression and restricted trace tests on 64 examples, six weighted Walsh chains and three signed-cell systems. [Lean](../Neo/SparseLocalization.lean) checks the scalar balance, correction norm, trace arithmetic and endpoint coefficient. The graph theorem is external. The reduction and the constructions are paper arguments. A preliminary literature search located the graph result and its [2018 predecessor](https://epubs.siam.org/doi/10.1137/1.9781611975031.103). Priority for the two-entry extension, the examples and the margin application is unverified.

[The scale-dependent three-entry test](THREE_ENTRY.md) excludes the displayed Walsh systems as the full middle span at low cost and strengthens the logarithmic bound under a column sparsity condition.
