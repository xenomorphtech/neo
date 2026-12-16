# Minimum XOR differences and additive carries

For independent draws from the nonzero 256-bit vectors, the expected minimum weight is 72.673 at $2^{20}$ mask evaluations and 14.739 at $2^{90}$. At the latter budget the 5th and 95th percentiles are 14 and 15. Requiring all eight words to have weight one or two gives a 3.9184% chance of any hit at that budget. Matching one specified nonzero vector has the same cost for every target weight.

## 1. The independent-draw curve

Write $N=2^{256}$, $S=N-1$ and $M=\lfloor q^2/2\rfloor$. The floor gives an integer draw count at odd $q$. Every grid point has even $q$. Evaluations are of the mask function. Choose the minimum over an empty family to be $+\infty$.

For a family $A$ of nonzero vectors let $a_j$ count its members of weight $j$, $C_j=\sum_{i=0}^j a_i$, and $K=C_{256}$. Put $H(C)=1-(1-C/S)^M$. For the minimum $W_A$ among the sampled members,

$$
\Pr(W_A\le j)=H(C_j),\qquad
\Pr(W_A=+\infty)=1-H(K).
$$

**Proof.** A single draw avoids the $C_j$ target vectors with probability $1-C_j/S$. Independence gives the $M$th power for simultaneous avoidance. Taking consecutive differences of the CDF gives every finite point mass. In particular, the unrestricted survival function at $w\ge1$ has numerator $\sum_{k=w}^{256}\binom{256}{k}$ in each of its $M$ factors.

For $K>0$, the conditional CDF given a hit is $H(C_j)/H(K)$. The tail-sum identity for a bounded nonnegative integer gives

$$
E[W_A\mid W_A<\infty]=\sum_{j=0}^{255}\left(1-\frac{H(C_j)}{H(K)}\right).
$$

For $K=S$ this is the unconditional mean. For any proper family the extended unconditional mean is infinite at finite $M$. Each reported percentile is the least integer where the corresponding CDF reaches the specified level, with infinity allowed. The JSON uses `null` for infinite percentiles.

### Unrestricted minimum

The exponent grid takes steps of four through 88 and includes the requested endpoint 90.

| $\log_2 q$ | Mean | 5% | 95% |
|---:|---:|---:|---:|
|20|72.673|70|74|
|24|67.105|65|69|
|28|62.071|60|64|
|32|57.462|56|59|
|36|53.201|51|54|
|40|49.236|48|50|
|44|45.524|44|47|
|48|42.043|41|43|
|52|38.747|37|40|
|56|35.635|34|37|
|60|32.685|31|34|
|64|29.887|29|31|
|68|27.246|26|28|
|72|24.696|24|25|
|76|22.311|21|23|
|80|19.981|19|21|
|84|17.799|17|18|
|88|15.737|15|16|
|90|14.739|14|15|

### Structured families

The following polynomials have coefficient $a_j$ at $z^j$. Words are aligned, indexed from 0 through 7, with bit 0 least significant in each word.

| Family | Counting polynomial |
|---|---|
| Unrestricted | $(1+z)^{256}-1$ |
| Any one word | $8((1+z)^{32}-1)$ |
| Low $b$ bits of any one word | $8((1+z)^b-1)$, $1\le b\le32$ |
| Each word of weight one or two | $(32z+496z^2)^8$ |
| One word repeated eight times | $(1+z^8)^{32}-1$ |

**Proof.** Choosing $j$ bits in a block of size $b$ gives $\binom bj$ choices. A nonzero one-word pattern identifies its unique occupied word. For spread vectors the eight word choices are independent in the count, with $\binom{32}{2}=496$ two-bit choices per word. For repetition each selected bit of the base word contributes eight to the total weight. If the occupied word is prescribed, remove the factor eight from the one-word counts.

At $q=2^{90}$ both unconditional percentiles are infinite for each structured family. Conditional on finding a member, the results are as follows. The final column gives the cost exponent at which the chance of any member first reaches one half.

