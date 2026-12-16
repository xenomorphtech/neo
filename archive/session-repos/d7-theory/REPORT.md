# Three finite laws for masked table lookups

Write $W=\{0,\ldots,N-1\}$ in binary, with $N=2^w$ and word addition given by XOR. Throughout Part 1, $D$ is uniform on $W$, independent of all tables and strategy coins. The strategy coins are also independent of the tables. The proposed joint baseline $1/N^2$ has a uniform secret marginal. Each table is uniform on the $N^N$ functions from $W$ to $W$. Total variation on a finite set is $\operatorname{TV}(p,u)=\frac12\sum_x|p(x)-u(x)|$.

## 1. Choosing the auxiliary input after oracle queries

There are two readings of the oracle in the question. In the **separate-table model** write $I=H_1,O=H_2$ for independent tables. One query reads one tagged cell of either table. In the **shared-table model** $I=O=H$ and a query reads one cell of $H$. In both cases $Y=O(D\oplus I(A))$. XOR shifts of the entire domain of one table would reuse its cells. Independence of the two tables in the first model is an assumption.

**Lemma 1 (transcript fibres).** Fix a strategy coin and a feasible ordered query-and-answer transcript $t$. If it specifies $m$ distinct cells among $L$ cells with $L=N$ or $L=2N$, its fibre contains $N^{L-m}$ tables or table pairs. Given $t$, a consistent assignment to $s$ additional distinct cells has probability $N^{-s}$. The value of $D$ remains independent and uniform.

**Proof.** A table extending the assignments in $t$ follows the recorded path. Induct on the query number, since the fixed coin and preceding answers determine the next query. Conversely every table following that path extends the assignments. Each free cell has $N$ choices, so the conditional probability is the ratio $N^{L-m-s}/N^{L-m}$. For each table extension there is one configuration for each of the $N$ possible secrets. This proves the last assertion. Include all randomness for choosing the queries, $A$, and the guess in the initial coin. On its fibre $A=a(t)$ and the guess are fixed. Averaging the results with the coin weights covers randomized choices. Equivalently on these finite decision trees any distribution of independent coins induces a distribution on finitely many deterministic strategies. ∎

**Lemma 2 (prediction).** Let $S$ be the set of revealed outer cells, $m=|S|$, and $c_y=\#\{x\in S:O(x)=y\}$. In either model, conditional on the coin and transcript,
$$
 \Pr(Y=y\mid t)=\frac{c_y}{N}+\frac{N-m}{N^2}.
$$
Thus any transcript guess succeeds with probability at most
$1/N+(1-1/N)\min(q,N)/N$, in particular at most $1/N+2q/N$.

**Proof.** Fix any full table completion in the fibre of Lemma 1. The translation $d\mapsto d\oplus I(a)$ takes each outer input exactly once as $d$ ranges over $W$. The success count for $y$ is exactly the number of outer cells with value $y$. Averaging this count over completions leaves the $c_y$ observed occurrences and adds $1/N$ for each of the $N-m$ free outer cells, by Lemma 1. Divide by $N$, substitute the transcript guess and use $c_y\le m\le\min(q,N)$. This proof includes the case where evaluating the nonce reuses its inner cell. ∎

**Lemma 3 (a fixed secret and output).** For $d,y\in W$, let
$\Delta_{d,y}=|\Pr(D=d,Y=y)-1/N^2|$.
In the separate-table model $\Delta_{d,y}\le q/N^2$ for every $q\ge0$. In the shared-table model $\Delta_{d,y}\le(q+1)/N^2$, which gives the requested $2q/N^2$ for $q\ge1$. For $q=0$ the shared-table assertion with right side zero is false.

**Proof.** Work with $D=d$ fixed. Let $E_y$ mean that a query has revealed an outer value $y$. At each first visit to an outer cell the conditional probability of seeing $y$ is $1/N$ by Lemma 1. Charging $E_y$ to its first such visit and summing over at most $q$ steps gives $\Pr(E_y)\le q/N$. Repeats cannot be first visits.

On a transcript fibre expose $u=I(a)$ if needed and put $b=d\oplus u$. If $a$ was queried in the inner table, $u$ is fixed. If it was fresh, each $u$ has conditional probability $1/N$. In particular $b$ then hits $S$ with probability $m/N$. Whenever $b\in S$, success for this particular $y$ requires $E_y$. If $b\notin S$, the outer cell is fresh after exposing $u$, except when one table is shared, $a$ was fresh and $b=a$. For a fresh outer cell, the ratio of extension counts is $1/N$, so this branch contributes at most $1/N$ to the unconditional success probability. The exceptional shared-table branch requires $u=d\oplus a$, which has conditional probability $1/N$ on every fibre with fresh $a$, and contributes at most $1/N$.

