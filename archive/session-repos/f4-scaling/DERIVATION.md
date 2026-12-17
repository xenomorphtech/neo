# Exact laws under word-width scaling

**Proved.** For both scales and every allowed width, the eight-word map into
the first state is bijective after eight rounds, the schedule has the same
word dependencies, and the first complete bit dependence of the double
compression is at $R=8$. For the separate uniform-state experiment, a
penultimate top-bit flip gives **256 equiprobable offsets only at floor 32
and round 24–32**. At every other setting there are fewer offsets, still
equiprobable. The sign at the top bit disappears under modular reduction.
The selector also absorbs a sign at the **second highest** bit.

**Exact conventions.** Labels apply to the text, displays and tables of
their paragraph or labelled group. “Exact” specifies a definition, input or
criterion. “Proved” includes finite proofs by explicit witnesses or binary
elimination. “Checked-exhaustively” describes a complete enumeration over
the indicated domain. All counts are integers.

## Two experiments

**Exact.** Write $n=2^u, T=n/2, h_*=u-1$, with $3\le u\le32$.
Word arithmetic is modulo $n$, bits start at zero, and round $j$
is included when $R\ge j+1$. Use the low $u$ bits of the constants
and the padding in `arxw.py`. Floor uses $\lfloor ru/32\rfloor$.
Round uses $\lfloor(ru+16)/32\rfloor$ clamped to $[1,u-1]$, including
for shifts. This rounds half upwards. In classifications, “floor 3”
and “round 3” abbreviate scale and width, with round indices identified
separately. The two objects are

* $F_R(t)=\operatorname{compress}(\operatorname{compress}(S1,t\Vert C,R),\mathrm{PAD},R)$, with **both** feedforwards. Functional dependence
  means there exists a pair differing only in the stated coordinate that
  changes the specified result.
* The offset of two **single** compressions from the same uniform state,
  unprimed minus primed. Fix the blocks and inject a top-bit flip into
  the last or penultimate schedule word read, with all other words read
  equal. For example, use the base block in `WIDTH.md`, injection at 0,
  and $R=1,2$. The initial feedforward terms cancel.

**Proved.** In a common prefix with fixed words each state round is a
permutation. From the shifted registers recover the old $a,b,c,e,f,g$.
Put $G(a,b,c)=\Sigma_0(a)+\mathrm{Maj}(a,b,c)$ and
$H(e,f,g)=\Sigma_1(e)+\mathrm{Ch}(e,f,g)$. Recover
$p=a'-G$, then $d=e'-p$ and $h=p-H-K_j-w_j$, where primes in
this inversion denote the next state. Thus the state before injection
and the unprimed state immediately afterwards are uniform. This argument
needs a uniform starting state. In $F_R$ the two second compressions
generally start from different states, so the offset laws below do not
give offset probabilities for $F_R$.

## 1. Injecting the eight words

**Proved, all 60 settings.** Let $A_i,E_i$ be the new first and fifth
words after $i$ rounds. Index the initial registers by
$(A_0,A_{-1},A_{-2},A_{-3},E_0,E_{-1},E_{-2},E_{-3})$.
For $1\le i\le8$ put $G_i=G(A_{i-1},A_{i-2},A_{i-3})$.
The round equations give
$$
 p_i=A_i-G_i,\qquad E_i=A_{i-4}+p_i,\qquad
 t_{i-1}=p_i-E_{i-4}-H(E_{i-1},E_{i-2},E_{i-3})-K_{i-1}.
$$
Given the output $A_8,\ldots,A_5,E_8,\ldots,E_5$, in order
$i=8,7,6,5$ find $A_{i-4}=E_i-A_i+G_i$. The entire first-word
history is now known. Run the displayed equations forwards to recover
every $E_i$ and message word uniquely. This constructs an inverse on
every target state. Local invertibility in a message word by itself would
leave the displaced registers to account for.

