# XOR masks at the first modular sums

All mathematical identities, counts, parameters and rational probabilities here are **exact** unless marked sampled or rounded. The word size is \(u\), \(q=2^u\), \(T=q/2\), \(W=8u\), \(N=2^W\). Bits are numbered from zero at the low end. Brackets \([x]_m\) mean the least nonnegative residue. A word in an integer expression uses that representative. The subscript 0 on a block denotes the first word read, which need not be the least significant limb of an integer.

## A signed change and its reduction

For a fixed mask \(v\) and a word \(x\), the new bit at position \(i\) is either unchanged or \(1-x_i\). Thus in the **integers**
\[
 L_v(x)=(x\mathbin{\mathrm{xor}}v)-x
 =\sum_{i:v_i=1}(1-2x_i)2^i=v-2(x\mathbin{\&}v).
\]
The common addend \(y\) cancels in the ring. Subtracting two separately reduced representatives as integers can introduce a multiple of \(q\). We take changes as new minus old. To use the order in WIDTH.md, put the new block first, or negate the changes if the old block is first.

Write \(r\preceq v\) for a submask. For uniform \(x\), every prescription of \(k=\operatorname{wt}(v)\) selected bits has \(2^{u-k}\) completions, so the signs are independent fair coins. The integer support is \(\{v-2r:r\preceq v\}\), with no collisions. In the ring the support is
\[
 \{[v-2r]_q:r\preceq (v\mathbin{\&}(T-1))\}.
\]
Indeed equality modulo \(q\) is equivalent to equality of the submasks modulo \(T\). Put \(k_* = k\) for integers and \(k_* = k-v_{u-1}\) for residues. In each case support size is \(2^{k_*}\), every atom has mass \(2^{-k_*}\), and both top mass and \(P_2=\sum_z p(z)^2\) are \(2^{-k_*}\). For example \(v=T\) gives two integer signs but just the residue \(T\). For a random mask, apply this argument conditionally only if the selected bits are still fair and independent given the mask.

For any number of addends the offset is the sum of their changes, reduced once in the ring. For independent offsets their laws convolve. In general use the joint law. Conditional on the masks, independent fair signs mean exactly that each assignment to the selected bits of all addends has mass \(2^{-\sum k_j}\). Independence between groups alone means the joint probabilities factor into the group probabilities. Independent uniform words with fixed masks suffice. Distinct names for derived words do not suffice. For bits linear over the binary field in a uniform source, fairness and independence together are equivalent to full row rank of the selected linear forms, by equal sizes of the fibers.

For example take \(f\) all ones and \(g=0\). Then \(\mathrm{Ch}(e,f,g)=e\). Complementing \(e\) complements both this word and \(\Sigma_1(e)\) because there are three rotations. The signs for both full masks are determined by only \(u\) bits. Conversely, for independent uniform \(f,g\), the selected word \(\mathrm{Ch}\) is uniform conditional on any \(e\), hence independent of \(\Sigma_1(e)\) before conditioning on changes. Conditioning on an observed selector change can alter this argument. Shared inputs require a check.

## One-round theorem

Fix the state and constants. In the word ring let
\[
 A=h+\Sigma_1(e)+\mathrm{Ch}(e,f,g)+K_0,\qquad
 B=\Sigma_0(a)+\mathrm{Maj}(a,b,c).
\]
For a family of pairs \((D,H)\) with any joint law let \(J\) be the first word read. Define
\[
 F_S(j)=(A+j,B,A+B+j,d+A+j),\quad
 G_S(j)=(A+B+j,d+A+j).
\]
These are the requested tuple and its last pair. Both are injections, since subtracting \(d+A\) from the last coordinate recovers \(j\). Thus the entire law is obtained by putting mass \(p_j=\Pr[J=j]\) on each indicated point. The pair lies on \(a'-e'=B-d\). Support, top mass, collision probability and total variation (TV) between any two laws at that state are preserved. For any coupled inputs \(J,J_0\), their tuple difference is
\[
 (J-J_0,0,J-J_0,J-J_0).
\]
Feedforward from the same state cancels. Relative to an independent uniform reference word, this difference is uniform on the indicated diagonal for **every** family. TV of the two value laws is a different comparison, equal to \(\frac12\sum_j|p_j-1/q|\).

