# Determination in a bounded-offset system

Let $F=\mathbb F_p$ for prime $p$, let $S\subseteq F$ have size $q$, and fix
the public rows $(A_j,B_j,C_j,s_j)$, with $A_j C_j\ne0$. Write
$A,B,C,s$ for the corresponding columns. A fibre at $x$ consists of
**all** admissible local unknowns giving that transcript. Determination
means exactly one nonempty fibre. In particular, inconsistent data never
determine an unknown. Counts below exclude any extra public test on $x$
unless explicitly included.

| Local variables or constraint | Total number of assignments | What follows for $x$ |
|---|---:|---|
| Separate unrestricted $k_j$ | $p q^n$ | Every $x$ has $q^n$ completions |
| Pairwise unequal $k_j$ | $\sum_x N_x$ from §1 | Even a unique $x$ is possible |
| One reused pair in $m$ rows | $p^{2-r}h$ from §2 | The ranks and the action of $B$ matter |
| V-sum with the original rows and universal cancellation | $p q^n$ for $T=0$, zero otherwise | The sole combination is zero |

Here $r=\operatorname{rank}[A\ C]$ and $h$ counts compatible shared
offsets. Thus the parameters alone do not give all the requested counts.
One reused pair means one choice of $(k,\delta)$ even when written in $m$
positions. We take $S^0$ to be a singleton, including for $S=\varnothing$.
For positive session counts an empty $S$ gives no assignments.

## 1. Separate variables and the distinctness condition

### Independent coordinates

For each fixed $x$ the map
$$
(d_j)_j\longmapsto
\left(\left(A_j^{-1}(s_j-B_j d_j-C_j x)\right)_j,(d_j)_j\right)
$$
is a bijection from $S^n$ onto the fibre. Projection onto the offsets is
its inverse. There are no remaining free $k$ coordinates. For $q>0$ there
is **no threshold in $n$**. Every value of $x$ occurs even if the offsets
are known exactly.

There is a separate probabilistic statement. Conditional on the fixed
coefficients, assume the mask vector $K$ is uniform on $F^n$ and independent
of the pair $(X,\Delta)$. At each supported $(x,d)$ the transcript is a
translated invertible diagonal image of $K$, hence has probability $p^{-n}$
at each $s$. Averaging gives independence of the transcript and $X$ for
any prior on $X$. Nonuniform masks, side information or the coefficients
themselves may convey information outside these hypotheses.

### Pairwise unequal values

Independent full-support draws can collide. If the values must actually
differ, the preceding bijection must be restricted. Put
$$
f_j(d)=A_j^{-1}(s_j-C_j x-B_j d),\qquad
w_j(y)=\#\{d\in S:f_j(d)=y\}.
$$
For $B_j\ne0$ the weight is the indicator of $f_j(S)$, and for $B_j=0$
it is $q$ at the constant output and zero elsewhere. The exact count is
$$
N_x=\sum_{y:[n]\hookrightarrow F}\prod_j w_j(y_j).
$$
Indeed, for specified distinct outputs the offset choices multiply.
This also gives an exact decision criterion for any transcript. Keep $x$
precisely when the sets $f_j(S)$ have distinct representatives. Count the
surviving $x$ to decide uniqueness. For $n>p$ there are none.

For a block $I$ put $M_I=\sum_y\prod_{i\in I}w_i(y)$. At $n=1,2,3$,
respectively, the counts are
$$
q,\quad q^2-M_{12},\quad
q^3-q(M_{12}+M_{13}+M_{23})+2M_{123}.
$$
These follow by excluding pair collisions. Each intersection of two of
the three collision events forces all three values equal, as does the
intersection of all three.

For any feasible transcript, fix one witnessing offset tuple and vary
$x$ alone. The $k_j$ follow affine lines of slopes $-C_j/A_j$. Equal
slopes never meet for this witness, and each other pair excludes at most
one $x$. At least $\max(1,p-\binom n2)$ values survive. In particular
$\binom n2\ge p-1$ is necessary for uniqueness. It is insufficient as a
guarantee, since equal slopes preserve all differences.

* At $p=7$, take $A_j=1$, $B_j=0$, $C=(1,2,3,4)$ and $s=(0,1,3,2)$,
  with any nonempty $S$. The six intersection abscissas
  $(s_i-s_j)/(C_i-C_j)$ in lexicographic pair order are $1,5,3,2,4,6$.
  Exactly $x=0$ survives, with $q^4$ completions. Taking all $C_j=1$
  instead gives $p q^4$ in total for the same parameters.
