# Five entries and a local polynomial test

The [four-entry argument](FOUR_ENTRY.md) leaves a possible pattern with three early coefficients and a pair of very wide rows. The two wide labels need not repeat. We rule out this pattern at the fourth-root order by filtering the wide coefficients **before** restricting to a random set of columns.

Use the [same middle stack and scale assignments](THREE_ENTRY.md) for the identity budget Z=W or the smooth extraction Z=C₀/(ρd), n=⌈d/2⌉. Set

    g=Z/n^(3/2),    f=C₁g/√n,    m=1/(256 f²),
    L=log n,        l=log L,     t=log l.

All statements concern sufficiently large n. Fix C₁ sufficiently large as detailed below.

**Theorem.** If at least half the columns of the stacked middle right factors have at most five nonzero entries, then

    g ≳ L^(1/4) t^(1/24).                                         (1)

Equivalently the conditional matrix lower bound is of order n^(3/2) L^(1/4) t^(1/24), and the corresponding smooth upper bound is

    ρ ≲ d^(−5/2) (log d)^(−1/4) (log log log d)^(−1/24).

One may first discard up to f in absolute coefficient mass in each column. Count the remaining entries of the original factors with the original widths and scales. The gain over the [unrestricted estimate](TRACE_FILTER.md) grows very slowly. No optimality of the power 1/24 is asserted.

## 1. Isolating the two wide rows

Suppose instead that g≤L^(1/4) t^(1/24). The unconditional lower bound gives g≳L^(1/4). Put

    R₀=D(Z/L)^(2/3),     R₁=D(Z l/L)^(2/3),    δ=ε t^(−4/9),

with D sufficiently large and ε>0 sufficiently small, both fixed. In particular

    R₀/m ≲ t^(1/9),       R₁/m ≲ t^(1/9) l^(2/3),      R₁=o(δ n).

Here and below implied constants are independent of ε unless indicated.

Use a slightly smaller upper cutoff for the middle while leaving its lower cutoff unchanged. Move all scales above n/64 into the entry error E. In the matrix case the sum of their column charges is at most 64² Z/n² by the weight budget. In the dyadic case the geometric sum is at most (4/3)64² Z/n². Thus choosing C₁≥8192, or larger if required by the initial split, gives ‖E‖max≤2f including the optional deletion. The remaining middle has total width ≤n/32. Removing rows can only increase the number of columns meeting the sparsity assumption. The tail F still has rank ≤m.

