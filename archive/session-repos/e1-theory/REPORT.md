# Two compressions from a common state

All block, byte, word and round indices start at zero. Differences of states are first evaluation minus second evaluation, wordwise modulo $2^{32}$. A bit weight counts ones in an XOR mask. The two operations play different roles.

## 0. The nonce input

**Lemma 1 (length and block location).** Let $A$ be the encoded aggregate key length, either 32 or 0. Let $u$ be 1 when a message is present and 0 otherwise, $M$ its byte length (set to zero when absent), and $E$ the extra input length. The payload length, including the index byte, is

    L = 73 + A + u(8 + M) + E.

For the requested 32-byte aggregate key this gives $105+E$ when the message is absent and $113+M+E$ when present. The total byte count before padding is $64+L$.

*Proof.* Lines 365–384 use 32 bytes for rand, 34 for the length and value of pk, and $1+A$ for the length and value of aggpk. The message field takes one presence byte in both cases, plus eight length bytes and the message itself when present. Absent and present-but-empty have distinct encodings. Four bytes encode $E$, followed by $E$ data bytes and one index byte. The tag definition on line 247 prepends two copies of a 32-byte tag digest. Summing proves the formula. All lengths here refer to encodable inputs within the specified hash length limit. ∎

**Lemma 2 (all residues and common blocks).** Write $L=64q+r$. The table gives the differing block $j$ relative to the payload, the byte position $p$ in it, and the padding location. For the actual tagged input the differing block index is $j+1$.

| $r$ | $j$ | $p$ | Padding |
|---|---:|---:|---|
| 0 | $q-1$ | 63 | Entire padding in next block |
| 1 through 55 | $q$ | $r-1$ | Marker at $r$, length in same block |
| 56 through 63 | $q$ | $r-1$ | Marker at $r$, length in next block |

*Proof.* Divide $L-1$ by 64. Padding appends 0x80, the minimum number of zeros, then the eight-byte big-endian encoding of $8(64+L)$ at positions 56–63 of the final block. Thus the tag block and payload blocks 0 through $j-1$ have identical contents and give identical incoming states by induction. Any block after $j$ also has identical contents, but its incoming states need not coincide. In the split-padding cases the two full digests involve another compression after the differing block. Equality of the incoming states at the differing block is exact. Uniformity of their common value is a separate modeling assumption. ∎

**Lemma 3 (word ownership).** The following intersection rule gives all sixteen word masks, including partially free words, for every choice of lengths. Use half-open byte intervals in payload coordinates. Put $H=67+A$ (start of the message presence flag), $D=H+1+8u$, $T=D+M$, and $I=L-1=T+4+E$. At fixed presence and lengths the freely assignable common bytes are precisely

    [D,T)       message
    [T+4,I)     extra input.

For word $k$ of the differing block take $J_k=[64j+4k,64j+4k+4)$. Its free bytes are the intersection of $J_k$ with the union above. It is fully free if the intersection has size four, mixed if the size is one through three, and has no free content if it is empty. Convert each free byte at absolute position $v$ to word mask `0xff << (8*(3-v%4))` and take the bitwise union. The inter-evaluation XOR mask is always zero except in word $⌊p/4⌋$, where it is `1 << (8*(3-p%4))`.

*Proof.* The serialization puts the message length, when present, at $[H+1,D)$, and the extra length at $[T,T+4)$. These bytes follow from the chosen lengths. The presence flag follows from the choice to supply a message. Earlier key material and its length fields are supplied separately. Position $I$ is exactly 0 in the first evaluation and 1 in the second. All subsequent bytes are determined by padding. Changing lengths can move field boundaries, change encoded lengths and padding, and change the common prefix state. At fixed lengths every assignment on the two data intervals extends to a legal pair, and both evaluations receive the same assignment. Thus counting an entire mixed word as freely assignable, or treating common free bytes as selectable *differences*, would overstate control. ∎

## 1. Expanded schedule weights

**Lemma 4 (two meanings of expanded offset).** Write $W$ for the expansion in the reference module. For specified base $B$ the exact offset is $W(B)\oplus W(B\oplus D)$, computed by two modular expansions. A map of $D$ alone is obtained by replacing the three word additions per recurrence by XOR. Denote this binary linear map by $G$. Its image is a code of length 2048 and dimension equal to the number of allowed input bits.

