# Uniformity of a masked two-step composition

A uniform entry in a random table can have a biased value when selected
after inspecting the table. This distinction changes the answers to Q1,
Q3, Q4 and Q5.

| Question | Result |
|---|---|
| Q1 | With external inputs, both single-output conclusions hold even for fixed auxiliary values. In that experiment distinct second-table addresses give independent outputs. Distinct auxiliary values alone do not suffice. |
| Q2 | For uniform input, the distance is $r(n-r)/(2^{256}n)$ with $r=2^{256}\bmod n$, about $2^{-127}$ in the example. |
| Q3 | Full inspection permits dependence and bias. For fixed public inputs a uniform independent secret protects the first output's marginal law, but even that protection can fail after feedback. |
| Q4 | The constructions differ even for two fixed evaluations. For deterministic functions, a uniform hidden pad can remove dependence on the secret before further processing. |
| Q5 | With external inputs the conditional min-entropy is 256 bits. For arbitrary deterministic functions the best general lower bound is zero. Unique recovery in the congruences requires a unit difference. |

## 1. Single and paired evaluations (Q1)

Write $D=\{0,1\}^{256}$, $N=|D|=2^{256}$, and identify words with
integers from 0 through $N-1$ in binary. Use $S,A,P,M$ for the
secret, auxiliary value, public word and message, with realizations
$d,a,p,m$. Let $F=H_1$, $G=H_2$, and define

$$
 T=S\oplus F(A),\qquad X=(T,P,M),\qquad Y=G(X).
$$

For a fixed secret take $S=d$ with probability one. Independence of a
constant is automatic. To test dependence meaningfully we also let
$S$ have an arbitrary distribution, or compare the laws for different
fixed secrets with the same choice rule.

**Finite model.** Fix any nonempty finite message set $\mathcal M$
containing the messages under study. Put
$I=D\times D\times\mathcal M$, $L=|I|$. Take normalized counting
measure on

$$
 D^D\times D^I,\qquad |D^D\times D^I|=N^{N+L},
$$

where $D^I$ denotes maps from $I$ to $D$. A data vector is called **external** if it is
independent of the pair of tables. Its components may depend on
one another.
For uniform external coins use the product with their finite sample
space. For arbitrary finite laws, condition on each external outcome
and weight the counts by its probability. Rational weights can equally
be implemented by copies of outcomes. Only finite sums are needed.

The unrestricted string domain cannot have its entire random table
on a finite probability space. Indeed, $j$ distinct cells would require
at least $N^j$ outcomes for every $j$. The counts below agree under
enlargement of $\mathcal M$ since every table has the same number of
extensions. They apply to arbitrary fixed messages and finite table
experiments. The counterexamples to full inspection use only finitely
many entries, so additional access cannot rescue the universal claims.
An arbitrary rule using infinitely many entries would require a
different probability-space specification.

For fixed public inputs and a fixed finite number of evaluations,
extra independent information used for selection can be represented
by finite randomization. With all extra information and coins fixed,
a rule prescribes a choice at each possible history and each pair
of relevant finite tables. There are finitely many such prescriptions,
since the histories, tables and choices range over finite sets.
Assign each prescription its probability and sample it once before
the experiment. Induction on the history then gives exactly the same
choices and outputs in law. This argument requires that the extra
information and coins be independent of the secret and relevant
tables jointly, and that the prescription probabilities exist.

**Lemma 1 (table counts).** Fixing values at $i$ distinct addresses of
$F$ and $j$ distinct addresses of $G$ has probability $N^{-i-j}$.
Given such a specification, all unspecified cells are still independent
uniform words.

*Proof.* Each unspecified cell admits $N$ choices, giving
$N^{N+L-i-j}$ completions. Divide by the total count. Fixing any
additional $b$ distinct free cells divides the completion count by
$N^b$, which proves the conditional assertion. $\square$

**Theorem 2 (single evaluation).** If $W=(S,A,P,M)$ is external, then
$T$ is uniform and independent of $W$, and $Y$ is uniform and
independent of $(W,F,T)$. In particular this covers uniform $A$
independent of $S$ with external public data.

*Proof.* For each positive-probability $w=(d,a,p,m)$ and each $u$,

$$
 \Pr(T=u\mid W=w)=\Pr(F(a)=d\oplus u\mid W=w)=1/N.
$$

XOR by $d$ is its own inverse, so exactly one cell value works.
Multiplication by $\Pr(W=w)$ gives the joint factorization, and
summing over $a,p,m$ gives $\Pr(T=u,S=d)=\Pr(S=d)/N$.
Given $W=w,F=f$, the address $x=(d\oplus f(a),p,m)$ is fixed.
Exactly $N^{L-1}$ of the $N^L$ possible second tables have
$G(x)=v$ for each $v$. Thus