**Proved.** Rounds 8–15 read only $C$, hence preserve bijectivity by
the state inverse above. So does adding fixed $S1$ to the resulting
state. This proves bijectivity of the first compression for $8\le R\le16$.
There is no such inference here for the second feedforward.

## 2. Schedule geometry

**Proved, all 60 settings.** The first expansion is
$$
 w_{16}=t_0+\sigma_0(t_1)+C_1+\sigma_1(C_6).
$$
The first expanded reads of $t_0,\ldots,t_7$, respectively, have indices
**16, 16, 17, 18, 19, 20, 21, 22**. The sets of free-word indices are

| Round | Indices |
|---|---|
| 0–7 | just the round index |
| 8–15 | none |
| 16, 17 | 0–1, 1–2 respectively |
| 18, 19 | 0–3, 1–4 respectively |
| 20, 21 | 0–5, 1–6 respectively |
| 22–63 | 0–7 |

**Proved.** Start with singleton sets and empty sets for the first
sixteen words. Taking unions at lags $16,15,7,2$ gives the table as an
upper bound. Both 22 and 23 are full, and lag 2 then suffices. The first
full expanded read is round 22 ($R=23$). Earlier reads remain partial.
To show equality for actual functions requires ruling out cancellation
and loss at shifts. The finite witness proof below supplies every
positive entry with $C$ fixed. For example, at floor 10 use
$t=(195,472,448,941,593,44,852,204)$ and flip the high bit of
$t_0$. The two even-index subsequences from 16 through 28 are
$$
(661,54,429,1019,966,231,727),\qquad
(149,1014,549,10,840,216,726).
$$
Here the two rotations of $\sigma_1$ cancel, leaving a right shift by
three. Carries in the additions still permit the final change.

**Proved by scaling the four triples.** The small $\sigma_0$ first
rotation is zero at floor 3–4, its shift is zero at floor 3–10, and
the $\sigma_1$ shift is zero at floor 3. The two $\sigma_1$ rotations
coincide at floor 3–6, 8, 10 and round 3–5, 7, 9. There are no other
zero small rotations or shifts, or equal pairs of small rotations.
These facts change the functions within the graph.

## 3. First complete bit dependence

**Proved, all 60 settings.** For $R<8$ the first compression has not
read $t_7$, and the second has no other access to it. At $R=8$
each of the $(8u)^2$ input–output bit pairs has a witness. This proves
the first such round count. It states neither a probability of change
nor a monotonicity theorem for later rounds.

**Proved by finite certificates for sections 2 and 3.** The following
bounds and generation rule specify short reproducible lists of pairs.
Start $x=1$ anew per test. For each next word successively XOR into
$x$ its left shift by 13, right shift by 17, and left shift by 5,
using the latest value and reducing to 32 bits after each operation.
Take its low $u$ bits. Group successive words into tuples of eight,
numbered from one.

* For schedules take at most 36 tuples. For each coordinate separately
  XOR $T$ into that word on odd tuples and $n-1$ on even tuples.
  Record a bit for the coordinate at every changed schedule index.
  The OR masks equal the union bounds in section 2.
* For $F_8$ take at most 23 tuples. For each input bit $i$, OR the
  packed values $F_8(t)\oplus F_8(t\oplus 2^i)$ across the list,
  packing word zero lowest. Every OR is $2^{8u}-1$.

**Proved.** Each set bit certifies an existential statement by a direct
evaluation. A zero outside the schedule bound follows from the recurrence.
Thus the finite loops give a proof without any inference from a success
frequency. `schedule_proof` and `bit_proof` stop as soon as the
certificates are complete. The per-setting prefix lengths are in
`results/checks.json`.

## 4. Signs, projection sets and rank

**Exact.** For $L=\Sigma_k$, take the binary matrix whose column
$j$ is the word $L(2^j)$. Write $\rho_L(I)$ for the rank over
$\mathbb F_2$ after keeping the rows in $I$. Set
$m=L(\delta)$, $I=\operatorname{supp}(m)$ and $z=L(x)$.
The effective projection of bit $b$ consists of the positions
$b-r\bmod u$ occurring an **odd** number of times in the rotation
triple. Write $P_k$ for that projection of $h_*$. The raw set
returned by `projection` keeps even multiplicities once.