*Proof.* Rotations and logical shifts are binary linear, and the first 512 output bits reproduce the input. For the distinction, take $D_0=1$ and every other difference zero. With base zero, word 16 changes from 0 to 1. With the single base word $B_9=1$, it changes from 1 to 2. The exact XOR offsets are 1 and 3. One base-independent bound also holds for the actual schedule. Its weight is at least four for distinct input blocks because each of the four disjoint 16-word windows determines the original block. Run the recurrence backwards by subtracting the three known contributions to recover the oldest word. ∎

**Lemma 5 (index-byte weights, exact for $G$).** In row $k$ the first four entries give the weights for $p=4k,4k+1,4k+2,4k+3$. Each position admits exactly one nonzero index mask. The last column minimizes over all 32 single-bit masks in that word.

| Word | $4k$ | $4k+1$ | $4k+2$ | $4k+3$ | Best single bit |
|---:|---:|---:|---:|---:|---:|
|0|516|480|495|518|467|
|1|635|647|660|627|610|
|2|617|633|645|612|596|
|3|600|616|627|590|579|
|4|584|600|609|572|563|
|5|570|586|594|557|547|
|6|551|570|577|541|535|
|7|544|552|559|527|521|
|8|527|534|543|514|504|
|9|560|534|559|568|532|
|10|542|518|544|553|516|
|11|532|499|526|541|499|
|12|512|486|512|526|486|
|13|499|471|494|506|471|
|14|551|516|533|551|498|
|15|530|499|511|532|484|

*Proof by enumeration.* Expand each of the 512 unit inputs under $G$ and sum the popcounts of its 64 words. Big-endian byte order selects bit indices 24, 16, 8, 0, in that order. The table minimum over the 64 index masks is 471 at $p=53$. The full 512-column enumeration and the extraction of these four entries per word are in `schedule_weight.py`. The input restriction for the separate 32-byte layout is words 0–7. Its marker and length in words 8–15 give zero input difference there. ∎

**Lemma 6 (certified distance intervals for $G$).** Minima throughout exclude the zero input. For words 0–7 free the distance lies in **[24, 342]**. For words 0–15 free it lies in **[16, 342]**. With exactly one nonzero word of arbitrary bit pattern it lies in **[205, 467]** for unrestricted word position, or **[210, 467]** for positions 0–7. The following are per-position bounds, distinct from the exact single-*bit* minima.

| Word | Disjoint information sets | Lower | Upper |
|---:|---:|---:|---:|
|0|43|215|467|
|1|48|240|610|
|2|48|240|596|
|3|46|230|579|
|4|46|230|563|
|5|44|220|547|
|6|43|215|535|
|7|42|210|521|
|8|41|205|504|
|9|45|225|532|
|10|44|220|516|
|11|43|215|499|
|12|43|215|486|
|13|41|205|471|
|14|44|220|498|
|15|43|215|484|

*Proof and certificate.* Restrict the generator to the allowed input bits. An information set is a set of output coordinates on which projection is invertible. Greedily select a row basis of the generator matrix (rows indexed by output bits), remove its coordinates, and repeat on the remaining rows until rank is deficient. For each selected basis solve the binary system for its unit assignments. XOR combinations of up to $t$ such solutions enumerate **all** nonzero words whose projection there has weight at most $t$. If the lightest word found over all these searches has weight $U$, any missed nonzero word weighs at least $s(t+1)$ for $s$ disjoint sets. Thus $\min(U,s(t+1))$ is a rigorous lower bound and the witness gives an upper bound.

The half and full layouts give $s=6,4$ respectively with $t=3$. The half-layout witness of weight 342 also belongs to the full layout. The 32-dimensional single-word searches use $t=4$. Taking minima over the allowed positions gives the bounds for the two unions of single-word codes. The program prints the nonzero input words of each witness and re-expands it. Optimality within these intervals is open in this calculation. ∎

Run `schedule_weight.py` for the tables. With `--mask HEX` it prints all 64 words of $G(D)$. Adding `--base HEX` prints the exact modular-schedule XOR difference and weight. Each hexadecimal argument encodes 64 bytes in message order.