**Inertness criterion.** At fixed \(S\), two families give the same output law exactly when their read-word laws agree. In particular X agrees with the uniform-mask X reference exactly when
\[
 \sum_x\Pr[D_0=x,H_0=x\mathbin{\mathrm{xor}}j]=1/q
 \quad\text{for every }j.
\]
X agrees with C exactly when the left side is \(\Pr[D_0=j]\) for every \(j\). For public fixed \(D\) these conditions respectively require uniform \(H_0\) and almost surely zero \(H_0\). Equality for each realized input requires \(H_0=0\) almost surely even with random \(D\). Dependence only through the law of the read word holds for **all** families at fixed state. It does not imply equality with either reference. The unread words can have arbitrary dependencies.

For a random state these statements hold conditional on each state, with conditional input probabilities. Equality of joint laws of \((S,J)\) is equivalent to equality of joint laws of \((S,G_S(J))\) by the same inverse. For output alone, mix over states. The marginal law of \(J\) suffices if the common state is independent of it. Without that hypothesis even uniform \(J\) may cancel \(h\), for example with all other state words fixed, uniform \(h\) and \(J=-h\) versus an independent uniform word.

For the uniform independent state convention in WIDTH.md, fix \(a,b,c,e,f,g,J\). For any target pair \((x,y)\), solve uniquely \(t_1=x-B,\ d=y-t_1,\ h=t_1-(A-h)-J\), where \(A-h\) is known. There are exactly \(q^6\) states per pair per input. Hence all pair laws are uniform on \(q^2\) points and all their TVs vanish. The full tuple has mass \(\Pr[B=b_0]/q^2\) at \((v,b_0,v+b_0,y)\), since \(h,d\) supply independent uniform translations. Here \(\Pr[B=b_0]\) is the count of triples \((a,b,c)\) giving that value divided by \(q^3\). Same-state differences still follow the diagonal law above.

### Carries and families

For the five-addend column convention set \(c_0=0\), and let \(m_i\) be the sum of bit \(i\) of the four fixed addends in \(A\) before reduction. Then \(c_{i+1}=\lfloor(c_i+m_i+j_i)/2\rfloor\), with output bit \([c_i+m_i+j_i]_2\). The carry vector \(C_S(j)\) is deterministic, including the discarded final carry. The joint mass at \((j,c)\) is \(p_j\mathbf1\{c=C_S(j)\}\). Other fixed association orders give their own deterministic traces. No extra random choices arise from carries.

* For independent uniform \(H\), conditional on \(D\), translation by XOR permutes all \(N\) blocks. Thus \(t\) is uniform and the joint law just given has mass \(1/q\) per compatible pair. Uniform marginals of \(H\) alone are insufficient, as \(H=D\) for uniform \(D\) shows.
* For fixed \(D\) and a uniform counter on \(m=2^s\) indices, let \(r_z\) count encodings with first word \(z\). Then \(p_j=r_{D_0\mathbin{\mathrm{xor}}j}/m\). The support is the number of positive counts, top mass is \(\max r_z/m\), and \(P_2=\sum_z r_z^2/m^2\). Distinct encodings give \(m\) distinct blocks. A low-first binary encoding gives \(\min(m,q)\) equiprobable read words and TV \(1-\min(m,q)/q\). A counter wholly in unread words gives a singleton.
* Reusing a fixed mask gives one point conditional on it. Repeating a single random word in eight positions gives a translated copy of that word's law. A uniform repeated word therefore passes the first-word uniformity criterion. Reuse across trials can create dependence even if a single trial has uniform law.
* With uniform \(D_0\) independent of \(H_0\), all these X value laws coincide with the uniform reference. The dependent subtraction family is treated below.
* C always reads \(D_0\). Changing only the appended mask gives zero offset. M as specified replaces the external mask by a deterministic function \(M(D)\), so its law counts preimages of \(D_0\mathbin{\mathrm{xor}}M(D)_0\). There is no second independent family argument in that formula.

