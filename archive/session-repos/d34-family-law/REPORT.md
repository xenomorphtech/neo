# Modular differences through the word step

## Scope and conventions

Write \(M=2^n\), use indices from zero, and write \(B,C\) for the second
and third input words to reserve \(b\) for the bit index. Differences are
copy 1 minus copy 0. Subscripts count steps, so the step with the public
offset \(\Omega=(w\oplus\omega)-w\) gives \(A_1,E_1\). The horizon \(D\)
counts **further** steps, with equal block words in each.

Uniform marginal laws of \(x,y\) alone do not specify the requested law.
For example at \(b=n-1\), setting \(f=g\) removes the choice difference,
whereas opposite top bits give a fixed extra \(2^{n-1}\). Even independence
of \(x,y\) needs specifying. I use the product-uniform law on the six words
in the exhaustive check, and independent uniform \(d,h\) for later steps.
This is the uniform law on the initial state. With a different prior the
pointwise formulas still hold, but counts need reweighting.

The numerical benchmark uses \(\Omega=0\), since no numerical public words
were supplied. The one-step pair mass table works for **every** offset.
The two-step and horizon results specify their offset. See [RESULTS.md](RESULTS.md)
for the tables and [family.py](family.py) for executable integer calculations.

## One step

**Lemma 1 (shift and signed digits).** Put \(\alpha=2^b\). Let
\(R_z=z\oplus(z+\alpha)\), \(D_i=\Sigma_i(R_z)\) and
\(s_j(z)=1-2z_j\). Define
\[
 H_i(z)=D_i-2(D_i\mathbin{\&}\Sigma_i(z)).
\]
Then the full difference is
\[
 (A_1,\alpha,0,0,E_1,\alpha,0,0),\qquad
 E_1=\Omega+U,\quad A_1=E_1+V,
\]
where the two independent summands are
\[
 U=H_1(x)+\sum_{j\in R_x}2^j s_j(x)(f_j-g_j),\qquad
 V=H_0(y)+\sum_{j\in R_y}2^j s_j(y)(B_j\oplus C_j).
\]
Membership in a mask denotes a set bit.

*Proof.* The two shifts copy \((a,B,C)\) and \((e,f,g)\) verbatim.
In the new fifth word \(d,h,k\) cancel and the first word has the same
increment plus the change of the second sum. The rotation map is linear
over the two-element field. XORing a mask into a word adds the mask minus
twice its intersection with that word. A changed selector switches between
\(f_j,g_j\). Majority copies its first input precisely where the other
two bits disagree, and is constant elsewhere. Independence follows from
the disjoint triples. ∎

This corrects two proposed simplifications. Even with no carry, interchanging
\((f_b,g_b)=(1,0),(0,1)\) keeps their XOR fixed but gives opposite signs,
distinct for \(b<n-1\). During a carry take \(x=y=2^b\) with \(b+1<n\).
Changing just \(f_{b+1}\) from zero to one with \(g=0\), or just
\(B_{b+1}\) with \(C=0\), changes the corresponding result by \(2^{b+1}\).
The entire run matters. Each rotation mask has at most three times the
run size, with repeated positions cancelled by XOR.

**Lemma 2 (run and conditional law).** Let \(r\) count consecutive ones
from bit \(b\), capped at \(m=n-b\). Then
\[
 \Pr(r\ge j)=2^{-j}\ (0\le j\le m),\quad
 \Pr(r=j)=2^{-j-1}\ (j<m),\quad \Pr(r=m)=2^{-m}.
\]
The flipped length is \(L=\min(r+1,m)\). Conditional on a specified pattern
of the run, put \(F=(z\mathbin{\&}R_z)/\alpha\).
The two Boolean increments have the respective laws
\[
 \alpha(P-Q),\qquad \alpha(P-F),
\]
with fresh independent uniform integers \(P,Q\) in \([0,2^L)\) in each
formula. Both laws are independent of the remaining bits of their input.

*Proof.* Each prescribed run bit costs one fair bit, including a terminating
zero unless the run overflows. For choice, complement both auxiliary bits
at every negative sign. For majority complement the disagreement bit at
those signs, then subtract the mask of complemented positions. These
operations preserve uniformity. In particular the choice coefficient has
mass \((2^L-|j|)/4^L\) for \(|j|<2^L\), before modular folding. ∎

