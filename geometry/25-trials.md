# 25. How many one-bit test results are enough?

For each trial keep **only the agreement flag** from [Section 24](24-probes.md). Use fresh, independent random starting points every time. Consider two equally likely cases. One table is optimal. The other is obtained by changing one entry of an optimal table. The law of the flag is independent of the particular table and defect location in each case.

| Case | Probability the flag is one |
|---|---:|
| Optimal | $1/2$ |
| One changed entry | $1/2+8/N^2$ |

The test's job is to decide which case generated the sequence, with average success at least 75%. The sample unit is a trial of up to four queries. The input locations, the individual labels and any cache of previous labels are unavailable to the decision rule. This is a restriction on the recorded statistic, not a lower bound on direct inspections.

## Fourth-power sample cost

For $k$ flags, a necessary condition and a sufficient condition are

$$
\text{necessary}\quad N^4+256\le512 k,\qquad
\text{sufficient}\quad N^4\le16 k.
$$

The growth is therefore $\Theta(N^4)$ in the number of input states. For comparison, exact direct inspection of all $N$ labels suffices [without any reference](22-discovery.md).

**Necessary.** More generally, use probabilities $1/2$ and $(W+D)/(2W)$ with $0<D\le W$. Each flag has integer weights $(W,W)$ in the first case and $(W-D,W+D)$ in the second. The transcript weights $w_0,w_1$ have common total $(2W)^k$. For any decision rule, multiply the difference of those weights by the sign of its verdict and sum. Success of at least $3/4$ makes that sum at least $(2W)^k$. Cauchy–Schwarz and the product law give

$$
\sum_t (w_1(t)-w_0(t))^2
=2^k\left((W^2+D^2)^k-(W^2)^k\right).
$$

It follows that $(W^2+D^2)^k\ge 2(W^2)^k$. To avoid logarithms, use $c(c^k-a^k)\le k(c-a)c^k$ for $c\ge a>0$, with $a=W^2$ and $c=W^2+D^2$. This yields $W^2+D^2\le2kD^2$.

**Sufficient.** Score an agreement as $+W$ and a disagreement as $-W$. The sum has mean zero or $kD$ and variance at most $kW^2$. Test at the midpoint $kD/2$. An error requires a deviation of at least $kD/2$. Bounding the second moment gives error at most $4W^2/(kD^2)$ under either case. Substitute $W=N^2$, $D=16$ in both arguments.

[TrialBounds.lean](../Neo/Geometry/TrialBounds.lean) formalizes both arguments with integer sums, including the exact variance, `necessary_power`, `lower`, `upper` and `four_point_rate`. For statistical context see [Rigollet's MIT notes on finite testing and lower bounds](https://ocw.mit.edu/courses/18-s997-high-dimensional-statistics-spring-2015/501374d1714bfd55ff6345189b9c2e26_MIT18_S997S15_Chapter5.pdf).

## The exact answer for four input bits

Here $N=16$ and the two probabilities are $16/32$ and $17/32$. If the record has $j$ agreements in $k$ trials, compare $16^k$ with $17^j15^{k-j}$. Select the larger likelihood. With equal priors this minimizes errors separately on each transcript. There are $\binom{k}{j}$ transcripts of each type. The minimum error is

$$
\frac{1}{2\cdot32^k}\sum_{j=0}^k {k\choose j}
\min\!\left(16^k,\ 17^j15^{k-j}\right).
$$

| Number of independent flags | Best success |
|---:|---:|
| 464 | 74.9789647% |
| 465 | 75.0008231% |

**Exactly 465 trials are necessary and sufficient.** An additional sample can always be ignored, so the two inequalities at the boundary suffice. [TrialThreshold.lean](../Neo/Geometry/TrialThreshold.lean) proves `likelihood_iff`, `reliable_mono`, `binomial`, `sixteen_boundary` and `sixteen_threshold`. Lean multiplies each single-trial weight by 16 to match the general parameters $W=256,D=16$. The common factor cancels. The integer boundary is evaluated in the kernel with factorials, and [Python](question_checks.py) independently checks the simplified likelihoods. The displayed percentages are rounded.

The likelihood principle here minimizes error under an equal prior. For related tests with a fixed false-positive budget see [Berkeley's notes on likelihood ratio tests](https://stat210a.berkeley.edu/fall-2025/reader/hypothesis-testing.html).

[Overview](../information-and-geometry.md) · [Next, compare five observation models](26-comparison.md)
