# Exact recovery with unchanged output frequencies

There are q distinct output words, each occurring b times, and N = qb rows. A prescribed label takes k values equally often, with k dividing q. A repair changes only the output words and preserves every word's frequency. After repair, a deterministic decoder must read the correct label on every row. The decoder may be chosen freely.

Let t be the fewest prediction errors on the original table, R the fewest changed rows in a repair, and H the fewest flipped output bits when words are binary. All three are counts. The two minimum costs may use different repairs. The model permits arbitrary reassignment of words to rows.

## Theorem 1 — Cost of simultaneous recovery

For counts n(i,y) of label i at word y,

$$
t=N-\sum_y\max_i n(i,y),\qquad
R=N-\max_{d}\sum_y n(d(y),y),\qquad t\le R\le 2t,
$$

where the second maximum uses exactly q/k words for each label. Thus k = 2^r covers joint recovery of r uniformly distributed bits.

**Proof.** Majority at each word minimizes ordinary errors. After a repair each label needs exactly q/k words by counting rows. For such a decoder all original mistakes must move. Keep all correct rows and fill the remaining slots of each label with its mistaken rows. The counts match, proving the formula.

Start with a majority decoder. If label i has s more words than its quota, at least sb rows at those assigned words have other labels, since there are only N/k rows of label i. Summing positive excesses gives at most t/b surplus words. Reassign them to deficient labels. Each reassignment adds at most b mistakes. This gives the upper bound. ∎

## Theorem 2 — Sharp binary bound

For k = 2 write e = t/N. Then

$$
e\le R/N\le \frac{2e}{1+2e}.
$$

The upper curve is sharp in the limit even for Boolean cubes with powers of two for both q and b.

**Proof.** Write q = 2h. Exchange label names so a majority decoder assigns h+j words to zero, with j nonnegative. Let A count its errors on these words and C its remaining errors. Balance implies A−C = jb and A+C = t. Switch the j words with the largest error counts in the zero group. Their combined errors are at least jA/(h+j). This is optimal because those words have the smallest cost of switching, and extra switches in opposite directions cannot improve a majority decision. Ties are harmless. Hence

$$
R\le t+jb-2jA/(h+j)=\frac{h(t+jb)}{h+j}.
$$

Put x = j/(2h). Dividing by N gives (e+x)/(1+2x), increasing in x for e ≤ 1/2. Since x ≤ e the result follows.

For sharpness take j = floor(2he), set C = 0 and distribute jb ones as evenly as possible across h+j zero-majority words. Choose b even, so no count exceeds b/2. The other h−j words are pure ones. The actual error fraction is x. Rounding changes the sum of the largest j counts by at most j, so the normalized gap from the upper curve at x is at most 2j/N. Let h and b grow through powers of two. The lower bound is attained for even b by using h words of each majority with the same minority count per word. ∎

## Theorem 3 — Exact finite envelope

For fixed h,b,t, the largest possible R is the following integer maximum. For every j from 0 to h set

$$
A=(t+jb)/2,\qquad C=(t-jb)/2.
$$

Keep only integers A,C satisfying

$$
0\le A\le(h+j)\lfloor b/2\rfloor,\qquad
0\le C\le(h-j)\lfloor b/2\rfloor.
$$

Write A = (h+j)u + r with 0 ≤ r < h+j. Then

$$
R_{\max}=\max_j 2\big(A-ju-\min(j,r)\big).
$$

An empty maximum means the prescribed mistake count cannot occur.

**Proof.** Every table supplies a feasible j by Theorem 2. For that j, let L be the sum of the largest j minority counts in the zero group. The optimal cost is t+jb−2L = 2(A−L). Moving one unit from a largest count to a smallest count when they differ by at least two never increases L. Indeed, any j-subset containing only the recipient of the two could previously have gained at least two by taking the donor instead. Iteration terminates because the sum of squares decreases. The evenly distributed counts give L = ju + min(j,r). Conversely use those counts and distribute C arbitrarily within its capacity in the other group. The balance equation gives exactly N/2 ones, so the claimed value is attained. ∎

**Example.** Eight words occurring four times each have respective one-counts (1,1,1,1,0,4,4,4). Majority makes four mistakes. It predicts zero on five words. Changing one of the first four decisions adds two mistakes, so preserving the histogram costs six rows. Theorem 3 shows this is worst possible for t = 4 at this size.

## From row counts to Hamming distance

For a fixed balanced binary decoder form two multisets. L contains the observed words of true zeros decoded as one. U contains those of true ones decoded as zero. Their sizes agree. The least bit cost for this decoder is twice the minimum total Hamming distance of a bijection from L to U.

**Proof.** Swap the observed words of matched rows to attain this cost. Conversely, trace the moves of true zeros as directed edges between words. Net supply is L and net demand is U, counting multiplicities. Following edges decomposes the moves into supply-to-demand paths and cycles, by pairing incoming and outgoing edges at each vertex until only the prescribed endpoints remain. The triangle inequality bounds each path below by its endpoint distance. The true ones require the reverse transport and obey the same bound. ∎

## Theorem 4 — Distance between two ambiguous outputs

Use every m-bit output word with the same positive even multiplicity b. Start with a balanced binary decoder and all rows correct. Choose oppositely labelled words u,v and exchange one target label at each to form the test table. Labels are fixed from this point on. Then

$$
t=R=2,\qquad H=2\,d_{\rm Ham}(u,v).
$$

**Proof.** Each affected word contributes one majority error, including when b = 2. Swapping those two rows' output words repairs the table. For the lower bound, draw an undirected edge for every moved true-zero row between its old and new words. The parity of each vertex degree equals the parity change in its count of true zeros. Every repaired word has either zero or b true zeros, both even. Initially exactly u and v have odd counts. They must be in the same connected component since every component has an even number of odd-degree vertices. A path between them costs at least their Hamming distance. True ones give a second disjoint set of moves with the same lower bound. ∎

**Consequence.** For any table on m-bit words, R ≤ H ≤ mR. Both bounds are attained by this family, at adjacent and antipodal words respectively. A permutation of the output alphabet can realize either geometry without changing the joint counts up to relabeling. The result isolates exactly which part of the cost depends on the chosen coordinates.

## Corollary — All ambiguous sets at multiplicity two

Suppose b = 2 and the binary target is balanced. Let D contain the words with one row of each label. Its size is even since the number of true zeros is q, which is even. Then R = t = |D| and H equals twice the minimum total Hamming length of a perfect pairing of D. An empty pairing has cost zero.

**Proof.** For each label the move graph in Theorem 4 has odd vertices precisely D. Add a temporary vertex connected once to each odd vertex. All degrees are now even. Traverse Euler circuits in each nonempty component and delete the temporary edges. The resulting trails pair the odd vertices, with any leftover cycles costing a nonnegative amount. Thus each label costs at least the minimum pairing length. Conversely, for each optimal pair swap the output word of the zero row at one end with that of the one row at the other end. This makes both words pure at the stated cost and changes exactly one row at each ambiguous word. ∎

This need not extend to b = 4. In the three-bit cube take counts of ones in lexicographic order (1,1,0,0,4,4,3,3). The four odd words pair at total length two along the last coordinate. Yet H = 8. Keeping the majorities requires two matches from {000,001} to {110,111}, each of distance at least two, and this is attainable. Changing any majority requires switching at least two decisions to preserve balance, adding at least four row errors to the original four. Thus H cannot fall below eight.