**Proved, all settings.** As an integer identity on unsigned representatives,
$$
 L(x\oplus\delta)-L(x)
  =m-2(z\mathbin{\&}m)
  =\sum_{i\in I}(1-2z_i)2^i .
$$
Indeed $L$ is XOR-linear, so precisely the bits in $I$ toggle.
For uniform $x$, any restriction of $z$ is uniform on its binary
image by equal kernel sizes. Every individual sign is fair since each
row has odd weight. The signs on $I$ are jointly independent exactly
when $\rho_L(I)=|I|$. The respective numbers of equiprobable offsets are
$$
 K_{\mathbb Z}=2^{\rho_L(I)},\qquad
 K_{\bmod n}=2^{\rho_L(I\setminus\{h_*\})}.
$$
The integer map from the masked sign vector is injective, while
multiplication by two modulo $n$ loses exactly its top bit. Thus the
maximum of $|I|$ independent sign bits means **$2^{|I|}$ values**.
For that modular maximum the exact conditions are full row rank on
$I$ and $h_*\notin I$. These also cover $\delta=0$. If the
cardinality $|I|$ itself is intended literally, equality requires it
to equal the relevant power of two above.

**Proved.** Independence for *every* $\delta$ is equivalent to full
matrix rank. Necessity follows by taking $\delta=n-1$, whose image
is all ones. Here are all rank defects, written as width (rank).

| Scale | $\Sigma_1$ | $\Sigma_0$ |
|---|---|---|
| floor | 3 (1), 12 (10), 21 (18), 24 (20) | 3 (1), 6 (2), 9 (3), 12 (4), 30 (28) |
| round | 9 (7), 12 (10), 15 (11), 30 (28) | 21 (19), 28 (25), 31 (26) |

**Proved by finite elimination.** For this and subsequent rank tables
loop over $3\le u\le32$ and both scalings. For each column XOR
$2^{(j-r)\bmod u}$ over the three scaled rotations, then AND with the
row mask. While the leading one already has a pivot, XOR out that pivot.
Save each nonzero remainder as a new pivot. This preserves the span
and the saved leading ones are distinct, so their count proves the
rank. `basis` and `projections` implement these steps. In particular,
a singular full matrix can have independent signs on a small projection.

**Proved classification for a single bit.** The following cases exhaust
the exceptions to three effective positions and three independent integer
signs per branch. Translating the input bit cyclically translates the
row set and permutes the columns, preserving rank.

* Round 3 has triples $(1,1,2)$ on both branches. Round 4 has
  $(1,1,3)$ on branch 1. The repeated pair cancels, leaving only
  position 0 for the top input in each of these triples. All other
  triples have three distinct rotations.
* At floor 3 both restricted ranks are one. At floor 6, 9 and 12
  branch 0 has rank one. In these cases the rotations are
  $0,u/3,2u/3$, so the three selected rows are identical.
* A zero rotation puts the top bit back on itself at floor 3–5 on
  branch 1 and floor 3–15 on branch 0. Round has none. Thus both
  branches have eight distinct modular offsets for the top input
  exactly at floor 16–32 and round 5–32.
* The literal pair $\{6,20,25\},\{9,18,29\}$ occurs at floor 31–32
  and round 32. The pairs of sets below determine every
  intersection and union. In particular, disjointness first occurs
  at floor 8 and round 9 and need not persist at the next width.

**Proved by the same finite rotation rule.** Entries are $P_1/P_0$.
Beyond width 12 the sets are disjoint for both scales.

