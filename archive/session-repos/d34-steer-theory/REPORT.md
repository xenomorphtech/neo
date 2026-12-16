# What the two registers force

All round indices start at zero. State time t means that t steps have finished.
Differences Δ are copy 1 minus copy 0 in the word ring. The symbol δ means
XOR. Write i for the position of α = 2^i to distinguish it from register b.
Unless stated otherwise the width is 32 and 1 ≤ R ≤ 64.

| Question | Result | Status |
|---|---|---|
| Q1 | Same block impossible through R = 8, and at R = 9 for i ≥ 25. Forward shift identities through R = 11. | Proved |
| Q1 | Every coordinate varies with the state for one fixed padded base block, for each i and R = 12…64. | Proved by finite witnesses |
| Q2 | Terminal equivalence and a seven-word history constraint. | Proved |
| Q3 | No pair of blocks works for R = 1…7. | Proved |
| Q4 | The proposed restricted path has probability zero. The two input difference models disagree in general. | Proved |
| Q5 | Prefix equivalence for R ≤ 13 and the effects of padding on the set of readable words. | Proved |
| Q6 | Exact joint probability formula for all i and fixed word-8 changes, with a simplified list for i = 31. | Proved |

The same-block claim for all R remains open here. The results do not establish
a smallest feasible positive R, give a collision construction, or optimize
differential paths or payloads. In particular the first round count passing
a necessary test need not be feasible. See [the word and bit tables](paths.md)
and [check coverage](RESULTS.md).

## Terminal constraints

### Lemma 1. Feed-forward and the last step (Q1, Q2, proved)

Write D = (α,0,0,0,α,0,0,0) and let X be the state before feed-forward.
Agreement is equivalent to ΔX = −D. Equivalently, just before the final
step there must be a word H such that

    Δstate = (0,0,0,0,0,0,0,H),
    H + Δw[R−1] = −α.

Here w is the expanded sequence. For R = 8 its last used word is block word 7.

**Proof.** The output difference is ΔX + D. The six shifted outputs of the
last step force equality of a,b,c,e,f,g at its input. Thus the two t2 values
coincide and Δt1 = Δh + Δw[R−1]. The two new head differences are Δt1
and Δd + Δt1. Both must equal −α, forcing Δd = 0. Substitution proves
sufficiency for that step. ∎

For a common block the two raw outputs must be distinct, as guaranteed by
bijectivity. This is consistent with their required nonzero difference.
For example, the abstract permutation X(S) = −S has constant feed-forward
output. Bijectivity alone cannot prove the proposed general impossibility.

### Lemma 2. Seven previous heads must agree (Q2, Q3, proved)

Let x_t and y_t be Δa and Δe at time t. Extend the histories through times
−1,−2,−3 using the initial b,c,d and f,g,h differences. Let F_t be the
difference of t2 at step t. The exact identity

    y[t+1] = x[t−3] + x[t+1] − F[t]

follows by eliminating t1. In particular F[t] = 0 whenever
x[t], x[t−1], x[t−2] are zero.

**Proof.** The final shifts give x and y zero at R−1,R−2,R−3.
By Lemma 1, x[R−4] = 0 as well. For R ≤ 4 this already contradicts
x[0] = α. Otherwise apply the identity successively at
t = R−2, R−3, R−4. Each time x[t+1] = y[t+1] = 0, and the three
arguments giving F[t] have equal values across copies. Thus
x[R−5], x[R−6], x[R−7] vanish in turn. For R = 5,6,7 this reaches
x[0], a contradiction. For R ≥ 8, a further application at R−5 yields

    H = y[R−4] = x[R−8].

Here H is the h difference at time R−1. Consequently at R = 8 it is
fixed to α, despite the apparent freedom in the one-step test. ∎

Thus P_R = 0 for 1 ≤ R ≤ 7, even with unrestricted round words. If the
empty chain is included, its output is 2S. Then P_0 is one for i = 31
and zero otherwise. The positive-round qualification matters.

### Lemma 3. Common blocks and the restricted proposal (Q1, Q4, proved)

For R = 8 a common block would require 2α = 0 by Lemmas 1–2.
This leaves only i = 31. For any i ≥ 25 and equal first words, the
least significant set bit of x[1] is i−25.

**Proof.** Adding α flips a consecutive run starting at i. For i ≥ 25
none of these bits wraps under any of the six rotations. In the lower
rotation sum the unique lowest flipped bit comes from rotation by 25.
In the upper sum it comes from rotation by 22. A modular difference has
the same lowest set bit as the XOR of the two values, since the lower
residues agree and the next bit differs. Choice and majority cannot
change below i. In the sum giving x[1] a single term therefore contributes
at i−25 with no possible cancellation there. This excludes x[1] = 0
at R = 8 for i = 31. At R = 9 for a common block the required
x[1] = −α also has the wrong lowest bit for every i ≥ 25. ∎

