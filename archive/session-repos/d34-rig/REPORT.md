# Interpretation of the measurements

The reference self-test passed before any other work. All requested measurements
are in RESULTS.md and results.json. Some expectations in the task are not
properties established by the reference: the XOR comparator is not a modular
difference identity, invertibility of the round chain does not prove
invertibility after feed-forward, and replacing Ch/Maj with XOR did not produce
frequent full-output agreements.

## Reproduction and scope

Run `/home/sdancer/neo/.venv/bin/python run.py` inside this repository. It runs the
reference self-test, scalar/vector checks, formula checks, every measurement,
and the planted checks; it rewrites results.json and RESULTS.md. REPORT.md is
the accompanying mathematical analysis. Seeds, public omega patterns, sample
sizes, numpy version, every training score, held-out counts, and timings are
recorded. Timings vary between runs; the numerical results use deterministic
streams keyed by task, variant, round count, bit, pass, and coordinate.

S1 is IV throughout. Normal measurements call arxref.compress_np directly.
The modified implementation changes just Ch and Maj, in both blocks, leaving
rotations, modular additions, constants, schedule, and feed-forward intact.
Both implementations are checked against scalar calculations at every R=7..14;
the normal calculations also match arxref.compress. The complete two-block
pipeline, including related blocks and payload changes, is also checked on
six scalar rows per variant and R. Measurement compression
batches have 2^14 to 2^18 rows, including candidate batches of 8*2^14 rows.
All state and block arrays use uint32. No packages or external data were added.

B2 uses uniform 32-byte payloads in Tasks 3(a,b,c,d). Its final eight words are
exactly those from payload_block, including its authoritative default prefix
of 128. A modular difference on any of its first eight words remains a legal
32-byte payload. Padding is unchanged. Each coordinate comparison uses one
fresh 2^14-row sample shared by all 70 distinct candidate values. This makes
the count comparison paired; subsequent coordinates and both passes use new
samples. The independent 2^18-row held-out sample is never used for selection.

The workload uses one CPU thread and is far below the two CPU-hour budget;
the reproducible stage timings, including total CPU time, are in RESULTS.md.

## Exact first-block propagation

Round indices start at zero. The two blocks agree through rounds 0..6. Round 7
reads word 7 and changes t1 by alpha and t2 by zero. Therefore just after that
round the working states differ by

    (alpha, 0, 0, 0, alpha, 0, 0, 0).

The common initial state is added back in both copies, so it cancels from the
modular difference. At R=8 this vector is exact for every base block and both
bits, regardless of omega: words 8..15 have not been read. Subsequent shifts
preserve the following exact facts in all four variants:

| R | Words exactly +alpha | Words exactly zero |
|---:|---|---|
| 8 | 0,4 | 1,2,3,5,6,7 |
| 9 | 1,5 | 2,3,6,7 |
| 10 | 2,6 | 3,7 |
| 11 | 3,7 | none |

At R=9 the newly computed words 0 and 4 already depend on the base state.
At R=10 words 0,1,4,5 vary; at R=11 all except 3,7 vary. At R=12..14 every
word varies in the samples. There is no claim that an unlisted word has a
universal constant difference.

All 56 Task 1 cells had exactly the same **sampled classifications** at a given
R, with the b=31 alias noted below:

| R | Word 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---:|---|---|---|---|---|---|---|---|
| 8 | P | Z | Z | Z | P | Z | Z | Z |
| 9 | O | P | Z | Z | O | P | Z | Z |
| 10 | O | O | P | Z | O | O | P | Z |
| 11 | O | O | O | P | O | O | O | P |
| 12 | O | O | O | O | O | O | O | O |
| 13 | O | O | O | O | O | O | O | O |
| 14 | O | O | O | O | O | O | O | O |

Z means fraction 1.000000 at zero; P means fraction 1.000000 at +alpha;
O means fraction 1.000000 in “other.” Every other sampled category fraction is
zero, except that at b=31, +alpha=-alpha modulo 2^32: both requested columns
are 1.000000 at P. Those columns overlap and must not be summed as distinct
categories. The “other” category excludes their union.

