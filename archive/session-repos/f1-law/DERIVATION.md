# Signed offsets over a uniform state

Numbers and identities are **exact** unless marked **sampled** or **derived bound**.
Use unsigned representatives modulo \(N=2^u\), \(T=N/2\), with bit zero least
significant. Write \(x\) for a word on the **primed** path. A difference
is always unprimed minus primed. Feedforward cancels since both paths start
from the same state. The batch routine in the reference returns the raw
round state, which is exactly what the paired checks need.

The tables concern an isolated top-bit injection. More generally the
schedule supplies known differences \(w_t-w'_t\). A nonzero later
difference adds to the corresponding \(t_1\) difference, so isolation
must be checked when the schedule expands. In particular, changing word
14 can affect word 16 two rounds later. For three active rounds a
reinjection in the third just translates both new outputs by the same
constant, preserving all three summary statistics. The block length
word in the fixture differs from the one in the width notes. The program
checks the fixture schedule as given, including round count 17.

A fixed round is a permutation. The six shifted words recover old
\(a,b,c,e,f,g\), then new \(a\) minus \(t_2\) gives \(t_1\), new
\(e-t_1\) gives old \(d\), and subtraction in \(t_1\) recovers old
\(h\). Thus the primed state is uniform at every round boundary. This
does not establish independence from the offsets.

## 1. Signs, selectors and the first two rounds

For an XOR of rotations \(L\), set \(D=L\delta\). By linearity, a bit
of \(Lx\) changes exactly on the set bits of \(D\). A changed zero
adds its place value and a changed one subtracts it. Hence

\[
 L(x\mathbin\oplus\delta)-Lx =
 \sum_{i:D_i=1}(1-2(Lx)_i)2^i = D-2(Lx\mathbin\& D).
\]

Let \(I=\operatorname{supp}(D)\setminus\{u-1\}\) and
\(q=\operatorname{rank}_{\mathbb F_2} L_I\), restricting output rows.
The top sign has no effect modulo \(N\). The remaining sign patterns
are uniform on a space of size \(2^q\) by equal kernel fibers. Distinct
patterns give distinct differences since multiplication by two is
injective on representatives below \(T\). Support is \(2^q\), and
\(P_2=\Pr[X=X'] = \sum_v p(v)^2=2^{-q}\) for independent draws.

Fair **independent** signs require independent rows. Distinct positions
alone do not imply this. For example at width 6, floor \(\Sigma_0\)
has rotations 0, 2, 4 and identical rows two positions apart.
At width 32 the maps are invertible. A rotation polynomial acts by
multiplication modulo \(z^{32}-1=(z+1)^{32}\) over the binary field
(using powers for right rotations). Each three-term polynomial is one
at 1, hence a unit. Here \(q=|I|\) for every change. The implementation
uses elimination, retaining even the redundant top sign for conditioning.

**Addition and selectors.** A summand changed from \(x\) to \(x+d\)
contributes exactly \(d\). A known XOR perturbation to a block word
instead contributes \(B_j-(B_j\oplus\Delta B_j)\) at injection.
For first-argument XOR mask \(\beta\), the signed contributions at
position \(i\), in units of \(2^i\), are

| function | change |
|---|---|
| \(\mathrm{Ch}(e,f,g)\) | \(\beta_i(1-2e_i)(f_i-g_i)\) |
| \(\mathrm{Maj}(a,b,c)\) | \(\beta_i(1-2a_i)(b_i\oplus c_i)\) |

Indeed the first selects between \(f_i,g_i\), and the second equals
\(a_i\) when \(b_i\ne c_i\) and is otherwise constant. Away from the
top, the other two words alone determine the possibility of a change
but cannot fix its sign. Even a single low bit needs the old first bit.

**One active round.** An injection \(d\) gives
\((d,0,0,0,d,0,0,0)\) with probability one. At the top \(d=T=-T\).

**Two active rounds.** On the primed input to round two, let
\(D_i=\Sigma_iT\), \(s_1=\Sigma_1(e)\mathbin\&D_1\) and
\(s_0=\Sigma_0(a)\mathbin\&D_0\). These patterns are independent of
each other and the two independent tests
\(j_1=f_{u-1}\oplus g_{u-1}\), \(j_0=b_{u-1}\oplus c_{u-1}\).
The tag \((A,E)\) and full output are

\[
 E=D_1-2s_1+Tj_1,\qquad A=E+D_0-2s_0+Tj_0,\qquad
 (A,T,0,0,E,T,0,0).
\]

Enumerate the two image spaces and both tests with equal weight, adding
weights when tags coincide. At width 32 the projection sets are
\(\{6,20,25\}\) and \(\{9,18,29\}\). For each leg the eight signed
sums have absolute value below \(T/2\), hence remain distinct even
modulo \(T\). The additional test doubles each support to 16.
Recovering \(E,A-E\) makes the joint map injective on these 256
choices. The mass and repeat probability are both \(1/256\). The two
disjoint sets also give 64 distinct combined signed sums modulo \(T\)
(the sum of all place values is below \(T/2\)). Only the parity of
the two tests survives in \(A\), giving 128 values there.

### Fixture checks

These are **sampled** counts. The intervals are **derived** central
95% Poisson prediction intervals for fixed cells, computed by discrete
quantiles. The true fixed-cell sampling model for independent states is
binomial. Counts are in fixture row order.

| statistic | exact mean for a fixed cell | sampled counts | Poisson interval | result |
|---|---:|---|---|---|
| specified offset | 4096 | 4042, 4150, 4000 | [3971, 4222] | all inside |
| largest of 256 counts | 1024 | 1117, 1116, 1104 | [962, 1087] | all outside |

For the selected maxima, using total tail probability \(0.05/256\)
per cell gives [907, 1145] by the same Poisson model. All maxima are
inside this simultaneous band (union bound, no independence needed).
All sampled support sizes equal 256. The separate zero-hit note concerns
a different injection and gives no fixed output for comparison here.

## 2. Conditional law of the third round

### Carry transfer

Let \(x\) be uniform and \(\beta=x\oplus(x+\delta)\). With row
index the incoming carry \(c\), column index the outgoing carry \(c'\),
use the two-by-two matrices

\[
 M_i(b)_{c,c'}=\frac12\sum_{v=0}^1
 [b=\delta_i\oplus c]\,[2c'\le v+\delta_i+c<2c'+2].
\]
Then
\[
 \Pr(\beta)= (1,0)\prod_{i=0}^{u-1} M_i(\beta_i)\binom11
\]
in increasing bit order. If \(c=\delta_i\), the outgoing carry is
\(c\). Otherwise it equals \(x_i\). This treats interacting carries
jointly. The top outgoing carry is discarded. Each feasible mask fixes
all carries into the word's positions, and thus fixes exactly the bits
of \(x\) on \(m=\beta\mathbin\&(T-1)\). Write \(v=x\mathbin\&m\)
for their forced pattern and \(n=\mathrm{wt}(m)\). Its path mass is
\(2^{-n}\). All other bits, including the top, are free. The generator
`paths` is this transfer with the forced pattern retained. Discarding
that pattern and resampling independent signs can change the answer.

### Conditioning in the new coordinates

Use lower-case \((a,b,c,d,e,f,g,h)\) now for the primed state **entering
round three**. The unprimed state adds \((A,T,0,0,E,T,0,0)\). By the
round shifts, the old sign constraints in these coordinates are

\[
 \Sigma_0(b)\mathbin\&D_0=s_0,\qquad
 \Sigma_1(f)\mathbin\&D_1=s_1 .
\]

The two old tests specify the top bits of \(c\oplus d\) and
\(g\oplus h\). Integrating out \(d,h\) leaves \(c,g\) uniform.
Neither eliminated word has a difference and both occur only additively.
In particular \(a,e\) are independent uniform words and independent
of the constrained \(b,f\). The two triples are independent conditional
on a full choice from §1. If several choices give the same tag, their
probabilities must be added **before** taking the maximum or squaring.

Let \(P\) denote the new \(t_1\) difference, from \((e,f,g)\)
with \(\delta=E\), and \(Q\) the new \(t_2\) difference, from
\((a,b,c)\) with \(\delta=A\). The full offset is

\[
 (P+Q,A,T,0,P,E,T,0).
\]

Thus the joint probability at a specified vector of this form is the
sum over compatible choices of their weights times
\(p_1(P\mid E,s_1)p_0(Q\mid A,s_0)\). This is an exact factored
distribution at width 32 as well.

### One leg as a finite affine mixture

In either leg use \(x\) for the first argument and \(F\) for the
second. Draw \(F\) uniformly on the affine fiber just derived. The
third argument is fresh and uniform. Its bits can be integrated out
independently. Below the top the selector difference has law

\[
 U_m-W,\qquad W=\begin{cases}
 (v\oplus F)\mathbin\&m & (\mathrm{Ch}),\\
 v & (\mathrm{Maj}),
 \end{cases}
\]

where \(U_m\) is an independent uniform submask of \(m\).
For choice the two values at a flipped bit are \(F_i-1,F_i\) if
\(x_i=0\), and \(-F_i,1-F_i\) otherwise. For majority the test
against the third bit is fair. The second argument also flips at the
top, giving a top contribution \(TH\) with the following exact bit law.

| selector | \(\beta_{u-1}=0\) | \(\beta_{u-1}=1\) |
|---|---|---|
| choice | \(x_{u-1}\) | fresh fair bit |
| majority | fresh fair bit | \([x_{u-1}=F_{u-1}]\) |

For example, when both majority inputs flip, unequal inputs still leave
the third bit in control, while equal ones force a flip. For choice,
switching the selected argument compares one fixed bit to a fresh one.

Set \(D=L\beta\), \(J=D\mathbin\&(T-1)\). With complements restricted
to the word, define
\[
 C=D-2J-m,\quad Y=(2(\overline{Lx}\mathbin\&J))\oplus TH,
 \quad Z=m\oplus W .
\]
The leg equals \(C+Y+Z+U_m\) modulo \(N\). Adding \(TH\) indeed
acts as XOR even if another term already occupies the top position.
The pair \((Y,Z)\) is affine in the remaining free bits of \(x,F,H\).
`components` computes its origin and a basis by binary elimination.
The sources in the two words separate. Choice uses \(F\) only in
\(Z\), and majority has constant \(Z\). This representation retains
all within-word correlations. Conditional on the path the basis
coefficients and the submask coins are independent. A single assignment
in the mixture has mass \(2^{-2n-\mathrm{rank}}\), including the path
weight. All leg masses fit a common denominator \(2^{3u}\), since the
rank is at most \(u+n\) and also at most \((u-n)+n+1\) (with a fresh
top bit) and \(n\le u-1\).

### Mode certificate

Eliminate the two bases separately, pivoting at the **least** set bit.
A coefficient first used at a pivot is a new fair coin. The submask
provides one more such coin on each position in \(m\). Mark by \(G\)
the union of the three sets of fresh positions. Given every previous
coin, the next output bit at a marked position is fair, regardless of
incoming carry. Hence a single path contributes at most
\(2^{-n-|G|}\) to any specified output.

The search splits on low output prefixes. Keep one residual base and
two residual affine origins per path and branch, applying pivot vectors
before shifting off a bit. If \(k\) fresh coins enter, enumerate
\(2^k\) assignments and send each to its actual output bit with the
updated carry. The bound for each assignment is the parent bound divided
by \(2^{\max(k-1,0)}\), since one fair output bit was already charged
when \(k>0\). Equal residuals merge by addition. At full depth these
bounds are exact probabilities. A subtree whose sum cannot beat the
incumbent cannot contain an improvement. Partial mixtures supply valid
lower bounds because all weights are nonnegative. The last pass includes
every path, even those omitted in earlier passes.

At width 32 all 256 tags are distinct, and the final vector recovers
both leg outputs. The mode is the maximum of the products of the leg
modes divided by 256. Negating a difference exchanges the two inputs,
complements the old sign pattern on its mask and negates the leg
output. This preserves all summary statistics. For majority, only the
top of \(b\) matters after averaging over \(c\). It stays fair on
every fiber since the kernel has a vector with that bit set (checked
by elimination). Thus its sign pattern can be dropped at width 32.
There are 64 majority and 8 choice cases after these reductions.

### Counting distinct outputs

Use the same pivot transitions, replacing addition of weights by union of
sets. For each carry path build a binary decision diagram in increasing
bit order. For each possible next digit, its child is the union of all
reachable suffixes for that digit. An exhausted word accepts its only
empty suffix, since the final carry is discarded. Union over all paths
therefore accepts precisely the support, by induction on remaining width.

Nodes with equal children can skip that bit. Intern identical triples
(position, zero child, one child) and memoize unions, comparing the full
keys after hashing. For a node at bit \(i\) with child at bit \(j\),
the child's count contributes \(2^{j-i-1}\) times its number of
accepted suffixes. Terminals have position \(u\), counts zero and one.
Also multiply the root count by two for each skipped initial bit. All
per-leg counts fit in 64 bits. The two independent leg supports multiply
within a tag. Distinct tags give disjoint sets, so their sizes add.

### Counting equal pairs

For each pair of paths draw independent basis coefficients and submask
bits. Write a path's assignment exponent as \(e=2n+\mathrm{rank}\)
and its number of remaining independent coins at step \(i\) as \(r_i\).
Count paired assignments with equal outputs. Initially the signed
residual is the first base minus the second. After choosing the new
basis coefficients, add the first current \(Y,Z\) digits and subtract
the second ones from this residual to get \(q\). With submask digits
\(v,w\) (fixed to zero off their masks), the recursion is

\[
 F_i=\sum_{\text{new coins}} [q+v-w\equiv0\pmod2]\,
 F_{i+1}\big((q+v-w)/2,\text{shifted affine origins}\big),\quad F_u=1 .
\]

This is division of the remaining difference by two after checking its
low bit. Memoize on path pair, position, residual and four affine origins.
If every remaining digit has a fresh coin on at least one side then
the equality tests each cost exactly one bit, even conditional on all
previous assignments. The remaining count is then
\(2^{r_i+r'_i-(u-i)}\). This shortcut includes the terminal case.
Eliminating later pivots from earlier vectors leaves the law unchanged
and makes more suffixes identical.

The contribution to leg \(P_2\) is \(F_0/2^{e+e'}\), doubled for
distinct paths when iterating unordered pairs. The verifier checks that
each path uses at most 63 coins after selecting its mask, and that the
number of paths is below \(2^{16}\). Thus individual counts, even
doubled, fit in 128 bits and the sum in any exponent bin fits in 192.
The final weighted sums use arbitrary precision integers. For distinct
tags of equal mass the final repeat probability is

\[
 256^{-2} \sum_{\text{tags}} P_2(P\mid\text{tag})P_2(Q\mid\text{tag}).
\]

### Reference checks

All checks use unsigned residues. At width 4 the paired batch sweep
starts at injection word zero with every one of the \(2^{32}\) states
once per scaling. To run one step at a time with the batch interface,
add \(K_t-K_0\) to its first word. Check the four constant columns
at each step and histogram all four remaining columns together.
Compare full count maps, including multiplicities, for rounds 1, 2, 3.

At width 5 there are \(2^{40}\) states. For one round a single class
suffices. For two rounds enumerate the two first arguments and the four
selector input top bits on the uniform primed input. Give each class
the same number of states. For three rounds, use the uniform third
input coordinates. Run the reference second round for all
\((b,c,d_{u-1},f,g,h_{u-1})\). Old fourth and eighth words can be set
to zero when measuring differences, and the lower bits of \(d,h\)
cannot affect the tag. For each measured tag make a joint frequency
matrix \(J_{(b,c),(f,g)}\). Use separate third-round reference lookups
\(L_{(b,c),Q}\) and \(R_{(f,g),P}\), counting all \(a\) and all
\(e\) respectively. The exact reference count matrix is

\[
 2^{2u-2} L^\mathsf{T} J R .
\]

The multiplier restores the lower bits of \(d,h\). This calculation
retains the joint table without imposing the analytic independence
factorization. It is also checked at width 4. Compacted transfer paths
are compared against every \((x,\delta)\) at both widths. For every
small conditional leg the prefix search, support diagram and paired
recursion are each compared against its explicit distribution.

| width | scale | two-round support | three-round support | three-round mode mass | three-round \(P_2\) |
|---:|---|---:|---:|---:|---:|
| 4 | floor | 16 | 4096 | 9/16384 | 18795/67108864 |
| 4 | round | 32 | 6272 | 11/4096 | 28453/67108864 |
| 5 | floor | 32 | 20736 | 1/1024 | 39825/268435456 |
| 5 | round | 64 | 65536 | 231/4194304 | 2716553/137438953472 |

The two-round rows are uniform. All entries here are exact.

### Three rounds at width 32

The exact support is **714099999582995095104** and the exact modal mass is

\[
\frac{280028272136624221349}{2^{103}}.
\]

The exact repeat probability is

\[
 P_2=\frac{1025889724663126330493293883855641114718006351409069946296567995}
 {2^{253}}.
\]

One maximizing vector, with unsigned hexadecimal words, is

```
b88acf58 e20c01c0 80000000 00000000 0007de00 020fffc0 80000000 00000000
```

The full vector list would already exceed \(2^{69}\) rows. The
affine mixture and `offset_mass` supply the exact distribution as a
point query. The JSON records the 72 canonical leg summaries.

## 3. Rotation alignment and carry-free positions

For **every** block index \(0\le j<16\) and bit \(0\le b<32\),
the direct projection through \(\Sigma_1\) has positions
\(b-6,b-11,b-25\), and through \(\Sigma_0\) has positions
\(b-2,b-13,b-22\), all modulo 32. Every one of these 512 positions
has the maximal pair of weights \((3,3)\). None is a singleton.
There is a top output bit in the first projection precisely at
\(b\in\{5,10,24\}\) and in the second at
\(b\in\{1,12,21\}\). In those projections one sign drops out.
In general a singleton has deterministic rotation difference only
if it lands at the top. A selector can still change the whole word.

This classification describes direct XOR images. At injection the
signed increment is \(\pm 2^b\). Only \(b=u-1\) guarantees a
one-bit XOR mask on the next round input for every state. At lower
bits a carry or borrow into the next position occurs on half the
inputs. For multi-bit block changes the signed increment must likewise
go through the carry transfer before applying the rotation law.

For any width translate the displayed top sets by \(b-(u-1)\)
modulo \(u\) to classify all bits. Entries use the code's half-up
rounding and count rotations with **odd multiplicity**. At rounded width
4, rotations \((1,1,3)\) cancel down to rotation 3, giving a singleton
at bit 0 for a top flip. A set of distinct rotation distances alone
(as returned by the reference projection helper) would give a different
answer.

In the last two columns a pair counts inputs of weight at least two
giving image weight one and two respectively. All entries are exact.

| width | scaling | top set 1 | top set 0 | ranks 1,0 | counts 1 | counts 0 |
|---:|---|---|---|---|---|---|
| 4 | floor | 0,2,3 | 1,2,3 | 4,4 | 4,6 | 4,6 |
| 4 | round | 0 | 0,1,2 | 4,4 | 0,6 | 4,6 |
| 5 | floor | 1,3,4 | 1,2,4 | 5,5 | 5,10 | 5,10 |
| 5 | round | 0,2,3 | 1,2,3 | 5,5 | 5,10 | 5,10 |
| 6 | floor | 1,3,4 | 1,3,5 | 6,2 | 6,15 | 0,0 |
| 6 | round | 0,3,4 | 1,3,4 | 6,6 | 6,15 | 6,15 |
| 7 | floor | 1,4,5 | 2,4,6 | 7,7 | 7,21 | 7,21 |
| 7 | round | 1,4,5 | 1,3,5 | 7,7 | 7,21 | 7,21 |
| 8 | floor | 1,5,6 | 2,4,7 | 8,8 | 8,28 | 8,28 |
| 8 | round | 1,4,5 | 1,4,6 | 8,8 | 8,28 | 8,28 |
| 32 | both | 6,20,25 | 9,18,29 | 32,32 | 32,496 | 32,496 |

For a complete enumeration, row-reduce the columns \(L(2^i)\)
with input witnesses attached. For each target \(2^i\) and
\(2^i\oplus 2^k\), \(i<k\), solve once and add the entire kernel
by XOR if consistent. Discard inputs of weight less than two. This
enumerates exactly the requested preimages since the targets are
disjoint and exhaustive. Equivalently for invertible maps, take
all cyclic shifts of \(L^{-1}(1)\) and all pairwise XORs of distinct
shifts, then filter by weight. For floor width 6 the singular map
repeats each parity-class bit three times, so no nonzero target of
weight below three is attained. The report `law2_width32.json` includes
every input as an unsigned mask under `exact_projections`. All lists
through width 8 also agree with a direct scan.

## 4. Scoring the specified two-round transition

The probability term to replace is the **joint transition to the
specified signed offset** from the fixed post-injection difference.
Injection costs zero bits, as do the shifted copies and the final
additions once their summand differences are known. Score the actual
signed rotation outcomes and the selector tests. A rotation XOR mask
is fixed at this step. The sign choices describe which signed sum
appears, so charging for the apparent bit transitions or carry runs
in its modular representation would count information already fixed
by the signs. Likewise scoring \(A\) and \(E\) separately would
charge shared information twice.

The fixture offset has \(E=D_1\) and \(A-E=D_0\). This fixes
three signs and one test independently on each side. Its exact
negative log probability is
\[
 -\log_2[(2^{-3}2^{-1})(2^{-3}2^{-1})]=8\text{ bits}.
\]
The supplied heuristic score of 35 bits exceeds this by 27 bits.
The permitted references give no transition-count formula or itemized
score. The value 35 is a reported baseline, and its internal summands
cannot be reconstructed uniquely from those files.

## Reproduction and data layout

From the repository root, run

```sh
/home/sdancer/neo/.venv/bin/python -B exact_law.py --enumerate4
/home/sdancer/neo/.venv/bin/python -B law3.py --workers 5
```

The first command writes a reusable local histogram cache `.all4.npz`.
Either script generates it if absent. The second command checks the
small laws and regenerates all width-32 statistics. Add `--small-only`
to run just its small checks without replacing the complete report.
The arithmetic in both reports is integral or rational except for
evaluating the requested Poisson quantiles. The Python verifier compiles
two embedded counting routines with the local `cc` command, using
128-bit integer support and a temporary directory inside the repository.
The routines need no headers. Workers run in separate processes.

* `results/law2_width32.json` lists each offset with its probability,
  the fixture comparisons and all projection masks. In addition to the
  round checks, all XOR changes and all inputs at widths 4 through 8
  are checked against the rank formula for both maps and scalings.
* `results/law3_small_width.json` stores one count matrix per tag.
  Index by row \(P\), column \(Q\), and divide by the given state count.
  Tags absent from a table have mass zero. For width 32, `which=1`
  designates choice and `which=0` majority. Canonicalization negates
  increments with the top bit set, complements their projected signs,
  then sets the irrelevant majority sign parameter to zero.

For an exact probability query, use

```python
from arxw import ARX
from law3 import offset_mass

value = offset_mass(ARX(32), (0xb88acf58, 0xe20c01c0, 1 << 31, 0,
                              0x7de00, 0x20fffc0, 1 << 31, 0))
```
