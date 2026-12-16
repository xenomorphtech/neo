# Two tagged iterations with an XOR mask

## Findings

The exact fresh-output claim fails even with hidden, uniformly random compression and two distinct queries. In a simple case their outputs agree with probability
$1-(1-2^{-256})^3$. A random function on the tuples would give $2^{-256}$.
Even independence from the secret can fail for particular public tag values.
Theorem 6 gives a bounded-query replacement for a hidden primitive. The bound counts **blocks**, allows adaptive messages and handles a completed message that is a prefix of another padded computation. Section 4 uses this theorem to analyze structure. Proposition 8 explains what changes with public evaluation.

## 1. Encoding and trace (Q1)

Let $n=256, N=2^n$, let $I$ be the IV, and call $(s,b)$ the address of a read of $C(s,b)$. Set $z_i=\mathrm{SHA}(T_i)$ and $G_i=z_i\|z_i$. Here SHA just denotes the untagged iteration in the question. Distinct strings need not give distinct digests.

Use byte strings, zero-based positions from the left, most significant bit first, and unsigned big-endian 64-bit bit lengths $L(v)$. Write $80$ for the single hexadecimal byte and $0^j$ for **j zero bytes** in byte formulas. Encode a payload of $u$ bytes by appending
$$
  80\|0^{(55-u)\bmod 64}\|L(8(u+\lambda)).
$$
The literal $G_i\|\mathrm{pad}(x)$ uses $\lambda=0$. Padding the entire tagged message uses $\lambda=64$. The residue is the same because the tag fills a block. Use one convention throughout and require the length to fit. MD here processes the supplied blocks once, without a second padding pass.

**Lemma 1 (trace).** With precomputed tags, the complete inner chain is
$$
 S_1=C(I,G_1),\quad A(a)=a\|P,\quad P=80\|0^{23}\|L(8(32+\lambda)),\quad
 h=C(S_1,A(a)),\quad t=d\oplus h .
$$
The inner length field is 256 or 768 bits respectively. The complete outer chain starts with
$$
 S_2=C(I,G_2),\qquad W_0=C(S_2,t\|p).
$$
Split $m=M_1\|\cdots\|M_k\|r$ into full blocks and a short remainder. In every row below, perform $W_i=C(W_{i-1},M_i)$ for $1\le i\le k$ in order, then
$$
 y=C(W_k,r\|80\|0^j\|L(v)).
$$
Here the table's $j$ counts zero bytes in the last block. All lengths in the two $v$ columns are decimal bit counts.

| m bytes | full blocks k | r (half-open byte slice of m) | j | v for λ = 0 | v for λ = 64 | outer calls including tag |
|---:|---:|:---|---:|---:|---:|---:|
| 0 | 0 | empty | 55 | 512 | 1024 | 3 |
| 31 | 0 | [0,31) | 24 | 760 | 1272 | 3 |
| 32 | 0 | [0,32) | 23 | 768 | 1280 | 3 |
| 33 | 0 | [0,33) | 22 | 776 | 1288 | 3 |
| 1000 | 15 | [960,1000) | 15 | 8512 | 9024 | 18 |

*Proof.* The first 64 payload bytes of the outer iteration fill one block. The remainder sizes in the table are at most 55, leaving space for the delimiter and eight-byte field. Substitution gives each row. For general messages a remainder of 56 through 63 bytes needs two closing blocks. If tags are computed afresh, for each short tag of length $l_i<32$ also compute $z_i=C(I,U_i)$ with $U_i=T_i\|80\|0^{55-l_i}\|L(8l_i)$. These calls precede the corresponding chain. ∎

The first secret-dependent compression input is **outer block 1** (the second block). Bit $i$ of $d$ enters message bit $i$ there as $d_i\oplus h_i$, at stream offset $512+i$, for $0\le i<256$. In the concatenated compression input $s\|b$ its offset is $256+i$. The incoming state is independent of this injection. The outgoing state is the first that can depend on it. No output-bit dependency or diffusion follows from the format alone.

