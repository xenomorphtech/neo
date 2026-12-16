# Algebra and differences of the two-stage ARX map

For the executable `arx.F`, the last round count with a constant coordinate is **1**, the last with an affine coordinate is **2**, and the first with all **65,536** bit dependencies is **8**. These results cover the supported range through 64. The dependency triangle in the question has the wrong register indexing and does not describe the two-stage function. The proposed cyclic slide fails already on the zero state.

## Object and proof conventions

Words belong to the ring of integers modulo $2^{32}$. All word sums and differences use this ring. Masks and differences use XOR. Bits are numbered from the least significant bit, words from zero. Write $U_R(s,B)$ for `rounds` and $H_R(s,B)=s+U_R(s,B)$ for wordwise feedforward. With $s=\texttt{arx.S1}$, the executable computes

$$
m=H_R(s,x\Vert C),\qquad F_R(x)=H_R(m,\mathrm{PAD}).
$$

Both feedforwards matter. The displayed formula in the brief and the docstrings use $U_R$ for the first stage and therefore describe a different function. All constants here come directly from the code. For $R=0$, $F_0=4s$. The schedule and round constants support $0\le R\le64$.

An exact finite witness is a proof of an existential statement even when a pseudorandom generator located it. The generator, seeds, arithmetic, reductions, and assertions are in `checks.py`. Its vector evaluator is a transcription of the scalar recurrence. Each array lane uses unsigned 32-bit shifts, bitwise operations and wraparound addition. Induction over schedule entries and over round assignments identifies each lane with the scalar computation. The script also compares whole outputs to `arx.F` at every round count, and replays the coordinate exclusions directly with scalar `arx.F`. An unobserved difference alone never certifies independence.

## Q1. Which coordinates are affine?

**Lemma 1 (four-input criterion).** Write $D_f(x,y,z)=f(x)\oplus f(y)\oplus f(z)\oplus f(x\oplus y\oplus z)$. An affine Boolean function has $D_f=0$ everywhere by cancellation. Conversely, set $z=0$. The function $f(x)\oplus f(0)$ is then additive and hence linear over the binary field.

**Lemma 2 (carries in a translation).** If $k\ne0$ has $v$ trailing zero bits, the affine coordinates of $x+k$ are exactly bits $i\le v+1$ within the word. Below $v$ the bits copy, bit $v$ toggles, and the carry into $v+1$ is $x_v$. For $i\ge v+2$, the carry into $i$ is the indicator that $x\bmod 2^i\ge 2^i-(k\bmod 2^i)$. It has exactly $k\bmod 2^i$ ones on the low-bit cube. That count is neither zero, half, nor all of the cube, by its 2-adic valuation. A nonconstant affine bit is balanced by pairing along a direction on which its linear part is one. Thus this carry is nonaffine, as is its XOR with the affine term $x_i\oplus k_i$. For two *independent variable* summands, every sum bit above bit zero is nonaffine. Fix one summand to $2^{i-1}$ times a variable bit and put another variable at the same position of the other summand. Bit $i$ restricts to their product. Such a restriction need not survive substitution of related words or subsequent additions.

**Theorem 3 (exact counts and thresholds).** At $R=1$ there are 128 constant bits and 136 affine bits including the constants. At $R=2$ there are no constants and exactly six affine bits. At each $3\le R\le64$ there are none of either kind.

*Proof.* Number the register heads $A_t,E_t$ by the number of completed updates, so $A_0,E_0$ are the starting heads. In the first stage $A_1,E_1$ each equal $x_0$ plus a constant. At $R=1$ the intermediate words $b,c,d,f,g,h$ are fixed. The second-stage copies followed by feedforward make $c,d,g,h$ fixed, and $b,f$ are translations of $x_0$. At $R=2$ the second-stage output $d$ is $m_d+m_b$, and $h$ is $m_h+m_f$. Here $m_d,m_h$ are fixed and $m_b,m_f$ contain respectively $A_1,E_1$ plus constants. Evaluating at zero gives the following translation constants.

| R | Words | Constants in word order | Affine bit indices |
|---:|---|---|---|
| 1 | b, f | 73a181c4, a8ed5f24 | 0–3 in both |
| 2 | d, h | 5f010604, a8907dd1 | 0–3 in d, 0–1 in h |