$$
 \Pr(Y=v,W=w,F=f,T=u)
 =\frac{1}{N}\Pr(W=w,F=f,T=u)
$$

even when $u$ is inconsistent with $w,f$, since then both sides
vanish. Sum over unwanted variables to obtain the claimed independence.
$\square$

**Lemma 3 (fixed first table).** If $F=f$ is fixed and $A$ is uniform
independently of $S$, then

$$
 \Pr(T=u\mid S=d)=|f^{-1}(d\oplus u)|/N.
$$

Consequently uniformity for each secret holds exactly when $f$ is
a permutation.

*Proof.* Count the auxiliary words solving $f(a)=d\oplus u$.
All fibers have size one exactly for a permutation. $\square$

**Theorem 4 (two evaluations).** Suppose all data for both evaluations
are jointly external. Set $C=\{X_1=X_2\}$ and $c=\Pr(C)$. Then

$$
 \Pr(Y_1=u,Y_2=v)=\frac{1-c}{N^2}
                   +\frac{c}{N}\mathbf 1_{u=v},\qquad
 \Pr(Y_1=Y_2)=\frac1N+c(1-1/N).
$$

Conditional on distinct addresses, when possible, the two outputs
are independent uniform words. Unconditionally this holds exactly
when $c=0$.

*Proof.* Condition on the external data and $F$. For distinct
addresses, each prescribed pair leaves $N^{L-2}$ second tables.
For equal addresses it leaves $N^{L-1}$ if $u=v$, zero otherwise.
Average these counts divided by $N^L$. The conditional law is the
same for every distinct pair of addresses. Summing the diagonal
gives the second formula, which differs from the independent uniform
value whenever $c>0$. $\square$

**Corollary 5 (address collisions).** Different messages or different
public words force distinct addresses. For fixed common $d,p,m$ and
different fixed $a_1,a_2$, the equality probability of the two outputs
is $2/N-1/N^2$.

*Proof.* A different tuple coordinate precludes equality. In the
second case equality of addresses means $F(a_1)=F(a_2)$, which
has probability $N/N^2=1/N$ by Lemma 1. Apply Theorem 4. $\square$

## 2. Exact reduction error (Q2)

**Theorem 6 (remainder law).** For $n\ge 1$, write
$N=qn+r$, $0\le r<n$. For uniform $Y$, put $K=Y\bmod n$.
The signed point bias is

$$
 b_i=\Pr(K=i)-\frac1n=
 \begin{cases}
 (n-r)/(Nn), & 0\le i<r,\\
 -r/(Nn), & r\le i<n .
 \end{cases}
$$

The total-variation distance is

$$
 \mathrm{TV}(\mathcal L(K),U_n)
 =\tfrac12\sum_{i=0}^{n-1}|b_i|=\frac{r(n-r)}{Nn},
$$

where $U_n$ is uniform on the residues.

*Proof.* The first $qn$ integers starting at zero form $q$ complete
cycles of residues. The remaining $r$ give one additional preimage
each to $0,\ldots,r-1$. Subtract $1/n$ from $(q+1)/N$ or $q/N$
and use $qn=N-r$. The $r$ positive contributions and the magnitudes
of the $n-r$ negative ones have equal sums for $r>0$. At $r=0$
every bias vanishes. $\square$

**Corollary 7 (specified modulus).** Here
$r=2^{129}+2^{32}+977=680564733841876926926749214867831391185$.
Since $0<2r<N$, $n=N-r$ gives $q=1$. Every most-favoured
residue has mass $2/N$, every least-favoured one $1/N$. The
relative biases (signed biases divided by $1/n$) are
$(N-2r)/N$ and $-r/N$, respectively. The exact signed numerators
on a common denominator are as follows.

~~~text
n          = 115792089237316195423570985008687907852589419931798687112530834793045298248751
N n        = 13407807929942597099574024998205846127400561808199604419299003363520979479113848840433930099654031167687951872520049506895154055258733519592076731991719936
TV num.    = 78804012392788958424558080200784550958771799654045668949483692121998790387852089878075018531805886592944732022955710
most num.  = 115792089237316195423570985008687907851908855197956810185604085578177466857566
least num. = -680564733841876926926749214867831391185
~~~

Writing $\delta=\mathrm{TV}$, we have

$$
 5.87747175411143753984 < 10^{39}\delta < 5.87747175411143753985,
$$

$$
 \log_2\delta=\log_2 r+\log_2(N-2r)-256-\log_2(N-r)
             =-127+\epsilon,