* More generally, for odd $p$ take $n=p$, $A_j=1$, $B_j=0$, and let
  $s_j$ enumerate $F$. Set all $C_j=1$ except for one $C_j=2$. For
  every nonzero $x$ the exceptional output moves into an occupied slot
  of the common translate. Only zero remains. Both examples also work
  with arbitrary nonzero $B_j$ and $S=\{0\}$.

## 2. Reuse of a pair

Let $M=[A\ C]$, $U=\operatorname{im} M$, $r=\dim U\in\{1,2\}$, and
$$
D=\{d\in S:s-Bd\in U\},\qquad h=|D|.
$$
For each admissible $d$ the pair $(k,x)$ runs over a translate of
$\ker M$, of size $p^{2-r}$. This proves the total $p^{2-r}h$. If
$B\in U$, then $D=S$ for $s\in U$ and $D=\varnothing$ otherwise. If
$B\notin U$, there is at most one admissible $d$, since two distinct
ones would put a nonzero multiple of $B$ in $U$.

For the fibre at $x$ count $d\in S$ with $s-Cx-Bd\in\langle A\rangle$.
Each supplies exactly one $k$ since $A\ne0$.

* If $r=1$, $C$ is a multiple of $A$, and this fibre has size $h$ for
  every $x$. Different public pairs can be proportional, for example
  $(1,1)$ and $(2,2)$ for odd $p$.
* If $r=2$, every $d\in D$ gives one $x$. Two different offsets can
  give the same $x$ exactly when their difference times $B$ can be
  absorbed into $A k$. Thus for $h>0$ the number of distinct $x$ is
  one when $B\in\langle A\rangle$, and $h$ otherwise.

If a transcript also contains separate unrestricted rows, each extra
row multiplies the fibre by $q$. For multiple disjoint reused groups,
multiply the group fibre sizes **at the same $x$** and then sum over $x$.

### Two rows and an external test

Write $D_{12}=A_1 C_2-A_2 C_1$. A unique pair for each fixed $d$ is
equivalent to $D_{12}\ne0$. With $y_j=s_j-B_jd$ it is
$$
k(d)=\frac{C_2 y_1-C_1 y_2}{D_{12}},\qquad
x(d)=\frac{A_1 y_2-A_2 y_1}{D_{12}}=x(0)-\beta d,\qquad
\beta=\frac{A_1 B_2-A_2 B_1}{D_{12}}.
$$
The two columns span $F^2$, so **every** guess solves the rows. The
transcript alone determines $x$ for nonempty $S$ exactly if $q=1$ or
$\beta=0$.

Suppose in addition that a computable injection $g:F\to Y$ and the value
$z=g(x_*)$ are public, with decidable equality in $Y$. Visit each $d\in S$
once, solve the displayed pair and return the first $x(d)$ with $g(x(d))=z$.
Report no match if there is none. With true offset $d_*\in S$, that
offset supplies $x_*$ and injectivity excludes every wrong $x$. Success
is deterministic (probability one). There are at most $q$ solves and tests,
costing $O(q)$ with constant-time iteration, field operations and tests.
The extra datum already specifies $x_*$ uniquely in principle. The bound
is for finding it by this list.

For any true offset in $F$, $x(d)-x_* = \beta(d_*-d)$. If $d_*\notin S$,
the number of spurious candidates depends on the slope.

* For $\beta\ne0$ all $q$ candidates are distinct wrong $x$ values and
  none passes.
* For $\beta=0$ there are zero wrong $x$ values. All $q$ guesses pass
  and all give $x_*$, provided there is a guess. The offset is still
  wrong in every triple. Even the pair $(k,x)$ stays correct if $B=0$.

### Three or more rows

If $r=2$, choose any invertible pair, renumbered $1,2$. For each other
row require
$$
s_j-B_jd-A_j k(d)-C_j x(d)=0.
$$
Equivalently require the determinant of the three columns $A,C,s-Bd$
on rows $1,2,j$ to vanish. The slope in $d$ of that determinant is
$-\det[A\ C\ B]_{1,2,j}$. At least one slope is nonzero exactly when
$[A\ C\ B]$ has rank three. For consistent data that row rejects every
wrong offset, with no external test. Otherwise $B\in U$ and every
offset passes on consistent data. For example $A_j=1$, distinct nonzero
$C_j$, and $B=C$ give rows depending only on $k$ and $x+d$, regardless
of the row count. For rank one of $M$, even a uniquely fixed offset
leaves all $x$ possible.