Lemma 2 proves existence. For the exclusions, `affine_table` forms 128 specified triples for each $R$. It takes the bitwise OR of $D_F$ across rows and separately the OR of $F(x)\oplus F(y)$. The zero counts of these masks are tabulated below. At 1 and 2 their sizes equal the numbers already accounted for. At 3 through 64 the first OR is all ones at every individual round count. Lemma 1 excludes every remaining candidate. This last step is a finite proof for the given constants, with no assumption that nonlinearity propagates monotonically. ∎

## Q2. Linear correlations

For uniform $X$, put $C_G(u,v)=\mathbb E(-1)^{u\cdot X\oplus v\cdot G(X)}$. We maximize absolute value over masks with $v\ne0$. Allowing an affine offset changes only the sign. Probabilities of agreement are $(1+C)/2$.

**Lemma 4 (selector and majority).** For one-bit Ch the four nonzero entries with output mask 1 are as follows. With input masks $(p,0,1)$ the correlation is $+1/2$, and with $(p,1,0)$ it is $(-1)^p/2$. Condition on the selector bit. In either half the character average vanishes unless the two data masks select exactly the chosen input. For Maj the singleton input masks have correlation $+1/2$ and the triple mask has correlation $-1/2$. A given input agrees with Maj on six triples, and triple parity agrees on two. The other entries vanish by complementing all three bits for even masks. For wordwise gates the entries multiply across independent bit positions. The largest absolute nontrivial correlation is $1/2$, attained at one active output position with the listed masks and zero masks elsewhere.

**Lemma 5 (entire addition table by a carry recurrence).** Let $a,b,g$ mask two independent uniform $n$-bit inputs and their sum. Start with signed amplitude $V=1$ and $k=0$. Work from the most significant position down to zero. At bit $i$, write $z=g_i,\ p=a_i\oplus z,\ q=b_i\oplus z$.

- If $k=0$, a nonzero $p$ or $q$ gives a zero entry. Otherwise set $k=z$.
- If $k=1$, multiply $V$ by $(-1)^{pq}/2$ and set $k=z\oplus1\oplus p\oplus q$.

The final $V$ is the signed correlation for an entry that survived. Indeed, the conditional suffix average given incoming carry $c$ has the form $V(-1)^{kc}$. For outgoing-carry mask zero the current input characters must cancel. For outgoing-carry mask one, the carry function for incoming zero is $xy$, with Walsh average $(-1)^{pq}/2$. For incoming one it is $xy\oplus x\oplus y$, which replaces $p,q$ by $p\oplus1,q\oplus1$. Including the output character on the current carry gives exactly the new $k$. The terminal suffix is 1 and the initial carry is zero, proving the recurrence.

For $n=32$ the unique perfect nontrivial entry has $a=b=g=1$ as integer masks and correlation $+1$. In fact no halving may occur, so all three masks coincide and $g_i=0$ for $i>0$. The best strictly imperfect magnitude is $1/2$. All its entries are exactly the surviving paths with one halving, including $a=b=g=2$, whose sign is positive.

**Theorem 6 (one state update).** For uniform state and a fixed effective round word $K_t+w_t$, the best nontrivial absolute correlation is 1. The perfect entries are exactly matching parities of any nonempty subset of the 192 copied bits. The best strictly imperfect magnitude is $1/2$. These maxima also hold with an independent uniform message word included among the inputs.

*Proof.* Let the masks of the two fresh words be $A,E$. Suppose the highest set bit of $E$ is $k\ge1$. Pair states by toggling $d_{k-1}$. The parity change in the masked sum $d+t_1$ is $E_{k-1}$ XOR bit $k-1$ of $t_1$ XOR the carry into that position. This follows from the two cases for the carry out when that bit of $d$ flips. Other terms in the proposed relation contribute only the fixed input-mask change at $d_{k-1}$. Since $h$ makes $t_1$ uniform independently of $d$, exactly half these pairs cancel. Absolute correlation is at most $1/2$.