| Family | Hit probability | Conditional mean | Conditional 5%, 95% | $\log_2 q_{1/2}$ |
|---|---:|---:|---:|---:|
| One word | $2.274\,10^{-13}$ | 16.0000 | 11, 21 | 110.736 |
| Low 4 | $7.941\,10^{-22}$ | 2.1333 | 1, 4 | 124.782 |
| Low 8 | $1.350\,10^{-20}$ | 4.0157 | 2, 6 | 122.738 |
| Low 16 | $3.469\,10^{-18}$ | 8.0001 | 5, 11 | 118.736 |
| Spread | 0.0391842 | 15.5087 | 14, 16 | 92.058 |
| Repeated | $2.842\,10^{-14}$ | 128.0000 | 88, 168 | 112.236 |

### Half-probability budgets

The unrestricted family contains all the others. A named family is reachable as soon as one of its members occurs among the draws. For a target set of size $0<C<S$, solving $H(C)\ge1/2$ gives the exact first integer budgets

$$
m_*=\left\lceil\frac{\log(1/2)}{\log(1-C/S)}\right\rceil,\qquad
q_*=\left\lceil\sqrt{2m_*}\right\rceil.
$$

For $C=S$ one draw suffices. For $C=0$ the event is impossible. Using $C=a_j$ gives the cost of a hit of **exactly** weight $j$. Using $C=C_j$ gives the cost of a minimum **at most** $j$. These two thresholds are stored for every supported weight in every family. For a gap between supported weights the latter threshold stays constant.

| Named family | $C$ | Smallest $q$, in mask evaluations |
|---|---:|---:|
| Single bit | 256 | 25040741831125073529519644150354063941 |
| Weight two in one word | $8\cdot496$ | 6360354785463734320805223654533162780 |
| Low 4 in one word | $8(2^4-1)$ | 36574344420187791171494220381996893091 |
| Low 8 in one word | $8(2^8-1)$ | 8870581484244363236437880263095073717 |
| Low 16 in one word | $8(2^{16}-1)$ | 553331670187040959845037206126702364 |
| Exactly two in every word | $496^8$ | 6619732914697684085871227480 |
| One or two in every word | $528^8$ | 5155033396924854104672977267 |
| One bit in each of two adjacent words | $7\cdot32^2$ | 4732255394980650014083491082815982850 |

Adjacency here follows the linear order of words. There are seven boundaries and 32 independent choices of bit on each side. Cyclic adjacency changes the factor seven to eight. The budget counts evaluations, with all pairs of returned values available by hypothesis. The actual number of unordered pairs is $m=\binom q2$. For comparison the JSON also inverts $m\ge m_*$ exactly under the independent-draw law.

## 2. What carries over to pairwise mask differences

For an arbitrary public $h$ there is no distribution-free closeness guarantee. A constant function produces only zero. The following bound assumes that the queried masks $X_i=h(a_i)$ are independent uniform vectors. This holds in a random-function model on distinct fresh inputs, including adaptively chosen fresh inputs at a fixed evaluation budget.

For a fixed set $A$ of $C$ vectors and an edge $e=\{i,j\}$, write $I_e=1_{\{X_i\oplus X_j\in A\}}$, $p=C/N$. Each edge difference is uniform on the whole space. Conditional on being nonzero it is uniform on the $S$ nonzero vectors. Two distinct edges are independent, even if they share an endpoint, as conditioning on that endpoint leaves two independent uniform masks. Joint independence fails around cycles because the XOR of the edge differences on each cycle is zero.

Thus $Z=\sum_e I_e$ has mean $\lambda=mp$ and variance $mp(1-p)$. Cauchy–Schwarz on $Z\,1_{\{Z>0\}}$ and the union bound give

$$
\frac{\lambda}{1-p+\lambda}\ \le\ \Pr(Z>0)\ \le\ \min(1,\lambda)
$$