For R = 8, i = 0, the required sum in Lemma 1 has H = 1. Thus the final
word difference must be even. An XOR by one gives modular difference +1
or −1, both odd. This rules out the restricted proposal regardless of
the first seven block words. Its weight is infinite.

## Forward propagation from the preceding block

### Lemma 4. Shift positions and finite witnesses (Q1, Q6, proved)

The two copies here start at the **same** state. Feed-forward cancels
from their difference. With identical words 0…6 and a modular increment
α at word 7, step 7 changes only t1, by α. Both new heads change by α.
Each is then copied three times without modification. The guaranteed
positions are (0,4), (1,5), (2,6), (3,7) at R = 8,9,10,11 respectively.
Every older entry still present is equal. Later word changes cannot
affect these copies. In particular R = 9 reads word 8 but no word beyond it.

**Finite proof of variation.** Take the base block padded from 32 zero
bytes with the default prefix. Change word 7 only. Take the three states
with all words zero, all words 0xffffffff, and the vector `ref.IV`.
For every i and every R from 12 through 64, for each coordinate at
least one of the last two states gives a difference distinct from the
first state's. The loops in `check_reference` check the entire finite
certificate using the scalar reference, the array reference, and a
separate step implementation with the reference schedule. They also
check all newly computed positions at R = 9…11. ∎

This proves there is no state-independent coordinate law valid across
all blocks after the shift copies expire. The certificate fixes one base
block. It does not quantify over every possible fixed base block.

### Lemma 5. Exact law at R = 9 (Q6, proved)

Let (a,b,c,d,e,f,g,h) now denote the base working state at time 8 in
the preceding block. It is uniform with independent words, since the
fixed-prefix map is a permutation. Put

    λ = (w[8] XOR ω) − w[8],
    U = Δ(Σ0(a) + Maj(a,b,c)),
    V = Δ(Σ1(e) + Ch(e,f,g)).

Only a and e change at this time, each by modular addition of α.
For every pair of residues u,v the list of vectors and masses is

    (λ+v+u, α, 0, 0, λ+v, α, 0, 0)     with probability p0(u) p1(v).