If $E$ uses at most bit zero and $A$ has highest bit $k\ge1$, pair instead on $h_{k-1}$ in $h+T=t_1+t_2$. The $E$ term now contributes at most a fixed parity change. Conditional on $a,b,c,e$, the selector applied to independent $f,g$ is a uniform word, so $T$ is uniform independently of $h$. The same cancellation proves the bound. If both masks use at most bit zero, the nonlinear terms are $(A_0\oplus E_0)\mathrm{Ch}_0\oplus A_0\mathrm{Maj}_0$ on disjoint triples. Unless both masks vanish, Lemma 4 bounds the magnitude by $1/2$, attained using only the new $e$ low bit and the input masks for its linear terms and one best selector mask. When both masks vanish the round copies exactly the six other words, giving the stated perfect entries by character orthogonality. Conditioning on any extra uniform word preserves the upper bounds, and its low bit can be included in the attaining mask. ∎

**Theorem 7 (composition and a bound for the specified function).** For deterministic $G,H$ the normalized matrices satisfy $C_{H\circ G}=C_G C_H$. Expand the character of $H$ in the orthonormal character basis at its input, substitute $G(X)$ and take the average. Thus a specified endpoint entry is a signed *sum* over intermediate masks. A fixed-word round is a permutation. Its copies recover $a,b,c,e,f,g$, then the new $a$ gives $t_1$, and the new $e$ and $t_1$ recover $d,h$. Its square character matrix is orthogonal by change of variable, with operator norm 1. The resulting general bound for a sequence of fixed-word rounds is 1. In the message-driven map the message, schedule and values needed for feedforward must be carried as part of the intermediate variable to apply the composition identity. The two small rotation/shift maps are binary-linear. Theorem 16 exhibits a nonlinear coordinate of the expanded schedule.

A stronger certified, though numerically weak, bound for the **whole** $F_R$ is

$$
\max_{u,\ v\ne0}|C_{F_R}(u,v)|\ \le\ 1-4/2^{256}
\quad (3\le R\le64).
$$

For $R=1,2$ the maximum is 1 by Theorem 3. For the strict bound, `mask_checks` constructs two groups of 320 quadruples of the form in Lemma 1, with all 2,560 inputs distinct. In each group the 320 vector values of $D_F$ have binary rank 256 at every stated $R$, verified by XOR row elimination. Every nonzero $v$ therefore violates the four-input relation somewhere in *each* group. Any affine prediction for $v\cdot F_R$, of either sign, makes at least two errors on the full domain. This gives the bound. It neither estimates a particular bias nor assumes mask independence.

**Proposition 8 (data complexity depends on the experiment).** In the literal public-function versus uniformly random function experiment, **one oracle evaluation** suffices at each of $R=8,12,16,64$. At a predetermined input, the probability that the response equals the publicly computed value is respectively 1 and $2^{-256}$ under the two hypotheses. Zero evaluations give identical observations. This uses no linear approximation.

For a *specified parity statistic*, let its signed correlation be $\rho$ over the full input domain under the specified function. On $q$ distinct inputs chosen uniformly without replacement its sample mean has expectation $\rho$ and variance at most $1/q$. This follows from the finite-population variance formula, or from the nonpositive covariance of distinct draws. Under a uniform random function a nonzero output mask gives independent fair signs at distinct inputs. Thresholding halfway between the means and using Chebyshev gives error at most $4/(q\rho^2)$ on either side when that many distinct queries are available. Thus $O(|\rho|^{-2})$ is a sufficient scale for fixed error and known bias. An *upper* bound on the maximum absolute correlation does not supply an attaining bias. No round-specific parity sample counts for 8, 12, 16 or 64 follow from multiplying local maxima. **Heuristic (unused).** Multiplying gate correlations would require suitable independent error signs for a trail, and using that product for endpoints would also require controlling all other trails. Neither condition has been established for these reused state and schedule words.

## Q3. XOR characteristics under a stated distribution

A state characteristic specifies the XOR differences at successive round boundaries, including the intermediate state entering the second stage. It may additionally fix differences of internal wires and schedule words. Its probability for the actual function is over one uniform $x$ and its paired input $x\oplus\delta$ for a fixed nonzero $\delta$. An endpoint differential sums over compatible characteristics. In local gate calculations the distribution is specified separately.

