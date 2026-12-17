# Pairing columns at the fourth entry

A wide row can cover almost every column in a small restriction if the columns are chosen independently. We choose pairs sharing a wide row before selecting narrow rows. This preserves a rank deficit even if the retained set is much smaller than the number of wide rows.

Use the [middle split and budgets](THREE_ENTRY.md#1-width-budgets) in dimension n with Z the matrix cost W or the direct smooth budget C₀/(ρd) for n=⌈d/2⌉. Write

    g=Z/n^(3/2),   f=C₁g/√n,   m=1/(256 f²),   L=log n,   l=log log n,
    R₀=D(Z/L)^(2/3),           R₁=D(Z l/L)^(2/3).

Count entries in the vertical stack of the original middle right factors. As before one may discard arbitrary coefficients of total absolute mass ≤f independently in each column, keeping all widths, scales and charges unchanged. We work with what remains. The identity has error at most 2f entrywise, a tail of rank ≤m, and middle blocks of total width ≤n/8. Through scale H the number of rows is ≤2H. Take D sufficiently large and n sufficiently large throughout.

**Theorem.** The fraction with at most four entries is bounded by

    11/24 + O((g⁹ l/L³)^(2/3)).                                    (1)

In particular if at least half the columns have at most four entries, then

    g ≳ (L³/l)^(1/9),
    ρ ≲ d^(−5/2) (log log d)^(1/9)/(log d)^(1/3)

in the corresponding settings. The exponent 1/3 on the logarithm improves the unrestricted 1/4. The [three-entry bound](THREE_ENTRY.md) is stronger under its more restrictive hypothesis. The proof here uses the actual coefficients and their allocation to scales. We do not assume the projectors commute.

At g=O(L^(1/4)) this forces at least (13/24−o(1))n columns to need five or more entries. Section 4 shows that with five entries the last two must sometimes reach scales proportional to n. Section 5 gives a growing support version.

## 1. Trace estimate after a selection

Assume g≤L, since otherwise (1) is automatic. Separate some middle rows of total rank ≤m into the tail. On a principal restriction of size h suppose the remaining middle has two parts.

* One part factors through a matrix of at most r rows with at most two entries per column. Its left factors need no magnitude bound.
* The other part uses coefficients only at scales above R₁. Its stacked right factors have rank ≤q on this restriction. They can be masked subsets of the original blocks, with the original bounded left factors and column charges.

Then

    h−r−q−2m ≤ h/4.                                               (2)

Indeed let B project onto the kernel of the first part's generating matrix. The [two-entry projection estimate](SPARSE_LOCALIZATION.md) gives ‖|B|‖₂→₂≤1+6 log(2n+1) for r≤n, which suffices here. Use the [compressed trace test](THREE_ENTRY.md#2-the-compressed-trace-test) with the Gram matrices M_i of the second part. For M=Σ h_i M_i, set T₀=B(H_k(BMB)/k)² with k the largest power of three below cL/l for sufficiently small c. The fixed space contains the intersection of the two kernels, so tr T₀≥h−r−q. Masking only decreases the absolute column sums. The estimate S/k≤1/64 follows from S≲Z/R₁^(3/2) by choosing D large. The absolute operator estimate gives 2f ‖|T₀|‖₂→₂≤1/64. As usual bars inside the norm mean entrywise absolute values.

Project off the row space of the enlarged tail times T₀ on the right. This loses at most 2m in trace and at most 2hf√(2m) in error. Since 2/64+√2/8<1/4, the trace comparison proves (2). In particular for r≤2H and q≤h/2,

    h ≤ 8(H+m).                                                  (3)

## 2. Two exceptional sets

Fewer than n/6 columns have at most one entry through R₀. Fewer than n/6 have at most two through R₁. For the second assertion apply the preceding proof on those columns with no extra rows moved to the tail. The total rank loss for the two parts is at most the total middle width n/8, so

    h−n/8−m ≤ (2/64+1/8)h = 5h/32.

Since m≤n/256, h<n/6. For the first assertion the rows through R₀ have disjoint supports on these columns. Their row projector has entrywise absolute operator norm ≤1, since replacing each normalized nonzero row by its absolute values still gives an orthonormal list. Thus ‖|B|‖₂→₂≤2. Use k of order cL and S≲Z/R₀^(3/2) instead. The same dimension calculation applies.

## 3. Two targets per pair

After removing those two sets, each surviving column of degree at most four has at least two entries through R₀ and at least three through R₁. Let u be their number. Form disjoint items as follows.

* If all entries are through R₁, take the column alone and designate two of its rows through R₀.
* Otherwise there is exactly one entry above R₁. Group by its row index, including the block index. Make disjoint pairs within each group, dropping at most one column per group. In each member designate one row through R₀.

At most n/8 columns were dropped. Each item has at most two distinct designated rows, even when the two members designate the same row. Pick floor(m) rows uniformly without replacement through R₀, or all if fewer. Keep an entire item if all its designated rows were picked. With a available rows and b picked, two distinct targets survive with probability b(b−1)/(a(a−1)), and a single target with probability b/a. Since a≤2R₀, m tends to infinity and R₀≳m by the [unconditional bound](TRACE_FILTER.md), some choice keeps

    h ≳ (u−n/8) (m/R₀)²

columns. The estimate follows by linearity of expectation, with each item weighted by its number of columns.

Move the picked rows into the tail. Every retained column has at most two remaining entries through R₁. Each pair uses just one wider row, and the singletons use none, so the wider rank is ≤h/2. Formula (3) gives h≲R₁. Consequently

    u ≤ n/8 + O(R₁(R₀/m)²),
    (R₁/n)(R₀/m)² ≍ (g⁹ l/L³)^(2/3).

Adding the two exceptional sets proves (1). This is where selecting whole pairs matters. A selection of the same expected number of individual columns could leave all the wider labels distinct.

## 4. Five entries require two very wide scales

Suppose g≤K L^(1/4) and at least half the columns have at most five entries. There are at least c n columns with exactly five entries whose ordered scales, counting ties, satisfy

    x(2)≤R₀,      x(3)≤R₁,      x(4)≥δ_K n,      x(5)≥δ_K n.      (4)

Here c>0 is absolute and δ_K>0 may depend on K. All five magnitudes can be required to exceed f/5 in the original factors by first removing entries ≤f/5 from columns of original degree at most five. Apply the proof to those same columns. Every degree-five survivor lost nothing.

To see this, the two exceptional sets leave at least n/6 candidates. We have R₀=O_K(m), R₁=O_K(m l^(2/3)) and m≍_K n/√L. Columns of degree ≤5 entirely through R₁ number o(n) by [selection without replacement](THREE_ENTRY.md#4-how-widely-must-a-sparse-column-spread). Fix H=δ n>R₁. Among the remaining candidates with at most one entry above H, designate the last entry as the wide part, breaking ties arbitrarily. Its scale exceeds R₁ even when it is ≤H. All other entries are through H. Pair by the designated last row and lose at most n/8 columns. For each member select two targets through R₀. The designated last entry is outside R₀. Each pair now has at most four targets, so sampling as before keeps at least a constant fraction depending on K of the paired columns.

After moving sampled rows to the tail, at most two entries per column remain outside the designated last part. Use (3) with that part alone as the wider matrix. If the same original row is used in both parts on different columns, split its coefficients by the mask and keep its left column in both parts. Thus at most n/8+O_K(H+m) candidates had at most one entry above H. Taking δ sufficiently small leaves at least n/48 with two entries above H. Such columns necessarily have exactly five entries by the prefix counts. This proves (4).

### Repetition of the last two rows

Among all degree-five columns with x(2)≤R₀, x(3)≤R₁ and x(4)>R₁, one can delete O_K(R₁)=o(n) columns so that each unordered pair of last row indices occurs at most twice. Indeed group by that pair and pack disjoint triples, leaving at most two per group. Require one target through R₀ from each member. All three targets survive with probability bounded below in terms of K. Move the selected rows to the tail. The prefix now has at most two entries per column, and the wider rank on h kept columns is at most 2h/3. Consequently (2) gives h/12≤2R₁+2m. This bounds all the packed columns before sampling by O_K(R₁). Thus the positive fraction in (4) can be taken to use linearly many distinct pairs of very wide rows. This does not require the coefficients on those pairs to be proportional.

## 5. Growing support

Under the same bound on g, fix 0<η<3/8 and put s=⌊(3/8−η) l/log l⌋. All but at most n/8+o(n) columns satisfy at least one of the following conditions.

* They have more than s entries.
* After deleting the largest absolute coefficient above R₁, the remaining absolute mass above R₁ exceeds f. The mass is zero for an empty list.

Indeed, on columns violating both conditions discard the remaining wide mass, so that at most one wide entry remains. Pair by that row and retain the other columns as singletons. At most n/8 are lost. Target all but at most two prefix entries per member and sample floor(m) rows through R₁. Each item has at most 2s targets, so its survival probability is at least min(1,m/(4R₁))^(2s) for large n. Formula (3) bounds the kept count by O(R₁+m). Consequently the paired and singleton count before sampling, divided by n, is at most

    O_K(l^(2/3)/√L) · (C_K l^(2/3))^(2s) = L^(−4η/3+o(1)).

This mass statement is for the original factors, with the allowed deletion used once. It leaves open whether multiple wide entries can jointly evade the trace argument.

## Verification

[Lean](../Neo/FourEntry.lean) checks the dimension inequalities, two-target estimate, fraction and exponent arithmetic. [Tests](../experiments/four_entry.py) check the paired selections, noncommuting matrix estimates and five-entry triples. The graph input used in section 1 comes from [Theorem 1.3 of Gurel-Gurevich, Nachmias and Sachdeva](https://arxiv.org/pdf/2605.24130) via the signed unequal-weight reduction. The new matrix arguments are paper proofs. Priority is unverified.

[The local filter argument](FIVE_ENTRY.md) excludes the five-entry pattern forced in section 4 at the fourth-root order. It does not require repeated wide labels.