## 2. Probability of a modular output difference

**Lemma 7 (cancellation, uniform marginals and exact path sum).** Fix both base blocks and both actual modular schedules. Write $X_t,X'_t$ for the working states after $t$ rounds and $D_t=X_t-X'_t$. Then $D_0=0$ and the output difference is $D_R$. For paths $\pi=(0,d_1,\ldots,d_{R-1},\Delta)$, let $N_t(\pi)$ count initial states satisfying its first $t$ steps, with $N_0=2^{256}$. Exactly

$$
p_\Delta=2^{-256}\sum_\pi N_R(\pi)
=\sum_{\pi:N_R>0}\prod_{t=1}^{R}\frac{N_t(\pi)}{N_{t-1}(\pi)} .
$$

Either working state separately is uniform at every step.

*Proof.* The same feedforward addend cancels in each word. Each initial state follows exactly one path. Partition by path, then telescope the conditional count ratios. They depend in general on the entire prefix of the path. To invert one round with known round word, recover old $a,b,c,e,f,g$ from the six shifted words. Compute $t_2$ and recover $t_1=a_{\rm new}-t_2$, then $d=e_{\rm new}-t_1$ and $h=t_1-\Sigma_1(e)-{\rm Ch}(e,f,g)-K_t-w_t$. Thus each fixed-block working-state update permutes the state space and preserves its uniform law. ∎

**Lemma 8 (the first two rounds).** Set $d=w_0-w'_0$, $v=w_1-w'_1$. In word order $a,b,c,d_{\rm state},e,f,g,h$, the exact offsets are

$$
D_1=(d,0,0,0,d,0,0,0),\qquad
D_2=(v+U+V,d,0,0,v+U,d,0,0).
$$

Here $U$ is the change in $\Sigma_1(e)+{\rm Ch}(e,f,g)$ and $V$ the change in $\Sigma_0(a)+{\rm Maj}(a,b,c)$ at the **start of round two**, using first-minus-second subtraction. If $d=0$ the two changes vanish. If $d\ne0$, exactly the six shifted words of $D_2$ are deterministic.

*Proof.* Round one's selectors receive identical inputs. Only the round word changes $t_1$, by $d$, and $t_2$ is identical. At round two, $h$ and $d_{\rm state}$ still agree across evaluations, giving the displayed expression by subtraction. For nonconstancy, hold $e$ fixed in the first trajectory. In the second it is $e-d$. Choose a bit $k$ where these differ, set $g=0$, and vary $f$ between 0 and $2^k$. The change in the selector difference is $\pm2^k\ne0$ modulo $2^{32}$. Hold the entire majority triple fixed. Both new words vary, and all these choices occur by Lemma 7. ∎

For a fixed base, $d$ is known. Changing 0 to 1 gives $-1$, and changing 1 to 0 gives $+1$ with the same XOR mask. For the specified oriented index pair the differing word's signed offset is always the negative of its one-bit mask. The word additions in either execution can carry.

**Lemma 9 (one addition with XOR masks).** For independent uniform $n$-bit words $x,y$, fix input masks $\alpha,\beta$ and a target output mask $\gamma$ on addition modulo $2^n$. Index bits from least significant. Put $u_i=\alpha_i\oplus\beta_i\oplus\gamma_i$. Require $u_0=0$. For $0\le i<n-1$ with $\alpha_i=\beta_i=u_i$, require $u_{i+1}=\alpha_i$. A failed requirement gives probability zero. Otherwise the probability is $2^{-k}$, where $k$ counts the remaining positions among $0,\ldots,n-2$ (the three bits there are not all equal).

*Proof.* The sum bit forces the carry XOR to be $u_i$. Carry-out is majority of the two operand bits and carry-in. Complementing all three complements the majority, and changing none leaves it fixed. In every other case the carry-out difference is affine in the current operand bits with coefficients $\beta_i\oplus u_i$ and $\alpha_i\oplus u_i$, at least one of which is 1. Even conditional on both prior carries these operand bits are independent fair bits, so the required next carry XOR has probability $1/2$. The top carry is discarded. Multiplying these conditional probabilities proves the rule. `checks.py` counts every operand pair for every input-mask pair and compares the entire output histogram at widths 4, 5, 6 and 7. ∎