It follows that $p=\Pr(Y=y\mid D=d)\le 1/N+q/N$ for separate tables, and $p\le1/N+(q+1)/N$ for a shared table. The lower deviation $1/N-p$ is at most $1/N$ by nonnegativity. For separate tables with zero queries the outer lookup is always fresh and $p=1/N$. Multiplying the two-sided deviations by $\Pr(D=d)=1/N$ proves the bounds. In particular, when $a$ is already known, injectivity in a *varying* $d$ does not bound the hit probability for the *specified* $d$. The first-visit count for $y$ handles precisely that case. ∎

**Lemma 4 (endpoints for one table).** For a fixed auxiliary word $a$, a shared table gives
$$
 \Pr(Y=y\mid D=d)=\frac{N-1}{N^2}+\frac{\mathbf1_{y=d\oplus a}}{N}.
$$

**Proof.** Partition the $N^N$ tables by $H(a)=u$, with $N^{N-1}$ tables in each part. For the unique $u=d\oplus a$, the second lookup returns $u$ itself. For each of the $N-1$ other $u$, the second cell is distinct and returns $y$ on a $1/N$ fraction of that part. Summing gives the formula. At $N=4,a=0$ the diagonal conditional probabilities are $7/16$ and the off-diagonal ones are $3/16$, although the marginal is uniform by Lemma 2 at zero queries. This witnesses dependence both with zero queries and after reading the whole table and choosing the same constant $a$. At $q=N$ the requested estimates are vacuous. After reading all distinct shared-table cells the optimal conditional prediction probability is the largest output multiplicity divided by $N$, by Lemma 2. Reading both independent tables in full would take $2N$ tagged queries. ∎

## 2. Reduction modulo an odd integer and sign normalization

Let $V$ be the unsigned integer represented by a uniform word. Write $J=k'=V\bmod n$ and $K=k=(-1)^B J$ in $\mathbb Z_n$, with residues represented by $0,\ldots,n-1$. Zero is retained. Put $\bar x=(-x)\bmod n$. The only fixed point of negation is zero, since $n$ is odd.

**Lemma 5 (residue counts).** Write $N=sn+b$ with $0\le b<n$. The count of words giving $J=x$ is $c_x=s+\mathbf1_{x<b}$, and $\Pr(J=x)=c_x/N$.

**Proof.** Each of the first $s$ consecutive blocks of $n$ integers contains each residue once. The remaining $b$ integers give precisely residues $0$ through $b-1$. Dividing by the number of words proves the law. The proposed count $1+\mathbf1_{x<N-n}$ applies when $n<N\le 2n$. For example $N=8,n=3$ gives counts $(3,3,2)$. ∎

**Lemma 6 (independent fair sign).** Let $B$ be uniform on $\{0,1\}$ independently of $J$. Then
$$
 \Pr(K=x,B=0)=\frac{c_x}{2N},\qquad
 \Pr(K=x,B=1)=\frac{c_{\bar x}}{2N},\qquad
 \Pr(K=x)=\frac{c_x+c_{\bar x}}{2N}.
$$
In particular $\Pr(K=0)=c_0/N$. With $e_x=\mathbf1_{x<b}$, the exact distance to the uniform law $U_n$ is
$$
 \operatorname{TV}(K,U_n)=\frac{1}{4N}\sum_{x=0}^{n-1}
 \left|e_x+e_{\bar x}-\frac{2b}{n}\right|.
$$
The bit is independent of $J$. It is independent of $K$ exactly when $b=0$ or $b=1$.

**Proof.** The $2N$ equiprobable configurations are pairs $(v,B)$. In the $B=0$ half the fibre for $K=x$ requires $J=x$. In the $B=1$ half it requires $J=\bar x$. Its projection onto $J$ is $\{x,\bar x\}$, which for $x\ne0$ is $\{x,n-x\}$. At zero both halves require the same residue. Summing the two counts gives the mass. Inserting Lemma 5 and $N/n=s+b/n$ in the definition of TV gives the displayed sum.

Conditioning on the bit alone leaves $J$ with its original counts $c_x/N$ for either bit. Given both $K$ and $B$, the observer recovers $J=(-1)^B K$. The conditional laws of $K$ given the two bits agree exactly if $c_x=c_{\bar x}$ for every $x$. The extra-residue set is empty or $\{0\}$ at $b=0,1$, respectively. For $2\le b<n$ it contains $1$ and excludes $n-1$. Thus independence of the normalized value fails, for example at $N=8,n=3$, where the two conditional probabilities for $K=1$ are $3/8$ and $2/8$. ∎