## 3. Universal cancellation and the separate list question

Take the quantifier in V-sum over all of $F^n\times F$. Substitution of
$k=e_i$ gives $\lambda_i A_i=0$ for every $i$. Since the $A_i$ are units,
$\lambda=0$. This tuple also kills $C x$. The timing of the choice is
immaterial. If a nonzero combination is required there are no solutions.

The residual image of $S^n$ is empty if $S^n$ is empty and $\{0\}$
otherwise. With all rows observed, imposing $T$ leaves the original
$p q^n$ assignments for $T=0$ and zero for $T\ne0$. If only the combined
observation is retained and the individual right sides are unobserved,
the count at $T=0$ is instead $p^{n+1}q^n$, since the $k_j$ are free.
For a separate restriction to unequal values in the observed transcript,
replace $p q^n$ by $\sum_x N_x$ while keeping the stated universal test.

Consequently **no parameters** yield the proposed nontrivial list problem
under V-sum. In particular $q^n\ge p$ cannot imply full coverage. Even
if cancellation were dropped, for arbitrary weights $u_j$ the only
general upper bound needed here is
$$
R=\left\{\sum_j u_j d_j:d\in S^n\right\},\qquad
r_R=|R|\le\min(p,q^n).
$$
Over $F_7$ take all weights one and $S=\{0,1\}$. Three terms give
$\{0,1,2,3\}$ though $8\ge7$. Two terms give $\{0,1,2\}$ though
$4<7$. A domain size does not establish either surjectivity or injectivity.

### What a list model would give under added assumptions

No random lists, success rule for an unknown target or cost measure appear
in the equations. The following conditional comparisons distinguish
these choices. Let $n,L\ge1$, let each of $n$ lists have $L$ indexed
entries in $F$, and suppose each index tuple's sum is uniform conditional
on a fixed target set $T+R$. Independent uniform entries suffice. Write
$u=|R|>0$. The expected numbers of matching **index tuples** are

| Acceptance rule | Expectation |
|---|---:|
| One prescribed target | $L^n/p$ |
| Any member of $T+R$ | $uL^n/p$ |
| One hidden member independent of the lists, only that member accepted | $L^n/p$ |

For each tuple the corresponding indicator has mean $1/p$, $u/p$ or
$1/p$ respectively. Sum the means. No independence between different
tuples is needed. Counting witnesses with repetitions of the same target
can inflate this count. If the hidden member is uniform, a particular
allowed hit selected using only the lists and set is correct with
probability $1/u$. An expectation of one does not guarantee a hit.

Another sampling convention draws $L$ equations in $n$ unknowns and
counts subsets of $n+1$ rows. Conditional on the coefficient rows, assume
every such submatrix has rank $n$ and the right sides are independent
uniform field elements. Each subset has one independent consistency
constraint. Its scalar residual is uniform, so the same expectations
use $\binom{L}{n+1}$ in place of $L^n$. The sampling convention matters.

For the independent lists, the range in which allowing any target first
brings the expected count to at least one is
$$
\left\lceil(p/u)^{1/n}\right\rceil\le L <
L_0=\left\lceil p^{1/n}\right\rceil.
$$
If the offset map is injective and $q^n<p$, substitute $u=q^n$. The
work comparison depends on whether different targets share a list pass.

* Charge one unit per tested tuple sum and one per distinct target
  inserted into a membership table, with constant-time membership.
  With the same charge for the single target, using the smaller lists
  wins exactly if $u+L^n<1+L_0^n$ in the displayed range. This model
  assumes the $u$ targets can be enumerated directly.
* If each target needs a fresh pass costing $W(L)$, the comparison
  becomes $u W(L)<W(L_0)$. For $W(L)=L^n$, $uL^n\ge p$ already, so
  any strict gain over $L_0^n$ comes only from integer rounding. Neither
  comparison changes the expectation for a single hidden correct target.

For scale, take $2^{56}<p<2^{58}$ near $2^{57}$. At $q=64$ the strict
size inequality holds through $n=9$ and fails at $n=10$. For a concrete
**separate list model** within the requested bounds, take $q=2$, $n=4$,
$S=\{0,1\}$, weights $(1,2,4,8)$ and $L=2^{14}$. Then $u=16$,
$L^4=2^{56}<p\le uL^4$, and $16+L^4<1+(L+1)^4\le 1+L_0^4$.
Thus the first cost comparison can hold. These weights cannot arise
from the universal cancellation in V-sum.