for $0<p<1$. Taking $A=\{0\}$ bounds the probability of a repeated mask by $m/N<2^{-77}$ throughout the requested single-user grid. This controls the possible zero difference. Repeated **nonzero** edge differences can occur with all masks distinct.

A sharper comparison for the rare families is

$$
\left|\Pr(Z=0)-(1-p)^m\right|
\le q\binom{q-1}{2}p^2 .
$$

**Proof.** Order the edges. For the current edge $e$, let $B$ mean that all previous edges disjoint from $e$ missed. Let $T$ mean some previous incident edge hit and let $s$ count these previous incident edges. The edge event $I_e=1$ is independent of $B$. For $F=B\setminus T$, the difference $\Pr(I_e=1,F)-p\Pr(F)$ is the difference of $p\Pr(B\cap T)$ and $\Pr(I_e=1,B\cap T)$. Each is between 0 and $sp^2$, the second by pairwise independence. The recursion for the probability of missing through the current edge therefore differs from multiplying the previous miss probability by $1-p$ by at most $sp^2$. Iteration adds at most $\sum s\,p^2$. Each unordered pair of incident edges has a unique common endpoint, giving the stated count.

For $A$ excluding zero, put $p'=C/S$. To compare directly to the plotted miss probability $(1-p')^M$, add $m|p'-p|+(M-m)p'$ to this bound, capping the result at one. This follows by changing one independent trial probability or appending one trial at a time. At $mp=O(1)$ the incident-edge term is $O(1/q)$. These are eventwise bounds for each family or cumulative weight cutoff. The independent curves are exact for their stated draw model. Applying them to a particular deterministic $h$ is a heuristic.

### Pooled users

With all cross-user pairs usable, $u$ users and $q$ evaluations per user give $Q=uq$ pooled evaluations. Substitute $Q$ for $q$ throughout the curves and bounds under the same mask assumptions. The half-probability threshold per user is $\lceil q_*/u\rceil$. For example, $u=256$ and $q=2^{90}$ give an unrestricted mean of 10.9354 and percentiles 10 and 12. This pooling assumes the cross-user differences can be expressed in a common frame. For two distinct secrets the raw masked values also contribute their secret XOR, and repeated queries to the same $h$ return the same mask.

## 3. Exact carry counts

Let $L$ be the bit width, $d_i$ the independent fair bits of $d$, and $a_i$ the bits of a fixed increment. Starting at $c_0=0$, the emitted XOR bit and next carry are

$$
x_i=a_i\oplus c_i,\qquad c_{i+1}=\left\lfloor(d_i+a_i+c_i)/2\right\rfloor.
$$

**Proof.** The bit of the sum is $d_i\oplus a_i\oplus c_i$. XOR with $d_i$ leaves $x_i$, and the quotient by two carries to the next position. Both possible final carries are accepted because arithmetic is modulo $2^L$.

Weighting each transition by $z^{x_i}$ and counting its possible input bits gives two matrices, indexed by incoming carry along rows and outgoing carry along columns,

$$
T_0=\begin{pmatrix}2&0\\z&z\end{pmatrix},\qquad
T_1=\begin{pmatrix}z&z\\0&2\end{pmatrix}.
$$

Then the exact weight probability generating function is

$$
G_a(z)=2^{-L}(1,0)\left(\prod_{i=0}^{L-1}T_{a_i}(z)\right)(1,1)^{\mathsf T},
$$

with matrices in low-to-high order. Matrix multiplication enumerates each possible input exactly once, retaining its carry between positions. Restricting transitions to a prescribed output bit at each position counts the probability of a specified full XOR vector as well.