$$

$$
 9.10468778992215103468 < 10^{30}\epsilon < 9.10468778992215103469 .
$$

*Proof.* Substitute $n=N-r$ in Theorem 6. The three numerators
are $r(N-2r),N-2r,-r$. Multiplication by the positive denominator
verifies the decimal bounds for $\delta$. For reproducible rational
bounds on $\epsilon=\ln(2^{127}\delta)/\ln 2$, use $x=2^{127}\delta$
and $x=2$, both greater than one, and $z=(x-1)/(x+1)$. Then

$$
 B(x)=2\sum_{j=0}^{31}\frac{z^{2j+1}}{2j+1}
 \ \le\ \ln x\ \le\
 C(x)=B(x)+\frac{2z^{65}}{65(1-z^2)} .
$$

Indeed, integrate $2/(1-t^2)$ from zero to $z$, expanding as
a finite geometric sum with remainder $2t^{64}/(1-t^2)$ and
bounding its denominator below by $1-z^2$. The integral is
$\ln((1+z)/(1-z))=\ln x$. Substitution gives the displayed lower
endpoint below $10^{30}B(2^{127}\delta)/C(2)$ and upper endpoint
above $10^{30}C(2^{127}\delta)/B(2)$. The accompanying
**checks.py** performs both comparisons with rational arithmetic.
$\square$

## 3. Selection after inspecting the tables (Q3)

Here dependence means failure of probabilistic independence. The
examples also give nonzero covariance between indicator variables,
since for events $E,B$ this covariance equals
$\Pr(E\cap B)-\Pr(E)\Pr(B)$ by expanding its definition.
We first describe the exact freedom of the chooser, then give simple
rules witnessing the failures.

**Theorem 8 (selection criterion).** Fix the law just before a choice.
Let $V$ be the observable data, including $P,M,F,G$, history and
any retained private state, and let $Z$ be a variable already defined,
such as the secret or the history. For each $v=(p,m,f,g,\ldots)$ put

$$
 Q_{v,a}(z,y)=\sum_d\Pr(S=d,Z=z\mid V=v)
                 \mathbf 1_{\{g(d\oplus f(a),p,m)=y\}} .
$$

The attainable joint laws of $(Z,Y)$ are precisely

$$
 \sum_v\Pr(V=v)\sum_a \pi_v(a)Q_{v,a},
 \qquad \pi_v\text{ any probability distribution on }D .
$$

For every rule to give a uniform word independent of $Z$, it is
necessary and sufficient that one fixed choice give that law and
that $Q_{v,a}$ be independent of $a$ at each positive-mass $v$.
For just marginal uniformity use constant $Z$. For independence
alone, apply the same test with target zero to

$$
 Q_{v,a}(z,y)-\Pr(Z=z)\sum_{z'}Q_{v,a}(z',y).
$$

*Proof.* Fresh randomization is independent of hidden data given
the view. Conditional on the view and a chosen action, summing over
the possible secrets gives the formula. Conversely a chooser can
sample any of the stated distributions with its own randomness.
If one changes just the action at a single $v$, the change in the
joint law is $\Pr(V=v)(Q_{v,a}-Q_{v,b})$. This proves necessity,
and summation gives sufficiency. The last expression is linear in
$Q$ since the law of $Z$ predates the choice. Its average vanishes
exactly when the joint law factors. $\square$

In particular, given the view and the chosen index, the conditional
probability of each output is the total posterior mass of secrets
mapped to it.
For uniformity of a deterministic map from $N$ secrets to $N$
outputs, all outputs must be reached, forcing a bijection and uniform
secret masses. Conversely these two properties suffice by counting.
This conditional requirement is stronger than marginal uniformity.

**Theorem 9 (first evaluation).** Fix $p,m$, or condition on them
when external. Assume the secret law in this experiment is independent
of the tables and the chooser's coins. The marginal law of $Y$ is
uniform for every table-dependent choice exactly when $S$ is
uniform. Even then a rule can make $Y$ dependent on $S$.

*Proof.* Write $G_p^m(t)=G(t,p,m)$. For a uniform secret, condition
on the tables and coins. The choice is fixed and XOR translates
the uniform secret. Hence

$$
 \Pr(Y=y\mid F,G,\text{coins})=
 \frac1N\sum_t\mathbf 1_{\{G_p^m(t)=y\}}.
$$

The expectation is $1/N$ by Lemma 1. This also explains why the
conditional law given the tables need not be uniform.