**Lemma 9 (carry counts and one round).** For independent uniform $n$-bit addends, the exact probability that input XOR differences $\alpha,\beta$ yield sum difference $\gamma$ is obtained with four counters. Initially only the carry pair $(0,0)$ has count 1. At each bit, discard a pair $(c,d)$ unless $\gamma_i=\alpha_i\oplus\beta_i\oplus c\oplus d$. For every surviving pair and each of the four current bit pairs $(x_i,y_i)$, transfer its count to the new pair of majority carries for $(x_i,y_i,c)$ and $(x_i\oplus\alpha_i,y_i\oplus\beta_i,d)$. Sum final counts and divide by $4^n$. The filter is the sum-bit equation. The four extensions partition the assignments to the next bit, and overflow at the last bit is discarded. This proves the algorithm by induction. The script compares every entry of both the differential and linear recurrences to exhaustive enumeration at width three.

The maximum nonzero-input one-round characteristic probability is **1**. Toggle only the top bit of $h$ with the word fixed. At that position toggling is modular addition of $2^{31}$. This translation passes through $t_1$ and both fresh output words and affects no copied word. Every intervening sum difference is deterministic. With fixed starting state and a variable injected word the same example works by toggling its top bit instead.

Call an addition active when either input has a nonzero XOR difference. The minimum in a feasible nonzero state characteristic of one round is **zero**. Toggle only one bit of $f$ and prescribe an unchanged $e$ with zero at that bit as the event. The selector then has zero difference, as do all adder inputs, while $g'$ copies the difference. Under uniform state this characteristic has probability $1/2$. This is a minimum over feasible characteristics. If one specifically requires a nonzero injected word difference *and identical input states*, the left-associated expression in the code has three active binary additions, namely the one introducing $w$ and the two using $t_1$ for the fresh outputs. Uniform penalties for counting active additions fail even in the top-bit example.

**Lemma 10 (eight independently injected words).** For any fixed starting state, the first eight rounds give a bijection from the eight free words to the resulting state. Given the outputs $A_8,\ldots,A_5,E_8,\ldots,E_5$, proceed through $i=8,7,6,5$ in descending order. At each step $A_{i-1},A_{i-2},A_{i-3}$ are known and determine $t_{2,i}$ for update $i$. The identity

$$
E_i=A_{i-4}+A_i-t_{2,i}
$$

recovers $A_{i-4}$. Having recovered $A_1,\ldots,A_8$, start again at the given initial state. At update $i$, the equation for $A_i$ determines the unique $w_{i-1}$ by modular subtraction. Advance with that word. This is a left inverse between finite sets of equal size. Each of rounds with indices 8 through 15 is a fixed-word state permutation by Theorem 7. The addition of the fixed starting state for first-stage feedforward is also bijective. Consequently, for $8\le R\le16$ the intermediate state $m$ is uniform under uniform $x$, and distinct inputs yield distinct intermediate states.

**Theorem 11 (a multiround upper bound).** For nonzero input difference, any prescribed state characteristic of $F_R$ has probability at most 1 for $R<8$ and at most $1/2$ for $8\le R\le64$. The bound below eight is tight because an unread input can carry the difference. The upper bound of $1/2$ also holds for any eight consecutive fixed-word updates starting with a uniform state and distinct paired states, provided the characteristic fixes the input and output differences of the updates. Additional wire constraints only decrease the probability.

*Proof.* Number the states in the eight-update segment locally from 0. Every unprimed state at times 0 through 7 is uniform by the state permutation property. First suppose some prescribed $\delta e_t$ at those times is nonzero. Fix one of its set bits $i$. At time $t$, construct a hypothetical second state by XORing the prescribed full state difference into the first. Partition all first states into pairs by flipping $f_i$ and use the same flip for the hypothetical second states. The selectors of the two computations differ at $i$, so this flip changes exactly one of the two selector words and thus exactly one of the two new $e$ words. At most one member of the pair can give the prescribed next $e$ difference. Uniformity gives the factor $1/2$. Every realization of the full characteristic satisfies this local test even if its earlier conditions bias the state. We used the *unconditional* uniform state to bound a containing event.

Otherwise the $e$ differences at times 0 through 7 all vanish. At times 3 through 6, $e,f,g,h$ then have zero difference by the register copies. The fixed word gives equal $t_1$, and equality of the next $e$ forces equality of $d$. Hence $d_3,d_4,d_5,d_6$ have zero difference, so $a_0,a_1,a_2,a_3$ have zero difference. At time 3 both four-word registers are identical across the pair. This contradicts distinctness throughout a permutation segment.