| $u$ | floor | round |
|---|---|---|
| 3 | {0,1,2} / {0,1,2} | {0} / {0} |
| 4 | {0,2,3} / {1,2,3} | {0} / {0,1,2} |
| 5 | {1,3,4} / {1,2,4} | {0,2,3} / {1,2,3} |
| 6 | {1,3,4} / {1,3,5} | {0,3,4} / {1,3,4} |
| 7 | {1,4,5} / {2,4,6} | {1,4,5} / {1,3,5} |
| 8 | {1,5,6} / {2,4,7} | {1,4,5} / {1,4,6} |
| 9 | {1,5,7} / {2,5,8} | {1,5,6} / {2,4,7} |
| 10 | {2,6,8} / {3,5,9} | {1,6,7} / {2,5,8} |
| 11 | {2,7,8} / {3,6,10} | {1,6,8} / {2,6,9} |
| 12 | {2,7,9} / {3,7,11} | {2,7,9} / {3,6,10} |

## 5. One and two active rounds

**Proved, one round.** Since $-T=T\bmod n$, toggling $T$ in the
last word adds $T$ to $p$. The entire offset is
$(T,0,0,0,T,0,0,0)$ for every state. No uniformity assumption is
needed. For a fixed last word and any other fixed change the two
nonzero slots likewise equal the fixed unprimed minus primed word
difference, which need not act as a fixed XOR on the state.

**Proved, two rounds.** Immediately after injection only $a,e$ have
toggled at the top. In the next round let $D_1,D_0$ be the unprimed
minus primed offsets of $H(e,f,g),G(a,b,c)$ respectively. The output is
$$
 (D_1+D_0,T,0,0,D_1,T,0,0).
$$
The triples are disjoint independent uniform words. The selector terms
have offsets $T(f_{h_*}\oplus g_{h_*})$ and
$T(b_{h_*}\oplus c_{h_*})$. These fair bits are independent of each
other and of both rotation sign vectors. The two varying output words
recover the branch offsets by subtraction. Consequently overlap between
$P_1$ and $P_0$ can affect the first-word marginal but **cannot by
itself** merge joint outcomes.

**Proved.** Reduce a branch modulo $T$ first. The fair selector then
supplies either lift to modulo $n$ with equal probability. In the sign
formula modulo $T$, doubling discards positions $u-2,u-1$. Put
$$
 J_k=P_k\cap\{0,\ldots,u-3\},\qquad d_k=\rho_{\Sigma_k}(J_k).
$$
The marginal of branch $k$ is uniform on $2^{1+d_k}$ points. Hence
the joint law is uniform with
$$
 K=2^{2+d_1+d_0},\qquad
 K=2^{2+|P_1|+|P_0|}
 \ \Longleftrightarrow\
 \bigwedge_{k=0,1}\big(J_k=P_k\ \text{and}\ d_k=|P_k|\big).
$$
Every rank loss is nonnegative, proving both directions. In particular,
a rotation by one gives a sign whose two values differ by $T$.
At floor 31 even the literal projection sets agree with width 32,
but position 29 is now $u-2$.

**Proved classification.** With effective sets the equality on the right
holds at floor 32, round 3 and round 24–32. Round 3 gives $K=16$.
If using the raw sets from the helper, the equality holds only at floor
32 and round 24–32. At exactly these latter settings both projections
have three independent signs below $u-2$. The full 32-bit count law
then holds, including 16 values of $e$ and 128 of $a$. Disjoint
positions give six distinct sign bits modulo $T$ in $a$, and the XOR
of the selectors gives its remaining bit.

**Proved by finite rank and sumset enumeration.** Entries below are
$K,\ |\operatorname{supp}a|,\ |\operatorname{supp}e|$ for the offset.
For each branch form the set of $-m+2z+sT\bmod n$ with $s=0,1$
and $z$ ranging over the span of the columns masked by $m=\Sigma_k(T)$.
Count the sumset for $a$ and the branch-1 set for $e$.
The probability of each joint outcome is $1/K$. The first-word
marginal need not be uniform, for example 12 does not divide 32.