For \(b=0\), a full-width pattern has positive probability and both
Boolean laws on that event are uniform modulo \(M\). Thus the joint support
is exactly \(M^2\). For \(b=n-1\), only the top bit flips. Its sign is
immaterial in the Boolean increments. At 32 bits each rotation contributes
three independent fair signs below the top bit, and the Boolean increment
is an independent fair top bit. Each summand has 16 equally likely values,
so the pair is uniform on 256 points. Indeed the six off-centre input
positions in each triple of rotation rows are distinct, and signed sums
of those three powers are distinct modulo the top bit for these positions.

**Lemma 3 (closed no-carry terms and general transfer).** On the event
\(z_b=0\), put \(D=\Sigma_i(\alpha)\) and let \(W\) be the binary span of
\(D\mathbin{\&}\Sigma_i(2^j)\) for \(j\ne b\).
In the ring with \(X^M=1\), the conditional generating function is
\[
 \frac{1}{|W|}\sum_{s\in W} X^{D-2s}
 \begin{cases}
 (X^{-\alpha}+2+X^{\alpha})/4 & i=1,\\
 (1+X^\alpha)/2 & i=0.
 \end{cases}
\]
For both no-carry events multiply the independent laws, shift the first
by \(\Omega\), shear by \(A=E+V\), and weight by \(1/4\).
At 32 bits and \(b=0\) the three exponents for the choice rotation are
\(26,21,7\), and for majority \(30,19,10\). Each signed sum is equiprobable
among eight values. The largest contribution per pair from this branch is
\(1/1024\). Other runs add to it.

*Proof and algorithm.* A uniform binary linear image is uniform on its
span. For a general length \(L\), enumerate the pattern of \(L-1\) ones
then zero and, when \(L=m\), also the all-ones overflow. Each has weight
\(2^{-L}\). Replace \(D\) by \(\Sigma_i(R)\), discard all columns in
\(R\), and translate the span by the masked rotation of the fixed bits.
Use the Boolean factors of Lemma 2. This also covers coinciding rotations
at small widths.

In `Transfer`, eliminate the columns by their least set bit. Scan from
low to high, branching on a fresh fair coefficient at each pivot. Keep
the future part of the sign mask and a signed integer carry. At bit \(j\)
add the digit \(D_j-2s_j\), the carry and a Boolean digit. Inside the run
those digits are \((-1,0,0,1)\) for choice and \((0,1-2z_j)\) for majority.
Outside they vanish. Emit the parity and pass the floor of half the sum.
Discard the final carry. With rank \(d\) and \(s=2,1\) auxiliary bits per
digit respectively, the initial multiplicity is
\(2^{(1+s)(n-L)-d}\). This counts all completions, including the kernel
and unused auxiliary bits. The denominators are \(M^3,M^2\), the latter
integrating out one redundant majority word.

For support, merge equal reachable node sets and add the two child support
counts. For ranked output, a node's upper bound is the maximum over emitted
bits of the weighted sum of child bounds, with terminal bound one. Taking
the sum before maximizing each child's own suffix gives an upper bound by
induction. A priority queue expands the largest bound first. At a complete
word its weight is exact. Thus emitted weights are sorted, including ties.
Writing \(u,v\) for the two normalized histograms gives
\[
 p(a,e)=u(e-\Omega)v(a-e).
\]
The shear is bijective, so supports multiply, maxima multiply and the
top masses are sums of the largest products. `one_round` merges sorted
rows lazily, starting the next row when its predecessor's first entry is
popped. Every unopened row is bounded by that entry. ∎

## The XOR of the two modular differences

**Lemma 4 (finite modal formula).** For any width and bit, let
\(Z=A_1\oplus E_1\), \(J_z=z\mathbin{\&}(M/2-1)\). Define
\[
 P_z=\sum_{s\subseteq J_z} v(z-2s)
       \sum_{e:\ e\mathbin{\&}J_z=s}u(e-\Omega).
\]
Here \(s\) ranges over submasks. All maximizing words are exactly the
indices with \(\prod_{t=0}^{M-1}[P_z\ge P_t]=1\).
A closed finite expression for the least mode is
\[
 \sum_{z=0}^{M-1}z\prod_{t<z}[P_z>P_t]\prod_{t>z}[P_z\ge P_t].
\]
The histograms in this expression are the finite run sums of Lemma 3.
This general formula can be large. The endpoint simplifications below
avoid the exhaustive comparison at 32 bits.

