# What the six tests can detect

**The restricted affine scan detected G1 and all four short-round generators in every trial, even at 4,096 rows.** The four-round case also triggered the byte-pair test while passing the individual byte tests. The altered 64-round schedule passed all six tests at every size. These outcomes show why detection of the planted effects provides limited evidence about other structural changes. See the [measured rates](RESULTS.md) and [interpretation](#reading-the-measured-results).

## Experiment and error budget

The [tables](RESULTS.md) summarize 20 seeds for each generator and size. Each seed supplies two independent panels of contexts. Row $i$ in each panel uses the same eight-byte big-endian encoding of $i$ as $m_i$, starting at zero. A sample of size $N$ concatenates the first $N/2$ rows of each panel. Thus T5 has $N-1$ consecutive comparisons (including the join) and $N/2$ matched comparisons. Contexts are sampled uniformly with replacement. Even across both panels the chance of any repeated context in a million rows is at most $\binom{2^{20}}2/2^{256}$ by the union bound.

All generators share each seed's contexts. Smaller panels are prefixes, and G1 reuses G0's digest. This pairs comparisons and makes results across sizes and generators dependent. The listed recipes have no parameter for $d$. I use those recipes as given, with no additional secret bytes. The tests only consume observations. Any inference for a generator with a fixed hidden value would be conditional on that value.

**Null assumption.** Conditional on the entire context design, all output rows are independent uniform 256-bit strings. Marginal uniformity and independence from one's own context alone would allow repeated or correlated rows. The stronger sampling null is necessary for these calibrations. G0 is a deterministic reference. Treating its distinct inputs as having independent random outputs is a modeling assumption. A deterministic function of the public inputs does not literally satisfy the conditional sampling null.

The family consists of T1–T6 for **one** generator, size and seed. Each primary test compares its internally adjusted p-value to $a=0.01/6$. Bonferroni's union bound gives family-wise error at most 0.01, allowing arbitrary dependence between tests. The simulation grid measures rejection rates. Pooling the grid to make a single discovery claim would require additional adjustment. Alternative decision rules are diagnostic and cannot trigger the primary decision. Indices start at zero. Bit $8b+j$ means bit $j$ counted from the low end of byte $b$ in digest order.

### Shared power calculation for fair bits

For $m$ independent binary observations, let $K$ count successes and let $\epsilon=|P(1)-1/2|$. Under the fair null, $K\sim\mathrm{Bin}(m,1/2)$. Write $p_B$ for twice the lower tail at $\min(K,m-K)$, capped at one. For $M$ comparisons use $\min(1,M\min p_B)$. Hoeffding's inequality gives a sufficient rejection threshold on absolute empirical bias of $\sqrt{\log(2M/a)/(2m)}$. The probability of falling short in the direction of a true effect is at most $\delta$ if the true bias exceeds that threshold by $\sqrt{\log(1/\delta)/(2m)}$. Consequently a sufficient sample count is

$$
B(M,\epsilon,\delta)=\left\lceil
\frac{(\sqrt{\log(2M/a)}+\sqrt{\log(1/\delta)})^2}{2\epsilon^2}
\right\rceil .
$$

Here and below logs without a base are natural. One affected comparison suffices. Dependence **between** comparisons does not change this argument. Power statements require the indicated alternative sampling model.

## T1 · Marginal bit counts

For each $j$, report $K_j$ ones, hence signed bias $K_j/N-1/2$. The statistic is $\max_j X_j^2$ with $X_j^2=(2K_j-N)^2/N$. Each score converges to $\chi^2_1$ by the binomial central limit theorem. Under the full null the 256 counts are independent, so the maximum's CDF is the single-score CDF raised to 256. The primary rule uses exact $p_B$ with Bonferroni. The tables also show the $\chi^2_1$ tail with Bonferroni and the Benjamini–Hochberg step-up rule on exact p-values.

For the latter, take the largest $k$ with $p_{(k)}\le ka/256$ and reject ranks through $k$, or none if there is no such rank. The Benjamini–Hochberg theorem controls false discovery rate under independence of the null p-values from one another and the other p-values. Under the complete null this equals the probability of any discovery. General mixed alternatives need not have that independence. $N\ge B(256,\epsilon,\delta)$ suffices for the primary rule and at least one step-up discovery. The asymptotic rule substitutes $\sqrt{\chi^2_{1,1-a/256}}/(2\sqrt N)$ for the empirical threshold in the same power argument.

## T2 · Byte and byte-pair occupancy

Test all 32 bytes separately and 32 preselected pairs, namely the 16 disjoint adjacent pairs $(2j,2j+1)$ and the 16 pairs $(j,j+16)$. These cover neighbors and corresponding positions in the two halves of the digest. Other pairs are outside the scan. With $k=256$ or $65{,}536$ categories, counts $H$ are exactly multinomial with probabilities $1/k$. For $L=\binom N2$, $p=1/k$, $C=\sum_b\binom{H_b}2$ and $Z=C-Lp$, the Pearson statistic is

$$
X^2=\frac{k}{N}\sum_b(H_b-N/k)^2=k-1+\frac{2k}N Z.
$$

The fixed-$k$ limit is $\chi^2_{k-1}$ by Pearson's theorem. The recorded asymptotic tails can be unreliable for sparse pairs (expected counts 0.0625, 1 and 16). The primary rule uses a conservative finite-sample upper tail. Put $v=p(1-p)$. Then

$$
F=E_0 Z^4
=L v(1-3v)+6\binom L2v^2+
36\binom N3(1-2p)pv+72\binom N4p^2v.
$$

To see this, expand the fourth power in centered equality indicators on unordered row pairs. Any vertex used only once gives zero by conditioning on the other rows. The surviving cases are one edge four times (Bernoulli fourth moment), two doubled edges (pairwise independence even with one shared endpoint), a triangle with one doubled edge, and a four-cycle. For the triangle use $(I-p)^2=v+(1-2p)(I-p)$ and centered triangle expectation $p^2-p^3$. A centered four-cycle has expectation $p^3-p^4$ since every proper edge subset is a forest with independent equalities. The order counts are $1,6,3\cdot12,3\cdot24$ respectively.

For $Z>0$ Markov's inequality gives $P_0(Z'\ge Z)\le F/Z^4$. Use one otherwise and cap at one. Take the maximum Pearson statistic within each group, multiply its tail bound by 32 and double the smaller group p-value. This trades sensitivity for validity at every occupancy. The recorded overall statistic is the winning group's Pearson score.