The Z/P entries in the exact table above are deterministic identities. The O
entries are measured classifications: the actual differences vary even though
every sample falls in the same category. A fraction 1.000000 in O is not a
constant modular difference or a proof that the three special residues can
never occur. All-zero vector counts are zero in every Task 1 cell. For R<=11
the exact +alpha pair proves this; for R>=12 the statement here is measured.

## Exact family at R=9

Let `(A,B,C,D,E,F,G,H)` be copy 0's working state immediately after round 7,
before feed-forward, and let W be copy 0's block word 8. Copy 1 has A+alpha
and E+alpha, with its other six words equal. All equations below use modular
addition/subtraction unless an XOR symbol appears. Put

    U = (A+alpha) XOR A
    T = (E+alpha) XOR E
    Q = Sigma1(E+alpha) - Sigma1(E)
        + Ch(E+alpha,F,G) - Ch(E,F,G)
        + (W XOR omega8) - W
    P = Sigma0(A+alpha) - Sigma0(A)
        + Maj(A+alpha,B,C) - Maj(A,B,C).

Then, exactly,

    V = (Q+P, alpha, 0, 0, Q, alpha, 0, 0).

The family_checks stage checks this equation row by row on 2^14 base blocks
for each of the three omega patterns and both bits: 98,304 successful checks.
The feed-forward does not introduce extra terms here because S1 is common.
The other seven omega words cannot affect this R=9 formula.

Here is a bit-level specification of all its dependencies. Define

    D(x,m) = sum over i with m_i=1 of (1-2*x_i)*2^i  (mod 2^32).

This is the exact modular difference `(x XOR m)-x`, including signs. XOR
linearity of the rotations and the Boolean functions gives

    P = D(Sigma0(A), Sigma0(U))
        + D(Maj(A,B,C), U AND (B XOR C))
    Q = D(Sigma1(E), Sigma1(T))
        + D(Ch(E,F,G), T AND (F XOR G))
        + D(W, omega8).

For a +2^b increment, U/T include bit b and the run of consecutive ones above
it through the first zero; a carry out of bit 31 is discarded. At b=0 the run
can extend across the entire word. At b=31 both masks are always exactly
2^31. Thus the bits at position b alone do not specify U/T when b=0. Reading
the difference in the reverse direction describes the same event as a borrow.

Once a carry branch is fixed, the Sigma0 term needs the bits of Sigma0(A)
at the set positions of Sigma0(U). At position i these are the XOR of A's bits
i+2, i+13, i+22, with indices modulo 32. The Sigma1 term analogously needs E's
bits i+6, i+11, i+25 at positions set in Sigma1(T). Each toggled rotated bit
contributes +2^i or -2^i according to the **base Sigma output bit**. Replacing
these signed contributions by one XOR constant loses essential information.

The Maj term also needs B_i XOR C_i at positions in U. When those two bits
differ, the base Maj bit is A_i. The Ch term needs F_i,G_i at positions in T;
when those bits differ, its base bit is E_i XOR G_i. Finally, each set bit of
omega8 contributes a sign determined by W_i. In particular, a fixed nonzero
omega does not give a fixed *modular* message difference. A sign on the top
bit has no effect because +2^31=-2^31.

These equations give one vector per assignment of the sufficient bits, with
possible coalescence modulo 2^32. They do not give a family controlled only by
two carry bits. Even fixing both carry branches leaves the rotated signs,
Boolean selectors, and message signs free to change V.

### Reachability of the working state

For fixed S1, the map from the first eight message words to the eight-word
working state after round 7 is a bijection. Here is a constructive proof.
Let a_t,e_t be the new a,e after round t, and write
T2(x,y,z)=Sigma0(x)+Maj(x,y,z). For t=4..7 the step gives

    e_t = a_(t-4) + a_t - T2(a_(t-1),a_(t-2),a_(t-3)).

The final state specifies a_7,a_6,a_5,a_4 and e_7,e_6,e_5,e_4. In order
t=7,6,5,4, this equation uniquely recovers a_3,a_2,a_1,a_0. Starting from
the fixed initial state, each desired a_t then uniquely determines its message
word, since that word enters t1 with coefficient one. This recovers all eight
message words and produces the desired final working state. Consequently that
state is exactly uniform, with independent uniform words, and independent of
the later message words. The same proof works for the modified T2.

