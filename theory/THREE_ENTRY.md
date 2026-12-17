# Three entries per column at the middle scales

We combine the [two-entry projection bound](SPARSE_LOCALIZATION.md) with the [polynomial trace test](TRACE_FILTER.md). This is a conditional improvement for both the matrix cost and direct smooth extraction. The condition concerns columns of the middle right factors **with their scale assignments**.

Use dimension n and budget Z, with g=Z/n^(3/2). In the matrix problem Z=W. For a smooth witness of distance ρ in dimension d, n=⌈d/2⌉ and Z=C₀/(ρd). Take the [usual split](TRACE_FILTER.md#applying-the-inequality)

    I = E + Σ U_i V_i + F,      ‖E‖max≤f=C₁g/√n,      rank F≤m=1/(256 f²).

Stack the middle V_i vertically. The scale of a row is x_i=N_i/w_i in the matrix problem and N_i in the dyadic problem. In both, N_i is the number of rows of V_i. Write L=log n and l=log log n.

**Result.** If at least half the n stacked columns have at most three nonzero entries each, then for sufficiently large n

    g ≳ (L²/l)^(1/5).                                             (1)

Thus Z≳n^(3/2)(log n)^(2/5)/(log log n)^(1/5). For a smooth witness satisfying this condition,

    ρ ≲ d^(−5/2) (log log d)^(1/5)/(log d)^(2/5).

For the original factors this remains true after **discarding up to f in absolute coefficient mass per column**, independently in each column. In particular a tail of tiny nonzeros cannot bypass the conclusion. Keep all scales and budgets fixed when counting the retained entries.

This beats the general fourth root of the logarithm in the denominator. There is no restriction on the remaining columns. More quantitatively the fraction with at most three entries is bounded above by

    2/5 + O((g⁵ l/L²)^(2/3)).                                    (2)

In particular at g=O(L^(1/4)) at least 3/5−o(1) of the columns need four or more entries. The estimate allows a change of basis within any block, or any common choice of spanning rows described in section 5. A sparse spanning space mixing all scales without preserving the smaller spans need not satisfy the hypothesis.

## 1. Width budgets

For the optional deletion, replace each V_i by its retained part and add the discarded terms to E. Since the original U_i have entries bounded by one, ‖E‖max≤2f after this operation. All original a_i and h_i remain valid upper bounds and weights. The original m is unchanged. Use 2f throughout to cover both versions.

The bound is automatic for g>L, so assume 1≤g≤L. The middle has total width ≤n/8. The rows at scales ≤R have total count ≤2R. For the remaining blocks one can choose positive weights h_i summing to at most one so that

    S_R = Σ_{x_i>R} a_i √(N_i/h_i) ≲ Z/R^(3/2),                  (3)

where a_i is the maximum absolute column sum of V_i. In the matrix case take h_i=w_i and use a_i=Zw_i/x_i². In the dyadic case take h_i=R/(2N_i), use a_i≤Z/N_i² and sum the geometric series. These estimates apply even if a cutoff falls in a gap or the sum is empty.

Consider the two cutoffs, for an absolute constant D sufficiently large,

    R₀=D(Z/L)^(2/3),        R₁=D(Z l/L)^(2/3).

We will show that fewer than n/5 columns miss every row through R₀, and fewer than n/5 have at most two entries through R₁. These are two separate tests. Using the smaller cutoff for the first one saves a factor of (log log n)^(1/5) in (1) compared with using R₁ twice.

## 2. The compressed trace test

Restrict the identity on both axes to a set of h columns. Consider either of these situations.

* Through R₀ all the retained columns vanish. Set B=I_h.
* Through R₁ the retained columns have at most two nonzero entries each. Set B to the orthogonal projection onto the kernel of that restricted stack.

Let R denote the corresponding cutoff. In either case B kills the retained narrow middle rows on the right. Put b=‖|B|‖₂→₂, where bars take entrywise absolute values. In the first case b=1. In the second b≤1+6 log(2n+1) by [two-entry localization](SPARSE_LOCALIZATION.md#2-unequal-magnitudes-via-a-stationary-distribution), including zero rows and columns. This uses the weighted graph estimate of [Gurel-Gurevich, Nachmias and Sachdeva, Theorem 1.3](https://arxiv.org/pdf/2605.24130).

For each wider block form M_i=Σ vvᵀ/(a_i ‖v‖₁) with v the transpose of a nonzero restricted row. Keep a_i from the original block. Then M_i is positive semidefinite with induced 1-norm ≤1, hence ‖|M_i|‖₂→₂≤1 by symmetry. Set

    M=Σ h_i M_i,        C=B M B,        T₀=B (H_k(C)/k)²,

using the [triple-angle polynomial](TRACE_FILTER.md#constructing-the-test) at a power of three k. We have BC=CB=C, so T₀ is a positive contraction. It fixes the common kernel of all retained middle rows, of dimension at least h−n/8. Also

    T₀ M T₀ = T₀ C T₀ ≤ I/k².

This follows from x(H_k(x)/k)²≤1/k² and |H_k(x)/k|≤1 on [0,1]. Compressing M before applying the polynomial is essential to this argument when B and M do not commute.

The absolute operator norm is submultiplicative by entrywise domination. Since the squared polynomial has degree ≤k−1 and sum of absolute coefficients ≤7^(k−1), writing b₊=max(1,b) gives

    ‖|T₀|‖₂→₂ ≤ b₊ (7 b₊²)^(k−1).

Choose k as the largest power of three ≤c L in the first case and ≤c L/l in the second, with c sufficiently small. Then the right side is ≤n^(1/4). In particular 2f ‖|T₀|‖₂→₂≤1/16 eventually. By (3), increasing D if necessary, S_R/k≤1/16 in both cases.

Let Q project onto the row space of the restricted F times T₀. Set T=T₀(I−Q). Then FT=0 on the restriction, tr T≥h−n/8−m and

    |tr(E T)| ≤ 2hf (‖|T₀|‖₂→₂ + √m) ≤ 3h/16.

Indeed the absolute entry sum of T₀ is at most h ‖|T₀|‖₂→₂, and that of T₀Q is at most h√m. For each wider block Tᵀ M_i T has rank ≤N_i and operator norm ≤1/(h_i k²). The [weighted Cauchy–Schwarz estimate](TRACE_FILTER.md#paying-for-the-middle-blocks) uses Σ ‖v‖₁≤h a_i and left column norms ≤√h. It bounds the total absolute wider trace by h S_R/k≤h/16. Thus

    h−n/8−m ≤ h/4,       h < n/5,

since m≤n/256. Applying the test to the entire set of columns with each stated property proves both claims.

## 3. Hit one of three rows and eliminate the other two

Ignore the two exceptional sets of section 2, whose union has size <2n/5. Each remaining column with at most three entries has exactly three through R₁, at least one through R₀ and no entries beyond R₁. Let u count these columns.

Assign each of the u columns to one of its nonzero rows through R₀. Take the floor(m) most frequently assigned rows, or all such rows if fewer. Their assigned columns form a set of size v with

    v ≥ u min(1, floor(m)/(2R₀)).

Restrict the identity to those v coordinates. Move the selected rows and their left columns into F, increasing its rank to at most 2m. Each retained column now has at most two nonzeros in the entire remaining stack, which needs at most 2R₁ rows. A column hit twice or three times only helps. The [restricted projection estimate](SPARSE_LOCALIZATION.md#most-columns-must-meet-at-least-three-rows) gives

    v (1−2f(1+6 log(2n+1))−2f√(2m)) ≤ 2R₁+2m.

The multiplier is ≥1/2 eventually. The [unconditional fourth-root bound](TRACE_FILTER.md) implies R₀≳m because R₀/m is a constant times (g⁴/L)^(2/3). Thus v≲R₁ and u≲R₀R₁/m. Substituting the definitions,

    R₀ R₁/(mn) ≍ (g⁵ l/L²)^(2/3).

This proves (2). If the sparse fraction is at least 1/2, the last term must be bounded below by an absolute positive constant, giving (1).

## 4. How widely must a sparse column spread?

The selection step gives a tradeoff even when four or more entries are allowed. Number the scales on each nonempty column increasingly as x(1),…,x(s), counting ties. For any fixed s≥3 the number of columns of degree s with

    x(1)≤D₁, …, x(s−2)≤D_{s−2},       x(s)≤H

is at most

    O_s((H+m) ∏_{j=1}^{s−2} max(1,D_j/m)).                       (4)

Here the D_j are positive and at most H. This statement uses the original stacked rows or generators satisfying the same width counts at these thresholds. To prove it select independently for each j a uniform subset of floor(m/(s−2)) rows through D_j, taking all rows if necessary. Each designated j-th entry is selected in its own draw with probability at least min(1,m/(4(s−2)D_j)) eventually. The union has size ≤m. Some choice hits all the designated entries on at least the product of these probabilities times the column count. Each such column has at most two entries left. Apply section 3 with H in place of R₁ to bound the number hit by O(H+m), proving (4).

**Four entries.** Suppose g≤K L^(1/4) and at least half the columns have at most four entries. Then at least c n columns, for an absolute c>0 and large n, have exactly four entries with

    x(1)≤R₀,     x(3)≤R₁,     x(4) ≳_K n/l^(2/3).

Indeed the two exceptional sets in section 2 leave at least n/10 of the sparse columns. Among these survivors the three-entry count is o(n) by section 3. Now R₀/m=O_K(1), R₁/m=O_K(l^(2/3)). Use (4) with D₁=R₀, D₂=R₁ and H=δ n/l^(2/3) for sufficiently small fixed δ depending on K. This leaves at least n/20 columns with the asserted separation, since m l^(2/3)=o(n). Their last scale exceeds the third by a factor Ω_K(√L/l^(4/3)). For the original stack all four entries on these columns can be required to exceed f/4 in magnitude. First discard entries of magnitude ≤f/4 on each column of original degree at most four and apply the same argument to that set. A survivor of degree four lost nothing.

**Growing support.** More generally fix K and 0<η<3/4. Under the same budget g≤K L^(1/4), all but o(n) columns either have total absolute coefficient mass greater than f above R₁ or have more than

    (3/4−η) l / log l

entries. Discard all entries above R₁ on columns where this costs at most f. For this statement choose floor(m) rows uniformly among all rows through R₁, or all if fewer. On each column supported there with degree ≤s, target any max(0,degree−2) rows. When s≤m/2 the chance of selecting all targets is at least min(1,m/(4R₁))^s by sampling without replacement. One draw must hit at least this fraction of those columns, and the hit count is O(R₁+m). For s the floor of the displayed threshold, the resulting count divided by n is at most

    O_K(l^(2/3)/√L) · (C_K l^(2/3))^s = L^(−2η/3+o(1)).

Here both sides of g≍_K L^(1/4) were used. This argument is uniform in growing s. The constants in (4) alone would not justify that conclusion.

## 5. Scope and consequences for the Walsh examples

After any optional deletion in the original factors, the proof allows an ordered stack of at most n/8 generating rows with at most 2R_j rows through each cutoff R_j. Require that the original rows through each cutoff lie in the span of those generators through that cutoff, and that the full stack lie in the full generating span. In section 2 the kernel of the retained generators kills the original prefix, and the kernel of the full generating stack lies in the fixed space of T₀, of dimension at least h−n/8. The wider block estimates still use the original factors. In section 3 rewrite the entire middle sum through the generators. No bound on the new left factors is needed in that step. The sparse column count in (2) then refers to these generators.

The [three-entry Walsh examples](SPARSE_LOCALIZATION.md#4-three-entries-can-transmit-an-orthogonal-transform) also fail a simpler test even without scale assignments. In the weighted example each of the two endpoint lists occurs b times. In the signed example each column is repeated eight times. Project onto differences within each copy class, taking zero on all other coordinates. This projection has induced 1-norm ≤2 and kills the full row span on the right. Its trace is 2(b−1)d≥3n/4 in the weighted example (using the local dimension d of that construction) and 7n/8 in the signed one. Projecting off the row space of F times this projection as before gives 3n/4−m≤2nf(2+√m), forcing f bounded below by a constant. Thus neither specific example can supply the full middle at Z=o(n²). The general three-entry estimate does not yet establish a power improvement or exclude other three-entry constructions above (1).

## Verification

[Tests](../experiments/three_entry.py) exercise noncommuting compressed filters, right projection of the tail and row selection on 48 examples each. [Lean](../Neo/ThreeEntry.lean) checks the scalar energy, dimension, selection, count and exponent calculations. Matrix estimates and asymptotics are paper proofs. Priority of this application has not been established.

[Pairing columns sharing a wide row](FOUR_ENTRY.md) rules out the four-entry scenario of section 4 at the fourth-root order and gives a quantitative bound.