| $u$ | floor | round |
|---|---|---|
| 3 | 16, 4, 4 | 16, 4, 4 |
| 4 | 16, 8, 4 | 32, 8, 4 |
| 5 | 32, 8, 4 | 64, 16, 8 |
| 6 | 32, 12, 8 | 64, 16, 8 |
| 7 | 64, 16, 8 | 64, 24, 8 |
| 8 | 64, 32, 8 | 128, 24, 16 |
| 9 | 32, 16, 8 | 128, 64, 16 |
| 10 | 64, 32, 8 | 128, 64, 16 |
| 11 | 128, 64, 16 | 128, 48, 16 |
| 12 | 64, 32, 16 | 128, 64, 16 |
| 13–23 | 128, 64, 16 | 128, 64, 16 |
| 24–31 | 128, 64, 16 | 256, 128, 16 |
| 32 | 256, 128, 16 | 256, 128, 16 |

## 6. Carries and the meaning of “like the top bit”

**Exact.** Call an XOR translation carry-free if it commutes with every
additive translation. This asks whether a fixed XOR can pass unchanged
through an arbitrary addition. It is distinct from the rank question
for an XOR already present at the input to a rotation.

**Proved.** Commutation is equivalent, by starting at zero, to
$x\oplus\delta=x+\delta\bmod n$ for every $x$. Their difference is
$-2(x\mathbin{\&}\delta)$, so precisely $\delta=0,T$ qualify.
For a single bit $b$ only $b=u-1$ qualifies. In particular, for a
uniform word $x$, addition of $2^b$ toggles the interval of bits
starting at $b$ through the first zero, truncated at the top.
Subtraction interchanges zeros and ones. The length $L$ has law
$$
 \Pr(L=\ell)=
 \begin{cases}
  2^{-\ell} & 1\le\ell<u-b,\\
  2^{-(u-b-1)} & \ell=u-b.
 \end{cases}
$$
The shorter events specify $\ell-1$ continuing bits and a stop. The
last specifies only the continuing bits. The post-injection words
$a,e$ have independent such chains since they were independently
uniform in the unprimed state.

**Exact table, proved by sections 4–6.** The sign columns give all bits
for which a *direct* XOR $2^b$ gives $2^{|I|}$ modular signed values
on **both** projections, using their respective masks $I$. Omitted
bits fail at least one sign test. The first two bit columns apply to
both scales. None of these widths has a carry-free bit giving the full
width-32 two-round count.

| $u$ | carry-free | can propagate | maximal signs, floor | maximal signs, round |
|---|---|---|---|---|
| 3 | 2 | 0–1 | ∅ | 0,2 |
| 4 | 3 | 0–2 | ∅ | 3 |
| 5 | 4 | 0–3 | 3 | 4 |
| 6 | 5 | 0–4 | ∅ | 2,5 |
| 7 | 6 | 0–5 | 2,5 | 3,5,6 |
| 8 | 7 | 0–6 | 3,6 | 3,4,6,7 |
| 9 | 8 | 0–7 | ∅ | 4,7,8 |
| 10 | 9 | 0–8 | 1,4,7,8 | 4,5,8,9 |
| 11 | 10 | 0–9 | 0,4,5,8,9 | 2,4,5,6,9,10 |
| 12 | 11 | 0–10 | ∅ | 2,5,6,9,10,11 |

### A two-round test including non-top changes

**Exact.** For a fixed changed word let $d=w'_j-w_j\bmod n$.
Given an XOR mask $\delta$ on that word, $d=\delta-2(w_j\mathbin{\&}\delta)$.
For a multibit mask this can depend on the base word. In each branch
write $y=x+d\bmod n$, and compute primed minus unprimed for convenience.
Reversing the offset negates the answer without changing probabilities
up to relabelling. The two shifted output slots are fixed at $d$.