block_for_round8_state implements the inverse. Forward compression checks it
on 16384 uniformly chosen target states in each step variant. This is an
inverse with respect to message words, separate from the reference's inverse
of the round chain with respect to its input state.

### Size as a function of the bits

An exact compact population count is available at R=9, b=31. In that case

    Q = signed sum at positions {25,20,6}
        + q*2^31 + D(W,omega8),       q in {0,1}
    P = signed sum at positions {29,18,9}
        + r*2^31,                    r in {0,1}.

The six rotated signs and the two selectors are independently selectable
over the uniformly reachable working state. P has exactly 16 values. If m is the
number of set low-31 bits in omega8, there are 2^(m+8) sign/selector
assignments before coalescence. More precisely the number of vectors is

    16 * | { T0 + Z0 + q*2^30 (mod 2^31) :
             T0 is a submask of (omega8 AND 0x7fffffff),
             Z0 is a submask of 0x02100040, q in {0,1} } |.

The formula follows by factoring -2 from Q; translations and multiplication
by -2 from residues modulo 2^31 preserve the support count. The code counts
the subset sums exactly using carry sets, with independent exhaustive checks
of all 3,279 multiplicity strings of lengths 1..7. For the three omega draws,
the respective exact population supports are 10,616,832; 167,772,160; and
524,288. The message-to-state bijection proves reachability of all their
sign/selector assignments from the fixed IV.

At b=0 there are 33 carry branches per increment (trailing-one lengths
0..32, with the two final branches sharing the same XOR mask). A useful
conditional bound makes the growth explicit. For fixed carry branches let
ka=popcount(U), ke=popcount(T),
s0=popcount(Sigma0(U)) minus its top-bit indicator,
s1=popcount(Sigma1(T)) minus its top-bit indicator,
m=popcount(omega8 AND 0x7fffffff), and let t indicate whether T has its top
bit set. The number of possible V is at most

    min(2^32, 2^(s0+ka))
      * min(2^32, 2^(s1+m) * 3^(ke-t) * 2^t).

This counts the rotated signs, the Maj selectors, the Ch changes
(-2^i,0,+2^i), and message signs; dependencies between them or residue
coalescence can only reduce it. With no carry in either word, the simpler
bound is 16*24*2^m = 384*2^m.

In fact the union over carry branches at b=0 has **exactly 2^64 vectors**,
for any fixed omega8, even zero. To see this, choose the reachable working
state with A=E=0xffffffff. The increment then wraps each to zero, giving

    P = 1 - (B XOR C)
    Q = 1 + G - F + (W XOR omega8) - W.

B XOR C can be any word, independently of G-F, so P and Q range independently
over all pairs of words. The upper bound 2^64 from the vector's form is
attained. This construction uses a branch of probability 2^-64 for A,E;
the exact support statement cannot be estimated from a 2^18 sample. The
code constructs and verifies 16384 independently chosen P,Q pairs per omega
using the message-to-state inverse: 49152 additional full-carry checks.

### The requested comparator and later rounds

For a single-bit XOR change the rotation constants are:

| b | Sigma0(alpha) | Sigma1(alpha) | c=Sigma0 XOR Sigma1 | c'=Sigma1 |
|---:|---|---|---|---|
| 0 | 40080400 | 04200080 | 44280480 | 04200080 |
| 31 | 20040200 | 02100040 | 22140240 | 02100040 |

All values are hexadecimal. c and c' are the rotation-only XOR contributions
in the comparator; they are not constants for the actual modular V. For b=0,
an additive change need not even be a single-bit XOR change. Ch/Maj, the
message signs, and additions are additional obstructions. We report the
requested distance to this literal comparator, without treating it as an
identity or fitting its constants to the observations.

At R=10 and 11, fresh omega words enter and previously variable words enter
the nonlinear functions. For an exact recursive description, at each step
write delta for a modular difference between the full current working states:

    tau1 = delta h + delta Sigma1(e) + delta Ch(e,f,g) + delta w
    tau2 = delta Sigma0(a) + delta Maj(a,b,c)
    delta next = (tau1+tau2, delta a, delta b, delta c,
                  delta d+tau1, delta e, delta f, delta g).