## 4. Magnitude bounds and integer bases

Write $H=2^\sigma$ with integer $\sigma\ge0$ (the question's exponent
$s$), and use the centred representative in $[-p/2,p/2)$. There are
$\min(p,2H-1)$ residues of magnitude strictly less than $H$. Assume a
feasible transcript. In the invertible two-row case each such residue
gives a pair, and gives a different $x$ if $\beta\ne0$. In the free
case each $x$ still has $\min(p,2H-1)^n$ completions. Thus small magnitude
alone cannot in general single out the generating vector.

### A common construction

Use $m$ rows and $f$ full field unknowns $y$, with coefficient matrix $P$.
First normalize the offset part by invertible row operations over $F$.
Write $P',s'$ for the transformed data, with offsets in the first $b$
rows and exact equations in the rest. The number $b$ counts visible offsets.

* **Reuse.** $m=2$, $y=(k,x)$, $f=2$, $P=[A\ C]$. For $B\ne0$, swap
  rows if necessary, divide the first by its nonzero offset coefficient
  and subtract $B_2$ times that normalized row from the second (using
  the post-swap $B_2$). The offset column becomes $(1,0)^t$, so $b=1$.
  If $B=0$ take $b=0$ and leave both rows exact.
* **Free.** $m=n$, $y=(k_1,\ldots,k_n,x)$, $f=n+1$,
  $P=[\operatorname{diag}(A)\ C]$. Move the $b$ rows with $B_j\ne0$
  to the front and divide each by its $B_j$. Omit the invisible offsets
  of the exact rows from the embedding.

Lift the transformed data to integers. Put $R=pH$,
$W=\operatorname{diag}(p I_b,R I_{m-b})$, and let $w$ be a positive
integer. Use the **columns** of the integer matrix
$$
\mathcal B=
\begin{pmatrix}
 p W & -W P' & W s' \\
 0 & H I_f & 0 \\
 0 & 0 & wR
\end{pmatrix}.
$$
The ambient dimension and absolute determinant, by the diagonal blocks,
are
$$
D=m+f+1,\qquad
\det\Lambda=p^m p^b R^{m-b} H^f wR
   =R^D w\,p^{m-f}H^{-b}.
$$
Changing integer lifts adds multiples of the first $m$ columns to other
columns. A vector with coefficients $(z,y,t)$ has coordinates
$(W e,H y,wRt)$ where $e=pz+s't-P'y$. With $t=1$ and the true centred
$y$, choose $z$ so that $e$ equals the centred visible offsets followed
by zeros. This is possible by the transformed equations. Conversely,
a vector with $t=1$, those residual restrictions and centred $y$ supplies
a solution by reading the middle block and dividing by $H$. The bound
on the residuals and the value of $t$ must be checked separately.

### Length comparison

Let $V_D=\pi^{D/2}/\Gamma(1+D/2)$ be the unit ball volume. For the
planted vector $v$, set
$$
\rho^2=\|v\|^2/R^2=w^2+\|y\|^2/p^2+
                    \sum_{i=1}^b e_i^2/H^2
                    \le w^2+f/4+b.
$$
The Gaussian heuristic compares ball volume with covolume. Taking one
expected point as the scale, the below-scale test is
$V_D\|v\|^D<\det\Lambda$, or
$$
 b\sigma < (m-f)\log_2 p + \log_2 w
             -\log_2 V_D - D\log_2\rho. \tag{1}
$$
This is **neither a necessary nor a sufficient theorem of uniqueness**.
A shortest vector is at best unique up to sign. The basis also has
explicit structure ignored by the volume estimate.

**Two-row reuse.** Take $w=1$. Here $D=5=m+3$ and
$\det\Lambda=p^5 H^{5-b}$. With a visible offset, (1) reads
$$
\sigma < 0\cdot\log_2 p-\log_2(8\pi^2/15)-5\log_2\rho<0,
$$
since $\rho\ge1$. There is no positive fraction of $\log_2 p$
available. For $b=0$ the left side is zero, still too large. Even when
$H=1$ and an invertible pair fixes the solution algebraically, this
embedding need not make it shortest.