For $8\le R\le16$ use the first eight updates of the PAD stage, which starts uniform with distinct paired states by Lemma 10. For $R>16$ use updates 8 through 15 of the first stage, where the starting state is uniform with distinct pairs by the same lemma. This proves the bound without multiplying conditional probabilities. ∎

**Proposition 12 (granularity and initial schedule).** The largest supported $R$ at which a characteristic can exceed $2^{-256}$ is **64**. For any fixed nonzero $\delta$, the involution $x\mapsto x\oplus\delta$ has two-element orbits. Every XOR difference, including one at an internal wire, is unchanged by interchanging the two evaluations. Thus the probability of each prescribed characteristic is an integer multiple of $2/2^{256}$. At least one is realized for each $R$ and each $\delta$. This establishes existence without identifying a likely path for a fresh input. A product of independent local probabilities defines a different model.

At indices 0 through 15 the complete schedule difference is precisely $(\delta x_0,\ldots,\delta x_7,0,\ldots,0)$. Its bit weight is the original bit weight and its word weight is the original word weight. There are $\binom{256}{k}$ choices of bit weight $k$, and $\binom{8}{j}(2^{32}-1)^j$ of word weight $j$. Summing up to a given threshold describes all low-weight differences for either convention. These identities follow because no recurrence has yet been used. The first repeated injection can occur at index 16, where $w_{16}$ contains $x_0$ and the small sigma of $x_1$.

## Q4. Relabeling rounds and states