**Proved.** The following finite condition works for arbitrary $d$.
Consider possible carries $c_0=0,c_1,\ldots,c_u$ in adding $d$.
At position $i$, if $d_i=c_i$, then $c_{i+1}=c_i$ is forced and
$x_i$ is free. Otherwise $y_i=1-x_i$ and $x_i=c_{i+1}$.
Thus each valid path fixes exactly the bits in
$B=\{i:d_i\ne c_i\}$ and has probability $2^{-|B|}$. Include
both possible final carry values when allowed. Let $v$ contain the
fixed bits with free bits zero, $\beta=\sum_{i\in B}2^i$ and
$m=\Sigma_k(\beta)$. For that path use the affine sign set
$$
 Z_k=(\Sigma_k(v)\mathbin{\&}m)\ \oplus\
 \operatorname{span}_{\mathbb F_2}
 \{\Sigma_k(2^i)\mathbin{\&}m:i\notin B\}.
$$
Every element has equal conditional mass. The possible selector offsets
are the following integer sumsets, with one summand per changed bit.
$$
 C_1=\sum_{i\in B}2^i\{-1,0,1\},\qquad
 C_0=\sum_{i\in B}2^i\{0,1-2v_i\}.
$$
For Ch the two alternative selected bits are independent fair bits,
giving probabilities $1/4,1/2,1/4$. Maj copies the changed bit when
the two other bits disagree and otherwise stays constant, giving
$1/2,1/2$. All these choices are independent of the free signs given
the path. For each branch form
$$
 V_k=\bigcup_{\text{valid paths}}
 \{m-2z+c\bmod n:z\in Z_k,\ c\in C_k\}.
$$
The necessary and sufficient test for a proposed count $2^p$ is
$|V_1||V_0|=2^p$, by branch independence and invertibility of the
two-output sum map. This constructs the test from carries and restricted
linear images alone. Adding the stated probability products over
coincident residues gives the full law. Section 5 simplifies the test
for the carry-free change.

**Proved by reduction and finite enumeration.** For a single flipped
message bit $b$, now use $P_k(b)=\operatorname{supp}\Sigma_k(2^b)$
and $p=2+|P_1(b)|+|P_0(b)|$. Besides the top-bit cases of section 5,
the only equalities of **cardinalities** are floor $(u,b)=(4,0),(5,3)$.
Neither is a carry-free mechanism. For example at floor 4, bit 0,
the 16 values in branch 1 have counts ranging from 80 to 424 among
$16^3$ triples, so even equiprobability fails.

**Proved enumeration bound.** It suffices to add $s=2^b$ since
subtraction reverses uniform pairs. A chain through the top has positive
probability. Even just the selector choices on that chain include a
complete set of $2^{u-b}$ multiples of $s$ modulo $n$ in either
branch, up to a translation. Indeed subset sums of consecutive powers
of two with fixed signs give a translated interval in units of $s$.
If $u-b>4$, the product therefore exceeds 256. Otherwise loop over
the at most 16 high parts $x=0,s,\ldots,n-s$. Put $y=x+s\bmod n$
and $\beta=x\oplus y$. The low $b$ free columns give the span in
`carry_branch`. Since the changed bits form an interval, the two
selector sets are every multiple of $s$ in
$[-\beta,\beta]$ and
$[-(x\mathbin{\&}\beta),y\mathbin{\&}\beta]$, respectively. The latter
follows by translating negative subset choices, and Ch also permits
the opposite signs. Taking unions and comparing the products proves
the classification without enumerating wide states.

## 7. What size of effect survives?

**Exact convention.** A sequence needs an unbounded index for an
asymptotic assertion. The implementation stops at 32. For an explicitly
specified family of laws $p_u$ on $N_u=2^{8u}$ labels, write
$$
 \tau=\tfrac12\sum_x|p_u(x)-1/N_u|,\qquad
 P_2=\sum_xp_u(x)^2,\qquad M=\max_x p_u(x).
$$
These are total variation from uniform, the probability of equality
of two independent draws, and top-1 mass. Measure an effect by a
specified nonnegative $Q_u$, for example $\tau$,
$C=P_2-1/N_u$ or $D=M-1/N_u$. Say it **shrinks at least at the
one-bit-per-width rate** if there are constants $A<\infty,c\ge1,u_0$
with $Q_u\le A2^{-cu}$ for all $u\ge u_0$. Call the entire law
shrinking at this rate if all three effects shrink. For a signed statistic
take the absolute deviation from its specified baseline.