* **Single power $a=2^k$.** Set $s=L-k$. The affected bits form a run starting at $k$. For $1\le j<s$, $\Pr(W=j)=2^{-j}$, and $\Pr(W=s)=2^{1-s}$. To reach length $j$, the first $j-1$ source bits starting at $k$ must all be one. For $j<s$ the next bit must be zero to end the run. At the upper boundary either value of the last bit ends the observable run.
* **Two set bits $k<l$.** The product is $T_0^k T_1 T_0^{l-k-1} T_1 T_0^{L-1-l}$. It retains a carry arriving at the second set bit, including when the bits are adjacent.
* **Top bit and low set $B$.** Set $a_i=1$ precisely for $i\in B\cup\{L-1\}$ in the product. The final $T_1$ counts top-bit toggling or cancellation from the incoming carry.
* **Reflection $d\mapsto n-d$.** Write $\bar v=2^L-1-v$ for width-$L$ complement and take $s=\bar n=(r-1)\bmod 2^L$. Then $n-d=\overline{d+s}$ modulo $2^L$, so the reflected XOR image is the bitwise complement of the additive image for $s$. Its weight law is $z^L G_s(1/z)$. In the recurrence, use addend $s$ and emit $1-x_i$. This gives the full law for every $r$, including even $n$, where the two solutions of $2d=n\bmod 2^L$ have zero image.

### Word confinement, weight cutoffs and carry freedom

For either map let $y_i$ denote its emitted bit. To count images supported in word $v$, discard transitions with $y_i=1$ outside $v$, and set $z=1$. Sum the result over the eight words and subtract seven times the zero-image count. Every nonzero confined vector identifies a unique word. This convention includes the empty support. For a weight cutoff $t$, sum the coefficients of degrees $0,\ldots,t$ in the generating function.

For either map, the actual increment is $\delta_{\rm eff}=y_{\rm result}-d\bmod 2^L$, where $y_{\rm result}$ is the transformed integer and $\kappa=y_{\rm result}\oplus d$. The identity $d+\kappa=(d\oplus\kappa)+2(d\mathbin{\&}\kappa)$ implies
$\kappa=\delta_{\rm eff}$ exactly when $d_i y_i=0$ at every $i<L-1$. Discard the other transitions there. An overflow out of the top bit has no effect on this test. For fixed addition an equivalent test sets $d_i=0$ at each set bit of the increment below the top bit, giving probability $2^{-\mathrm{wt}(a\bmod 2^{L-1})}$. For reflection the increment being compared is $(n-2d)\bmod 2^L$, which varies with the input.

The table uses $L=256$. Listed positions denote set bits in a fixed increment. The top-plus-low example and the choice $r=2^{129}+19$ instantiate parameters left open in the question. For the final row each entry is an exact count divided by $N$.

| Increment or map | One word | Weight $\le8$ | Weight $\le16$ | Carry-free |
|---|---:|---:|---:|---:|
| 0th bit | $1-2^{-32}$ | $255/256$ | $65535/65536$ | $1/2$ |
| 31st bit | $1/2$ | $255/256$ | $65535/65536$ | $1/2$ |
| 255th bit | 1 | 1 | 1 | 1 |
| 0, 1 | $1-3/2^{32}$ | $127/128$ | $32767/32768$ | $1/4$ |
| 0, 31 | $1/2-2^{-32}$ | $247/256$ | $65519/65536$ | $1/4$ |
| 31, 32 | 0 | $127/128$ | $32767/32768$ | $1/4$ |
| 5, 68 | 0 | $247/256$ | $65519/65536$ | $1/4$ |
| 0, 3, 7, 255 | 0 | $109/128$ | $32749/32768$ | $1/8$ |
| Reflection | $36/N$ | $16384/N$ | $8388608/N$ | $127754/N$ |

## 4. Shifting the sampled differences

Fix an XOR image $\kappa$ of weight $k$ independently of the mask draws. Translating all nonzero vectors by $\kappa$ gives the whole cube except the vector $\kappa$ itself. Hence the accessible shell count at weight $j$ is $\binom{256}{j}-1_{\{j=k\}}$, including $j=0$. If $B_j=\sum_{i=0}^j\binom{256}{i}$, the shifted minimum $V$ satisfies