**Proposition 13 (the proposed slide fails).** Write $P(s)=(h,a,b,c,d,e,f,g)$ and $T_m$ for one update with effective word $m=K_t+w_t$. For a zero state $T_m(0)=(m,0,0,0,m,0,0,0)$. For $m\ne0$, $P T_m(0)$ has its nonzeros in the second and sixth positions, whereas $T_{m'}P(0)$ always has zeros there, whatever the new word. This disproves even the one-step conjugacy allowing arbitrary adjustment of the effective word. Already $K_0\ne0$. The inverse cyclic shift gives the same obstruction. The actual copy operation consists of two four-word registers, each with a freshly computed head.

There is a round-*index* identity. Two sequences of updates starting at the same state agree if their successive effective words agree. For a one-index offset this is achieved formally by $w'_{t+1}=w_t+K_t-K_{t+1}$, with no state relabeling. This follows by substitution. It puts constraints on the two schedules. For example the first two PAD effective words are $K_0+2^{31}$ and $K_1$, which differ. Hence reindexing arbitrary word streams does not induce the proposed transport for the fixed two-stage function. The check also tests the natural cyclic relabeling directly at $x=0$. With $C$ and PAD fixed, shifting $s$ cyclically fails to give the cyclically shifted output at every $1\le R\le64$. A shift of the eight free words fixes this test input.

**Proposition 14 (scope of an unrestricted block map).** Nontrivial relations of the displayed form in Q4 *exist* for the given fixed state and every $R$ if $g$ can be any map of the free block half. This assertion holds for every function $f$ on a finite binary vector space of dimension at least two with that same space as codomain. If $f$ has a collision, swap those two inputs to get a nonidentity permutation $g$ with $f=f\circ g$. If $f$ is injective it is bijective. Choose any nonidentity invertible linear $L$ and put $g=f^{-1}L^{-1}f$. Then $f=L f g$ and $g$ is nonidentity. Take $L'=I$ and extend $g$ to blocks with half $C$ by preserving that half. This is an existence proof with no efficiency or simplicity guarantee.

For specified distinct states $s,s'=L's$ and fixed $L$, an unrestricted $g$ exists exactly when $\operatorname{im} F_R(s,\cdot)\subseteq\operatorname{im}(L F_R(s',\cdot))$. Necessity is immediate, and sufficiency follows by choosing one preimage for each required value. If $g$ must be bijective, the corresponding fiber sizes must match, by the same argument on each fiber. In particular, for any pair of fixed nonzero public states and $8\le R\le16$ there is an explicit transport with $L=I$. Write $M_s(x)=H_R(s,x\Vert C)$ and take $g=M_{s'}^{-1}M_s$ using Lemma 10. The two PAD computations now have the very same input. An invertible $L'$ taking $s$ to $s'$ exists by extending each vector to a basis. This construction is specific to the chosen pair. A simultaneous identity for all states with one simple prescribed $g$ is a stronger condition. Failure of the cyclic slide proves no general nonexistence assertion about such maps.

## Q5. Entry geometry and full dependence

**Theorem 15 (two different dependency geometries).** Dependence means there exist two inputs differing only in the designated input word (or bit) that give different designated outputs. For the raw first-stage state, coordinate $i$ is the head of its own four-word register delayed by $k=i\bmod4$ rounds. Its exact word-dependence condition on these constants is

$$
0\le j\le7,\qquad j\le R-1-k,\qquad 1\le R\le64.
$$

Indeed the copies give the delay, and a head at time $R-k$ cannot depend on an input first read later. When $R-k\le0$ the word is still from the initial state. Once the schedule expands, all eight inputs have already been read. These facts prove the exclusion direction. For the converse, `register_checks` flips the least significant bit of each input word at 16 specified bases and ORs the observed word changes at each round count. The resulting Boolean matrix equals the displayed predicate entry by entry for all 64 counts. This is a witness for every allowed pair. In particular the first raw state with all 64 word dependencies occurs at **11**. At $R=1$ the new $e$ already depends on $x_0$ although $i=4$ would forbid it in the proposed triangle.

For $F_R$ itself, $j\ge R$ is always excluded. Of the remaining word pairs the only absences are $(j,i)=(0,2),(0,3),(0,6),(0,7)$ at $R=1$ and $(1,3),(1,7)$ at $R=2$. This follows from the copies and translations in Theorem 3 for the exclusions, and from the individual bit-flip witnesses in `dependency_table` for all positive entries. For $R\ge8$ all 64 word pairs occur. Even for $i=1,R=1$, output $b$ is a translation of $x_0$, contradicting the proposed single-register triangle for the composite.

The first $R$ with every output bit depending on every input bit is **exactly 8**. Before eight, $x_7$ is unread. At eight, flip each of the 256 input bits at the 48 fixed bases in the check. For every input bit the bitwise OR of the resulting output differences is all ones. This is an upper-bound certificate that covers each ordered bit pair individually. The same assertion is checked separately through $R=64$. The Q1 constants preclude complete mixing at $R=1$, but affinity alone cannot preclude complete dependence. The parity of all inputs is affine.

## Q6. Planted defects and measured tables

**Theorem 16 (three controls).** The `rot` control uses rotation distances 7 and 7 in the first small sigma, leaving just $x\mathbin{\gg}3$. Its low three input bits are in the kernel. In the real first small sigma the unit input at bit zero gives two distinct nonzero rotated bits. At $w_{16}$, with other words fixed, its toggle therefore always changes the real word and never changes the rotation control word. The `choice` control uses $f$ in place of Ch. This is affine with perfect correlation to $f$ and deterministic unit output difference on a unit $f$ toggle. The real selector has magnitude $1/2$ for that mask and passes the toggle with probability $1/2$ under independent fair bits. The first update already uses this gate. The `xor` control combines the four expanded schedule terms with XOR, making the full schedule binary-linear in the full block by induction and affine on the fixed-half slice. Neither schedule control can change $F_R$ before $R=17$, because the initial 16 words are identical. At 17 all three controls produce output differences from the reference on the test cube.

To isolate affinity, correlation and differential probability *at first use*, set $x_0=u,\ x_1=128v$ with $u,v$ bits and other free words zero. Observe bit 1 of $w_{16}$. In the real schedule, bit zero of the first small sigma is $v$. Adding the constant from the fixed half and the two variable summands makes the carry into bit 1 equal to $uv$ plus an affine function of $u,v$ (the carry is a majority of $u,v$ and a fixed bit). Higher summand bits contribute only affine terms here. The rotation control gives zero at bit zero of that sigma, removing the mixed term. The XOR control has no carries. On two variables, a nonzero mixed term gives Walsh magnitude $1/2$ for every mask and a balanced derivative along $u$, by the two-variable truth table. With no mixed term, one mask is perfect and that derivative is constant. These predictions prove the following plane results. The last column uses a separate toggle of bit zero of $x_1$ and observes the whole $w_{16}$.

| Variant | Mixed coefficient | Best absolute correlation on plane | Most probable derivative bit along u | Invisible toggle |
|---|---:|---:|---:|---|
| real | 1 | 1/2 | 1/2 | no |
| rot | 0 | 1 | 1 | yes |
| choice | 1 | 1/2 | 1/2 | no |
| xor | 0 | 1 | 1 | no |

### Real function, full-width inputs

The first two numeric columns give the exact Q1 counts. The last two count word and bit dependencies with a witnessed change. The word counts are exact by Theorem 15. The bit counts below full coverage are lower bounds, apart from counts that already cover all bits of all words read. Positive bit counts always represent individually established dependencies.

| R | Constant bits | Affine bits | Word pairs | Bit pairs witnessed |
|---:|---:|---:|---:|---:|
| 1 | 128 | 136 | 4 | 2,095 |
| 2 | 0 | 6 | 14 | 10,462 |
| 3 | 0 | 0 | 24 | 22,453 |
| 4 | 0 | 0 | 32 | 32,521 |
| 5 | 0 | 0 | 40 | 40,960 |
| 6 | 0 | 0 | 48 | 49,152 |
| 7 | 0 | 0 | 56 | 57,344 |
| 8–64, each | 0 | 0 | 64 | 65,536 |

The same full-width four-input and constancy tests give the following counts of surviving candidates in the planted variants. Zero certifies exclusion of all candidates. Positive entries count survivors of the specified test.

| R | Rotation (constant, affine) | Choice (constant, affine) | XOR (constant, affine) |
|---:|---:|---:|---:|
| 1 | 128, 136 | 128, 132 | 128, 136 |
| 2 | 0, 6 | 0, 5 | 0, 6 |
| 3–17, each | 0, 0 | 0, 0 | 0, 0 |

### Exact restricted-cube measurements

The cube uses $x_0=0,\ldots,255$, $x_1=1$, and all other free words zero. For each variant the script measures three quantities.

- **Affinity.** Count the coordinate directions of this eight-bit cube along which the derivative of output $a_0$ (bit zero of the output word $a$) is constant. A bit on this cube is affine iff all eight derivatives are constant, by adding coordinate vectors one at a time.
- **Linear correlation.** Take the maximum absolute Walsh sum for that output bit over all 256 input masks on the cube, including zero. Divide by 256 for correlation.
- **Characteristic probability.** For the unit difference at bit zero of $x_0$, record both fresh heads at every round in each stage, the full intermediate state after the first feedforward, and all final words. These specify the boundary differences because the other six words copy and the initial state is fixed. Count the largest number of cube inputs giving one recorded difference sequence. Divide by 256 for its probability on the cube.

Through 16 the two schedule controls have exactly the real column. All four variants at all displayed counts have characteristic peak **2/256**, the minimum possible peak on this paired cube. The constant-direction count is **zero** throughout except for **two** for the choice control at $R=1$. The remaining measured quantity is reported in full. These exact cube values give no estimate of the maximum correlation or characteristic probability under uniform 256-bit input.

| R | Real Walsh sum | Rotation control | Choice control | XOR control |
|---:|---:|---:|---:|---:|
| 1 | 122 | 122 | 48 | 122 |
| 2 | 42 | 42 | 46 | 42 |
| 3 | 50 | 50 | 48 | 50 |
| 4 | 48 | 48 | 56 | 48 |
| 5 | 42 | 42 | 56 | 42 |
| 6 | 48 | 48 | 58 | 48 |
| 7 | 44 | 44 | 48 | 44 |
| 8 | 46 | 46 | 40 | 46 |
| 9 | 42 | 42 | 42 | 42 |
| 10 | 48 | 48 | 54 | 48 |
| 11 | 52 | 52 | 44 | 52 |
| 12 | 50 | 50 | 50 | 50 |
| 13 | 46 | 46 | 44 | 46 |
| 14 | 52 | 52 | 52 | 52 |
| 15 | 52 | 52 | 42 | 52 |
| 16 | 52 | 52 | 46 | 52 |
| 17 | 48 | 50 | 44 | 58 |

### Reproduction

Run from the repository root with the supplied Python and NumPy. The script fixes each random seed, checks the planted identities, and prints the tables. Run with assertions enabled.

```sh
/home/sdancer/neo/.venv/bin/python -B checks.py
```