**Separate masks.** For $n\ge1$, $D=2n+2$ and
$\det\Lambda=w p^{2n+1}H^{2n+2-b}$. Now (1) requires
$$
 b\sigma < -\log_2 p + \log_2 w
   -\log_2\left(\frac{\pi^{n+1}}{(n+1)!}\right)
   -(2n+2)\log_2\rho .
$$
Each additional row brings one full-size unknown. The factor $p^{-1}$
in the normalized determinant persists for every $n$. For a concrete
choice, take $w=\lceil\sqrt n\rceil$ to scale the last coordinate with
the aggregate size of the $n$ mask coordinates. Since $\rho\ge w$,
$$
 V_D\rho^D/w\ \ge\ V_D w^{2n+1}
 \ \ge\ (\pi/2)^{n+1}/\sqrt n\ >1.
$$
Here $(n+1)!\le(n+1)^{n+1}$ and $n/(n+1)\ge1/2$. The right side
of the bound on $b\sigma$ is negative. This comparison is for the
specified scaling. Full field range by itself gives no deterministic
lower bound on the magnitudes of the particular $k_j$.

**Exact obstruction for both bases.** For any column index $i$ of $P'$,
take $t=0$, $y=p e_i$ with $e_i$ a coordinate vector and $z=P'e_i$.
This gives $(0,R e_i,0)$ of length $R$, independent of the planted
vector, whose length is at least $wR$. Thus no planted vector in either
construction is uniquely shortest up to sign, for any $w\ge1$. Restricting
to $t=1$ removes this competitor but leaves all the algebraic solutions
in §§1–2. No choice of length rule can tell which of two admissible
generating assignments produced identical public data without more
assumptions.

## 5. Scope of the single-row observation

Theorem P records the coefficient pair $(1+b,b)$ for the local term in
one row. We use it as given. In the present system $1+b\ne0$ and
$c\ne0$ are needed to specialize the row, and $b=0$ is allowed by these
two conditions. The coefficient pair alone supplies no independence
hypothesis, equality across rows, rank condition, cancellation relation
or offset distribution. The free-variable bijection, the reused-column
rank test, and the trivial universal annihilator are separate arguments.
None of the three follows as a multi-row guarantee from Theorem P alone.

For a direct comparison take $F=\mathbb F_7$, $S=\{0,1\}$ and the two
rows with $b=1$, $c=1,2$ respectively and both right sides zero. With
separate masks take both offsets zero and $k_j=-c_j x/2$ for any $x$.
With a reused pair, subtraction forces $x=0$, and $k=\delta=0$ works.
Even the public data and the local coefficient pairs are identical in
these two cases.

## 6. Exhaustive checks

Run from the repository root with

```sh
/home/sdancer/neo/.venv/bin/python counting.py
```

The script uses exact integer counts. It includes every subset, even
the empty set, and every size from one to three (also zero for free
coordinates and cancellation). The reductions below cover all transcripts
and coefficients without repeating equivalent cases.

1. For the free case, every nonzero multiplier and every translation of
   a field coordinate is tested. The product count uses direct offset
   tuples grouped by their support. Summing over submasks counts exactly
   the tuples contained in each $S$. For V-sum all vectors of products
   $\lambda_i A_i$ are checked on a basis.
2. For literal distinctness at fixed $x$, every row is an affine map of
   its offset. A common bijection on the outputs preserves all collisions.
   If there is a nonconstant map, compose with its inverse on the left,
   then sort the remaining rows and retain the least such representation.
   For constant maps only the equality pattern matters. Direct enumeration
   of distinct outputs by tuple support is compared with the intersection
   formulas of §1 for every subset. Summing over $x$ preserves the checks.
3. For reuse, divide by $A_j$ and subtract the first row, which fixes
   $k$ once $(x,d)$ are known. The remaining equations have form
   $a x+b d=c$. Normalize the first nonzero entry of $(a,b,c)$ to one,
   including the inconsistent case, and include the zero equation.
   Check all unordered row multisets against direct enumeration of
   $(x,d)$ by offset. Identical full solution sets have identical
   restrictions to every $S$, so the subset check is shared between them.
   This tests both total counts and distinct $x$ counts.

| $p$ | Subsets | Distinct-value representatives for $n=1,2,3$ | Reuse solution sets for $m=1,2,3$ |
|---:|---:|---:|---:|
| 7 | 128 | 2, 34, 505 | 1, 58, 107 |
| 11 | 2,048 | 2, 74, 2,757 | 1, 134, 255 |
| 13 | 8,192 | 2, 100, 5,264 | 1, 184, 353 |