*Proof.* For fixed \(e\), the required increment is
\((e\oplus z)-e=z-2(e\mathbin{\&}z)\). The top bit in the intersection
drops out. Independence proves the formula and the strict comparisons
break ties. `xor_count` sums subcube masses by tracking the carry in the
addition of \(\Omega\). For a shortcut, take leading lists of \(u,v\)
and reserve the last listed \(v\) value as a bound \(c\) on the omitted
entries. If the retained \(u\) mass is \(s\), each partial score is short
by at most \((1-s)\max v+sc\), since each \(e\) needs a single increment.
Extend lists until an omitted score cannot win, or use the entire table.
For fixed \(z\), a second upper bound starts at \(c\) and adds the excess
above \(c\) of each retained increment times the required subcube mass.
Only provably losing words are skipped. ∎

**Lemma 5 (32-bit endpoint modes).** For \(b=31\), one mode for every
offset is \(z=\mathtt{20040200}_{16}=\Sigma_0(2^{31})\), of mass \(1/16\).
For \(b=0\) put \(z_*=\mathtt{40080400}_{16}=\Sigma_0(1)\) and
\(p=\Pr((U+\Omega)_{30}=1)\). The mode is \(z_*\) for \(p<1/2\),
\(z_*\oplus 2^{31}\) for \(p>1/2\), and both at equality.

*Proof.* In the high-bit case every increment demanded by the displayed
mask is one of the 16 equal atoms. No score can exceed the largest atom.

