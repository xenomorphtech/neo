# Crossing directions from actual interpolation hats

The [prefix theorem](PREFIX_MIXING.md) counted a diagonal coefficient block representing the final interpolation error. Its n diagonal entries could account for the whole rank conclusion. Here we exclude that block. We obtain an unconditional result after a controlled number of further refinements and a necessary condition for failure at the original mesh.

## 1. A rank-dependent stopping rule

Use the [direct smooth extraction](FACTORIZATION.md#extracting-matrices-from-arbitrary-witnesses), its n=⌈d/2⌉ selected coordinates, Z=C₀/(ρd), g=Z/n^(3/2) and original mesh size D=2^⌈log₂ d⌉. Take C₀≥4K with K=12(3/2)²/8. As in the prefix theorem assume

    0<ε≤1/2,    g≤c ε³ log n,    H=C(Z/(ε log n))^(2/3),
    J=ε n/64,    a=4Z/J²,    τ=ε/(16a)

for sufficiently large n, small c and large C. Let Q be any orthogonal projection of rank r≤(1−ε)n containing the column space of the sum through H in its range. Write P=I−Q.

For a dyadic T≥D, refine the interpolant to T cells, using exactly the same witnesses throughout. Define V(Q,T) to contain only coefficient rows of genuine triangular hats at scales J<N<T with normalized discrepancy vectors u satisfying

    ‖Q u‖₂>τ,      ‖P u‖₂>τ.

Each such row has entries −K L_i h/(N² t_i) for the corresponding hat h. Neither the shared target column nor a final error column is included.

**Theorem.** For every dyadic T≥D satisfying

    T² ≥ 32 Z √r / ε,                                             (1)

every approximation A of rank ≤n−r−ε n/2 satisfies

    Σ_j ‖(V(Q,T)−A)[j,:]‖₂ > ε^(3/2) √n / 128.                    (2)

This is simultaneous in Q. One can take the first dyadic T meeting (1), with

    T/D ≲ 1 + ε^(−1/2) (r g²/n)^(1/4).

For fixed ε, if r=O(n/g²), only a bounded number of extra levels is needed. At g=O((log n)^(1/4)) and fixed ε, even for ranks proportional to n it suffices to add at most (log₂ log n)/8+O(1) levels. The rank conclusion concerns the actual witness differences L_i h on the chosen hats since nonzero row and column scalings preserve rank.

**A consequence for the witnesses.** If the original hat stack V(Q,D) has rank s, the added crossing hats alone have rank greater than n−r−ε n/2−s. More strongly, their distance in the sum of row norms to any approximation of rank at most this difference exceeds the right side of (2). Otherwise copy the original rows exactly. This gives information about fine-scale witness measurements whenever the original stack falls short.

## 2. What failure on a coarser mesh costs

Write ξ_T(x) for the fractional position of x in its mesh cell, taking either endpoint convention at knots, and put ψ_T(x)=4ξ_T(x)(1−ξ_T(x)). Define

    z_i = (ρd/(2|t_i|)) · (E_i ψ_T(X)+E_i ψ_T(Y))/2,     0≤z_i≤1,
    z_rms = (Σ z_i²/n)^(1/2).

The bound uses the selected coordinates with 1/|t_i|≤2/(ρd). If the entire witness pair is supported on knots then z_i=0. Failure of (2) at any dyadic T≥D requires

    (Z/T²) √r z_rms > ε/32.                                      (3)

Thus one may replace √r by √r z_rms in (1). At T=D and fixed ε, a failure with r≤C' n/g² forces z_rms bounded below by a positive constant depending on C' and ε. If z_rms>β with 0<β<1, at least β² n/2 coordinates have z_i>β/√2, by splitting the second moment. This rules out a deficit supported by just a vanishing fraction of off-grid witnesses in that regime.

### Proof

Let E_T denote the actual final error matrix, with column i equal to −L_i(F−F_T)/t_i, where F_T interpolates the selected generators. The two-point interpolation estimate gives the pointwise bound K ψ_T(x)/T² in each component. Consequently

    ‖E_T[:,i]‖∞ ≤ Z z_i/T²,      ‖E_T‖F ≤ n Z z_rms/T².

For a putative failure of (2) build R exactly as in [the crossing filter](PREFIX_MIXING.md#2-a-filter-that-sees-only-the-crossing-rows-at-the-wide-end) from the intermediate hats and V(Q,T), with the comparison A. The dyadic sum over J<N<T is still bounded by a, independent of how far refinement continues. The intermediate widths, the annihilation through H and the trace loss are unchanged. In particular tr(P R)≥27εn/64. By [the four trace charges](PREFIX_MIXING.md#3-the-four-trace-charges), the intermediate hats cost at most εn/16, the crossing hats at most 3εn/32 and the two remaining charges at most εn/16 each.

The identity now includes tr(P E_T R)=tr(E_T R)−tr(Q E_T R). Since ‖R‖₁→₁≤n^(1/8) and T≥D≥n,

    |tr(E_T R)| ≤ n^(1+1/8) Z/T² ≤ εn/32

eventually by g≤c ε³ log n. Subtraction leaves the signed requirement

    tr(Q E_T R) < −ε n/32.                                       (4)

Yet |tr(Q E_T R)|≤√r ‖E_T‖F by contraction. This proves (3), including impossibility when r=0, and establishes (1)–(2). The sign is a trace pairing with a generally nonsymmetric product RQ. It gives no sign requirement on the eigenvalues of E_T by itself.

## 3. Robustness to exceptional witnesses and freely placed knots

The same necessary condition holds after the following two operations, even when chosen jointly after seeing the witnesses. Insert p distinct new knots anywhere inside T-mesh cells and set aside q selected witness coordinates, with

    p+q ≤ εn/16.

On each new cell [l,h] replace ψ_T(x) by 4T²(x−l)(h−x)/(3/2)². For coordinates set aside put z_i=0, still averaging over n. **Failure of (2) on the original T-mesh forces (3) for every such choice.** The statistic is at most one, and decreases under refinement.

To prove this, represent the change from the T-mesh interpolant to the new interpolant in the nodal basis of the refined grid. Its values at old knots vanish. At each new knot its discrepancy vector has entries bounded by K/T². After normalization this gives p extra atoms with total maximum absolute column sum ≤Z/T², since the nonnegative nodal functions sum to one. The remaining error on the q set-aside inputs can be written with q bounded columns and diagonal coefficients bounded by Z/T². The error on all other inputs has the column bound of section 2 using the revised statistic.

Append those p+q rows directly to the filtered crossing stack irrespective of their projections. Copy them exactly in the comparison, leaving e unchanged. There is room in the original charge a: the genuine wide hats cost at most (4/3)Z/J², and the two new groups together cost ≤2Z/T². The rank loss increases by at most εn/16. Thus tr(P R)≥23εn/64. The other five charges total at most 20εn/64, leaving strictly more than εn/32 for the signed residual. This proves the assertion. Use the original filter constants, with the enlarged stack, throughout.

Two consequences follow if the rank or approximation test fails.

* For r>0 set β=ε T²/(32Z√r). Even after any p≤εn/32 new knots, more than floor(εn/32) witnesses have z_i>β before trimming. Otherwise set those witnesses aside to contradict (3).
* The off-grid supports of the selected pairs cannot be covered by floor(εn/16) extra points, even allowing some of this budget to discard exceptional witnesses. More quantitatively, if the remaining support meets only s open original cells, put b=max(1,⌈1/√β⌉). Subdividing each of those cells into b equal parts gives z_i≤1/b²≤β. Consequently q+s(b−1)>εn/16 whenever q≤εn/16 witnesses are set aside. At T=D, fixed ε and r≤n, this forces Ω_ε(n/√g) occupied cells even after removing floor(εn/32) witnesses.

These statements concern the selected witness laws. They require neither finite support nor a prescribed choice of extra knots.

## 4. Persistence and its cost

Take one common T satisfying (1) for the largest rank in a nested sequence of eligible cuts. The [departure proof](PREFIX_MIXING.md#4-persistence-by-counting-departures) applies verbatim to the genuine hats, using (2). Its interval count is at most

    1 + O(min(T/(ε n), ε^(−7/6) g^(1/3))).                        (5)

Indeed there are fewer than T hats. Alternatively split at N₀=n(g/√ε)^(1/3). At most 2N₀ hats lie below or at that scale and the total row mass above it is at most 2nZ/N₀² by dyadic summation. On every interval the common crossing rows satisfy (2) with rank threshold n−r_first−εn and denominator 256.

For fixed ε and maximum rank O(n/g²), (5) is bounded. For arbitrary ranks at fourth-root cost the second term can exceed the number of available dyadic cuts. Thus eliminating the terminal block in the single-cut result leaves open the original long-interval conclusion for all ranks.

There is a more specific alternative at the **original** mesh. At fourth-root order, fix ε=1/4 and take the Θ(log log n) dyadic cuts from H through n/8 given by the spans of the left columns. If (2) holds at D for at least half these cuts, apply the departure partition just to the successful subsequence. Its interval count is O(1). Every atom crossing at both ends also crosses every skipped cut between them. Hence Ω(log log n) consecutive original cuts share a stack of genuine original hats of rank Ω(n). Otherwise at least half the cuts require the signed terminal interaction (4), each with its own filter, and the added levels must supply the missing rank described in section 1.

## Scope and checks

This argument resolves the terminal ambiguity after refinement. It does not show that every original mesh already suffices, nor that any near-optimal design exists. The coefficient assertion gives no rank bound for the product of the hat columns with their coefficient rows.

[Lean](../Neo/HatRefinement.lean) checks the signed trace slack, energy implication and cutoff arithmetic. [Tests](../experiments/hat_refinement.py) check 492 uniform and 303 adaptive exact interpolation checks, 96 noncommuting trace estimates and 192 column restrictions. The matrix and asymptotic arguments remain paper proofs. No priority claim is made.