There is no field dedicated to raw $d$, and a 32-byte value is only half a block. This is a syntactic fact. For example $h=0$ gives $t=d$, and public data could coincidentally contain the same bytes. With public evaluation and known $a$, the XOR mask $h$ is known. Then knowing the masked word $t$ and knowing $d$ are equivalent given $h$. The observation $y$ restricts $t$ to the fiber of the outer map at fixed $p,m$. For a uniform prior on $d$ independent of a fixed public function and fixed inputs, the posterior on $t$ is uniform on this fiber by counting. A fiber can have multiple elements. Neither unique recovery nor absence of information follows. Corollary 7 gives a different conclusion for hidden compression.

## 2. Random compression and conditioning (Q2)

The following hypotheses specify the positive result and its exact local version.

1. **B1.** In the ideal experiment one uniformly random table on state-block pairs is sampled once. Distinct addresses have independent uniform entries. In particular this replaces the permutation constraint of the cipher.
2. **B2.** The observer has only the composed oracle, public parameters and its own coins. It receives no other table-dependent information except the tag setup specified in B3. Use independent observer coins, table and hidden secret, allowing a fixed secret as a degenerate prior. Public input choices use only the observer’s view and coins. The full-tuple game instead allows the observer to choose the secret field too.
3. **B3.** The two repeated-half blocks are distinct fixed constants independent of the table, or are generated by the short-tag calls of Lemma 1, conditioning on distinct public digests. In the latter case the two exposed IV addresses are distinct and neither is a tag-block address. Indeed for lengths 1 through 30 the first half ends in a zero byte and the second in a nonzero length byte. At length 31 the final bytes are hexadecimal 80 and f8. At length zero only the first half contains a nonzero byte.
4. **B4.** The encoding, sizes and length range of Section 1 are fixed. Every query has a complete, unambiguous padded representation. Query and block budgets include all adaptive choices.
5. **B5.** Uniformity of a *new draw* refers to the instant before reading a previously unassigned table address. Replay of a tuple uses its stored value. Freshness of a tuple alone does not ensure freshness of an address. Theorem 6 bounds the cost of dispensing with this local freshness condition.

**Lemma 2 (local uniformity).** Condition on all prior table reads and answers, coins, parameters, the secret, and the current path up to selection of the last address. If this address is unassigned, its answer is uniform. On this fresh event the answer is also uniform independently of the secret given the pre-answer public history.

*Proof.* Lazy sampling assigns an independent uniform word on the first read of each address. The decision to read this address and its freshness are measurable before that draw. Averaging over any compatible internal histories gives the second assertion. Conditioning on freshness can itself change the distribution of the secret. Conditioning on a view already containing this answer gives a point mass for the answer. ∎

For one fixed secret,
$$
 t_i=t_j\iff h_i=h_j,\qquad t_i\oplus t_j=h_i\oplus h_j.
$$
For varying secrets equality is equivalent to $h_i\oplus h_j=d_i\oplus d_j$. A repeated $a$ reuses the same inner read. For distinct fixed $a,a'$, conditional on the tag states being different from the IV, the two inner addresses are distinct, fresh after setup and give equal words with probability $1/N$. Adaptive selection after earlier observations does not generally preserve this conditional law. Equal $t$ and equal $p$ reuse the whole first data transition. Identical continuation then forces equal answers. Different continuations share only their common prefix automatically. Different $p$ means different blocks even for equal masked words.

