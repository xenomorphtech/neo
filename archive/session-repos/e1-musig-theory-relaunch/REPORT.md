# Algebraic checks on the proposed claims

All field equations use $F=\mathbb Z/q\mathbb Z$ with $q$ prime. The map
$u\mapsto uG$ takes $F$ onto a cyclic group of order $q$. We distinguish
three questions throughout. How many solutions do scalar equations have?
How many also satisfy the public point equalities? What can an efficient
algorithm compute? The first two counts alone cannot answer the third.

This is a partial mathematical review of the claims in `PROMPT.md`.
It excludes constructions of new valid pairs, procedures for extracting
secret scalars, and operational estimates for those constructions.

## Formal coefficients and sampling

### Lemma 1 (A3). Distinct slopes share only the zero vector

Take a vector space over $F$ with formal basis $e_j,f_j$ for
$1\le j\le\ell$. Let $b$ vary over a set of tuples, and allow $u_j(b)$
to be arbitrary functions of the **whole** tuple. If

$$
V(b)=\sum_j u_j(b)(e_j+b_j f_j)
$$

is constant, then $u_j$ vanishes everywhere for each coordinate $j$
that takes at least two values. The same conclusion holds if each
$V(b)$ is a **nonzero** multiple of one fixed vector.

**Proof.** Project a constant vector onto coordinates $e_j,f_j$, obtaining
a fixed pair $(A_j,B_j)$. At every allowed tuple we have $u_j(b)=A_j$
and $B_j=b_j A_j$. Two distinct values of $b_j$ force $A_j=B_j=0$.
In the nonzero multiple case divide by the common multiplier at each
tuple and apply the first result. This also covers rescalings by $1/b_j$
or $1/(1+b_j)$ on any domain where they exist and two slopes remain.
No independence between the coordinates of $b$ is needed. $\square$

**Scope.** This proves an identity about formal coefficients. In a
generic calculation one can use distinct formal symbols for independent
unknown inputs and reason this way absent additional relations or
accidental equalities. Actual points in one cyclic group are never a
basis of dimension $2\ell$. For any fixed coefficients the point of
a scalar sum is its corresponding point sum by additivity. Equality of
two evaluated points alone does not imply equality coefficient by
coefficient. Also, a fresh uniform function value can repeat a prior
value. A change of input alone does not guarantee a change of slope.

### Lemma 2 (A4). Loss from excluding one field value

On a fresh input with uniform output $b$, the probability of $b=-1$
is $1/q$. For $n$ independent fresh outputs the probability of at least
one exclusion is $1-(1-1/q)^n\le n/q$, and the expected number excluded
is $n/q$.

**Proof.** Exactly one field element is excluded. Multiply the independent
survival probabilities for the first formula, use the union bound for the
inequality, and sum the indicator expectations for the last formula.
These assertions concern unconditioned draws. Selection based on the
output can change its distribution. $\square$

## Counting solutions

### Lemma 3 (B1). Each scalar candidate has a singleton fiber

Fix the coefficients and observations in the proposed scalar system,
writing $d_j=\widetilde c^{(j)}a_1$ and $y_j=\widetilde s^{(j)}$.
Let all variables range over $F$, with a separate unrestricted $u_j$
in each equation $y_j=u_j+d_j x$. For each $x$ there is exactly one
tuple $(u_1,\ldots,u_\ell)$, hence exactly $q$ joint solutions.

**Proof.** At fixed $x$, translation by the vector $(d_jx)_j$ is a
bijection on $F^\ell$ with inverse translation by $(-d_jx)_j$.
Thus the whole solution set is the graph of a function on $F$.
This includes zero coefficients. $\square$

| $q$ | One equation, pairs $(u_1,x)$ | Two equations, triples $(u_1,u_2,x)$ |
|---:|---:|---:|
| 101 | 101 | 101 |
| 1009 | 1009 | 1009 |

The counts condition only on the displayed equations. Equating a
solution count with a posterior probability would additionally require
a sampling model for the variables and observations.

### Lemma 4 (B1, B4). Public consistency is a different count

Assume consistent observations. Including the public equality $X_1=xG$
leaves **one** solution to Lemma 3. With only the extra equalities
$R_1^{(j)}=u_jG$, the count is one if any $d_j\ne 0$, and $q$ otherwise.