**Lemma 7 (deterministic parity).** Let $B=J\bmod2$ and put $C_j=\sum_{z:\,z\bmod2=j}c_z$. The probability of bit $j$ is $C_j/N$. The normalized law is
$$
 \Pr(K=x)=
 \begin{cases}
 c_0/N & x=0,\\
 (c_x+c_{\bar x})/N & x>0\text{ even},\\
 0 & x\text{ odd}.
 \end{cases}
 \qquad \operatorname{TV}(K,U_n)=\frac{n-1}{2n}.
$$
For $n>1$ the requested absolute difference between the two conditional probabilities is
$$
 \begin{cases}
 c_0/C_0 & x=0,\\
 |c_x/C_0-c_{\bar x}/C_1| & x>0\text{ even},\\
 0 & x\text{ odd}.
 \end{cases}
$$

**Proof.** Each nonzero negation pair has one even and one odd member because their integer sum is odd. Both map to the even member, the former with bit zero and the latter with bit one. Only residue zero maps to zero, with bit zero. These fibres give the displayed law and, by division by $C_j$ within each bit class, the conditional differences. Given only $B=j$, the posterior mass at $J=z$ is $\mathbf1_{z\bmod2=j}c_z/C_j$ for $C_j>0$. Both classes occur for $n>1$. In each full block of $n$ residues there is one more even than odd. In the final prefix the excess is $b\bmod 2$. Thus $C_0-C_1=s+(b\bmod 2)>0$ for the stated range of $n$. At zero $c_0=\lceil N/n\rceil\ge N/n$. At a positive even residue the count is at least $2s\ge N/n$, since $s\ge1$ and $b/n<1$. Thus the entire deficit relative to uniform occurs at the odd residues, each with deficit $1/n$. The total deficit equals TV because both laws sum to one. If $n=1$, both scalars are zero, TV is zero and conditioning on deterministic bit one is undefined. ∎

## 3. Random inputs to a common outer table

Write $X_i=d_i\oplus h_i$ and $Y_i=H(X_i)$ for $1\le i\le r$. For the variable-input law assume the whole vector $X$ is independent of the uniform outer table $H$. The components of $X$ may be dependent. A partition records equality of coordinates, with one block for each distinct word. Write $\pi\preceq\sigma$ if every block of $\pi$ lies within a block of $\sigma$. Let $|\pi|$ be its number of blocks, $\pi_*$ the all-singleton partition and $\lambda_\pi=\Pr(\operatorname{part}(X)=\pi)$. Write $(N)_k=N(N-1)\cdots(N-k+1)$, set $(N)_0=1$ and set $(N)_k=0$ for $k>N$.

**Lemma 8 (joint law and exact TV).** For an output tuple $y$ of partition $\sigma$, let
$$
 f(\sigma)=\sum_{\pi\preceq\sigma}\lambda_\pi N^{-|\pi|}.
$$
Then $\Pr(Y=y)=f(\sigma)$, and
$$
 \operatorname{TV}(Y,U_{W^r})
 =\tfrac12\sum_{\sigma:\,|\sigma|\le N}(N)_{|\sigma|}
             |f(\sigma)-N^{-r}|
 \ \le\ \sum_{\pi\ne\pi_*}\lambda_\pi(1-N^{|\pi|-r})
 \ \le\ \Pr(\text{some input collision}).
$$

**Proof.** Fix a possible value of $X$ with partition $\pi$. Independence leaves all $N^N$ tables equally likely. The constraints $H(X_i)=y_i$ disagree at a repeated cell unless $\pi\preceq\sigma$. If consistent they specify $|\pi|$ cells, leaving exactly $N^{N-|\pi|}$ completions. Average the corresponding ratios over $X$. There are $(N)_{|\sigma|}$ output tuples of type $\sigma$, by assigning distinct words to its blocks in order of first coordinate. Grouping the defining TV sum gives the equality. Conditional on $\pi$, the law is uniform on the $N^{|\pi|}$ tuples constant within its blocks. On that support the conditional mass is at least $N^{-r}$ and off it the mass is zero. Its TV from uniform therefore equals the off-support uniform mass $1-N^{|\pi|-r}$. Applying the triangle inequality to the mixture gives both inequalities. In particular distinct fixed inputs, or independent-of-table inputs that are always distinct, give an exactly uniform output vector. ∎

**Lemma 9 (birthday bound and its hypotheses).** If each pair satisfies $\Pr(X_i=X_j)\le1/N$, then $\operatorname{TV}(Y,U_{W^r})\le\binom r2/N$ under Lemma 8. For independent uniform inputs (in particular fixed secrets and independent uniform masks), the exact specialization of Lemma 8 uses
$$
 \lambda_\pi=(N)_{|\pi|}/N^r,\qquad
 \Pr(\text{all distinct})=(N)_r/N^r.