For the converse, choose two distinct constants $a_0,a_1$ and
a fixed word $b$. Set $U_i=F(a_i)$, $B=\{G_p^m(b\oplus U_0)=0\}$.
Choose $a_0$ on $B$ and $a_1$ otherwise. This uses no secret
input. Relative to always choosing $a_1$, the change in the
probability of output zero at secret $d$ is

$$
 \Delta_d=\Pr(B,G_p^m(d\oplus U_0)=0)
           -\Pr(B,G_p^m(d\oplus U_1)=0).
$$

For the first term the addresses coincide exactly when $d=b$.
For the second they coincide with probability $1/N$, since
$U_0,U_1$ are independent uniform. Coincident addresses give
joint probability $1/N$, distinct ones $1/N^2$. Thus

$$
 \Delta_d=
 \begin{cases}
 (N-1)^2/N^3 & d=b,\\
 -(N-1)/N^3 & d\ne b.
 \end{cases}
 \qquad
 \Pr(Y=0)=\frac1N+\frac{(N-1)(N\Pr(S=b)-1)}{N^3}.
$$

Every nonuniform law has some $b$ with $\Pr(S=b)\ne1/N$.
In fact any fixed $b$ produces bias for every fixed secret.
For uniform $S$ the two conditional probabilities differ, proving
dependence. The choice itself is independent of $S$. It can even
be made uniform by taking $(a_0,a_1)$ uniformly among ordered
distinct pairs before applying the rule. Each index occurs in either
position with probability $1/N$, and $\Pr(B)=1/N$ for every
pair, so each is chosen with probability $1/N$. The calculation
of $\Delta_d$ is unchanged. $\square$

**Proposition 10 (feedback, including a new message).** A uniform
independent secret does not ensure unbiased or independent later
outputs under full inspection.

*Proof.* Repeating a fixed $a,p,m$ gives $Y_2=Y_1$ surely, with
$Y_1$ uniform. For an example even with distinct addresses, take
fixed $m_1\ne m_2$, fixed common $p$, and $S$ uniform.
Use $a_0$ first. On the second evaluation use the rule of Theorem 9
with message $m_2$ only if

$$
 Y_1=0\quad\text{and}\quad G_p^{m_1}(b\oplus U_0)=0 .
$$

Otherwise choose $a_1$. By Theorem 2, conditioning on any $Y_1$
leaves $S,F$ at their original law. The second slice is independent
of all first-slice data. For $Y_1\ne0$ the second output is uniform.
Given $Y_1=0,S=d,F=f$, the second test passes surely for $d=b$
and with probability $1/N$ otherwise, by distinct-cell counting.
These probabilities are constant in $f$, so passing the test does
not reweight $F$ for fixed $d$. Averaging the changes of Theorem 9,
for any $d'\ne b$,