**Proof.** If $vG=wG$, the order of $G$ divides $v-w$, so $v=w$ in $F$.
The first equality therefore fixes $x$, and Lemma 3 fixes all the $u_j$.
In the second case all $u_j$ are fixed. Two solutions would then satisfy
$d_j(x-x')=0$ for every $j$. A nonzero coefficient forces $x=x'$.
If every coefficient vanishes, the observations omit $x$ entirely.
Existence in all cases follows from consistency. $\square$

The generic group formulation still allows scalar multiplication and
equality tests. Testing one proposed scalar against its point takes
$O(\log q)$ additions by binary expansion. This says nothing about how
to find the scalar from the point. The claim that all candidates are
equally consistent with the points, or that testing one requires a
group-order search, is false.

**Counterexample to the identity in B2.** Over $F$ with $q=5$, take
the zero secret, states $0,1$ in that order and coefficients $1,0$.
The published values are $0,1$ and the stipulated offset is $1$.
The expression in B2 evaluates to $3$ in this field, contradicting
the choice of zero. Its denominator is nonzero.

### Lemma 5 (B3). Rank controls joint counts

For an $r\times n$ matrix $M$ of rank $h$ over $F$, each consistent
right-hand side has $q^{n-h}$ preimages. In particular, two independent
rows in three variables give $q$ solutions. That number alone does
not establish whether a specified coordinate varies.

**Proof.** Subtracting any one solution gives a bijection onto the
kernel. Rank-nullity gives its dimension $n-h$. A coordinate varies
exactly when some kernel vector has nonzero entry there. For example,
fixing the first two coordinates of a triple leaves the third free,
while fixing the last two leaves the third fixed. Both fibers have the
same size. $\square$

In B3(i) the two rows have first entry one. They are independent exactly
when their other entries differ, so the stated distinction between
parameter pairs suffices if $a_1\ne 0$. The definition in `protocol.md`
permits $a_1=0$. With $a_1=0$, $b_1=b_2=0$, $c_1=1$, $c_2=0$, and
both observations zero, the rows coincide and there are $q^2$ solutions.
The proposed inequality in B3(ii) also holds in this example. Adding
the relation with zero offset leaves $q$ solutions since $x_1$ is
absent. Thus neither universal count follows as written.

### Theorem 6 (B4). Scope of the non-identification claim

Fresh unrestricted nuisance variables leave every $x$ possible in the
scalar equations of B1 alone. A consistent transcript including $X_1$
has a unique compatible $x$. Neither result establishes a computational
lower bound or a necessary list of ways to obtain that value.

**Proof.** Apply Lemmas 3 and 4 to the two respective sets of equations.
Both proofs count solutions without estimating the cost of finding one.
$\square$

## Two evaluations with a shared random state

### Definition 7 (D1). Related-block experiment

Let $W=2^{32}$, $A=(\mathbb Z/W\mathbb Z)^8$, and let
$\mathcal D$ contain only nonzero 512-bit differences. An algorithm
selects a block $B$ and $D\in\mathcal D$ before seeing any answer.
It may retain private randomness. Give it the ordered pair

* in the real experiment, $(C(S,B),C(S,B\oplus D))$ for one uniform
  secret 256-bit $S$ independent of its choices,
* in the ideal experiment, $(F(B),F(B\oplus D))$ for an independent
  uniformly random function $F$ from blocks to $A$.

The algorithm outputs a bit. Its advantage is the absolute difference
of the two probabilities of output one. The related-block pseudorandomness
assumption bounds this advantage for all algorithms in a specified
resource class. This is an assumption about two queries. It does not
assert security for more queries or specify a numerical security level.

### Lemma 8 (D1). Exact prediction gap

Suppose a predictor commits to one value $z\in A$ before seeing either
answer, using the public inputs and independent coins. If its real success
probability for the ordered difference is $p$, the corresponding equality
test has advantage $|p-2^{-256}|\ge p-2^{-256}$.

**Proof.** Output one exactly when the first answer minus the second in
$A$ equals $z$. Real acceptance has probability $p$ by definition. In
the ideal experiment, condition on the block choices and predictor
coins. The blocks are distinct, so the answers are independent uniform
elements. For each second answer there is one first answer giving $z$.
Thus exactly $|A|$ of $|A|^2$ answer pairs pass, and
$1/|A|=W^{-8}=2^{-256}$. Averaging preserves this value. The test adds
one subtraction and equality comparison to the predictor's work.
The computational implication requires an efficient predictor. If
$D=0$, both answers coincide even in the ideal experiment, invalidating
the constant. $\square$

### Lemma 9 (D2). Masks and differences have different cardinalities

Number bits from zero at the low end of each byte, and index bytes by
$j=0,\ldots,63$ in the convention of the question.

| Family | Distinct XOR differences | Set bit positions of each difference | Weight |
|---|---:|---|---:|
| One flipped bit | 512 | One position $8j+i$, $0\le i<8$ | 1 |
| Two distinct repeated-byte masks | 1 | All $8j+i$ with $i\in\{1,3,5,6\}$ | 256 |

**Proof.** The first indexing runs exactly once over 512 positions.
For the second family the two masks have bytes `0x36` and `0x5c`.
Their XOR is `0x6a`, binary `01101010`, in every byte. The two
orders of the distinct masks give the same difference, with $4\cdot64$
set bits. The difference families are disjoint. This counting result
implies no ordering of the two security assumptions. $\square$

### Lemma 10 (D3). Four guesses do not suffice

There exists one word-wise offset with at least eight possible scalar
differences for **every** modulus in the specified interval. Even the
uniform conditional model can give eight equiprobable values.

**Proof.** Put $h=W/2$. Number words by increasing integer significance.
Choose $\delta=(h,h,h,0,0,0,0,0)$ for the first output minus the second.
It is its own negative in $A$. Restrict both outputs to have all five
upper words zero. Independently for each of the three lower words,
choose the first word $t$ uniformly and the second equal to $t+h$
modulo $W$. The ordinary integer change is $+h$ for $t<h$ and $-h$
otherwise. The possible second-minus-first integer differences are

$$
h(\epsilon_0+\epsilon_1 W+\epsilon_2 W^2),
\qquad \epsilon_i\in\{-1,1\}.
$$

The largest place at which two sign patterns differ dominates the sum
of the smaller places, so all eight values are distinct. Each pattern
has probability $1/8$. Both integers are below $W^3=2^{96}<q$.
Consequently neither reduction changes either integer. Even if the
final difference is itself read modulo $q$, the entire range has
width below $2W^3<q$, so all eight values remain distinct.

The same eight integer changes occur for independent uniform outputs
conditioned on this $\delta$, since the first output remains uniform
and all upper words agree. Reducing both integers preserves their
difference **modulo** $q$. Hence each of the eight residue classes has
probability $1/8$ in this conditional model. Each exact difference of
reduced representatives has probability at most $1/8$, since it belongs
to a single residue class. Four guesses based on this offset alone
succeed with probability at most $1/2$. $\square$

The missing distinction in D3 is between independent word arithmetic
and arithmetic on one 256-bit integer. The counterexample already works
with no wrap of the full integer and no reduction of either output.
A probability law for the real outputs cannot be inferred from an
offset value alone.

## Probability and growth

### Lemma 11 (C3). Marginals alone do not fix a waiting time

Suppose trials are independent and each succeeds with probability
$p\in(0,1]$. The mean number of trials through the $\ell$-th success
is $\ell/p$, including the successful trials. The expected number of
failures is $\ell(1-p)/p$.

**Proof.** For the waiting time $N$ through the next success, the event
$N>n$ means that all of the first $n$ trials failed. Thus
$\mathbb E[N]=\sum_{n\ge0}\Pr(N>n)=\sum_{n\ge0}(1-p)^n=1/p$.
After each success the future trials retain the same independent law.
Sum the $\ell$ expectations, then subtract $\ell$ to count failures.
For a counterexample under equal marginals alone, reuse one Bernoulli
outcome for every trial. For $0<p<1$ the waiting time is infinite with
probability $1-p$. $\square$

### Lemma 12 (C4). The displayed sample formula has no polynomial regime

For $\kappa=2$, the expression $T$ defined in C grows faster than
any polynomial in $\lambda$, uniformly over all positive integer
choices of $\ell$, including $\ell>\lambda$.

**Proof.** Write $t=1+\lfloor\log_2\ell\rfloor$. The ceiling can
only increase the list size. Since $\ell\ge 2^{t-1}$,

$$
\log_2 T\ \ge\ t+\lambda/t\ \ge\ 2\sqrt{\lambda}.
$$

The last step follows from $(t-\sqrt{\lambda})^2\ge0$. For fixed
$d$, the logarithm $d\log_2\lambda$ of $\lambda^d$ is
$o(\sqrt{\lambda})$. This proves the claim. $\square$

This is a bound on the particular expression in the question. It is
not a lower bound on solving a modular-sum problem. A polynomial running
time in the length of explicitly given lists could still be superpolynomial
in $\lambda$. A result with a polynomial bound in $\lambda$ for explicit
sampling would need a different sampling bound. I do not know a verified
theorem giving such a guarantee from $\ell>\lambda$ alone. No external
sources were consulted.

## Reproducing the checks

Run `python checks.py` with assertions enabled. The script needs only
the standard library.

* For $q=2,3,5,7$ it checks all pairs of slopes, every draw sequence of
  lengths one through four, every scalar assignment and coefficient
  vector in Lemma 3 for one and two equations, and every matrix with
  two rows and either two or three columns in Lemma 5.
* For $q=101,1009$ it fixes $(d_j,y_j)$ to $(7,23)$ and $(13,47)$.
  At each $x$ it exhausts both one-dimensional domains and multiplies
  their counts to count the Cartesian product exactly.
* For Lemma 8 it exhausts functions on four blocks with two base-four
  output words. It checks all positions in Lemma 9, the eight full-size
  sign patterns in Lemma 10, and all pairs of four-word base-four
  integers for the analogous offset, for every modulus from 129 to 255.
* For Lemma 11 it counts all finite prefixes of length at most six on
  alphabets of size two through five, for every positive number of
  successful symbols. For Lemma 12 it checks the squared inequality on
  integer parameters from one through 256. The proofs cover unbounded
  parameters.