**Power.** For independent draws with category probabilities $q_b$, define $\epsilon^2=k\sum_b(q_b-p)^2$ and $s_j=\sum_b q_b^j$. The mean shift is $L\epsilon^2/k$. The variance of $C$ is $L s_2(1-s_2)+6\binom N3(s_3-s_2^2)$ by counting ordered pairs of edges with one common vertex. Here $s_2=(1+\epsilon^2)/k$ and
$s_3-s_2^2=\operatorname{Var}_{b\sim q}(q_b)\le\sum_b q_b(q_b-p)^2\le(p+\epsilon/\sqrt k)\epsilon^2/k$.
Let $V$ be the variance formula with this upper bound substituted. A sufficient $N$ is the first integer satisfying

$$
L\epsilon^2/k\ \ge\ (64 F/a)^{1/4}+\sqrt{V(1-\delta)/\delta}.
$$

This follows from Cantelli's one-sided variance inequality. For fixed error levels and $0<\epsilon\le1$, $N=O(\sqrt k/\epsilon^2)$ suffices by substitution ($F=O(N^4/k^2)$ once $N\ge\sqrt k$). The explicit inequality retains the price of the conservative calibration.

## T3 · Restricted affine scan

For each selected output/context byte pair, bin the low six bits of each into a $64\times64$ histogram. Use all 32 matching byte positions plus $(7,3),(11,3),\ldots,(31,3)$ in (output, context) order. The extra seven comparisons include the low byte of every output word against the low byte of the first input word. This choice favors the planted short-round family.

For each side select all $6+15+20=41$ nonzero masks of weight at most three. A length-two Fourier transform maps $(x,y)$ to $(x+y,x-y)$. Applying it along all 12 binary axes gives the Walsh coefficients

$$
W_{uv}=\sum_i(-1)^{\langle u,y_i\rangle\oplus\langle v,c_i\rangle}.
$$