Omit zero masses. The following gives the two tables by finite sums for
any i, including carries. For x in the word ring put x' = x + α,
m = x XOR x', k = popcount(m), and s_j(x) = Σj(x') − Σj(x).
Write t ⊆ m for a submask and [·] for a truth indicator. All equalities
inside indicators are modular.

    p0(u) = 2^−32 Σ_x 2^−k Σ_{t ⊆ m}
                 [u = s_0(x) + (t AND x') − (t AND x)]

    p1(v) = 2^−32 Σ_x 2^−2k Σ_{t,z ⊆ m}
                 [v = s_1(x) + t − z]

**Proof.** At a flipped bit of a, majority follows a exactly when b and c
differ there. These independent fair decisions give the uniform submask t.
At a flipped bit of e, choice exchanges two independent fair bits of f
and g. Its new and old selected submasks are independent uniform t,z.
Unflipped bits cancel. The upper and lower triples of words are disjoint,
so U,V are independent. The two vector heads recover v then u uniquely,
which proves the mass formula without double counting. ∎

More explicitly, the run m is determined by bits from i through the first
zero or the top. The signs in s_j depend only on the base Σj(x) bits
at positions in Σj(m). Bit r of that sum uses x at r plus each of its
three rotation offsets modulo 32. The Boolean terms use only b,c or f,g
on the corresponding run. These are indices in the working state after
eight steps. The original input enters through that prefix map. A public
ω by itself need not fix λ if the original word is unspecified.

**Example, i = 31.** Independently choose signs in each sum and independent
bits J,L. Then

    u = ±2^29 ±2^18 ±2^9 + J·2^31
    v = ±2^25 ±2^20 ±2^6 + L·2^31.

All 256 vectors have probability 1/256 each. For each rotation sum the
three relevant parities share the top bit and have disjoint pairs of
other input bits, as seen by subtracting the three offsets pairwise modulo
32. Conditioning on the top bit leaves the parities independent and fair.
The Boolean contributions at that bit are fair multiples of 2^31.
Distinct sign choices give distinct residues even modulo 2^31, by
considering the lowest place where the signs differ. ∎

### Lemma 6. No further constant heads at R = 9 or 10 (Q6, proved)

At R = 10 the list has the form

    (*, λ+v+u, α, 0, *, λ+v, α, 0).

For each fixed block pair as above both starred entries vary with the base
state. The same holds for the two newly computed heads at R = 9.

**Proof.** At time 8 set f = g. Then q = λ + s_1(e) is the lower
head difference at time 9. It can take at least two values. Indeed take
e = 0 or a single set bit outside i. Choose that bit to affect a non-top
position of Σ1(α) via another rotation. In both cases e has bit i zero.
At least one non-top sign in s_1 changes, so the lowest changed sign
shows the residues differ. Hold the upper triple fixed to see variation
of both heads at R = 9.

Choose e giving q ≠ 0 and a set bit j of q. Compare two base states
at time 8 with f = g = 0 or f = g = 2^j. Adjust h so base t1 stays
fixed and take d so the base lower head at time 9 is zero. Then the
changed lower head is q in both cases and both upper heads are unchanged
between the two experiments. At step 9 the base choice selects the old
f at bit j, while the changed choice selects the old changed e there.
Only the base selection varies. The old g contributes to h equally in
both copies and cancels from the difference. Thus both new differences
at time 10 vary, even for a fixed further word change. Every chosen
base state at time 8 is attainable by bijectivity. ∎

## Probabilities and readable words

### Lemma 7. A bound for fixed blocks (Q3–Q5, proved)

For m = 32−i and R in {8,9},

    P_R ≤ 1/3 + (2/3)·4^(−m).

For i = 31 the bound can be replaced by 1/16.

**Proof.** Lemmas 1–2 prescribe a single value of x[1] for each fixed
pair of blocks at either round count. At R = 8 this follows from the
seven zero differences. At R = 9 use the equation for H instead.
By uniformity of the original state, x[1] is a constant plus independent
U and V with the same laws as in Lemma 5. Conditional on e and the
old selected submask, the new choice submask is uniform on 2^k
distinct residues. Thus any atom has mass at most the mean of 2^−k.
The run length k has probability 2^−k for 1 ≤ k < m and 2^(1−m)
for k = m, including overflow. Summing gives the stated bound. At the
top bit use the 16 equiprobable values of V from Lemma 5 directly. ∎

### Lemma 8. XOR masks and local weights (Q4, proved)

The XOR mask from adding α is ((1 << k) − 1) << i, with k distributed
as in Lemma 7. For i = 0 both initial masks equal 1 exactly when a and
e are even, an event of probability 1/4. Conversely an XOR flip of bit
zero is a modular decrement when the old bit is one. At the terminal
boundary subtraction flips a run through the first one, with truncation
at the top. Fixing a one-bit XOR mask there would impose an additional
condition.

**Proof.** Follow the carry or borrow to its first stopping bit. At the
last position either value of the old top bit gives the same mask.
The initial words are independent uniform. ∎

For the local addition rule, let d be the incoming carry XOR. The exact
outgoing carry XOR for two unchanged operand bits is d AND (x XOR y).
For two flipped bits it is d OR NOT (x XOR y). Indeed equal x,y force
the carry to their common value and unequal x,y propagate the carry.
With one operand flipped, complementing both base bits toggles exactly one
of the two outgoing carries. This pairs the possibilities and gives a
fair bit. The sum XOR fixes the incoming carry XOR at every bit, starting
with zero. Multiplying conditional probabilities for fresh fair operand
bits below the top gives the weight in `lm_weight`. The double-flip
formula in the module documentation now agrees with this identity. The
executable weight cases implement the fair and
forced branches correctly.

The hypothesis of fresh operands is material. For example at width ≥ 2,
adding zero to x propagates an XOR by 1 with certainty. For independent
uniform x,y the same transition through x+y has probability 1/2, since
it requires y even. Also, testing a single event twice leaves its
probability unchanged. The round reuses t1, and constants and chosen
words are fixed. Summed local weights are therefore a model score.
They do not give the exact probability of agreement, which sums disjoint
possibilities for each fixed block pair before taking a maximum. Neither
a positive cost per additional round nor a growth law for P_R follows
from counting additions.

### Lemma 9. Payload prefixes (Q5, proved)

At R ≤ 13, equal-length blocks of length 52 already realize every pair
of readable prefixes. Consequently permitting unequal lengths, or using
an unrestricted single block with the same feed-forward rule, leaves the
maximum and any minimum based only on the read prefixes unchanged.

**Proof.** The first 13 words contain 52 bytes, and the schedule reads
each directly. Bytes beyond the prefix do not enter. At R = 14 the next
word is word 13. It is zero for L < 52 and otherwise consists of L−52
payload bytes followed by 80 in hexadecimal and enough zero bytes to
fill it. Word 14 is zero for all the allowed lengths at the default
prefix. Word 15 equals 8(128+L) and first enters at R = 16. Thus, for
example, L = 32 gives word 8 equal to 0x80000000, whereas L = 33 gives
one payload byte followed by bytes 80 00 00 in hexadecimal. This
difference is first read at R = 9. ∎

Enlarging the set of block pairs at fixed R can only increase or preserve
a maximum and decrease or preserve a minimum. Changing R changes the
event itself. With several successive feed-forwards the new state need
not be uniform and the pair of states need not differ by D. The
single-block P_R has no block-count parameter. Applying its bound
independently at each stage would require a new distributional proof.