**Lemma 3 (distinct queries).** Take distinct fixed $a,a'$, the same $d,p$, and empty $m$. Choose public tag blocks different from the empty-message closing block $F$ and with second halves different from $P$. Choose $p$ distinct from $P$, the tag halves, the second half of $F$, and any exposed short-tag block halves. Then
$$
 \Pr[y=y']=1-(1-1/N)^3.
$$

*Proof.* The inner blocks, data blocks and final block belong to disjoint block classes, also disjoint from setup. For the inner and final classes this follows from the different encoded lengths and the tag restrictions. Thus the two inner answers coincide with probability $1/N$. Otherwise the first outer data blocks differ and their answers coincide with probability $1/N$. Otherwise the common last block is read at two different states and its answers coincide with probability $1/N$. Once merged the paths stay merged. Multiply the three conditional nonmerge probabilities. This uses one shared table, including when the tag **states** happen to coincide. ∎

Consequently even a fresh second tuple cannot always have a uniform answer conditional on the first view. Repeating an entire query is an even simpler obstruction.

**Lemma 4 (secret dependence at a public setup).** Even a single answer need not be independent of $d$ for every allowed public setup. Write $u=1/N$. Take
$$
 z_2=80\|0^{23}\|L(8(160+\lambda)),\qquad
 m=G_1\|z_2,\qquad p=P,
$$
and any $z_1$ distinct from $z_2,P$. These constants are allowed under B3, including as a positive-probability conditioning of the short-tag setup. For fixed $a$ put $c=d\oplus a$. Then
$$
 \Pr[y=I\mid d,z_1,z_2]=u+u^3(1-u)(\mathbf 1_{c=I}-u).
$$

*Proof.* The outer payload has 160 bytes. Its two blocks after $t\|p$ including padding are exactly $G_1,G_2$. Denote the random maps for these blocks by $X,Y$, and condition on $s=X(I),v=Y(I)$, two independent uniform states before conditioning. Every possible $t\|P$ belongs to a separate block class from setup and these two maps. Conditional on $s,v$, the word $h$ is uniform. The first outer data result $W$ uses the inner address exactly when $s=v,h=c$. On this event it equals $c$, and otherwise it is fresh. Hence
$$
 \alpha=\Pr[W=I\mid s,v]=u+\mathbf 1_{s=v}u(\mathbf 1_{c=I}-u).
$$
The remaining unassigned entries of $X,Y$ are still independent. Thus
$$
 \Pr[X(W)=I\mid s,v]=u+\alpha(\mathbf 1_{s=I}-u),\qquad
 \Pr[y=I\mid s,v]=u+(\mathbf 1_{v=I}-u)
      [u+\alpha(\mathbf 1_{s=I}-u)].
$$
The centered factors have mean zero, and their product restricted by $\mathbf 1_{s=v}$ has expectation $u^2(1-u)$ by direct summation. Substitution proves the formula. ∎

For any prior giving positive weight to both cases $c=I$ and $c\ne I$, the two different conditional probabilities rule out independence. The exceptional public digest in Lemma 4 has probability $1/N$ before conditioning in the short-tag random-table setup. This is a mathematical obstruction to an exact conditional identity. It gives no assertion about the digests of particular strings under a fixed deterministic compression function.

## 3. Composition with explicit losses (Q4)

Measure advantage by absolute difference of acceptance probabilities. A random function on tuples returns independent uniform words on distinct tuples and replays on repeats. For a fixed hidden $d$, restrict it to that slice. Let $r=q'$ bound the number of tuple queries. Write $l_i=|m_i|$ in bytes and choose a deterministic worst-case bound
$$
 K\ \ge\ 2+\sum_{i=1}^r\left(2+\left\lceil(l_i+9)/64\right\rceil\right).
$$
The leading two calls compute the tag states. Each summand covers an inner answer, an outer data transition and all suffix blocks. For a length cap $M$ one can use $K=2+r(2+\lceil(M+9)/64\rceil)$. Put $e=0$ for fixed blocks or $e=2$ for short-tag derivation. Use $Q=K+e$. Bounds may always be capped at one.

**Lemma 5 (independent prefix labels).** Under B1–B4 the distance in transcript distributions from an ideal tuple oracle, for any adaptive observer, is at most
$$
 D(K,r)=\frac{\binom{K+1}{2}+\binom{r}{2}}{N}.
$$
The distance here is total variation, the supremum of absolute event-probability differences. This bound is conditional on the public setup in B3. It also holds on the fixed-secret slice uniformly in the secret.

*Proof.* First run a symbolic experiment with independent uniform labels for the following objects, reusing labels when an object recurs.

* Give each tag state its own label, and each distinct $a$ a label $H_a$.
* Give each triple $(d,a,p)$ a node for the state just after the first outer data block. Starting at that node, give each nonempty prefix of the sequence of remaining padded blocks its own node, indexed by the triple and the prefix. Use one independent label per node. Return the label at the end.

The final-node index identifies the tuple. Indeed the length field and data determine $m$ for a fixed triple. Distinct tuples therefore have different final-node indices. A label first allocated as an internal state can later be returned and conversely. Since navigation in this experiment uses only indices, even an already allocated label is independent uniform when first *returned*. Equivalently preassign all labels independently and read only terminal labels for the observer. Thus this is exactly an ideal oracle, also when responses determine future messages.

The intended incoming addresses in the real table are
$$
 (I,G_i),\quad (S_1,A(a)),\quad (S_2,(d\oplus H_a)\|p),\quad
 (\text{parent label},\text{next block}),
$$
respectively. The two setup reads if present are already fixed. Consider these events in the symbolic experiment.

1. Two different labels have equal values or a label equals $I$. There are at most $K$ labels. Even with adaptive stopping, draw from a list of $K$ independent words in order of allocation. A union bound including $I$ costs at most $\binom{K+1}{2}/N$.
2. Two different triples with equal $p$ have equal first data blocks. For equal $a$ and distinct $d$ this is impossible. For distinct $a$ the equation is $H_a\oplus H_{a'}=d\oplus d'$. Condition on the entire **symbolic** public transcript and coins, which are independent of the inner labels. Each such pair costs $1/N$, hence at most $\binom{r}{2}/N$ overall. This calculation does not condition on absence of event 1.

Outside these events distinct objects have distinct incoming addresses. The IV is reserved for setup and tags. Different parents have different states. Siblings use distinct blocks by injectivity of $A$, exclusion of event 2, or the definition of a prefix. This argument allows arbitrary repetitions of block **values** at different parents. Couple by filling the real lazy table with the same independent words on new addresses until the first conflict, reusing existing entries on repeated objects. The first conflict requires one of the listed events. After a conflict complete the experiments separately. Any transcript event can differ only if the coupling diverges, giving the bound. ∎

**Theorem 6 (hidden composition).** Suppose a hidden keyed compression family is indistinguishable from a uniform table with advantage at most $\epsilon$ for at most $q$ forward queries and time sufficient for the observer plus the simulation. For fixed distinct public tag blocks, whenever $Q\le q$, the composition is indistinguishable from a uniform tuple function with
$$
 q'=r,\qquad \epsilon'\le \epsilon+D(K,r).
$$
For two short tags derived with the same primitive, compare the real joint setup and oracle to two independent uniform public digests and an independent ideal tuple oracle. The bound is $\epsilon+D(K,r)+1/N$. For a hidden ideal cipher used with XOR feed-forward, replace $\epsilon$ in either bound by $\binom{Q}{2}/N$.

*Proof.* The simulator receives one forward oracle. It computes setup, caches the two tag states and evaluates every query using that oracle for both iterations. It runs the observer once, copying its decision. It uses at most $Q$ calls and linear additional work in the processed blocks at fixed width. With a keyed oracle it gives the real distribution. With a uniform table apply Lemma 5. When deriving the tags, distinct $U_i$ yield independent uniform public digests. Charge their equality probability $1/N$ and apply the conditional lemma otherwise. The triangle inequality proves the PRF statements. This joint bound does not assert that PRF advantage is preserved when conditioning on a rare setup in the keyed experiment.

For a hidden ideal cipher, first replace each independent random permutation $E_b$ by an independent uniform function. On the $(j+1)$-st distinct state for block $b$, sampling with replacement hits an earlier output for that block with probability $j/N$. If this happens, resample uniformly from unused outputs on the permutation side only. Otherwise share the draw. Repeated inputs cost nothing. Summing over all first reads costs at most $\binom{Q}{2}/N$ even with adaptive blocks. XOR with the input state converts the independent function table bijectively into a uniform compression table. Apply the preceding proof. ∎

For example with fixed tags one may take any
$$
 0\le r\le\left\lfloor\frac{q-2}{2+\lceil(M+9)/64\rceil}\right\rfloor
$$
when $q\ge2$. With no bound on processed blocks a tuple count alone does not pay for this simulation. Repeated reads, shared prefixes and repeated masks reduce the actual cost. The state union bound charges even harmless equalities of leaf labels. One could count only conflicting outgoing addresses, including extensions of former leaves. Event 2 for fixed $d$ is already covered by event 1. The cipher term can use the sum of within-block pair counts along the function simulation (in expectation for adaptive counts).

**Corollary 7 (view of a hidden secret).** In the uniform-table setting of Lemma 5, let $V$ be the full observer transcript for a random hidden $d$ under B2. Its joint law with $d$ is within total variation $D(K,r)$ of an independent secret and ideal transcript. For two fixed secrets their transcript laws are within $2D(K,r)$ of each other. If the observer selects one of its queries after the interaction, the joint law of the secret, transcript and selected $t$ is within $D(K,r)$ of the ideal joint law with an additional independent uniform word. Thus the probability of guessing this $t$ from the view is at most $1/N+D(K,r)$.

*Proof.* Apply the coupling separately on each fixed-secret slice and average over the prior. The ideal transcript law on every slice is the same, since equality of tuples there tests only $(a,p,m)$. The second claim follows by the triangle inequality. In the symbolic experiment, even conditional on the secret, transcript and coins, the selected $a$ indexes an independent uniform $H_a$, because no inner label is used to navigate the symbolic tree or returned by index. XOR with the secret preserves uniformity. Until a coupling conflict, the real and symbolic selected masked words agree. This proves the joint bound, and an independent uniform word matches any guess with probability $1/N$. ∎

These bounds average over the transcript. For a history event of real probability $\rho>0$ on which the next tuple is new, the deviation of the probability of any given next-answer event from its fresh uniform prediction is at most $2D(K,r)/\rho$ for a fixed secret. Indeed the joint event and the history alone each change by at most $D$ and the ideal joint probability factors. Rare histories need not give small conditional errors.

**Proposition 8 (interface limitation).** Suppose the observer also has public access to the same compression function, with the ideal tuple function sampled independently of that interface. For a chosen full tuple, equality of the composed response and an independently evaluated path has probability one in the real game and $1/N$ in the ideal game.

*Proof.* Evaluation is deterministic given the table. In the ideal game the response is an independent uniform word. ∎

Thus an ideal cipher with a public cipher interface does not by itself give the requested full-tuple assertion. Proposition 8 assumes the tuple including $d$ is available. It is not a conclusion about a hidden-secret slice with unknown $d$. Even on such a slice, exact independence for every secret cannot hold with public evaluation. For fixed public parameters the response is deterministic given the secret, so independence for a full-support prior would require it to be constant in the secret. For instance in a random table with separated block classes as in Lemma 3, two fixed different secrets at the same $a,p,m$ give different answers with probability $(1-1/N)^2$, by the two remaining nonmerge steps.

## 4. Which structural facts matter (Q3)

### (a) Continuation and (d) length fields

**Lemma 9 (continuation identity).** Let $g(u)$ be the glue bytes appended in Section 1. For a payload $x$ of length $u$, let $x'=x\|g(u)\|w$ be in range. Then $\mathrm{TH}_T(x')$ equals the iteration starting at $\mathrm{TH}_T(x)$ on the blocks of $w\|g(|x'|)$.

*Proof.* The padded sequence for $x'$ begins with the entire padded sequence for $x$, ending on a block boundary. Iteration on concatenated block sequences is successive application of the same transitions. ∎

For $a$ the length after glue is 64 bytes before any continuation. No allowed 32-byte input is that extension. The two outer fields $t,p$ fill a block, so the same identity **does** hold between outer payloads when the free suffix is extended by the old glue and extra bytes. With public transition evaluation this gives an exact relation between outputs. Hidden access in B2 excludes direct evaluation of that continuation from the returned state. The identity is consistent with B1 and explains the need to share prefix nodes in Lemma 5.

For literal reuse of a previously computed state in another path, the second path must reach that state at a block boundary, with a compatible remaining sequence including its final length. Sharing the state and remaining blocks suffices by determinism. Sharing only an output value at the two ends could also arise from a later collision. For a different inner input reuse of the inner **final** state at its end requires a collision of the two inner reads. The second iteration starts from $I$, then $S_2$, and uses the masked word as block data. There is no assignment of $h$ to that incoming state.

The tag adds 512 bits to the full length and shifts no block boundaries. For both conventions, unequal payload lengths within range have different final fields and equal lengths have identical padding. In particular an inner last block and an outer last block cannot agree under the same convention because their payload lengths are 32 and at least 64. Arbitrary interior blocks can still equal padding blocks or tags. A change of length convention changes the final transition input, with no general equality of the answers. These facts use B4. Removing the length range invalidates the argument by distinct encoded lengths. No collision conclusion follows merely from a repeated length field.

### (b) Merging paths and many-way collisions

**Lemma 10 (first collision cost).** In a uniform table, even with adaptively chosen public forward reads, the probability of any collision between outputs of distinct addresses in at most $Q$ reads is at most $\binom{Q}{2}/N$. For fixed $d$, a collision of masked words for distinct $a$, or of outer answers for distinct $(a,p,m)$, implies such a collision among the reads evaluating the paths.

*Proof.* At fresh read number $j$, at most $j-1$ earlier words can match. Sum these conditional probability bounds. For masked words the XOR cancels and the inner addresses are distinct. For equal outer answers in the absence of a compression collision, the last addresses must be identical. Thus their length fields agree and the two computations have the same number of blocks. Induct backwards on the equal preceding states to conclude identical outer data blocks through the whole payload. This gives equal $m,p,t$, hence equal $a$ by the mask argument. ∎

Count all reads, including preparatory work and the evaluation of claimed pairs. Consequently success probability at least $\eta$ requires $Q\ge\sqrt{2\eta N}$ reads. For a public ideal cipher a similar lower bound holds even counting inverse reads. At a fresh forward or inverse read with $k$ pairs already exposed for that block, the missing endpoint is uniform on $N-k$ choices. XOR with the specified endpoint is injective. Thus at most $j-1$ choices collide with previous compression words at read $j$, giving an overall upper bound $\binom{Q}{2}/(N-Q+1)$ for $Q\le N$ by summation. Re-reading a known pair in either direction creates no new collision.

For scale, $k\le N$ distinct inner blocks at a fixed independently specified state have collision probability $1-\prod_{i=0}^{k-1}(1-i/N)$ by sequential exposure. This is at least $1-\exp(-k(k-1)/(2N))$, using $1-x\le e^{-x}$. For the inner tag state the same calculation applies with fresh blocks conditional on setup. At fixed $d$ the resulting collision of masked words propagates under identical public continuations.

In the many-way construction, two distinct equal-length block strings reaching the same next state give two interchangeable choices. Chaining $j$ such binary choices at their successive common states yields $2^j$ equal-length strings ending together, by induction. Equal length preserves common final padding. This increases multiplicity once pair collisions exist. It cannot bypass Lemma 10 for the first pair. The inner input has just one variable block. For a free outer suffix, a merge established at one specified state need not hold at a different hidden state. Public access relaxes B2, whereas the first-pair bound still uses B1. Output coincidences and repeated subsequent reads are allowed under B1 and can invalidate B5 locally. A sub-birthday claim for fixed $d$ would need a different premise, accounting unit or structure beyond this argument. With variable $d$ and known inner words the first data blocks can agree algebraically without a compression collision, so that case is excluded from Lemma 10.

### (c) Cipher symmetries

**Lemma 11 (transport of a relation).** Let $L$ be an invertible binary linear map on states, $v,w$ state constants, and $g$ a block transformation. Suppose on the relevant inputs
$$
 E_{g(b)}(Ls\oplus v)=L E_b(s)\oplus w .
$$
If $LS_1\oplus v=S_1$ and $g(A(a))=A(a')$, then
$$
 h'=Lh\oplus v\oplus w,\qquad
 t'=Lt\oplus Ld\oplus d\oplus v\oplus w.
$$

*Proof.* XOR the transformed state into the cipher relation, use linearity, and substitute $h=t\oplus d$. ∎

* At the same state a related-block output difference $\Delta$ is preserved in both $h$ and $t$. Zero difference gives equality. For general $L$, the term $Ld\oplus d$ remains unless the secret is fixed by $L$.
* A simultaneous rotation requires an invariant state and a transformed block ending in exactly $P$. For a rotation acting separately on the two halves the second condition requires that rotation to fix $P$. A rotation crossing the boundary must satisfy the suffix equation on the actual input. The name of the symmetry gives neither condition.
* Full simultaneous complementation has $L=\mathrm{Id}$ and $v=w$ the all-ones word. Feed-forward cancels the two complements, but no state equals its complement and complementing the entire block changes $P$. Thus that identity alone does not compare the two allowed inner calls.
* A shifted sequence of cipher rounds by itself supplies no equation between completed same-state evaluations. A sufficient exact slide relation would be $E_{g(b)}F=F E_b$ for a common state map $F$ fixing $S_1$, with the same block-validity requirement. Substitution gives $h'=F(h\oplus S_1)\oplus S_1$. For instance, if round lists factor as $E_b=J F$, $E_{g(b)}=F J$ (composition right to left), associativity proves the displayed slide relation. Without alignment, the relation compares a different starting state.

For two fresh distinct addresses at specified states and blocks, a prescribed functional prediction of the second word from the first succeeds with probability $1/N$ under B1. A reliable excess in this experiment contradicts B1. If inputs were selected using earlier table values the fresh-address premise must be checked. A relation among masked words alone does not prescribe any relation between outputs of two fresh distinct outer addresses.

### (e) Public initial blocks

**Lemma 12 (known states and fixed points).** For distinct fresh tag blocks the two random-table states are independent uniform words, so equality costs $1/N$. For a permutation cipher, $C(s,b)=s$ holds exactly when $E_b(s)=0$. Each block therefore has one fixed point. For an independently fixed state and block in the ideal cipher its probability of being that point is $1/N$.

*Proof.* The first assertion uses two distinct IV addresses. The second follows by cancelling $s$. A permutation has a unique preimage of zero and in a random permutation that preimage is uniform. ∎

Public evaluation makes both initial states computable and permits amortizing their computation. A prescribed IV or post-tag state is not freely selectable. The fixed-point probability just proved requires independence from the permutation for the block in question. A known state alone does not change the fresh-read distribution for an independent block. With public evaluation B2 changes, and a permutation's exact fixed-point count also illustrates why B1 is a separate model. A digest equality collapses the tag blocks (B3). Even with different blocks a post-tag state equality merges the chains. For short tags before conditioning these two events together have probability $1/N+(1-1/N)/N$ in the random table by sequential exposure. Public constants alone imply neither event.

### (f) Direction of reduction

**Proposition 13 (one-way implication).** For fixed public tag blocks a tuple distinguisher of advantage $\delta$ gives a forward compression distinguisher of advantage at least $\max(0,\delta-D(K,r))$ with the resources of Theorem 6. For derived short tags subtract another $1/N$ inside the maximum. There is no general converse of comparable strength.

*Proof.* Rearrange the triangle inequality in Theorem 6 for the same simulator. For the converse take a uniform table except for a forced zero at $(I,b_*)$, where $b_*$ differs from both fixed tag blocks. A single primitive query has advantage $1-1/N$. In the coupling of Lemma 5 the special address is never read before a label equals the IV, already charged to event 1. Thus the same $D(K,r)$ bound holds for the composition. ∎

This example is a distribution on functions. For a concrete hidden family any proposed primitive distinction still needs a proof that the relevant calls occur and leave an observable effect. A publicly specified, unkeyed deterministic table is not itself the hidden-key PRF experiment.

## 5. Exhaustive synthetic benchmarks (Q5)

Each toy uses an eight-bit state and **two-byte blocks**, preserving the two equal fields in a data block. Typewriter byte literals in this section are hexadecimal. The IV is `6a`, the tag strings are the single bytes `31` and `72`, and the public field is `42`. The free message is empty. Append a delimiter bit, enough zeros for alignment and seven length bits, counting the entire tagged input. Thus the untagged tag block is $(T_i,\texttt{88})$. Repeat its digest byte twice to obtain $G_i$. The two inner blocks are $G_1,(a,\texttt{98})$, and the three outer blocks are $G_2,(t,\texttt{42}),(\texttt{80},\texttt{20})$. These encodings follow from lengths 8, 24 and 32 bits. In this section only, bit 0 is the **least** significant bit.

Define $D(x)$ by shifting a byte left one place, discarding overflow, and XORing `1d` if the discarded bit was one. For a block of bytes $(x,l)$, put
$$
 C(s,(x,l))=D(s)\oplus k(x,l),\qquad E_{(x,l)}(s)=C(s,(x,l))\oplus s .
$$
Use $k(x,l)=x\oplus D(l)$ except for the indicated replacement in each toy.

| Toy | Exceptional low bytes l | Replacement key byte |
|---|---|---|
| Mask | low nibble `8` | upper nibble of l, lower nibble of x |
| Bias | low nibble `2` | upper nibble of l, lower nibble of x |
| Correlation | `18` or `98` | upper seven bits of x, low bit set to the high bit of l |

**Lemma 14 (exact marginal tests).** For every toy, at each fixed block both $C$ and $E$ are permutations of the state. At each fixed state, every compression value occurs exactly 256 times over all blocks.

*Proof.* The linear map $D$ has trivial kernel since the low output bit recovers the dropped bit, then the remaining bits are determined. The linear map $D+\mathrm{Id}$ also has trivial kernel. Without overflow, an ordinary left shift fixes only zero. With overflow, dropping a one changes bit parity, and `1d` has even weight, so equality is impossible. Adding any key byte by XOR preserves bijectivity.

For each ordinary low byte the 256 high bytes give all 256 key bytes once. For either nibble exception the 16 exceptional low bytes give all 16 upper nibbles once, and each lower nibble occurs 16 times among the high bytes. The exceptional group therefore contributes 16 of each key byte. For the last toy the two exceptional low bytes supply the two possible low bits, with each upper seven-bit pattern appearing twice among high bytes. This group contributes two of each key byte. Adding the ordinary contributions gives the claimed counts. ∎

**Lemma 15 (failure statistics).** With $d=\texttt{35}$ fixed and all 256 inputs $a$, Mask has 1,920 pairs with equal $t$ and Bias has 1,920 equal-output pairs. Over all 65,536 pairs $(d,a)$, Correlation has absolute bit correlation one.

*Proof.* Write $h=D(S_1)\oplus k(a,\texttt{98})$. For Mask the varying field contributes only its lower nibble, giving 16 equally frequent values of $t$. Thus the number of unordered agreeing pairs is $16\binom{16}{2}=1920$. In Bias the inner map is bijective so each $t$ occurs once. Its outer data block keeps only the lower nibble of $t$ and the final block permutes the state. This gives the same multiplicities for $y$. In particular $y$ at this fixed secret has total variation distance $1-16/256=15/16$ from uniform, by summing the probability excess on its support.

In Correlation the low bit of $h$ is constant and its remaining seven bits range freely. The data transition has the form $t\oplus c_0$ for a constant byte $c_0$, so the final answer is $D(t)\oplus c_1$ for another constant. Bit 1 of `1d` is zero, whence bit 1 of $D(t)$ equals bit 0 of $t$. Consequently $d_0\oplus y_1$ is constant. Both tested bits are balanced over the grid, so the absolute correlation
$$
 \left|2^{-16}\sum_{d,a}(-1)^{d_0\oplus y_1}\right|
$$
is one. Despite this, the marginal $y$ over the grid is uniform since for each fixed $a$, varying $d$ traverses all values of $t$ and the outer map is bijective. ∎

**Lemma 16 (diagnostic thresholds).** Under the reference model of independent uniform outputs for the *measured map*, a pair count at least 1,024 has probability below 0.00016 and an absolute bit correlation at least 0.25 has probability at most $1/4096$.

*Proof.* Each pair indicator has mean $1/256$. Distinct indicators are pairwise independent, including overlapping pairs since the probability of three equal words is $1/256^2$. The mean count is $32640/256=127.5$ and the variance is at most 127.5. For any centered variable $Z$, $\Pr[|Z|\ge b]\le \mathbb E[Z^2]/b^2$ by bounding the square on the event. Apply this with $b=1024-127.5$. For the correlation the signed average of 65,536 independent fair signs has mean zero and variance $1/65536$. Apply the same inequality at $1/4$. ∎

The pair references are independent values over $a$ for $t$ or $y$ respectively. The bit reference is independent answers over distinct $(d,a)$. Lemma 3 explains why a small iterated random table need not obey these reference laws. These are planted examples with exactly balanced marginals, with no inference about any particular large cipher.

### Reproduction

Run `python3 counterexamples.py` from the repository root to print [the results table](RESULTS.md). The standard-library script enumerates all block key bytes and all compression rows, checks the two state permutations up to XOR translation, computes both tag digests through the same toy, and tabulates all inner and outer byte inputs. It counts equal unordered pairs by their multiplicities and sums signs over the entire secret-input grid. It uses no sampling.