**Proved.** The rate condition is equivalent to bounded $2^uQ_u$
on the tail. One implication uses $2^{-(c-1)u}\le1$, and the converse
takes $c=1$. For $P_2$ and $M$ subtracting the uniform baseline
does not change this test since $1/N_u=2^{-8u}$. On a finite interval
every rescaled sequence is bounded, so this test cannot certify an
asymptotic rate from widths 3–6 or even 3–32 alone.

**Proved equivalence and limits.** With $N=N_u$,
$$
 M^2\le P_2\le M,\qquad
 D^2\le C=\sum_x(p_u(x)-1/N)^2\le D\le\tau
 \le \tfrac12\sqrt{NC}.
$$
Keep a largest term for the first lower bound and use
$p_u(x)^2\le M p_u(x)$ for the upper bound. Expand the squared
deviations, retain a largest positive deviation, and use $P_2\le M$.
The sum of positive deviations equals $\tau$, and the last inequality
is Cauchy–Schwarz. Hence simultaneous shrinkage is equivalent to
shrinkage of $\tau$. The three individual tests are **not**
interchangeable at this rate.

* Uniform mass on $2^u$ labels gives $M=P_2=2^{-u}$ but
  $\tau=1-2^{-7u}$.
* Mix uniform mass with a point mass of weight $\alpha=2^{-u/2}$.
  Then $D=\tau=\alpha(1-1/N)$ whereas $C=\alpha^2(1-1/N)$.
  Only the collision excess shrinks at the stated rate.

**Proved for the exact laws.** For a uniform law on $K$ labels,
$P_2=M=1/K$ and $\tau=1-K/N$ by substitution. Conversely
$P_2=M$ forces every positive mass to equal $M$, by equality in
the termwise upper bound. Within this class the two mass tests coincide
and are equivalent to $K\ge a2^u$ eventually for some $a>0$.
Here $K=1$ or $K\le256$. In any extension preserving those bounds,
neither mass shrinks and total variation tends to one. These are
statements about the full eight-word offset space. Choosing uniform
on the realized support would instead give zero variation.

**Exact criterion for a candidate.** Specify the same observable,
normalization, probability space and mechanism at all widths. A proved
width-independent positive value cannot shrink, since multiplying by
$2^u$ diverges. An invariant formula with a nonshrinking effect is a
candidate for a visible width-32 property. The numerical conclusion
at 32 requires either the invariant proof including 32 or evaluation of
that formula there. Nonshrinkage alone does not establish transfer.
For example, total variation near one can follow just from fixed
coordinates in the offset.

## 8. Testing extrapolations

**Proved sufficient test.** Match the active schedule and the conditioning
of the input law first. Enumerate the carry paths and their probabilities,
the effective masks after XOR cancellation, the affine sign images,
and the selector choices. Group those choices by equality of the
observed modular outputs. If the two widths admit a correspondence
of these events preserving their weights and which events give equal
outputs, their laws agree up to relabelling. Indeed each output
probability is a sum over one group. For matching the distribution up
to relabelling alone, equality of the multisets of positive group sums
is necessary and sufficient, by pairing equal masses. That weaker test
does not identify the underlying mechanism. For a marginal one must
regroup **after** projection. For more rounds one must propagate the
joint conditional law, since fresh independent signs are not guaranteed.

**Proved applications.**

* One active round with a top flip has only one group. Its top-1 mass
  is exactly one at every width. The bit label changes with $u$.
* Two active rounds with a top flip have length-one carries. Joint
  probabilities are determined by $d_1+d_0$, and the separate branch
  counts by the ordered pair $(d_1,d_0)$. The width-32 mechanism has
  two independent triples of signs below the two highest positions
  and two independent selector bits. None of widths 3–6 has that
  mechanism. The exact *formula* transfers. The small-width numbers
  do not.