By the [two prefix tests](FOUR_ENTRY.md#2-two-exceptional-sets), fewer than n/16 columns have at most one coefficient through R₀, and fewer than n/16 have at most two through R₁. Indeed each bad set of size h now gives h−n/32−m≤5h/32. Thus at least 3n/8 candidates of degree ≤5 have at least two coefficients through R₀ and three through R₁.

Call a row **wide** here if its scale exceeds δ n and it meets at most 1/δ columns in the remaining full stack restricted to the candidates. The other rows occurring on candidates number at most 7δ n, since at most 2δ n are at smaller scales and the total candidate incidence count is at most 5n. A candidate meets at most two wide rows.

We claim that at most n/8 candidates have fewer than two wide entries.

* Candidates entirely through R₁ number o(n). Select floor(m) rows through R₁ and target all but two entries per column. The [selection argument](THREE_ENTRY.md#how-widely-must-a-sparse-column-spread) bounds the count by O((R₁+m)(1+R₁/m)³)=o(n).
* Of the remaining candidates with at most one wide entry, designate that entry if it exists, otherwise any entry above R₁. Pair by designated row, dropping at most n/32 columns. Mark two rows through R₀ per member and sample floor(m) rows through R₀, taking all if fewer. The probability of including all marks in a pair is at least c min(1,m/R₀)^4, hence at least c' t^(−4/9).
* Keep whole successful pairs and move sampled rows to the tail. On the h retained columns the nondesignated part now has at most two entries per column in at most 7δ n rows. The designated part is above R₁ and has rank ≤h/2. Splitting coefficients by the designation mask is permitted in the [compressed trace estimate](FOUR_ENTRY.md#1-trace-estimate-after-a-selection). It gives h/4≤7δ n+2m.

Taking expectations bounds the preselection paired count by O(t^(4/9)(δ n+m))=O(ε n)+o(n). Choose ε small enough to prove the claim. We are left with a principal restriction of size N≥n/4 on which every column has three entries through R₁ and two wide entries. The rest of the proof allows arbitrary overlap of these wide pairs.

## 2. A filter with small neighborhoods

On this restriction write

    I = F + Y + E + U V,

where Y uses the early rows through R₁ and V consists of the wide rows. Zero rows may be removed. The left entries of U are bounded by one. The maximum absolute column sum of V is at most a=C f δ^(−2) for an absolute C, by the same width budget as in section 1. Let b_i be the absolute sum of row i of V. Form

    X=diag((a b_i)^(−1/2)) V,     M=Xᵀ X,    P=(H_k(M)/k)²

with the [triple-angle polynomials](TRACE_FILTER.md#constructing-the-test) and k the smallest power of three ≥max(1,a/f). Then M has induced 1-norm ≤1, P is a positive contraction fixing ker V and

    tr P ≥ N−n/32 ≥ 7N/8,      ‖P‖₁→₁ ≤ 7^k,       ‖XP‖op ≤ 1/k.

Since Σ b_i≤Na, the Frobenius norm of U diag(√(a b_i)) is at most Na. In particular for W=(E+UV)P,

    ‖W‖F ≤ 2Nf+Na/k ≤ 3Nf,       ‖W‖max ≤ (2f+a)7^k = f n^o(1).   (2)

For each column j, its neighbors in M are contained in the union of the two wide rows meeting j. There are at most 2/δ such coordinates including j. The degree of P is at most k−1, so every column and every row of P is supported on at most

    D₀=(1+2/δ)^k = exp(O_ε(t^(8/9) log t)) = l^o(1)

coordinates. The final equality uses t=log l. This bound on support is the reason for controlling row degrees in addition to row scales.

## 3. A restriction chosen after filtering

The task is to make the early term YP have small rank on a principal restriction while retaining the Frobenius saving in (2). Each column of YP uses at most 3D₀ early left columns. Use the original coefficient incidences to list those required rows, ignoring possible cancellations.

Include automatically all early rows meeting more than n^(1/4) columns of the N-column restriction. There are at most 3n^(3/4)=o(m) such rows. Sample another floor(m/2) rows without replacement from the remaining early rows, taking all if fewer. At most m rows are included in total. Denote by S_j the required set for column j after omitting the automatic rows. Each has size at most 3D₀. Each early row left in the sampling pool belongs to at most n^(1/4)D₀ such sets by the row support bound on P.

Let p_j be the probability of including S_j, and λ=min_j p_j. The pool has size ≤2R₁, so

    λ ≥ min(1,m/(8R₁))^(3D₀) ≥ exp(−o(l)).

Indeed 3D₀=o(m), and D₀ log(2+R₁/m)=l^o(1). If S_j is included, keep j with independent additional probability λ/p_j. Write J for the resulting coordinate set. Every j has probability λ of membership. For i≠j with disjoint required sets the joint probability is at most λ². After requiring one set, drawing without replacement can only reduce the inclusion probability for a disjoint set, since (b−u)/(a−u)≤b/a for u≤b≤a with u<a. Independent thinning preserves the inequality. If either set is empty its inclusion is certain before thinning.

The diagonal and overlapping pairs total at most N(1+3n^(1/4)D₀²). We can charge these pairs at the full entry bound from (2). With subscripts JJ denoting principal restrictions,

    E ‖W_JJ‖F² ≤ λ² ‖W‖F² + N(1+3n^(1/4)D₀²) ‖W‖max²
                ≤ (9+o(1)) λ² N² f².                            (3)

The second term is negligible since λ≥exp(−o(l)) and N≥n/4. Also E ‖P_JJ‖F² ≤ λN by the contraction bound and summing just over retained rows. Here E before a norm denotes expectation.

## 4. The contradiction

Let A=P−W=(F+Y)P. For every sample, A_JJ has rank at most 2m. The tail contributes at most m and all the selected columns of YP use the same list of at most m early rows. Filtering occurs before the restriction, so this is an assertion about (YP)_JJ, not about a product of principal submatrices.

From (2), ‖W‖max=o(1), and hence

    E tr A_JJ = λ tr A ≥ (7/8−o(1)) λN.

On the other hand |tr A_JJ|≤√(2m) ‖A_JJ‖F even without symmetry. The triangle inequality and (3) give

    E tr A_JJ ≤ √(2m) [√(λN) + (3+o(1)) λN f]
               ≤ 5√(2m) f λN < λN/2.

Here λ N f² ≳ λ g² tends to infinity since g²≳√L and λ≥exp(−o(l)). The final inequality uses f√m=1/16. This contradicts the previous display, proving (1).

## 5. A necessary intermediate scale for growing supports

The sampling proof applies beyond five entries. Keep the budget assumption g≤L^(1/4)t^(1/24), the reduced middle cutoff n/64 and the same allowance for deletion. Let S be the columns with at most floor(t) retained coefficients. For each active middle row i write d_i for its number of nonzeros on S and define

    y_i=min(x_i,n/d_i),      H=m exp(√l).

Here x_i is its original scale. The quantity y_i counts a row as small if it has small scale or is reused frequently. This qualification matters. The next claim does not force the original width itself to be intermediate. For large n, R₁<H<δ n.

**Corollary.** Apart from at most (3/32+o(1))n exceptions, every column of S uses at least two rows with y_i>H, including at least one with

    H < y_i < δ n.

First, there are at most (2+t)H rows with y_i≤H by the width count and the incidence count on S. On columns with at most one entry above H in this ordering, pair by that entry, leaving columns with no such entry as singletons. Drop at most n/32 unpaired columns. Mark all rows through H in each item. Sampling floor(m) of the (at most) (2+t)H rows, or all if fewer, selects every mark with probability at least

    [m/(4(2+t)H)]^(2t) = exp(−o(l)).

Every kept column has only the designated entry left after moving sampled rows to the tail. The designated entries have original scales above H>R₁ and rank at most half the kept count. The [compressed estimate](FOUR_ENTRY.md#1-trace-estimate-after-a-selection) with r=0 bounds this count by 8m. Consequently at most n/32+o(n) columns fail the two-row assertion.

Second, suppose at least n/16 columns in S avoid the open interval. Use them as the restriction of size N in sections 2–4. The early part now uses at most (2+t)H rows with at most t entries per column. The late rows have original scale ≥δ n and degree ≤1/δ. Their total number is still at most n/32. Thus tr P≥N/2, and D₀ can be replaced by (1+t/δ)^k=l^o(1). The automatic rows number at most t n^(3/4)=o(m), and the required sets have size ≤t D₀. Their minimum inclusion probability satisfies

    log(1/λ) ≤ t D₀ log(4(2+t)H/m) = l^(1/2+o(1)) = o(l).

The overlap count in (3) uses t in place of 3 and remains negligible. The lower trace is at least (1/2−o(1))λN, while the upper bound is at most (5√2/16)λN, a strict contradiction. Taking the union of the two exceptional sets proves the claim.

## Scope and checks

The proof handles the actual middle coefficients with the width assignments used in extraction. A general change of row basis can destroy both coordinate sparsity and the bounds on left factors. The theorem gives no unrestricted improvement. The two-entry prefix and pairing steps use [the graph reduction](SPARSE_LOCALIZATION.md) based on [Gurel-Gurevich, Nachmias and Sachdeva, Theorem 1.3](https://arxiv.org/pdf/2605.24130). Priority of the present application is unverified.

[Tests](../experiments/five_entry.py) enumerate thinned inclusion probabilities exactly, check polynomial propagation and suppression on 40 systems and check 2835 principal masks including a rank test with automatic rows. [Lean](../Neo/FiveEntry.lean) checks scalar probability, second moment, trace and counting inequalities. The matrix and asymptotic arguments remain paper proofs.

[Two filters separated by sampling](SCALE_GAP.md) exclude every fixed support size at the fourth-root order and give an absolute mass requirement after trimming the largest coefficients.