$$
 \Pr(Y_2=0\mid Y_1=0)-1/N
 =\frac{\Delta_b}{N}+\frac{N-1}{N^2}\Delta_{d'}
 =\frac{(N-1)^3}{N^5}>0 .
$$

The marginal change is this amount divided by $N$. This proves
both bias and dependence with no address repetition. $\square$

**Theorem 11 (a sufficient restriction on selection).** Suppose the
external data and coins are independent of the tables. Allow full
access to $F$, but let the choice use $G$ only through previous
evaluations. At any step with a previously unexamined address, the
new output is uniform conditional on the external data, $F$, coins
and prior transcript, including the event of a new address. If the rule guarantees fresh addresses
at every step for a fixed number of steps, the outputs are jointly
independent uniform words, independent of the external data.

*Proof.* Condition also on the secret as part of the external data.
For a possible transcript the choices and addresses can then be
reconstructed step by step. A table produces that transcript exactly
when it has the listed values at the listed addresses, by induction
on the steps. If $j$ distinct cells were specified, there are
$N^{L-j}$ completions. The next address is determined. When it is
new, exactly $N^{L-j-1}$ completions give each next word.
Multiplying these conditional probabilities proves the joint claim
for any fixed number of fresh steps. $\square$

### Assumptions and counterexamples

**Proposition 12 (roles of the hypotheses).** The following list
separates the table properties used in the positive results. Each
example preserves the other listed table properties. Unless changed
explicitly, tables have the original laws and are independent.

1. **A1.** For all $a,u$, $\Pr(F(a)=u)=1/N$. This gives the
   single pad law. Take $F(a)=0$ everywhere. Constant random
   variables are mutually independent since their joint point masses
   factor. But $T=S$, so even uniform external $A$ supplies no pad.
2. **A2.** The cells of $F$ at distinct inputs are mutually independent.
   Together with A1 the pairwise part yields the collision and shifted collision
   counts in Corollary 5 and Theorem 9. Set $F(a)=U$ for every
   $a$, with one uniform word $U$. Then distinct auxiliaries with
   common $d,p,m$ always give identical outputs. For the collision
   count in Corollary 5 alone, $\Pr(F(a)=F(b))=1/N$ suffices.
3. **A3.** For all $x,y$, $\Pr(G(x)=y)=1/N$.
   Set $G(x)=0$ everywhere. The cells are independent constants,
   but $Y=0$ surely.
4. **A4.** For any finite list of distinct addresses the $G$-cells
   are mutually independent. Set $G(x)=U$ at every address for
   one uniform $U$. Even distinct messages give identical uniform
   outputs. Pairwise independence suffices for Theorem 4. To see its
   limit for longer histories, assign three fixed distinct message
   slices at each $t,p$ the values
   $U_{t,p},V_{t,p},U_{t,p}\oplus V_{t,p}$,
   using independent uniform pairs and
   independent cells elsewhere. Any two values in a triple determine
   the pair bijectively, so all distinct cells are pairwise independent.
   For fixed common $d,a,p$, the third output is the XOR of the first
   two even though all three addresses are new.
5. **A5.** The random vectors $F,G$ are independent, i.e.
   $\Pr(F=f,G=g)=\Pr(F=f)\Pr(G=g)$ for every $f,g$.
   Draw $G$ uniformly and set $F(a_0)=G(0,p,m)$ for fixed
   $a_0,p,m$, filling all other first-table cells independently
   and uniformly. Both tables separately have the specified laws.
   With $d=0,a=a_0$, if $F(a_0)=0$ the output is zero, and
   otherwise a different independent cell is read. Hence
   $\Pr(Y=0)=1/N+(1-1/N)/N$.

*Proof of sufficiency and scope.* For Theorem 2 the pad uses A1
and the second step uses A3 and A5. Theorem 4 uses A3, the pair
case of A4, and A5. Theorem 11 uses A3–A5 up to the number of
distinct cells examined. In particular, replacing $F$ by *any*
fixed function preserves the single $Y$ law and the fresh-address
proofs. No example dropping A1 or A2 alone can break those conclusions.
The examples above establish the indicated failures by direct counts.
Theorem 9 uses only the pair cases of A2 and A4 with A1, A3 and
A5 for the displayed changes in probability. Theorem 19 below
uses the full independence in A2 to count simultaneous matches
and the uniform slice law from A3–A5.
$\square$

**Proposition 13 (sampling restrictions).** There is no sufficient
list of properties of the two table laws alone that is satisfied by
the stated model and implies the requested universal conclusion.
The following additional restrictions explain where the positive
arguments apply.

- For external $W$, $\mathcal L(F,G\mid W=w)=\mathcal L(F,G)$.
  For the pad calculation alone it suffices that
  $\Pr(F(a)=u\mid W=w)=1/N$ at the specified $a$.
- For the second step one can require that the conditional law of
  the selected $G(x)$ given the data determining $x$ be uniform.
  For a fixed pair of distinct selected addresses in that conditioning,
  require the corresponding joint probability $1/N^2$ per pair
  of values. Theorem 11 derives the single-step condition from
  restricted access and freshness.

*Proof and failures.* Both conditions give the stated results by the
conditional sums of Theorems 2 and 4. For a failure at the first
step, draw a uniform ordered pair of distinct indices $a_0,a_1$.
Take $A=a_0$ if $F(a_0)=0$, else $A=a_1$. As in Theorem 9,
$A$ is uniform and independent of an external secret. But
$\Pr(F(A)=0)=1/N+(1-1/N)/N$, so $\Pr(T=d\mid S=d)>1/N$.
For uniform $S$, $T$ is marginally uniform by the independent
translation, so it is dependent on $S$. Theorem 9 gives the
second-step failure even with uniform $A$ independent of $S$.
Proposition 10 separately illustrates repetition and inspection of
a new slice. All use the original table laws, proving impossibility
of the proposed table-only guarantee. $\square$

## 4. Masked and plain composition (Q4)

Use a uniform table $J:D^3\times\mathcal M\to D$ for the plain
construction $J(S,A,P,M)$. Its distinct cells are counted as in
Lemma 1 with the larger address space. Comparing laws requires no
coupling between $J$ and $G$.

**Theorem 14 (inequivalence).** Both constructions give one uniform
word for external inputs, and independent uniform sequences under
the fresh, restricted experiment of Theorem 11. Their laws need
not agree for general choices, even on a single evaluation.

*Proof.* The same fixed-cell and completion counts apply to $J$.
For two different fixed auxiliary words at common $d,p,m$, the
plain addresses are distinct, giving equality probability $1/N$.
The masked probability is $2/N-1/N^2$ by Corollary 5.

For one evaluation, take a uniform independent secret and fixed
$b,p,m,a_0,a_1$ with $a_0\ne a_1$. In both experiments choose
$a_0$ if the construction evaluated at the fixed test word $b$
and $a_0$ gives zero, and $a_1$ otherwise. Theorem 9 gives
masked probability $1/N$ of zero. In the plain case, given $S=b$
the probability is $1/N+(1-1/N)/N$ by independence of the two
test-row cells. Given $S\ne b$, the actual row is independent of
the test row, giving probability $1/N$. The average is
$1/N+(N-1)/N^3$. $\square$

### What deterministic processing can preserve

For fixed functions $f,g$, let $R$ be any observed information
including $P,M$, possibly partial information about $A$.
Assume the secret enters the subsequent computation only through
$T$. For each $d,v$ of positive joint mass define

$$
 q_{d,v}(u)=\Pr(f(A)=u\mid S=d,R=v).
$$

For $v$ fixing $p,m$ write $g_v(t)=g(t,p,m)$.
An iterated function, meaning a finite sequence of deterministic state
updates followed by an output map, is covered by composing those maps.

**Theorem 15 (conditional masking).** If

$$
 \tag{M} q_{d,v}(u)=1/N\quad\text{for every }u,d,v
 \text{ in the stated conditioning},
$$

then $T$ is uniform conditional on $S,R$. Every deterministic
function of $T,R$, including every intermediate state computed
solely from them, is independent of $S$ given $R$. The output
is additionally uniform given $S,R$ exactly when each relevant
$g_v$ is balanced, here a permutation. If the pad distribution
given $R=v$ is independent of $S$ and the conditional secret
has full support, (M) is also necessary for $T$ to be independent
of $S$ given that $v$.

*Proof.* Directly,

$$
 \Pr(T=t\mid S=d,R=v)=q_{d,v}(t\oplus d),\qquad
 \Pr(Y=y\mid S=d,R=v)=\sum_{t:g_v(t)=y}q_{d,v}(t\oplus d).
$$

Under (M) the latter equals $|g_v^{-1}(y)|/N$, independent of
$d$. The same count works for any deterministic observation of
$T,v$. Uniform output is equivalent to every fiber having size
one. For necessity write $q_v$ for the common pad distribution.
Independence at $t=0$ implies $q_v(d)$ is constant over every
possible $d$, hence $1/N$ by full support. $\square$

**Corollary 16 (scope of the benefit).** For conditional independence
from the secret alone, (M) replaces the random pad argument and
dispenses with A3–A5 entirely. For single-output conditional
uniformity as well, (M) and balance suffice in place of A1–A5.
There is no automatic relaxation preserving the full random-table
conclusions merely because the hashes are iterated.

*Proof.* The first two statements follow from Theorem 15. For an
explicit comparison, take $A$ independent uniform given $S,R$
and $f$ the identity. Then (M) holds. A first input block consisting
of $T$ is independent of $S$ given $R$. A plain block containing
$S$ reveals it by projection, precluding independence whenever
two secret values have positive conditional probability. Indeed
the event that the projection equals one such value is determined
by the block and the secret and has conditional probability
$z$ strictly between zero and one. Independence would imply
$z=z^2$, a contradiction. A deterministic iteration can retain the first word
as its state and ignore every later word, giving uniform $T$ in
one layout and $S$ in the other. It can also overwrite the state
with zero, producing a constant in both layouts. Thus iteration
alone implies neither balance nor protection of the secret.

For a fixed $f:D\to D$, (M) requires surjectivity, hence bijectivity
by equal finite sizes, and then also conditional uniformity of $A$.
Revealing all of $A$ makes the conditional pad a point mass.
Any nonconstant deterministic observation of $A$ restricts it to
a proper fiber and likewise precludes (M). With a repeated pad,
$T_1\oplus T_2=S_1\oplus S_2$ by cancellation, and identical
$S,A,P,M$ reproduce the same output. Thus none of low entropy,
reuse or leakage is automatically repaired by this layout. The
block comparison applies only to the specified layouts and observations.
$\square$

**Lemma 17 (approximate version).** If for every relevant $d,v$
the pad law $q_{d,v}$ has total-variation distance at most
$\eta$ from uniform, the conditional law of $Y$ is within
$\eta$ of the common reference law $g_v(U)$, for $U$ uniform.
For two possible secrets at fixed $v$ their output laws are
within $2\eta$ of one another.

*Proof.* Translation permutes the summands of the distance to
uniform. Summing the signed differences over each fiber of $g_v$
before taking absolute values can only decrease the sum, by the
triangle inequality. Apply that inequality once more through the
common reference law. $\square$

## 5. Auxiliary entropy and the congruences (Q5)

Put $H_\infty(A)=-\log_2\max_a\Pr(A=a)=h$, and let
$C=(A,P,M)$. To disambiguate conditional min-entropy, define

$$
 H_{\rm worst}(Y\mid C)=-\log_2\max_{c,y}\Pr(Y=y\mid C=c),
$$

$$
 H_{\rm avg}(Y\mid C)=-\log_2\sum_c\max_y\Pr(Y=y,C=c),
$$

using positive-mass contexts. The sum is the best guessing
probability, since at each $c$ a maximizing word can be chosen
separately. It is a weighted average of the conditional maxima.
Each maximum lies between $1/N$ and one, so
$0\le H_{\rm worst}\le H_{\rm avg}\le256$.

**Theorem 18 (external data and deterministic limits).** With
external $(S,A,P,M)$ and random tables, both quantities equal
256 for every $h$, even zero. Without any constraint on the
deterministic second function, the best lower bound for either
is zero for every $h$. In the random model, additionally
conditioning on both public tables gives zero for a fixed secret.

*Proof.* Theorem 2 gives probability $1/N$ for each word given
$C=c$, after summing over the conditional secret. This proves
both equalities. The constant second function realizes zero
entropy regardless of the other variables. With fixed $d$ and
both tables in the conditioning, $Y$ is determined by $C$ and
the tables. This last assertion concerns the specified probability
law, regardless of who knows the constant $d$. $\square$

**Theorem 19 (sharp bounds if Q3 selection continues).** Suppose
$(S,P,M)$ are external but $A$ may depend on the tables.
Write $\alpha=2^{-h}$. For $h=0$ both entropies are 256.
For every $0<h\le256$ the sharp general worst-case lower bound
is zero. For the average convention the sharp general bound is

$$
 H_{\rm avg}(Y\mid C)\ge
 -\log_2\min\{1-\alpha+1/N,\ \rho_N\},
$$

where the constant is the finite count

$$
 \rho_N=1-\frac{1}{N^N}\sum_{g:D\to D}
        \prod_{i\in D}\left(1-\frac{|g^{-1}(i)|}{N}\right).
$$

Here sharpness means attainment for some allowed experiment at each
$h$, with the two bounds allowed different experiments.

*Proof, worst case.* At $h=0$ the auxiliary value is constant
almost surely, so Theorem 18 applies. Otherwise fix $d=0,p,m$
and take distinct indices $a_0,a_1$. Prescribe mass $\alpha$
at $a_1$ and $\beta=(1-\alpha)/(N-1)$ at each other index.
Then $0<\beta\le1/N\le\alpha$. Choose $a_0$ only on the event
$G(F(a_0),p,m)=0$, using an independent coin of success
probability $N\beta$ there. In all remaining cases sample among
the other indices proportionally to their prescribed masses.
The tested event has probability $1/N$, so $a_0$ has mass
$\beta$ and the entire distribution is as prescribed. Given
$A=a_0$, $Y=0$ surely. This and the attainment rules below
use the literal test word zero, with no secret input to the rule.

*Proof, two upper bounds on guessing.* Fix any guess
$w(A,P,M)$. Take a most probable $a_*$ of mass $\alpha$.
The event of success together with $A=a_*$ is contained in

$$
 \{w(a_*,P,M)=G(S\oplus F(a_*),P,M)\},
$$

which has probability $1/N$ by Theorem 2. Off $A=a_*$ the
contribution is at most $1-\alpha$.

For the other bound, condition on $S=d,P=p,M=m$. Success requires
at least one match among all indices,

$$
 G(d\oplus F(a),p,m)=w(a,p,m)\quad\text{for some }a.
$$

Given the slice $g(t)=G(t,p,m)$, the words $d\oplus F(a)$
are independent uniform over all $a$, by Lemma 1. Set
$x_i=1-|g^{-1}(i)|/N$, and let $k_i$ count the indices guessing
$i$. The probability of no match given the slice is
$\prod_i x_i^{k_i}$, taking zero powers as one.

Its average over slices is minimized when all $k_i=1$. Indeed
if a count $k_i=k\ge2$, some $k_j=0$ since the sum is $N$.
Change these to $k-1,1$. Swapping the output labels $i,j$
preserves the table law, so the old expected product minus the new
one equals the expectation of

$$
 \frac12\left(\prod_{\ell\ne i,j}x_\ell^{k_\ell}\right)
 (x_i-x_j)(x_i^{k-1}-x_j^{k-1})\ \ge\ 0 .
$$

Each such move fills one missing label. With all labels present
the match probability is exactly $\rho_N$ by averaging over the
$N^N$ slices. This proves the second upper bound on success for
every conditional triple, hence also unconditionally. In particular
$\rho_N<1$ since a permutation slice gives positive probability
of no match, and $\rho_N>1/N$ since the identity slice and a
constant first table can realize a match at one specified index but
not another, each individual match having probability $1/N$.

*Proof, attainment for average guessing.* Fix $d=0,p,m$ and guess
$w(a,p,m)=a$. Call $a$ a match if $G(F(a),p,m)=a$. The match
set has a law invariant under permuting labels. Indeed for any
permutation $\sigma$, replacing $F$ by $F\circ\sigma^{-1}$
and the slice $g$ by $\sigma\circ g$ preserves the table count
and permutes the match set by $\sigma$.

One rule chooses uniformly among matches, or uniformly among all
indices if none match. Symmetry gives uniform $A$, and success
has probability $\rho_N$. A second rule favours $a_*$, choosing
it whenever it matches or there is no match, and otherwise choosing
uniformly among matches. This still succeeds with probability
$\rho_N$, with mass $\gamma=1/N+1-\rho_N$ at $a_*$ and equal
remaining masses by symmetry. A random mixture of these two rules
realizes every $\alpha\in[1/N,\gamma]$. For
$\alpha\in[\gamma,1]$, mix the second rule with always choosing
$a_*$, with weight $(1-\alpha)/(1-\gamma)$ on the second.
The mass at $a_*$ is $\alpha$, still largest, and success is

$$
 1/N+\frac{1-\alpha}{1-\gamma}(\rho_N-1/N)=1/N+1-\alpha.
$$

These are exactly the smaller of the two upper bounds in each
range. Taking negative logarithms proves the result. $\square$

### Linear congruences

Here $d,y$ denote residues modulo $n\ge2$. Uniqueness of a
residue need not mean uniqueness of an original word. For example,
if $n<N$, both 0 and $n$ reduce to zero.

**Theorem 20 (existence, multiplicity and solution).** In
$\mathbb Z_n$ suppose

$$
 s_1=y+e_1d,\qquad s_2=y+e_2d.
$$

Choose integer representatives and put $a=e_2-e_1$,
$b=s_2-s_1$, $g=\gcd(a,n)$. A solution exists exactly when
$g\mid b$, and then there are exactly $g$ solution pairs.
In particular, unique solvability is equivalent to $g=1$, when

$$
 d=(s_2-s_1)(e_2-e_1)^{-1},\qquad
 y=(e_2s_1-e_1s_2)(e_2-e_1)^{-1}\quad\text{in }\mathbb Z_n .
$$

*Proof.* Subtraction gives $ad\equiv b\pmod n$. Conversely any
solution of this congruence gives exactly one $y=s_1-e_1d$
and satisfies both equations. The gcd divides $ad$ and $n$,
so it must divide $b$. The gcd and this divisibility test do not
change on adding multiples of $n$ to the representatives.

When $g\mid b$, set $a'=a/g,b'=b/g,n'=n/g$. Dividing the
integer relation $ad-b=\ell n$ by $g$ gives the equivalent
congruence $a'd\equiv b'\pmod{n'}$. Since $a',n'$ are coprime,
there are integers $u,v$ with $ua'+vn'=1$. Indeed take the
smallest positive integer linear combination, which exists since
$n'>0$. Dividing either generator by that combination leaves a
nonnegative remainder which is itself a combination, so minimality
forces both remainders to vanish. Coprimality forces the combination
to be one. Multiplication by $u$ now yields $d\equiv ub'\pmod{n'}$,
and substitution verifies the converse. Thus all solutions are

$$
 d_j=ub'+jn'\pmod n,\qquad y_j=s_1-e_1d_j\pmod n,\qquad 0\le j<g .
$$

Two lifts coincide exactly when their indices agree modulo $g$,
giving the count. For $g=1$, $u$ is an inverse of $a$ and
substitution gives the two displayed formulas. $\square$

**Corollary 21 (the given modulus is composite).** Distinct exponents
are insufficient even for the modulus in Q2.

*Proof.* Since $2^3\equiv1\pmod7$, the residues of
$2^{256},2^{129},2^{32},977$ are respectively $2,1,4,4$.
Thus $n\equiv2-1-4-4\equiv0\pmod7$, and $n>7$.
With $e_1=0,e_2=7,s_1=s_2=0$ the seven pairs
$(d,y)=(jn/7,0)$, $0\le j<7$, are exactly the solutions
by Theorem 20. Changing $s_2$ to one gives none. $\square$