**Lemma 10 (selector costs).** Prescribe XOR input masks $A,B,C$ on an independent uniform input triple and output mask $H$. For choose, put $T=A\mathbin{\lor}(B\oplus C)$. Outside $T$, $H$ must agree with $C$. For majority, put $T=(A\oplus B)\mathbin{\lor}(A\oplus C)$. Outside $T$, $H$ must agree with $A$. In either case the feasible isolated-gate cost $-\log_2 P$ is exactly $\mathrm{wt}(T)$. The cost for an infeasible mask is infinite.

*Proof.* The bit functions are $z\oplus x(y\oplus z)$ and $xy\oplus xz\oplus yz$ over the binary field. Their derivatives are affine. The first has variable part $(B\oplus C)x\oplus A(y\oplus z)$ and the second has variable part $(B\oplus C)x\oplus(A\oplus C)y\oplus(A\oplus B)z$. A nonconstant affine bit on uniform inputs is fair. The constant cases give the stated forced values. Distinct bit positions are independent under this local input law. On a round with only the first selector inputs changed, the costs for prescribed feasible XOR transitions are therefore the popcounts of those first-input masks. At the first round both costs are zero. ∎

**Lemma 11 (selector costs in the modular convention).** For a gate $F$ and three fixed additive displacements $a,b,c$, the isolated cost for output displacement $h$ equals $3n-\log_2 N$. The following four-carry recurrence computes $N$ exactly, with zero count giving infinite cost.

*Proof.* Start with count 1 on four zero carries. At bit $i$, enumerate the eight choices of primed input bits $x,y,z$. Add $a_i,b_i,c_i$ and the three incoming carries to the respective bits. Call the low bits of these sums $X,Y,Z$. Keep a choice precisely when $F(X,Y,Z)$ agrees with the low bit of $F(x,y,z)+h_i+$ the fourth carry. Transfer its count to the four outgoing carries of these sums. Sum all terminal counts, since the modular convention discards final carries. This counts every primed triple giving the prescribed difference once among $2^{3n}$ triples. The program verifies all offset triples and targets against direct enumeration at width three. At round two the input modular displacements are fixed, and the two triples are independent by Lemma 7, so the joint selector event has the product of these two local probabilities. Conditioning further on an earlier path generally changes the operand law. ∎

**Lemma 12 (rigorous path bound for any $R$, including $R\ge3$).** Refine the paths in Lemma 7 by recording the XOR input and output masks of both selectors, the internal addition $h+{\rm Ch}(e,f,g)$ (group $t_1$ with this addition first), and $d_{\rm state}+t_1$ at each round. For a path $\pi$ let $c_t,m_t$ be its two costs from Lemma 10 and $k_t,\ell_t$ its two costs from Lemma 9. Define

$$
K(\pi)=\max_{0\le t<R}\max\{c_t+m_t,\ k_t,\ \ell_t\}.
$$

For any enumeration $\mathcal P_\Delta$ containing all such attainable paths ending at $\Delta$, a rigorous lower bound is

$$
-\log_2 p_\Delta \ \ge\
-\log_2\min\left(1,\ \sum_{\pi\in\mathcal P_\Delta} 2^{-K(\pi)}\right).
$$

*Proof.* Evaluate a fixed path's gate constraints on the **unconditioned** first trajectory, imposing the recorded masks as constants. Actual membership in the path implies these constraints. By Lemma 7 the two disjoint selector triples are independent and uniform, so the joint constraint at one time has probability $2^{-(c_t+m_t)}$. Choose outputs a uniform word, independent of $h$. Also $t_1$ is uniform by its independent summand $h$ and is independent of $d_{\rm state}$. Each selected addition separately has the operand law in Lemma 9. Taking the strongest of these upper bounds on path mass requires no independence across gates or times. Sum over the refined paths and cap at one. Infeasible gate labels contribute zero. ∎

**Lemma 13 (a positive bound after the first injection).** Suppose the first differing round word has index $j$ and signed displacement $d\ne0$. At word width $n$ let

$$
\lambda_n(d)=2^{-n}\sum_x 2^{-\mathrm{wt}(x\oplus(x-d))},
$$