## Subtraction, word by word

The main experiment takes \(D\) uniform on all \(N\) bit strings and \(H=[n-D]_N\), the literal fixed-width subtraction. Write \(Z=D\mathbin{\mathrm{xor}}H\). Here \(H\) is itself uniform since subtraction permutes this space. It is completely determined by \(D\). An additive inverse in the ring of order \(n\) requires a separate domain convention, treated below.

Use a borrow \(b_i\) **into** bit \(i\), with \(b_0=0\). For bit \(x=D_i\) and \(k=n_i\),
\[
 H_i=k\mathbin{\mathrm{xor}}x\mathbin{\mathrm{xor}}b_i,\qquad
 Z_i=k\mathbin{\mathrm{xor}}b_i,\qquad
 b_{i+1}=\mathbf1\{x+b_i>k\}.
\]
When \(Z_i=1\), the next borrow equals \(b_i\) and either input bit works. When \(Z_i=0\), the next borrow is \(x\). The current bit is fresh given all lower bits. With row index the incoming borrow and column index the outgoing borrow, the probability matrices weighted by \(v^{Z_i}\) are
\[
 T_0(v)=\begin{pmatrix}1/2&1/2\\0&v\end{pmatrix},\qquad
 T_1(v)=\begin{pmatrix}v&0\\1/2&1/2\end{pmatrix}.
\]
Multiply in increasing bit order between \((1,0)\) and the all-ones column. The coefficient of \(v^w\) is the weight probability. Separate variables per bit give the entire joint law. The implementation uses integer matrices \(2T_k\) before normalizing.