This specifies the dependence on the base words, carries, and rotated signs
without a one-bit assumption after the first affected step. There are at
most 2^128 vectors at R=10 (four variable words) and 2^192 at R=11 (six).
The fixed alpha pair shifts as in the exact table. The supplied comparator
stays at its literal R=9 positions in the reported R=10,11 distances.

Observed R=9 supports range from 206,345 to 262,119 in 262,144 samples. The
largest observed top-vector count is six. All 12 R=10,11 samples have support
262,144: top mass 1/N and top-eight mass 8/N. These are sample statistics,
not exact population supports or a claim that every possible vector is
equally likely. Distances to the comparator are 2,6,8 at R=9,10,11 in every
draw/bit cell. In particular, closeness to the R=9 sparse shape does not make
its two variable words fixed.

## Agreement counts and detection floor

Every requested R=8..12 held-out count is 0/262144, for all three strategies
and both step variants. All 70 candidates scored zero in all 160 coordinate
comparisons, so the explicit zero-first tie rule kept the zero pattern in
every fit. A flat full-output-equality objective supplies no gradient to this
greedy search; this result does not rule out other patterns or adaptive choices.

As clarified in the repository's CORRECTION.md, the round chain is a bijection
of the state for a fixed block. The measured
output here is F(S)+S, not just F(S). An equality requires
F(S+delta)-F(S)=-delta, which does not contradict injectivity of F. Therefore
the original brief's bijection rationale for strategy (a) does not prove zero
agreements. We found zero, and would investigate any nonzero row rather than
discard it as necessarily a software bug.

The modified Ch/Maj step retains modular additions and their carries. The
whole compression is consequently not an XOR-linear transformation. Its
zero counts fail the proposed expectation of a frequently agreeing control;
they cannot be replaced by an invented positive count. Separate positive
checks demonstrate that the comparison code detects exact full-output
equalities: duplicate inputs agree in all 16384 rows at every measured R,
and the actual word-7 perturbation agrees in every R=7 row.

Each held-out cell's zero count has the requested approximate one-sided
binomial 95% bound p <= 3/N = 0.000011444091796875. The exact bound is
1-0.05^(1/N), about 0.0000114278. These bounds apply to the sampled uniform
input distribution and, for greedy, its selected fixed pattern on independent
data. They are not impossibility proofs, simultaneous bounds, or evidence at
probabilities far below the sampling floor. No exact same-block probability
or differential-model weight is inferred; this experiment cannot distinguish
a probability near 2^-256 from zero. Zero training counts use
3/16384; zero Task 1 counts use 3/65536 unless a stronger identity is proved.

## Planted two-scalar consistency

There are no R=8..12 agreements in the requested strategies, so their planted
checks are vacuous and explicitly recorded as zero. The positive checks
provide 163,840 duplicate-input instances plus 65,536 R=7 instances. Every
one passed the planted equation, using big-endian concatenation of all eight
output words as x and independent draws per row.

For R=7 both first-block copies read only words 0..6. Word 7, and its +alpha
change, is first read at round index 7, which is excluded. Thus their block-1
outputs are identical, and using the same arbitrary payload in block 2 gives
identical final outputs, exactly. The experiment covers all payload lengths
0..55 for both b values and both step variants. This statement holds for
every same payload, beyond the sampled ones.

For any common output x, the planted scalars give the identity

    u1-u0-e1*alpha = (e1-e0)*z (mod p).

When e1 differs from e0, multiplying by its inverse recovers z identically,
independent of the map, output distribution, or alpha wraparound in the
32-bit words. alpha is the ordinary integer 2^b in this equation. The
singular event e1=e0 makes the specified inverse undefined; the implementation
redraws e1 in that case and records the rejection count (zero in this run).
All draws are in 1..p-1 with p=2^256-189. The check records a digest of its
outputs and recovered scalars for reproducibility. It is a bookkeeping
identity for these deliberately planted values, not an additional property
of the compression.