**Exact top-1 masses from the preceding counts.**

| $u$ | one round, either | two rounds, floor | two rounds, round |
|---|---|---|---|
| 3 | 1 | 1/16 | 1/16 |
| 4 | 1 | 1/16 | 1/32 |
| 5 | 1 | 1/32 | 1/64 |
| 6 | 1 | 1/32 | 1/64 |
| 32 | 1 | 1/256 | 1/256 |

**Proved limitations.** Equal masses at 3 conceal different projections.
The floor plateau at 5–6 ends at 7 and even a monotone trend fails
from 8 to 9. Equality of literal masks at floor 31 and 32 misses the
selector collision. Neither a fitted decay exponent, a plateau, a
ranking of scales, nor equality of mechanisms follows from a top-1
table. In particular the laws for one and two active rounds do not
determine any top-1 value for three or more active rounds. The same
obstruction applies to moving a flip away from the top without
matching the resulting carry law.

## 9. Enumeration and reproduction

**Checked-exhaustively.** For each scale the streamed domains at widths 3
and 4 contain $2^{24}$ and $2^{32}$ elements, respectively. The same
counter serves separately as a free tuple and as an initial uniform
state. The following are the exact results.

| $u$ | scale | recovered histories | witnessed $F_8$ bit pairs | two-round outcomes | states per outcome |
|---|---|---:|---:|---:|---:|
| 3 | floor | 16,777,216 | 576/576 | 16 | 1,048,576 |
| 3 | round | 16,777,216 | 576/576 | 16 | 1,048,576 |
| 4 | floor | 4,294,967,296 | 1,024/1,024 | 16 | 268,435,456 |
| 4 | round | 4,294,967,296 | 1,024/1,024 | 32 | 134,217,728 |

**Checked-exhaustively, scope.**

* For every tuple, compute the 48 expanded words, recover the four
  displaced first words from the eight-round state and compare them
  with the forward history, then compute the double compression at
  eight rounds. Given the history, the remaining message recovery in
  section 1 consists of subtracting known terms. Keep column sums of
  the streamed tables. From the same traversal retain the subcube of
  packed inputs $0,\ldots,255$ and all its one-bit neighbours. These
  entries alone witness all schedule dependencies and every required
  bit pair. This enumerates all inputs and checks every dependence
  claim. It does not count all changing edges of the input cube.
* For each branch check every $(x,\delta)$ against the integer
  identity and both predicted support sizes and uniformities. For
  each bit check the carry support against all triples of words.
* For every initial state check both top toggles after injection and
  count the actual second-round offsets using the two round functions,
  cancelling unchanged terms. All one-round offsets agree. Every cell
  of the two-round histogram agrees with section 5.

**Exact reproduction.** From the repository root run in the background

```sh
/home/sdancer/neo/.venv/bin/python -B checks.py &
```

**Exact implementation details.** The interpreter invokes a local C
compiler for the two small-width sweeps. The source is embedded in
`checks.py`. Temporary build files stay in the repository and are
removed on exit. `CC` selects the compiler and `JOBS` the worker
count (default 8). The script uses assertions and no sampling.

**Exact data layout.** In `results/checks.json`, `schedule_masks` uses
bit $i$ for dependence on $t_i$. The `proved` rows give the
certificate lengths, raw and effective masks as position lists,
ranks, branch and marginal counts, and the joint probability per
outcome. `signs`, `modular_signs` and `joint_signs` are ranks on
$P_k$, on $P_k$ without the top, and on $J_k$.
`equality_bits` uses the effective sets of section 6.
`integer_modular_sizes_by_delta` lists pairs in increasing mask order
for branch 1 then branch 0. Under `checked-exhaustively` the histogram
key is the decimal encoding of $n\Delta a+\Delta e$. All unlisted
cells are zero. Sums are ordinary integer sums, in schedule order
16–63 and output word order $a,\ldots,h$.