At limb \(j\) counted from the least significant end, write \(L=q^j\), \(a=\lfloor n/L\rfloor\bmod q\), \(x=\lfloor D/L\rfloor\bmod q\), \(b=b_{uj}\). The output digit is \(y=[a-x-b]_q\) and the next borrow is \(b'=\mathbf1\{x+b>a\}\). Thus the unmarked word matrix is
\[
 \frac1q\begin{pmatrix}a+1&q-1-a\\a&q-a\end{pmatrix}.
\]
To mark any statistic \(g(x,y)\), replace entry \((b,b')\) by
\(q^{-1}\sum_{x=0}^{q-1}\mathbf1\{b'=\mathbf1\{x+b>a\}\}v^{g(x,[a-x-b]_q)}\).
Taking a distinct variable for each limb preserves correlations. Use \(j=0\) for a low-first read and \(j=7\) for a high-first read. Reversing the order of presentation does not reverse the propagation of borrows.

### Weight and support of the XOR word

A borrow enters bit \(i\) exactly when the low \(i\) bits of \(D\) exceed those of \(n\). Put \(p_i=1-([n]_{2^i}+1)/2^i\). Then
\[
 \Pr[b_i=1]=p_i,\quad p_{i+1}=(p_i+1-n_i)/2,\quad
 \mathbb E\operatorname{wt}(Z)=\sum_{i=0}^{W-1}\big(n_i(1-p_i)+(1-n_i)p_i\big).
\]
Restrict the sum to one limb for its mean. Oddness forces \(Z_0=1\). It does not determine an approximate mean. For \(n=N-1\), every bit differs and the weight is always \(W\). The example below deliberately illustrates a mean near the proposed value. Neither that mean nor a universal asymptotic \(6u\) follows from the stated hypotheses.

For any candidate word \(z\), recover each incoming borrow within it as \(b_i=n_i\mathbin{\mathrm{xor}}z_i\), using the local bits of the modulus. The initial borrow must have positive mass \(\pi_b\), where \(\pi_1=p_{uj}\). At each position except the last, a one in \(z\) must leave the borrow unchanged. If either test fails the mass is zero. Otherwise let \(r\) count zeros in the first \(u-1\) bits. The exact mass is \(\pi_b 2^{-r}\) since each such zero prescribes one input bit. The terminal borrow is unobserved. The same rule works over the full \(W\) bits with initial borrow zero.

For explicit support and top mass, let \(C_i(b)\) count feasible suffixes starting with borrow \(b\) and \(M_i(b)\) be their maximum conditional probability. Initialize \(C_{u-1}(b)=M_{u-1}(b)=1\). For \(i=u-2,\dots,0\), using local bits,
\[
 (C_i(b),M_i(b))=
 \begin{cases}
 (C_{i+1}(b), M_{i+1}(b)) & n_i\ne b,\\
 (\sum_c C_{i+1}(c),\ \tfrac12\max_c M_{i+1}(c)) & n_i=b.
 \end{cases}
\]
The two outgoing branches have disjoint next output bits. The answers are \(\sum_{b:\pi_b>0} C_0(b)\) and \(\max_b\pi_b M_0(b)\). The code groups strings of the same multiplicity, which gives \(P_2\) as well. For a low-first limb every positive mass is at least \(1/q\), so TV from uniform is exactly one minus the support fraction.

### Which signed change is being measured?

In this section \(x,y,z=x\mathbin{\mathrm{xor}}y\) are one limb of \(D,H,Z\). Each scalar offset \(r\) below induces the tuple offset \((r,0,r,r)\). Its pair has exactly the scalar support size and masses.

1. **Changing the addend from \(x\) to \(y\)** uses the mask \(\delta=z\). Then
   \[
   L_z(x)=y-x=a-b-2x+q b',\qquad [L_z(x)]_q=[a-b-2x]_q.
   \]
   Conditional on a feasible \(z\), the bits of \(x\) at ones of \(z\) are free, even though the mask is dependent. The path test only prescribed bits at zeros. Thus the signed-change law above applies conditionally, including its top-bit correction. Unconditionally given \(b\), doubling has two preimages per allowed residue. Every residue of parity \([a-b]_2\) has mass \(2/q\). Mixing borrows gives support \((q/2)\#\{b:\pi_b>0\}\), top mass \((2/q)\max\pi_b\), and \(P_2=(2/q)\sum_b\pi_b^2\). In particular the low limb is uniform on the odd residues. For an unreduced integer offset given \(b\), the two intervals of inputs \(x\le a-b\) and \(x>a-b\) give symmetric step-two progressions of lengths \(a-b+1\) and \(q-1-a+b\). One contains the other. Support is the larger length, top mass \(2/q\) if both are nonempty and \(1/q\) otherwise.
2. **Changing the read word from C to X** uses the mask \(\delta=y\), since X reads \(z\). Now the offset is \([L_y(x)]_q=[z-x]_q\). For fixed incoming borrow this map of \(x\) is a permutation. Indeed bit \(i\) of \(z\) is determined by lower bits of \(x\), and the borrow in subtracting \(x\) from \(z\) is also determined by them. Therefore bit \(i\) of the offset is \(x_i\) XOR a known bit. Solve successively from low to high. Each limb offset is uniform even conditional on all lower limbs. The vector of wordwise offsets is uniform on all \(N\) vectors. Per limb the support is \(q\) and top mass and \(P_2\) are \(1/q\). This is compatible with a sparse law for the X **value** because the offset and the old word are dependent.
3. **Changing only the unread part of C** gives a point mass at zero. **Changing C to M** gives \([L_{M(D)_0}(D_0)]_q\). For fixed \(D\) it is a point mass. For random \(D\), count its preimages, since the conditional fairness argument for subtraction need not apply to an iterated map.

### Inversion modulo the odd integer

For \(0<D<n\), the literal difference already equals \([-D]_n\). At \(D=0\) the latter is zero. With uniform \(D\) in \([0,N)\), inputs above \(n\) are also possible. As \(N/2<n<N\), these require \(2n-D\). In particular the full-range permutation proof for \([n-D]_N\) cannot simply be reused.

The additional exact table `inverse_mod_n_low_first` uses \(H=[-D]_n\) and uniform inputs on three domains. The following counting rule specifies the entire law.

* Start with the first branch \(0\le D\le n\), \(H=n-D\). To get `nonzero`, delete the two endpoints. To get `canonical`, also insert \((0,0)\). To get `full`, retain the endpoint \((n,0)\), replace \((0,n)\) by \((0,0)\), and include the second branch \(n<D<N\), \(H=2n-D\).
* For branch \(m=1,2\), track both the borrow from \(n-D\) and that from \(mn-D\) with the bit recurrence above using the **same** input bit. At the end of all \(W\) bits, keep paths with the first borrow equal to \(m-1\). The second borrow generates the XOR bits using the bits of \(mn\). Mark their weight as before. The two original endpoints each contribute weight \(\operatorname{wt}(n)\). The inserted point contributes zero.
* For a low word \(x\) ending with first borrow \(b\), the number of high completions in branch one is \(k=\lfloor n/q\rfloor+1-b\). Branch two has \(N/q-k\) completions. Emit \(z\), \([y-x]_q\) or \([z-x]_q\) one bit at a time, keeping the extra subtraction borrow for the latter two. For each output prefix, its vector of counts indexed by branch and borrows determines both child vectors. Group equal vectors with identical pending endpoint corrections, retaining the number of prefixes in each group. Multiplying by the completion counts and applying the corrections gives the multiplicity of each atom in a group. This explains how support, top mass, collision probability and TV from word-uniform are computed without listing \(2^{32}\) words. For other limb positions pass through lower bits without marking them, then mark only that limb and continue to the terminal branch test.

For the example at width 32, the exact low-word XOR supports for `nonzero`, `canonical`, `full` are respectively 1,781,292, 1,781,293 and 4,622,893. The extra canonical atom is zero. These auxiliary tables use the indicated domains only. The composition comparisons below use full-width subtraction throughout.

## Reproducible experiments

The following are **exact parameter choices** for the examples. No numerical modulus, counter layout, repeated value, or round count for the two calls was fixed by the general question.

* The outer observation is one round without feedforward using `ARX(u, "floor")`. The fixed state is `S1`. The fixed public block uses the eight digits `C` in reference order. Integer digits are low first. The second experiment draws all eight digits of \(D\) uniformly. The inverse row at fixed \(D\) is a conditional point mass. Its uniform-\(D\) counterpart uses the borrow law. The independent uniform-state result is included separately in every file.
* The counter is the low-first expansion of \(0\le c<2^{\lfloor u/2\rfloor}\), with uniform index. The reused constant is the truncated `ipad` word in every position. The additional repeated-word variant samples one uniform word and copies it eight times. For these experiments the external uniform, counter and repeated masks are independent of \(D\).
* The illustrative modulus is
  \[
  n=2^{8u}-2^{3u}+\sum_{8\le i<3u,\ i\text{ even}}2^i+165.
  \]
  Its alternating region and low byte were chosen to illustrate a rounded mean near 191.5 at width 32. This is an example constructed for that purpose. All probabilities are evaluated from the bits of \(n\).
* With \(O=[\mathtt{0x5c5c5c5c}]_q\), \(I=[\mathtt{0x36363636}]_q\), \(P=\mathtt{PAD}[8:]\), define
  \[
  M(D)=\mathrm{compress}\big(
     \mathrm{compress}(\mathrm{IV},(D\mathbin{\mathrm{xor}}O^8)\Vert P,R),
     I^{16}, R\big).
  \]
  Exponents on words denote repetition. M reads \(D_0\mathbin{\mathrm{xor}}M(D)_0\). Both calls include feedforward. The examples use \(R=2\), so only the first two digits of \(D\) are read. This makes exact enumeration at all three small widths practical. Results for M are specific to these parameters. For general \(R\), sum the indicator of the desired read word over the law of \(D\). Changing \(R\) can change the required classes.

### Counting and output format

For fixed \(D\), the counter XOR permutes the low \(s\) bits of \(D_0\), giving an aligned interval of length \(2^s\). The other fixed-input distributions are uniform on the whole word or a singleton. For uniform \(D\), any independent choice of \(H_0\) permutes the \(q\) equally weighted first digits. Subtraction at the low limb also requires only \(D_0\), with \(q^7\) completions. For M, enumerate all \(q^2\) ordered digit pairs, each with \(q^6\) completions. This gives complete counts after cancelling equal factors. Every possible read word is evaluated in the reference outer round. All M classes at small widths are also recomputed with scalar calls and different unread digits.

Run from the repository root with the specified interpreter.

```sh
/home/sdancer/neo/.venv/bin/python -B interface.py
```

Use `--width 6` to restrict the run, or `--width 6 --modulus 0xffffffffffff --out results/alternate` for another exact example. Default outputs are `results/u4.json`, `results/u5.json`, `results/u6.json`, `results/u32.json`. Assertions check all word masks and base words, both incoming borrows for every subtraction digit, terminal borrow counts, support membership, weight counts, carry recomposition, free-state classes, and the modular-inverse variants against direct two-limb enumeration at three moduli per small width.

* Everything in `exact` is exact, including the parameters. Rational strings are reduced fractions. A null comparison at width 32 has no exact numerical evaluation here. The corresponding empirical values are under `sampled_uniform_D`.
* In each fixed-state experiment `rows` gives the law key for each family and composition. In small-width `laws`, a triple in `a_e_count` gives \((a',e',\text{count})\) with probability count divided by `denominator`. Missing pairs have zero mass. The width-32 fixed-input laws give the starting word and length of a uniform interval. Translate by the two `affine` constants to recover pairs. The inverse word masses at large width are given by the path test above. `M_minus_C` counts paired modular offsets from the same \(D\), indexed by residue in the small-width files.
* TV is \(1-\sum_z\min(p_z,r_z)\). The three `between` entries compare columns within a row. The two other sets compare each entry to X with independent uniform mask, and to its own column with external uniform mask, respectively. C and M ignore that external argument. Neither the point masses nor the repeated columns represent missing trials.

### Selected exact results

All entries in the following tables are **exact**. The first uses uniform \(D\), fixed state and the subtraction family. C is the uniform read-word reference. The first three statistics concern X values.

| \(u\) | X support | X top mass | X \(P_2\) | TV(X,C) | TV(X,M) | TV(C,M) |
|---:|---:|---:|---:|---:|---:|---:|
| 4 | 3 | 1/2 | 3/8 | 13/16 | 215/256 | 11/128 |
| 5 | 5 | 1/4 | 7/32 | 27/32 | 217/256 | 55/1024 |
| 6 | 7 | 1/4 | 23/128 | 57/64 | 3617/4096 | 213/4096 |
| 32 | 1,781,292 | 1/32768 | 1028113322739/576460752303423488 | 1073296501/1073741824 | — | — |

For the other external families with uniform \(D\), X and C agree, so TV(X,M) is TV(C,M). At small widths M values and M minus C offsets each have full word support. The latter top masses in width order are \(21/256,47/1024,81/4096\).

With fixed \(D\), TV from X with independent uniform mask is as follows.

| \(u\) | X counter | X reused constant or X inverse | X repeated uniform word | C or M, any row |
|---:|---:|---:|---:|---:|
| 4 | 3/4 | 15/16 | 0 | 15/16 |
| 5 | 7/8 | 31/32 | 0 | 31/32 |
| 6 | 7/8 | 63/64 | 0 | 63/64 |
| 32 | 65535/65536 | 4294967295/4294967296 | 0 | 4294967295/4294967296 |

### Width 32 sampling

All statistics in `sampled_uniform_D` and the table below are **sampled**. The exact design uses \(2^{20}\) independent draws per distinct random law with seed 72439, reusing a histogram only for identical laws. The M offset is paired with its own input. Counts in `low_byte_counts` are indexed by the low byte of the read word or offset. Translating the former modulo 256 by the affine constants gives the projected output pair.

| sampled TV, subtraction family | X,C | X,M | C,M |
|---|---:|---:|---:|
| full empirical laws | 8191/8192 | 524217/524288 | 1048301/1048576 |
| low-byte empirical laws | 970531/1048576 | 970743/1048576 | 4549/524288 |

The full empirical TV is highly biased for the population TV. Even an ideal uniform source observed \(2^{20}\) times has empirical support at most \(2^{20}\), so its empirical distance to the true uniform law is at least \(1-2^{-12}\) **exactly**. The low-byte table compares a coarser observable. A further check uses the exact X support event. The **sampled** M fraction in it is \(55/131072\), versus X probability one **exactly**. For population laws TV(X,M) is at least one minus the true M probability of that event. The **sampled** mean full XOR weight is \(25096505/131072\), about 191.4711. The **exact** mean from the transfer matrix is stored as a fraction and rounds to 191.4757. The independent bit-marginal sum gives the same fraction.

## Finite formulation for Lean

Here is a proof formulation for the fixed-state theorem using finite sums and rational weights. It assumes the usual finite-sum and additive-group imports. It has not been machine checked. Use \(R=\mathrm{ZMod}(2^u)\). The family is a finite index type with weight \(p\), public input \(D\) and mask \(H\) on each index. Require \(p\ge0\) and \(\sum p=1\) for probabilities. The equality itself holds for arbitrary rational weights. Distinct index spaces can be put on a common product with the product weights.

```lean
open scoped BigOperators Classical

namespace FirstWord

variable {Ω β R : Type} [Fintype Ω] [AddGroup R]

noncomputable def mass (p : Ω → ℚ) (X : Ω → β) (y : β) : ℚ :=
  ∑ i, if X i = y then p i else 0

def pair (A B d j : R) : R × R := ((A + B) + j, (d + A) + j)

theorem pair_inj (A B d : R) : Function.Injective (pair A B d) := by
  intro j k h
  exact add_left_cancel (show (d + A) + j = (d + A) + k from congrArg Prod.snd h)

theorem same_law_iff (p : Ω → ℚ) (A B d : R) (X Y : Ω → R) :
    mass p (pair A B d ∘ X) = mass p (pair A B d ∘ Y) ↔
    mass p X = mass p Y := by
  have atom (V : Ω → R) (j : R) :
      mass p (pair A B d ∘ V) (pair A B d j) = mass p V j := by
    simp only [mass, Function.comp_apply, (pair_inj A B d).eq_iff]
  constructor
  · intro h
    funext j
    rw [← atom X j, ← atom Y j, h]
  · intro h
    funext z
    by_cases hz : ∃ j, pair A B d j = z
    · obtain ⟨j, rfl⟩ := hz
      rw [atom, atom, h]
    · have miss : ∀ j, pair A B d j ≠ z := fun j hj => hz ⟨j, hj⟩
      simp [mass, Function.comp_apply, miss]

end FirstWord
```

Instantiate \(X(i)\) by the natural-number XOR of the representatives of \(D_0(i),H_0(i)\), cast back to the ring. For C take \(Y(i)=D_0(i)\). For M replace \(H\) by \(M\circ D\). For the uniform reference introduce a fresh uniform word on a product index and use its projection for \(Y\). The right side of `same_law_iff` then becomes precisely the family criterion above. The same proof applies to the four-coordinate observation using its last projection.