The statistic is the largest absolute coefficient. The reported bias is $|W|/(2N)$. Conditional on any contexts, a nonzero output mask makes $(N-W)/2$ exactly fair binomial. Use $M=39\cdot41^2=65{,}559$ in the shared rule. At 95% power the sufficient count is $\lceil17.9683/\epsilon^2\rceil$ (rounded constant upward), or 128 rows for $\epsilon=3/8$ and 288 for $1/4$. Time is $O(39(N+12\cdot2^{12}))$ and workspace is $O(N+2^{12})$ for fixed row width, processing one histogram at a time. For comparison all pairs of nonzero masks of weights one through three would give $(\sum_{j=1}^3\binom{256}j)^2=7{,}819{,}942{,}445{,}056$ scores. No power guarantee extends to an unscanned mask.

## T4 · Full-output collisions and support

Use all 32 bytes to verify every tie after sorting 64-bit prefixes. Let $D$ denote distinct rows and $C=\sum_x\binom{H_x}2$ equal pairs. For a uniform support of size $S$, the exact occupancy distribution is multinomial. In particular
$P(D=d)=(S)_d {N\brace d}/S^N$ by partitioning the rows into nonempty classes and assigning distinct labels (falling factorial and Stirling number of the second kind). Summing occupied-cell indicators gives
$E D=S[1-(1-1/S)^N]$. The occupancy estimate inverts this mean by bisection. For any independent draws from $q$, $E C=L\sum_x q_x^2$, so $L/C$ estimates inverse collision probability, which equals $S$ for uniform support. Both estimates are unstable with few repeats. With no repeats both are recorded as missing. Neither estimates the literal number of positive-probability cells for an arbitrary nonuniform law.

Under uniform sampling $E C=\lambda_S=L/S$ and $\operatorname{Var}C=\lambda_S(1-1/S)$ by pairwise independence. Write $S_0=2^{256}$. For feasible $N$, use the Markov bound $p=\min(1,\lambda_{S_0}/C)$ for $C>0$ and one for $C=0$. When $\lambda_{S_0}>a$, the code also uses a Poisson upper tail plus the Chen–Stein dependency-neighborhood error bound

$$
e_S=2\min(1,\lambda_S)(4N-7)/S.
$$

Indeed each of the $L$ pair indicators has $2N-3$ neighbors including itself. The products of means sum to $L(2N-3)/S^2$, and the joint probabilities with other neighbors sum to $L(2N-4)/S^2$. Indicators outside this neighborhood are independent of that pair. The Chen–Stein total variation bound multiplies the sum by at most $2\min(1,1/\lambda_S)$. Taking the smaller of two upper bounds on the same tail remains valid.

**Power.** Parameterize compression by $\epsilon=S_0/S-1$. With $\lambda_{S_0}\le a$, one repeat rejects. The exact power is $1-\prod_{j=0}^{N-1}(1-j/S)$ for $N\le S$ and one thereafter. Since $1-x\le e^{-x}$, $N(N-1)\ge 2S\log(1/\delta)$ suffices in this regime. For larger null means choose an integer $h$ with Poisson upper tail at $h$ plus $e_{S_0}$ at most $a$. Increase $N$ until the upper tail at $h$ for mean $(1+\epsilon)\lambda_{S_0}$ **minus** $e_S$ is at least $1-\delta$. For small relative changes in the birthday regime the mean gap is $\epsilon\lambda_{S_0}$ versus noise of order $\sqrt{\lambda_{S_0}}$. Thus the Poisson normal limit gives sample scale $\sqrt{S_0}/\epsilon$ at fixed power and level.

| Uniform support | Approximate sufficient rows for 95% power | Rejection threshold |
|---|---:|---:|
| $2^{255}$ | $2.636\times10^{39}$ | 48 pairs |
| $2^{200}$ | $3.103\times10^{30}$ | 1 pair |
| $2^{128}$ | $4.516\times10^{19}$ | 1 pair |

For the first row use $N\approx\sqrt{60S_0}$, giving means 30 and 60. Summing the Poisson tails from 48 gives 0.0014883 and 0.9508233, with errors below $10^{-35}$. The last two rows use $\sqrt{2S\log20}$ rounded up at the displayed precision. All are infeasible here. The first repeat scale alone for $2^{255}$ would give an appreciable false-alarm probability under full support.

This limit extends beyond T4 for an unknown uniformly random subset. Averaged over that subset, conditional on no repeats, every ordered tuple of distinct values is equally likely under both models by symmetry. Total variation is therefore at most the sum of their repeat probabilities, bounded by $L/S+L/S_0$. For $N\ll\sqrt S$, no test has appreciable advantage on average over such subsets. Known structure can make a particular subset far easier to distinguish.