For the low-bit case the following integer certificate uses the transfer
of Lemma 3. `low_xor` verifies the leading 17 counts with denominator
\(2^{64}\). The largest 16 are at
\[
 t=z_*-2(2^{30}h+2^{19}j+2^{10}k)+d,\quad h,j,k,d\in\{0,1\},
\]
with counts \(C-5592404h-33554432(j\oplus k)\),
\(C=614891469153850710\). The next count is
\(C'=38430716850427222\). Hence any winning mask must request a top-16
increment except on a set of probability at most
\((5592404+33554432)/(C-C')<10^{-9}\), since \(z_*\) always requests
one of them.

An odd mask requires \(t=1\bmod 4\) for those increments, forcing one
parity of \(E_1\). Already on the no-carry choice branch the parity is
fair. An even mask must have its first one at bit 10 by reduction modulo
\(2^{11}\). At position \(i=10\), the signed digits starting there must
sum to \(\pm1\bmod 2^9\) in units of \(2^i\). If bit \(i+1\) of the mask
is set, reduction modulo 8 forces a fixed XOR of bits \(i,i+1\) of
\(E_1\), depending on whether mask bit \(i+2\) is set. This is impossible
at the required probability. Indeed, for \((i,L)=(10,4),(19,13)\)
the sign basis of Lemma 3 has pivots at \(i-1,i\) (checked in `low_xor`).
Conditional on that terminating run, the two corresponding sign bits
are fair jointly given the earlier pivots. In \(D-2s\) they make bits
\(i,i+1\) jointly fair even after any fixed translation and independent
Boolean increment. The failure probability is at least \(2^{-L-1}\).

With mask bit 11 absent, the sign at 10 is fixed by reduction modulo 4
in those units. All intervening mask bits through 18 must vanish, since
a nonempty signed sum would have valuation at its lowest set bit.
Subtract the signed term at 10 and repeat at 19, this time modulo
\(2^{11}\) in units of \(2^{19}\). Thus bits 19 and 30 are required
and 20 through 29 vanish. Only bit 31 remains optional. Toggling it
interchanges the sign of the term at 30 in the increment modulo \(2^{32}\).
The count formula now gives the claimed comparison. ∎

## Two steps

**Lemma 6 (conditional factorization).** The difference vector becomes
\[
 (A_2,A_1,\alpha,0,E_2,E_1,\alpha,0).
\]
Thus the third and seventh words carry the prescribed increment. A table
of just the new pair omits two random coordinates. Write \(u_0,v_0\) for
the new base fifth and first words after step one. For \(e=E_1,a=A_1\)
put
\[
\begin{aligned}
 p &= \Sigma_1(u_0+e)-\Sigma_1(u_0)
 +\mathrm{Ch}(u_0+e,x+\alpha,f)-\mathrm{Ch}(u_0,x,f),\\
 t &= \Sigma_0(v_0+a)-\Sigma_0(v_0)
 +\mathrm{Maj}(v_0+a,y+\alpha,B)-\mathrm{Maj}(v_0,y,B).
\end{aligned}
\]
Then \(E_2=p, A_2=p+t\). Let \(L(e,p)\) count \((x,f,g,u_0)\)
and \(R_e(a,t)\) count \((y,B,C,v_0)\) with \(a=e+V\). The vector atom
has numerator \(L(e,p)R_e(a,t)\) over \(M^8\). The pair numerator is
\[
 N(p+t,p)=\sum_e L(e,p)\sum_a R_e(a,t).
\]
Its support is \(\sum_{p,t}[N(p+t,p)>0]\) and its top sums use the
largest entries of \(N\). For full vectors, sum the products of the
two support sizes at each \(e\), and merge their sorted product lists.

*Proof.* Shifting gives the displayed coordinates and the agreed fourth
and eighth inputs cancel in the new sums. With the other six original
words fixed, \(h\) fixes \(v_0\) bijectively, then \(d\) fixes \(u_0\)
bijectively. Thus both are fresh independent uniform words independent
of all six. Assigning the first difference \(e\) to the right computation
gives the stated product. Resampling every state word independently at
step two would destroy the dependence on the original selectors. ∎

**Lemma 7 (reduced-width evaluation).** The matrices of Lemma 6 can be
formed by additions of uniform subset sums.

*Proof.* For fixed \(x\) and first choice coefficient \(j=P-Q\), the
permitted \(P\)'s form
\([\max(0,j),\min(2^L,2^L+j))\). Split it into aligned binary blocks,
undo the sign complements, and leave all outside bits of \(f\) free.
The run of \(g\) is determined and its other bits give multiplicity
\(2^{n-L}\). In the second choice the coefficient of a free \(f_i\)
in units of \(2^i\) is \((u_0)_i-(u_0+e)_i\).
Move negative coefficients into the offset by complementing their bits.

On the right, \(B\oplus C\) is independent of \(B\), so the first
majority count comes from Lemma 2. In the second majority
\(\mathrm{Maj}(v,y,B)=(v\mathbin{\&}y)+((v\oplus y)\mathbin{\&}B)\).
The variable mask is the XOR of the changes in \(v,y\). Outside the
run of \(y\), a flip of \(v_i\) contributes its signed change times
a fair bit regardless of \(y_i\). Thus only the run and its signs need
retaining after counting first increments. Again shift away negative
coefficients. For each variable bit, add the row to its cyclic shift
by the bit weight. Unused bits multiply the count by two each.

`left_two`, `right_slabs` and `two_round` implement this calculation
for widths through 12. Intermediate weighted histograms are exact since
all partial counts are nonnegative integers at most \(2^{48}\), inside
the exact integer range of binary64. Larger final products use split
integer limbs with sums below \(2^{63}\) and arbitrary-precision
recombination. `direct_two` gives a separate unrestricted-width integer
algorithm by the defining finite sums. Its cost makes it useful only
on tiny examples. The 32-bit second-step population table has not been
evaluated exhaustively. ∎

**Corollary 7.1 (large supports without sampling).** At \(b=0\) the new
pair has full support \(M^2\) at every offset, and the vector has at
least \(M^3/2\) possibilities. At 32 bits with \(b=31,\Omega=0\) the
new pair has at least \(2^{50}\) possibilities and the vector has at
least \(2^{58}\).

*Proof.* For the low bit fix \(x=y=M-1\), so both changed words are
zero. Choose any odd \(e\), set \(u_0=(M-1-e)/2\) and \(v_0=a=0\).
Then \(u_0+e\) is the complement of \(u_0\). The second choice changes
from \(u_0\mathbin{|}f\) to \(u_0\mathbin{\&}f\), giving difference
\(-(u_0\oplus f)\). Thus \(f\) can give any desired \(p\) after
accounting for the rotation. The first choice difference is \(g-f\),
so use \(g\) to obtain the chosen \(e\) including the public offset. The second majority difference
is \(-B\), allowing arbitrary \(t\). The first majority difference
is \(-(B\oplus C)\), allowing \(C\) to enforce \(a=0\). Lemma 6 permits
these fresh base values. Thus \(p,t\) are arbitrary for each of \(M/2\) choices of \(e\).

For the high bit take any of the 256 first pairs. In \(e\) the lowest
rotation term has weight \(2^6\), and the lowest in \(a-e\) has weight
\(2^9\). Thus both \(e,a\) are odd multiples of 64. For either increment
\(d\), choose a fresh word \(z\) flipping exactly the mask
\(J=M-64\). The equation \(2(z\mathbin{\&}J)=J-d\pmod M\) is solvable
because the right side is divisible by 128. Holding the first pair fixed
leaves bits 6 through 30 of \(f,B\) arbitrary. In the second choice and
majority these each have coefficient plus or minus their bit weight,
since only the fresh bit flips at these positions. Their subset sums
are distinct modulo \(M\). This gives at least \(2^{25}\) values per
side independently, for each first pair. ∎

## Horizon

**Lemma 8 (finite evolution and recurrence).** Let \(S_D\) be the support
size of the full difference vector and \(P_D\) its greatest atom.
For \(0\le D<3\),
\[
 S_D\le S_{D+1}\le M^2 S_D,\qquad P_D/M^2\le P_{D+1}\le P_D.
\]
The optimal mass for any given list size is nonincreasing through
\(D=3\). The same projection argument from \(D=3\) to 4 no longer works.

*Proof.* Both length-four shift registers keep the previous random
pairs through four steps. During this interval each new pair refines
each existing atom into at most \(M^2\) pieces. Projection also maps
a list to one of no greater size. At the next step the first random
pair drops out. At arbitrary depth exact evolution can retain counts
of \((s,\delta)\), starting with one for each base state and the specified
input increment. For the two step maps \(F,G\) move each count to
\((F(s),G(s+\delta)-F(s))\) and sum over the base state to read the law.
Always \(S_D\le M^8\), \(1/S_D\le P_D\le1\). There is no general
independent branching law on differences alone.

In particular choose the later public words to make \(k+w\) constant.
Each common step is the same permutation. Its inverse recovers the six
shifted inputs directly, subtracts the second sum from the first output
to recover the first sum, then solves for \(d,h\). A permutation of a
finite set has finite order \(T\). At every \(D=jT\) both copies return
to their states just after the initial step. This proves recurrence of
the entire law, even for nonzero initial offset. Consequently **no finite
largest D follows from the question**. In this allowed example the set
of successful depths is unbounded whenever depth zero succeeds. ∎

**Lemma 9 (a certified first failure).** For \(n=32,\Omega=0\) and either
endpoint bit, the longest initial interval of depths satisfying the
half-mass test ends at \(D=0\). The test fails for \(D=1,2,3\).

*Proof.* The depth-zero optimal masses in RESULTS exceed half. The
following certificate bounds depth one without relying on simulation.
For \(b=0\) discard inputs on which either original run extends beyond
the low six bits. Their union has probability at most \(2/64\).
Block those six positions, or just the top position for \(b=31\), when
counting free bits below.

Fix the six old words. For either fresh word \(z=u_0,v_0\) with assigned
increment \(d=e,a\), reveal the flip mask \(J=z\oplus(z+d)\) and the
bits on it and on the blocked positions. The other bits remain fair and
independent. Indeed the equation \(d=J-2(z\mathbin{\&}J)\) imposes no
further condition. This revelation fixes the second Boolean difference,
since outside these positions neither changing input flips.
Let \(r\) be the rank of the remaining input columns of the rotation
map restricted to rows in \(\Sigma_i(J)\) below the top bit.
The rotation difference is uniform on \(2^r\) points because doubling
the projected sign pattern is injective below the top bit. The two
fresh words are independent. If their ranks are at least 3 and 8
respectively, any individual new pair costs at most \(2^{-11}\) in
conditional probability.

`weak_mass` counts an upper bound on words failing a rank test. In the
remaining width an even increment leaves the next bit unchanged and
divides by two with multiplicity two. An odd increment flips that bit
and leaves the floor or ceiling half with one choice each, modulo the
remaining width. A zero increment finishes the mask. At 15 flips the
routine charges every remaining completion as a failure, a conservative
shortcut. Thus for each first pair of mass \(w_i\), the product \(g_i\)
of the two certified good fractions lower-bounds the chance of the
rank test passing, independently of the old words.

Use a price \(\lambda\) per listed vector. For group \(i\), the sum
of positive excesses above that price is at most \((w_i-\lambda)_+\).
Another bound after charging the discarded inputs separately is
\[
 w_i(1-g_i)+(w_i-2^{11}\lambda)_+.
\]
Indeed the bad component contributes at most its mass. Every good atom
has mass \(x\le w_i/2^{11}\), hence
\((x-\lambda)_+\le x(1-2^{11}\lambda/w_i)_+\).
Use the smaller bound for the first 384 groups (or all if fewer).
For the rest use the first bound. Add \(65536\lambda\) and the discarded
mass. For the low bit take the 65536th first-pair probability as price,
so no later group contributes. For the high bit take \(1/(256\cdot2048)\).
The exact integer results from `list_certificate` are below 0.4220 and
0.1863 respectively. The pair \((A_2,E_2)\) and \((A_1,E_1)\) remain
together through step four, hence the certificate applies through
\(D=3\).

At \(D=4\) only the second pair remains from those two. The preceding
certificate used both pairs and does not by itself bound this depth. ∎

## Candidate selection

**Lemma 10 (selection).** For a weight limit \(t\), let
\(G_t=\sum_{j=0}^{\min(t,n)}\binom nj\). The success probability in
\(q\) trials is \(1-(1-G_t/M)^q\). The mean number of trials through
the first success is \(M/G_t\). For the joint mode, the probability of
meeting threshold \(2^{-k}\) in any positive number of trials is exactly
\([\max u\max v\ge2^{-k}]\).

*Proof.* Count possible sets of occupied positions and multiply independent
failure probabilities. Summing the geometric tail gives the mean.
Changing \(\omega\) only translates both first differences by the same
known modular offset. Every ordered pair of atom weights is preserved.
With zero trials both successes have probability zero. ∎

If the threshold refers instead to the **XOR** mode, Lemma 5 gives the
same answer for all positive trial counts at either 32-bit endpoint.
For \(b=0\) the answers at \(k=4,8\) are respectively zero and one,
since the displayed 16 counts all lie strictly between the two thresholds
after normalization. For \(b=31\) both answers are one. At general
width count offsets meeting the modal threshold by Lemma 4 and substitute
that count for \(G_t\), since \(\omega\mapsto\Omega\) is a bijection.

## Validation and interpretation

**Lemma 11 (exhaustive multiplicities).** Comparing the two marginal
histograms of direct steps with the transfer determines every joint
count on the six-word input space.

*Proof.* For fixed \(x\) or \(y\), outside the flipped positions the
two Boolean outputs agree bitwise. Values there cancel in their modular
subtraction. Enumerate both auxiliary words on the run and multiply
each entry by \(2^{2(n-L)}\). Direct evaluation of both complete steps
gives the histograms for \(E_1\) and \(A_1-E_1\). The two projection
loops can share indices since their outer product later forms every
combination independently. This counts \(M^6\) tuples exactly. The
majority histogram from the transfer must be multiplied by \(M\) to
restore the redundant input. The change of coordinates to \((A_1,E_1)\)
is bijective. ∎

The 32-bit first-step checks use **fixed** lists chosen by exact counts
before sampling. Each hit count has binomial standard deviation
\(\sqrt{Np(1-p)}\) under independent sampling. For later steps ranks
chosen from the sample would bias point estimates upward. Instead report
observed counts and conservative one-sided bounds. If the observed
largest \(k\) bins contain \(H\) hits, the fixed population-optimal list
has at most \(H\) hits in these trials. For its mean hit count \(m\),
the binomial lower tail at \(h<m\) is bounded by
\(\exp(-(m-h)^2/(2m))\), by exponential Markov applied to the binomial
generating function and \(1-x\le e^{-x}\). Inverting gives the upper
bound \((H+l+\sqrt{l^2+2lH})/N\) capped at one, with \(l=\log(10^6)\)
and per-comparison failure probability at most \(10^{-6}\).
Observed support is always a lower bound. A sample with all distinct
outputs cannot resolve the true modal mass. These sample statements
are separate from the exact rank certificate.