$$

**Proof.** Each colliding tuple is counted at least once in the sum of pair-collision indicators, so its probability is at most the sum of pair probabilities. For independent uniform inputs all $N^r$ tuples have equal mass. Specifying an equality partition leaves $(N)_{|\pi|}$ assignments of distinct words to its blocks. Translation by fixed secrets preserves uniform product measure. This proves both assertions, also when $r>N$. For $r=3$, distinctness has probability $1-3/N+2/N^2$. The proposed $1-\binom r2/N$ is generally only a lower bound. ∎

**Lemma 10 (information needed for exact TV).** The probability of an input collision alone does not in general determine TV. Without restrictions on the masks or their relation to the table even the birthday bound can fail.

**Proof.** At $r=2$ write $p=\Pr(X_1=X_2)$. Lemma 8 gives mass $(1-p)/N^2+p\mathbf1_{y_1=y_2}/N$ and TV $p(1-1/N)$. For $r=3$, $N\ge3$, choose an all-distinct input with probability $1-p$. In the rest of the input distribution choose a fixed tuple with just its first two coordinates equal, or in a second experiment choose a fixed all-equal tuple. In each experiment the output law is $(1-p)U_{W^3}+pL$ where $L$ is the conditional law for its one collision pattern. Factoring $p$ out of TV gives respectively $p(1-1/N)$ and $p(1-1/N^2)$ by Lemma 8. This applies even if the value of $p$ is supplied exactly.

With arbitrary correlated masks and $d_1=d_2=0$, take $h_1=h_2$ to be one common uniform word independent of $H$. Then $p=1$ and TV is $1-1/N>1/N$ for $N>2$. With table-dependent masks even distinctness need not suffice. For $r=1$, set $d_1=0$ and $h_1=H(0)$. Lemma 4 gives $\Pr(H(X_1)=0)=(2N-1)/N^2>1/N$ for $N>1$, while the birthday upper bound would be zero. ∎

## Exact enumeration

Run the checker from the repository root with the following command.

~~~sh
/home/sdancer/neo/.venv/bin/python checks.py
~~~

The checker visits all $4^4=256$ and $8^8=16{,}777{,}216$ single tables. At width 2 it also forms the entire Cartesian product of independent tables. It checks both oracle models at $q=0,1,2$. Explicitly listing adaptive strategies one at a time would require over $10^{22}$ rows even for the shared table at width 2 and $q=2$. The checker enumerates those functions **with multiplicities**, as follows.

* At a leaf, each pair (auxiliary, guess) contributes a monomial $z^j$, where $j$ counts successful table-secret configurations on the leaf in a common integer unit. The checker obtains each score by indexing the tables. It builds a separate polynomial for prediction and for each fixed-secret, fixed-output event.
* At a query node, the polynomial is the sum over query choices of the product over answer branches of the child polynomials. Indeed a response tree chooses a query and one continuation per answer. Success counts add across the disjoint transcript fibres, so exponents add and multiplicities multiply. On an impossible branch every continuation contributes score zero. Thus the coefficient of $z^j$ counts **every** response tree with that score. The total is checked against $T_0=N^2$, $T_{i+1}=L T_i^N$. Coefficients are packed in a base larger than the total tree count, so integer multiplication performs the convolution exactly.
* At width 3 the checker propagates minimum and maximum counts through the same choices. The counts of table extensions come from enumerated projections onto at most four cells, since two queries and the two nonce lookups read at most four. A permutation of the domain carries any ordered list of distinct cells to a prefix, giving a bijection of completions. For independent tables the two projection counts multiply. For the joint bound it suffices to optimize $(d,y)=(0,0)$ at this width. Replacing each table $F$ by $F'(x)=F(x\oplus s)\oplus t$ is a bijection. Relabel all query addresses and the auxiliary by XOR with $s$, relabel answers and guesses by XOR with $t$, and set $d'=d\oplus s\oplus t$. Then the inner value becomes $u\oplus t$, the outer address becomes $(d\oplus u)\oplus s$, and the output becomes $y\oplus t$. Taking $t=y$, $s=d\oplus y$ gives the asserted symmetry in both models.
* Scalar checks use every word, every sign and every odd $n<N$. Slice checks use all input and output tuples for $r=1,2,3$, testing individual equality patterns and mixtures. For independent uniform inputs, the checker also counts outputs directly on each full table. If a word occurs $m$ times as an output of that table, there are $m$ choices for each input required to produce it. Multiplying these multiplicities and summing over tables checks the joint counts independently of the partition formula.