where the subtraction is modulo $2^n$. For $R=j+2,j+3,j+4,j+5$ within the round range, **every** prescribed output difference has $p_\Delta\le\lambda_n(d)^2\le1/4$. For the index byte put $s=8(3-(p\bmod4))$ and $b=n-s$. Then $\lambda_n(-2^s)=(1+2\cdot4^{-b})/3$. This gives the explicit lower bound $2\log_2(3/(1+2\cdot4^{-b}))$ bits in those rounds.

*Proof.* Up to round $j$ the inputs were common. The proof of Lemma 8 applies starting there, with a uniform state by Lemma 7. In the round after injection, fix $e$ and $g$ in the choose triple. Vary $f$ at the positions where $e$ and $e-d$ differ. At each such bit $i$ the choose-output **modular** difference gains a signed coefficient $\pm 2^i$ times the freely chosen bit, plus a fixed term. The signed subset sums are distinct modulo $2^n$ because at the least differing position $i$ the sums already differ modulo $2^{i+1}$. The rotation term is fixed. Thus any value of $U$ has conditional probability at most $2^{-\mathrm{wt}(e\oplus(e-d))}$. For majority, fix $a,b$ and vary $c$. At a changed bit of $a$ the signed majority difference equals $\pm 2^i$ times the indicator that $b_i\ne c_i$. These independent indicators give the same bound for $V$. Average over the selector words. The two triples are independent and specifying both new words fixes both $U$ and $V$, giving the squared bound. Those two words are copied into successive register positions for three more rounds. Specifying the full output still specifies their differences. A nonzero $d$ changes at least one bit, hence $\lambda_n(d)\le1/2$.

For a flip displacement of magnitude $2^s$, let $H$ count the bits changed by adding or subtracting $2^s$ from a uniform word. The carry or borrow stops with $\Pr(H=i)=2^{-i}$ for $1\le i<b$ and is truncated with $\Pr(H=b)=2^{1-b}$. Summing $2^{-i}\Pr(H=i)$ gives the formula. This argument uses only the first two active rounds and the register copies. ∎

**Lemma 14 (thresholds and limitations).** For attainable targets, neither the general bound in Lemma 12 nor the index-byte bound in Lemma 13 exceeds 128 or 256 in its range. The uniform numerical bound available without path information is zero bits. In particular, there is no general inference that three or more rounds already give positive cost. A strict bound above 256 is impossible for any attainable target, even with exact state counting.

*Proof.* An attainable path has each selector cost at most 32 and each addition cost at most 31, hence $K(\pi)\le64$. Its term alone makes the logarithmic bound at most 64. The index-byte expression in Lemma 13 is less than $2\log_2 3$. For an example with distinct blocks, put the only changed bit in word 15. Through 15 rounds the two working states coincide, and at round 16 the first injection gives the deterministic vector of Lemma 8 with the displacement in word 15. In both regimes an attainable target has probability one. More generally, every positive probability is an integer multiple of $2^{-256}$. An impossible target has infinite cost and says nothing about the likeliest difference. No first round with an actual 128-bit guarantee for general later-round pairs is established here. ∎

**Heuristic boundary.** Multiplying isolated gate probabilities through successive rounds would assume the necessary operand laws survive conditioning on earlier labels. Uniformity of each unconditioned working state does not supply that assumption. Even exact probabilities for single paths must be summed over every path with the requested endpoint. Neither a schedule weight nor a sum of local costs gives the requested threshold for a modular output difference.

## 3. The independent-function comparison

**Lemma 15 (the assumption is computational).** Define $F_S(B)={\rm compress}(S,B,R)$. The one-block keyed-compression PRF assumption, for a specified resource and query budget, bounds the distinguishing advantage between access to $F_S$ with one uniform secret $S$ and access to a uniformly random function from 512 to 256 bits. Distinct, publicly related queries are allowed. Only the ideal oracle assigns exactly independent uniform values to distinct blocks and reuses a value on repeat queries.

*Proof.* In the ideal experiment expose an independent uniform table entry on each new query. In the real experiment even a fixed pair of outputs is a deterministic function of one 256-bit seed and has support of size at most $2^{256}$ among $2^{512}$ ordered pairs. Literal independence and uniformity of the pair are therefore impossible. The assumption concerns efficient tests of the two experiments. A MAC can retain unforgeability while failing the PRF test. Appending a public constant bit to every tag preserves the difficulty of producing a valid tag for a fresh message while giving an immediate test against uniform strings of the new tag length. ∎