$$
\Pr(V\le j\mid k)=H(B_j-1_{\{k\le j\}}),\qquad
E[V\mid k]=\sum_{j=0}^{255}\Pr(V>j\mid k).
$$

For a random image shared by all $M$ comparisons, let $F_j=\Pr(\mathrm{wt}(\kappa)\le j)$ from the carry law. Conditioning once on this shared image gives, for $0\le j<256$,

$$
\Pr(V\le j)=F_j H(B_j-1)+(1-F_j)H(B_j).
$$

At $j=256$ the CDF is one. In particular $F_8,F_{16}$ come directly from the preceding table. The JSON gives the mean, percentiles and cancellation probability at each grid point for every $k$ and for every tabulated tweak. The weight law suffices because this draw model is invariant under bit permutations. Word confinement would also depend on the location of the set bits if the mask draws themselves were restricted to a word.

On the requested grid the shift has a very small effect on the mean. Relative to the unshifted CDF, the only changed radii are $j<k$, each gaining $H(B_j)-H(B_j-1)$. Adding one target vector can increase a hit probability by at most $M/S$ by the union bound. Summing over the $k$ radii gives $0\le E[W]-E[V\mid k]\le kM/S$, at most $1.70\,10^{-21}$ even at $q=2^{90}$. Here $W$ denotes the unrestricted unshifted minimum.

For any fixed $k>0$, exactly one of the $S$ allowed vectors equals the target. Thus $\Pr(V=0\mid k)=H(1)$, which at $q=2^{90}$ is $6.6174449004\,10^{-24}$. The smallest half-probability evaluation budget is **400651869298001176472314306405665023048**, independent of $k>0$. For $k=0$ cancellation is impossible under the nonzero-draw convention. An unconditioned random target has cancellation probability $(1-F_0)H(1)$. These are existence probabilities for a match among the available differences, conditional on the target as specified.

## Reproduction and checks

Run the following commands from the repository root.

```sh
PY=/home/sdancer/neo/.venv/bin/python
"$PY" -B aux_delta_curve.py
"$PY" -B aux_delta_curve.py --users 256 --out results/multi_user.json
"$PY" -B tweak_law.py
"$PY" -B aux_delta_curve.py --shift-from results/tweak_law.json --out results/shifted.json
```

`aux_delta_curve.py --low-bits` accepts any list in 1 through 32. `tweak_law.py --delta` accepts any fixed increment and `--r` selects a reflection, with optional `--width`, `--word` and `--out`. The default JSON files contain the grid, individual thresholds, and full 257-entry weight histograms. Carry-law probabilities are exact integer counts over the indicated denominator.

The difference calculation uses integer shell sizes and 180-digit decimal log miss probabilities. A single-trial probability as small as $1/S$ remains resolved when subtracting from one. Multiplying the log by the draw count precedes exponentiation. For log miss below $-1000$, replacing the hit probability by one incurs absolute error below $e^{-1000}$. The family log miss itself is retained. Curves are printed to 20 significant digits. The half-cost routine encloses the single-draw log using neighboring decimal values, then checks that consecutive integer draw counts straddle $\log 2$ before inverting with integer square roots.

The carry check directly computed the two arithmetic maps on every input at widths 8, 12, and 16, comparing every weight count and all four event counts. The 42, 84, and 142 parameter cases respectively cover all single-bit and two-bit increments, a top-plus-low case, zero increment, and odd and even reflection parameters. Four aligned words at each small width exercise internal boundaries. At width 256, a separate direct calculation used 65,536 seeded uniform inputs per example. Across the nine cases the largest observed absolute weight-CDF error was 0.002823. Seeds, sampled histograms, event counts, and individual errors are recorded in `results/tweak_law.json`. The small reflection probabilities come from the integer recurrence.