## T5 · Consecutive and matched sign correlations

For each bit set $X_i=(-1)^{y_i[j]}$ and report the mean of $X_i X_{i+1}$ over the $N-1$ edges of the sequence and of $X_i X_{i+N/2}$ over the $N/2$ matched rows. Each group keeps the signed value of largest magnitude. The overall score comes from the group with smaller adjusted p-value. This measures correlation relative to the known null mean zero and variance one. Marginal bias alone can cause a signal, since independent signs of common mean $b$ have expected product $b^2$.

For each path, the initial sign and the sequence of products determine all signs bijectively. Thus the products are independent fair signs under the null, despite overlap. Matched edges are disjoint and have the same null law. For either group $m(1-\hat\rho)/2$ is fair binomial. Use $M=512$ across both groups with no assumption of independence between groups. If the relevant products are independent under the alternative with $|E X_i X_{i'}|=2\epsilon$, then $N\ge 1+B(512,\epsilon,\delta)$ suffices for lag or $N\ge 2B(512,\epsilon,\delta)$ for matched pairs, rounding to even. Arbitrarily dependent products admit no such guarantee from their mean alone.

## T6 · Longest constant runs

Record each bit's longest constant stretch $R_j$, the count with $R_j=N$ and the maximum $R$. Counting zero runs between sign changes computes each length minus one. Packed 16-bit lookup tables account for interior runs and neighboring boundaries. Whole zero words are merged to handle longer stretches.

For a fixed bit, $P(R_j=N)=2^{1-N}$. For the complete exact null at threshold $r\ge2$, let $f_t(s)$ be the probability of no length-$r$ run through time $t$ and final run length $s<r$. Start with $f_1(1)=1$ and other entries zero. A flip gives $f_{t+1}(1)=\sum_s f_t(s)/2$ and a repeat gives $f_{t+1}(s+1)=f_t(s)/2$ for $s+1<r$. Thus $P(R<r)=(\sum_s f_N(s))^{256}$ by independence. The implemented tail bound is faster. A run of at least $r$ from the beginning has probability $2^{1-r}$ and each later start requires a flip then $r-1$ repeats, probability $2^{-r}$. A union bound gives

$$
P(R\ge r)\le\min(1,256(N-r+2)2^{-r}).
$$

**Power.** A permanently stuck bit is detected with certainty once $N\ge\lceil1+\log_2(256/a)\rceil=19$ (20 in the even design). Exact T1 has the same cutoff on a constant bit. The gain comes from *local* runs. At the three experimental sizes the shortest guaranteed detectable runs are 30, 34 and 38 by the bound above. A planted stretch occupying fraction $\epsilon$ of the sample gives power one if $\lfloor\epsilon N\rfloor$ reaches that cutoff, equivalently use the first $N$ satisfying the displayed bound at $r=\lfloor\epsilon N\rfloor\ge1$. For stochastic persistence suppose independent repeat decisions with probability $q=1/2+\epsilon$. Each disjoint block of $r$ observations is constant with probability $q^{r-1}$. A sufficient sample size is the first $N$ for which some $r$ meets the null cutoff and $\lfloor N/r\rfloor q^{r-1}\ge\log(1/\delta)$, by bounding the probability that all blocks fail by an exponential.

## Reading the measured results

- **G0 and G2b.** Neither triggered any primary test at any size. G2b changes the two right rotations in the schedule's $\sigma_0$ from $(7,18)$ to $(8,19)$, retaining the right shift by three. The separate implementation tests confirm different digests. These statistics found no reliable marker of that difference. At a given size, zero hits in 20 independent seed trials gives a one-sided 95% binomial upper confidence bound of $1-0.05^{1/20}=13.9\%$ on the hit probability, by solving $(1-p)^{20}=0.05$. Likewise 20/20 gives a lower bound of 86.1%. These bounds are pointwise. Nested sizes cannot be pooled as 60 independent trials. There is no basis here to declare G2b undetectable at every feasible size.
- **G1.** Only T3 rejected, in 20/20 trials at each size. The winning masks always compared bit zero with bit zero. Overwriting with probability $3/4$ gives match probability $3/4+(1/4)(1/2)=7/8$ under the reference model. The bias is **$3/8$**, correcting the stated $1/4$ while preserving the generator. The measured mean biases were 0.37604, 0.37476 and 0.37507. Since both the context bit and the original bit are fair and independent in this model, the replacement preserves the output's marginal law. Output-only tests should have null behavior.
- **G2 with one to three rounds.** T1, T2, T3, T5 and T6 each rejected every seed from 4,096 rows onward. Each round shifts the prior first and fifth working words along two four-word registers, inserting two new words. After $R\le4$ rounds, $2(4-R)$ words are still constants, including after the fixed initial words are added back. T6 measured exactly 192, 128 and 64 constant bits respectively. Both T5 components respond to the constants. These hits provide no independent evidence of memory across draws. T1's two diagnostic rules agreed on whether any bit was detected.
- **G2 with four rounds.** Only T2 pairs and T3 rejected, both in 20/20 seeds at all sizes. In each of the first four rounds the new first and fifth words each equal a fresh uniform 32-bit message word plus an offset determined by earlier words, modulo $2^{32}$. This makes every active word marginally uniform. The two words inserted in round one share the same message word and differ by a fixed offset. Their low bytes still differ by a fixed offset modulo 256 after shifting and adding back constants. At four rounds these are bytes 15 and 31, occupying only 256 of 65,536 pair categories. For each $R=1,\ldots,4$ the low bit of byte $4R-1$ equals the low bit of context byte 3 up to a fixed flip. This explains T3's perfect absolute bias of $1/2$.
- **T4 across the short rounds.** The first register retains all $R$ inserted words in reverse order. Their mapping from the first $R$ input words is triangular with a unit coefficient on each fresh word, hence bijective. The other register is determined by those same inputs. The support is exactly $2^{32R}$ with equal masses. For $R=1$, the expected pair counts $L/2^{32}$ are 0.00195, 0.500 and 128. The Poisson repeat probabilities $1-\exp(-L/2^{32})$ are about 0.195%, 39.35% and effectively 100%. Observed rates were 0%, 40% and 100%. For $R\ge2$ even the largest sample has repeat probability at most $L/2^{64}<3\times10^{-8}$ per trial. No repeats were observed there.

A clean result limits only the effects to which these statistics are sensitive. For example, an independent draw uniform on the even-parity half of the output space has uniform marginals on any 255 bits, because each assignment has exactly one completion. All measured single-coordinate and byte-pair laws are then unchanged, as are individual scanned affine laws for independent contexts. The joint dependence between statistics can change, but there is no individual mean shift for those scans. T4 faces the infeasible half-support scale, while measuring full parity directly would separate this particular alternative. A comparison against known reference outputs can likewise expose a deterministic implementation difference. Passing this suite cannot certify a generator's structure or exclude uncatalogued deviations.

## Reproduction and data dictionary

Run from the repository root with the supplied interpreter.

```sh
/home/sdancer/neo/.venv/bin/python -m unittest -v
/home/sdancer/neo/.venv/bin/python run_tests.py
/home/sdancer/neo/.venv/bin/python run_tests.py --render
```

The second command produces both files. The third only checks the saved grid and rebuilds the tables. The full single-process run including rendering took **147.24 seconds** on the available CPU. This is a measurement on this host, with no timing guarantee for different hardware. No subsampling was used. The scalar implementation handles general padding and multiple blocks. The batch path shares its compression arithmetic and specializes padding to 40-byte messages. Validation covers one deterministic random vector at every length 0 through 200, plus direct scalar comparisons for all batch variants.

Each line of [measurements.jsonl](measurements.jsonl) identifies generator, $N$ and seed (0–19). Under `scores` each test has `stat`, within-test adjusted `p` and `reject`. Multiplying `p` by six and capping at one gives the suite-adjusted p-value. Floating-point zeros for tiny tails indicate underflow. T1 saves all counts and step-up discoveries. T2 saves per-group maxima, their positions and both calibrations. T3's witness lists output byte, output mask, context byte, context mask and signed coefficient. T4 records distinct count and both support estimates. T5 saves the two group winners. T6 includes all run lengths.

Inputs occupy 32 bytes per row per array. T1, T5 and T6 share bit-transposed bytes and adjacent differences where applicable. At fixed width these scans take linear time and space. T2 uses one histogram at a time and costs $O(32(N+256)+32(N+65536))$. T4 uses sorting with typical $O(N\log N)$ time and linear workspace, including full-row verification of tied prefixes. The driver holds one seed's panels at a time.