**Lemma 16 (two block-difference families).** Let $e_p$ be the 64-byte string with byte 0x01 at position $p$ and zeros elsewhere. Let $K_0$ be a normalized 64-byte key block. The two families have the following invariants.

| Family of block pairs | XOR | Differing bytes | Differing bits per changed byte | Total bit weight |
|---|---|---:|---:|---:|
| Nonce index at $p$, index 0 then 1 | $e_p$ | 1, at $p$ | 1, least significant | 1 |
| Inner/outer masks on $K_0$ | 64 copies of 0x6a | 64, at 0 through 63 | 4, bits 1, 3, 5, 6 from the least significant end | 256 |

*Proof.* Lemma 3 gives the first row. In the second family the two inputs are $K_0\oplus{\tt 36}^{[64]}$ and $K_0\oplus{\tt 5c}^{[64]}$, with bracketed exponents denoting repeated hex bytes. The key cancels from their XOR and 0x6a is binary 01101010. This proves the comparison of public block masks. The inner/outer construction applies the key blocks from a public initial state and later processes different strings. The nonce pair shares the state preceding its differing block. The block-mask identity alone implies no equivalence of the two keyed constructions. ∎

**Lemma 17 (two-query reduction).** For distinct queried blocks in the uniform-secret-state game, suppose an efficient predictor commits to a wordwise modular difference before seeing the second fresh answer, with real success probability $p$. It may use the first answer. Both queries are fresh at the time they are made, and public side information is independent of the hidden state. There is a two-query distinguisher with advantage at least $p-2^{-256}$.

*Proof.* Query the two blocks, respect the predictor's information order, and accept precisely when the difference equals its prediction. In the real game the acceptance probability is $p$. In the ideal game, conditional on the first answer, the query choices, and predictor coins, the second answer is fresh and uniform. Exactly one second answer passes. The signed acceptance gap is $p-2^{-256}$ and its absolute value is the usual distinguishing advantage. An excess larger than the claimed PRF advantage bound contradicts that bound. ∎

The reduction applies to the index pair as **one-block queries with a uniform secret state and raw 256-bit compression outputs**. To transfer a prediction about line 384 itself one must account for the actual distribution of the incoming state given the public inputs, any common trailing padding block (Lemma 2), and the conversion of the final digest to an integer modulo the group order. Line 385 also rejects zero scalars. A prediction about the two resulting scalars does not by itself give the raw-output predictor in Lemma 17.

## Reproducing the counts

Run both scripts from the repository root.

~~~sh
/home/sdancer/neo/.venv/bin/python schedule_weight.py
/home/sdancer/neo/.venv/bin/python checks.py
~~~

The small-width model reduces rotation counts modulo the word width, keeps logical shifts as written and uses the low bits of the round constants. The default checks include a literal width-four histogram with one entry per original state ($2^{32}$ entries in batches) for first words 0 versus 1 and equal second words. An independent calculation partitions the permuted first-round state by the two selector triples and counts all states for **every** first-word modular displacement. A change of the second-word displacement translates both new output words by the same known amount.

At width three, exhaustive window enumeration uses $8^4$ disjoint classes, one for each assignment to the four words read by a schedule update, with exactly $8^{12}$ completions each. This covers all $2^{48}$ blocks. In both versions of the update the oldest word is recovered by subtracting or XORing the other three contributions. Therefore every 16-word window ranges over the same full space, and the local verification applies at each shift. For an initial bit-0 flip in word 0 the exact word-16 XOR histogram over the full block space has masses $1/2,1/4,1/4$ at 1, 3, 7 respectively. The default checks also expand individual width-three schedules in two boundary shards. The optional `--literal blocks` and `--literal states` modes visit individual inputs and accept half-open `--start` and `--stop` indices. The full width-three result above uses exact class multiplicities, without a literal scan of $2^{48}$ schedules.

The selector truth tables, addition histograms, layout checks across all 64 residues and small-code distance checks are separate from the 32-bit schedule calculation. The proofs establish the range of validity of the finite-width identities.
