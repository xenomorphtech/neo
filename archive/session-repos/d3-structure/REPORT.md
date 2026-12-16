# Internal states in a block iteration

A shared state can be forced by the input bytes, or it can be a collision of the particular compression function. The padded block sequences determine the first kind exactly. For the second kind, even two different first blocks can lead to the same state. The distinction matters both for the catalogue and for interpreting its executable checks.

## Conventions

Write $D_L$ for the **suffix bytes** appended to a payload of $L$ bytes. The abstract proofs need only deterministic padding to a block boundary. A numerical padding length needs a format. In the byte calculations and the program we use the format consistent with the reference's fixed padding block,

$$
D_L=\mathtt{80}_{16}\;\|\;0^{z(L)}\;\|\;\operatorname{be64}(8L),
\qquad z(L)=(-L-9)\bmod64,\qquad 0\le L<2^{61}.
$$

Here $z$ counts zero **bytes**. All lengths, including extended lengths, must be representable. The extension identity requires that the old padding bytes can be included as data in a new message. It requires no suffix identity between two padding strings.

Take $|t|=|P|=32$, $T\ne T'$, and count states from $IV$ at depth zero. Write $H(U)$ for the state after the block string $U$ from $IV$, and $M_V(s)$ for iteration of the blocks $V$ from $s$. The full paths are

$$
X(t,m)=[T,\ t\|P]\;\Vert\;\mathrm{blocks}(m\|D_{128+|m|}),
\qquad A(a)=[T',\ a\|D_{32}].
$$

The auxiliary length field is literally $8\cdot32$ as specified. Counting $T'$ in that field would give a different auxiliary map. The reference is the local `arx.compress`, including its wordwise feedforward. We compute $S_1$ from $IV,T$ and use a separate symbol $P$ for the public block half.

## Which states are shared

**Lemma 1 (completeness for state occurrences).** Two occurrences with identical block histories from $IV$ always agree. For two or three fixed paths in the byte domain above, these are exactly the equalities of specified occurrences forced by iteration for **every** compression function. For a fixed compression, all additional equalities arise from a return to $IV$, equal outputs of distinct calls, or propagation of an earlier equality along identical blocks.

*Proof.* Induct on the common prefix using $H(Ub)=C(H(U),b)$. For the converse, put all prefixes of the selected paths in a tree, with one vertex for each distinct prefix. Even three maximum-length paths have fewer than $2^{256}$ vertices (each path has at most $2^{55}+1$ blocks). Assign distinct states to vertices, assigning $IV$ to the root. Define $C(s,b)$ on tree edges by their destinations and arbitrarily elsewhere. This is consistent because an outgoing block label has one destination at each vertex. It separates every pair of different histories at once.

For a concrete equality, compare its two producing calls. If either occurrence has depth zero, the other is the root or a return to it. If the argument pairs differ, there is a compression collision. If they agree, strip the common last block and apply the same argument to the parents. This terminates. Equivalently, label every prefix with its computed state and group by label, allowing comparisons at *different* depths. All pairs, triples and larger groups for the concrete paths are precisely the groups of equal labels.

There is also an exact characterization if an abstract padding permits paths too long for the distinct-state construction. Partition the prefix vertices into at most $2^{256}$ classes. Require that whenever two vertices have the same class and both have an edge labeled $b$, their $b$-children have the same class. Every compression induces such a partition. Conversely, name each class by a distinct state, using $IV$ for the root class. The edge rule defines a consistent compression on those states, which can be completed arbitrarily. Thus precisely these partitions can occur, and a specified equality is universal if it holds in all of them. The concrete byte domain admits the singleton partition for the two or three paths in the lemma. ∎

**Lemma 2 (R1, extension at a block boundary).** Put $L=128+|m|$, $g=|D_L|$, $m'=m\|D_L\|w$, and $L'=L+g+|w|$. For every byte string $w$ with admissible $L'$,

$$
\operatorname{out}(t,m')=M_{\mathrm{blocks}(w\|D_{L'})}(\operatorname{out}(t,m)).
$$

*Proof.* The first $L+g$ bytes of the longer path are the entire shorter path. Since $L+g$ is block-aligned, the remaining bytes split into blocks independently. This proves the identity for the entire output state.

For $r=|m|\bmod64$ the suffix length is $64-r$ for $0\le r\le55$ and $128-r$ for $56\le r\le63$. The suffix itself occupies an integral number of blocks exactly at $r=0$, when it is 64 bytes. At $r>0$ its marker starts inside the last partial data block. **Continuation from the digest always starts at a block boundary**, including for $w$ empty and for $|w|$ not divisible by 64. The last padding starts inside a block when $|w|\bmod64\ne0$.

To evaluate the public function on the digest, it suffices to know $w$ and the old **padded** length $L+g$, which determines the new final suffix. To construct the literal extended message one also needs the old glue bytes (computable from $L$) and access to the old message or a way to append to it. If one instead tries to resume *before* the old padding at a partial block, one needs its buffered bytes, the preceding block-boundary state and the processed length. The final digest does not supply that buffer. Using $D_{|m|}$ as the embedded bytes in place of $D_L$ generally writes the wrong length field. ∎

**Lemma 3 (R2, common padded prefix).** For the same $t$, the states through $S_2=C(S_1,t\|P)$ agree for every $m$. More generally all paths agree through the longest common prefix of their *padded blocks*. If one complete padded path is a prefix of another, its digest is the continuation state for the remaining blocks.

*Proof.* Apply Lemma 1 at each prefix. This covers common message blocks, padding bytes that match data bytes, and any number of branches from one state. It also covers continuations whose longer data alone do not contain the whole old padded path. For example, take $|m|=16$. The bit length is $8\cdot144=\mathtt{0480}_{16}$. Delete the last byte of $m\|D_{144}$ to form a 63-byte $m'$. Its padding marker restores the deleted byte. Its padded path is the old path followed by one block. This is an exact public continuation outside the literal input pattern of R1.

For distinct inputs, a random oracle on pairs $(t,m)$ gives independent final values. If a public continuation function is fixed independently of that oracle, a proposed continuation identity for two fixed distinct inputs holds there with probability $2^{-256}$. The random oracle on pairs supplies no intermediate $S_2$ interface. In the real iteration R1 holds identically, jointly with the public compression. For the concrete function, knowing $t$ suffices to compute $S_2$. An unconditional assertion that nothing about $S_2$ is computable without $t$ is false. A constant compression, for instance, reveals the entire state, and a mask drawn from a small public set permits enumeration of candidate states. A hiding claim needs hypotheses on $C$, the distribution of $t$, observations and query access. ∎

**Lemma 4 (R3, distinct masks and ideal-cipher coupling).** A nonzero XOR difference of masks gives distinct block labels $B,B'$ at $S_1$. In the ideal model with fresh keys $B,B'$, their two children are independent uniform states, conditional on the history used to reach $S_1$. Every ordered child pair is possible. In particular each specified XOR output difference has probability $2^{-256}$, including zero.

*Proof.* Let $N=2^{256}$ and model $C(s,B)=\pi_B(s)\boxplus s$, where each $\pi_B$ is an independent uniform permutation on the state space and $\boxplus$ is the reference wordwise addition. At a fresh key, the permutation response at the given state is uniform. Translation by $s$ preserves uniformity. Independence follows from the distinct keys. For unrestricted $C$, the tree construction likewise imposes no difference law at the fork. Subsequent states still obey the ordinary repeated-call and collision rules. “No relation” here means no further forced child constraint from the input XOR alone.

More generally, couple a forward ideal-cipher transcript with one using independent random functions per block key, with identical feedforward. Cache repeated queries. At the $j$-th distinct state input under a given key, use the random-function response as the permutation response unless it repeats an earlier raw response for that key. The conditional failure probability before divergence is $(j-1)/N$. Thus for fixed per-key query caps $q_B$ the distinguishing advantage is at most

$$
\min\!\left(1,\sum_B {q_B\choose2}/N\right),
$$

or $\min(1,{q\choose2}/N)$ for at most $q$ adaptive forward queries in total. The coupling is on raw permutation responses, before feedforward. The coupled function model is random **compression**, with repeated state/block calls cached. For a comparison on fixed paths, give each distinct nonroot prefix in the tree a fresh uniform state label. With $q$ such prefixes, the probability that independent labels repeat or hit $IV$ is at most $q(q+1)/(2N)$. Until the first such event the random-compression calls on different tree edges have distinct arguments, so these tree labels and random compression can be coupled. Including the permutation switching term above gives distance at most $\min(1,q^2/N)$ to independently labeled prefix vertices. Identical prefix vertices always use one label, including when a digest is reused as a continuation state.

Freshness matters when a block equals $T$, $T'$ or a previously queried key. At a fresh input under a used key the response excludes earlier raw responses. At a repeated input it is fixed. For example, if $B=T$ and $S_1=IV$, the child equals $S_1$ with certainty given that history. Include the initial calls in the coupling budget. Exact conditional independence for every possible public prefix would be false. ∎

**Lemma 5 (R4, cross-chain intersections).** For $T\ne T'$, the only common *block history* of $A$ and $X$ is the empty one. Further common state **values** are possible at any pair of depths permitted by the evaluated transitions. In particular the initial children coincide with probability $1/N$ over the ideal cipher.

*Proof.* The histories diverge at the first block. Lemma 1 gives both the universal prefix statement and the criterion for concrete exceptions. At $IV$ the two distinct keys give independent uniform children, proving the probability. If $S_1=S_1'$ then an internal state is already shared. Given that equality, $a=t$ and $P=D_{32}$ make the next calls identical. Here $|D_{32}|=32$, so this is a legal choice of the fixed public half. With another $P$, equal block labels can still occur elsewhere, for instance inside message data. Equal block labels at different parents do not force equal children. In fact, conditional on two fixed distinct parents $s,t$ and a common fresh block key, the probability that the children agree is $1/(N-1)$. Given raw response $u$ at $s$, exactly one raw response at $t$ satisfies $v\boxplus t=u\boxplus s$. It differs from $u$ by cancellation and is among the $N-1$ possible remaining responses. Conversely, different labels can yield equal children. These cases include returns to earlier states and matches involving the auxiliary output. No choice of the stated lengths rules out a concrete collision. ∎

**Lemma 6 (R5, self-extension and composition).** At a fixed starting length the public extension functions on digests are the maps $M_V$ from Lemma 2 and their ordered compositions. The empty-$w$ case applies exactly one block of fresh padding at length $L+g$.

*Proof.* $D_{L+g}$ has length 64. More generally, let $m_0=m$ and choose $w_i$ in order. Set $L_i=128+|m_i|$, $m_{i+1}=m_i\|D_{L_i}\|w_i$ and $V_i=\mathrm{blocks}(w_i\|D_{L_{i+1}})$. Induction gives $M_{V_{j-1}}\circ\cdots\circ M_{V_0}=M_{V_0\Vert\cdots\Vert V_{j-1}}$ on every state. Choosing $w_0$ empty gives the nested padding pattern in the question. Equivalently the extension operations act on (length, digest) pairs, updating both components. Composition is associative wherever lengths are admissible, with the empty composition as identity. This states the generated functions without assuming distinct block sequences induce distinct functions or that a digest determines its original length. ∎

## What a public digest function implies for the scalar equations

Iteration acts on 256-bit strings. The scalar analysis below assumes a specified, single-valued $f:\mathbb F_n\to\mathbb F_n$. Converting a digest to its integer residue does not automatically give such a map. If $h$ and $h+n$ are both valid digest integers, a public continuation descends to residues only if their continued digests also agree modulo $n$, or if some side information fixes the representative. A 256-bit prime admits at most two representatives per residue among 256-bit strings. One can retain the representative as an additional unknown instead. R1, R5 and complete padded-prefix cases of R2 supply functions on full digests. A shared proper prefix alone and an input XOR alone supply no such function. A witnessed internal collision with a common suffix supplies the identity function.

**Lemma 7 (exact candidate criterion, including degeneracies).** If $e_1\ne0$, put $a=e_2/e_1$ and $b=s_2-a s_1$. Then the solution count is exactly the size of the fiber at $b$ of $g_a(x)=f(x)-ax$. Each root $g_a(x)=b$ gives one pair $(k_1,d)=(x,(s_1-x)/e_1)$. Unique solvability for every right-hand side at fixed $a$ is equivalent to $g_a$ being a permutation. Efficient recovery also needs an efficient way to find its preimages.

*Proof.* Substitute $d=(s_1-k_1)/e_1$ into the second equation. This reversible substitution proves the fiber statement. If $e_1=0$, $k_1=s_1$ is fixed. For $e_2\ne0$ there is one $d=(s_2-f(s_1))/e_2$. For both coefficients zero there are $n$ choices of $d$ if $s_2=f(s_1)$ and none otherwise. ∎

**Lemma 8 (invertibility, affinity, bias and differentials).** Only the appropriate line intersections in Lemma 7 count solutions. Among the four proposed properties, affinity gives an exact formula with a necessary slope condition.

*Proof.* Assume $e_1\ne0$.

1. **Invertible $f$.** Take $f(x)=x$, $a=1$, $b=0$. All $n$ inputs solve the system. With the same $a$ and $b\ne0$ there are none. For $a=0$ an invertible $f$ does give one root at each $b$.
2. **Affine $f(x)=ux+v$.** For $u\ne a$, $x=(b-v)/(u-a)$ is unique. For $u=a$, the count is $n$ if $v=b$ and zero otherwise. In particular a known repeated scalar gives unique recovery exactly when the two coefficients are distinct for consistent data, including the zero-coefficient cases of Lemma 7.
3. **Linear approximation.** Fix a binary encoding and a parity prediction, and write its probability of agreement on a uniform input as $1/2+\epsilon$. For $q$ independent labeled samples, the mean agreement has variance at most $1/(4q)$. Chebyshev's inequality bounds the probability of error at least $|\epsilon|/2$ by $1/(q\epsilon^2)$. Thus $O(1/\epsilon^2)$ independent samples suffice for a constant-confidence test against a specified unbiased null. That is a sample count. The identity has a perfect matching-bit approximation ($\epsilon=1/2$) and still gives $n$ roots in example 1. No claimed candidate-list bound follows.
4. **Differential.** For a fixed nonzero additive $\alpha$, a differential of probability $p$ means exactly $np$ ordered pairs $(x,x+\alpha)$ satisfy $f(x+\alpha)-f(x)=\beta$. If both endpoints solve the same line equation, necessarily $\beta=a\alpha$. Even then the intercept $f(x)-ax$ has to equal the observed $b$. The identity has $p=1$ for $\beta=\alpha$, while its root counts above differ by $n$. For XOR differences use the stated binary domain and its own denominator. An XOR difference does not imply a fixed field difference.

These examples concern the number of mathematically compatible pairs. Finding a root and identifying a particular hidden root are different tasks when the fiber has size greater than one. ∎

**Lemma 9 (classical random-function benchmark).** For $e_1\ne0$, fixed $a,b$, and a uniform random function $f$ independent of them, the fiber size has distribution $\operatorname{Binomial}(n,1/n)$. If a uniformly random solution $x_*$ is planted, the size has distribution $1+\operatorname{Binomial}(n-1,1/n)$. In the latter experiment, classical forward-query cost for a constant probability of finding *some* root is $\Theta(n)$.

*Proof.* For fixed $a,b$ each input hits its prescribed value independently with probability $1/n$. Plant by setting $f(x_*)=ax_*+b$ and drawing the other entries independently. Equivalently choose a random function and uniform $x_*$ first, then publish $b=f(x_*)-ax_*$. Other public data here fix the line and disclose no extra information on $x_*$. Couple the planted table to an independent table changed only at $x_*$. With $q$ queries and one final candidate, the chance of testing or guessing the planted location before divergence is at most $(q+1)/n$. In the independent table the chance of any tested or guessed input satisfying the line is at most $(q+1)/n$, by deferred decisions. A union bound gives success at most $2(q+1)/n$ in the planted experiment. Checking at most $n$ entries suffices. For a 256-bit prime this is on the order of $2^{256}$ classical evaluations. The first equation already leaves just $n$ possible pairs before testing the second. In the planted experiment the expected number left afterwards is $2-1/n$. The work estimate comes from locating those few entries. ∎

**Lemma 10 (scope of a reduction).** An efficient solver with planted success $\delta$ gives a distinguisher for the *induced scalar-function oracle* in an experiment that can sample a planted instance and verify the returned root. Its advantage over an independent uniform function is at least $\delta-2(q+1)/n$ if the solver uses at most $q$ oracle queries and has only the access of Lemma 9.

*Proof.* Given an oracle, sample uniform $x_*$, evaluate it there to generate $b$, run the solver on the public line, and check its answer with an oracle call. If equation form is required, choose $s_1$ independently, set $e_2=ae_1$ and $s_2=b+a s_1$. The acceptance probability is the solver's verified success in each experiment. Lemma 9 bounds the random-oracle branch. The wrapper uses at most $q+2$ calls in all.

This reduction specifies an oracle interface and a direction. Access to the concrete round implementation, extra transcripts, and the scalar encoding must be modeled if they are available to a solver. Inverting $f$ at a target solves the special case $a=0$. For general $a$ the target map is $g_a$. For a single continuation block, $f$ before encoding is $s\mapsto C(s,B)$ with fixed $B$ and *varying state*. A fixed-state compression challenge varies the block. Neither an arbitrary distinguisher nor an inverter for that different challenge supplies preimages of $g_a$. No reduction involving a minimum of 57 rounds follows from the definitions. The 64-round reference has no random-function query lower bound proved here. ∎

**Lemma 11 (reduced-round properties depend on the tested map).** For the one-block continuation $f_R(s)=C_R(s,B)$, at $R=1$ the second output word is $b+a$ modulo $2^{32}$ for input state $(a,b,c,d,e,f,g,h)$. At $R=3$ the fourth output word is $d+a$ and the eighth is $h+e$. In particular there are exact affine output bits at round three.

*Proof.* Before feedforward, one round shifts $a$ into the second register. Three rounds shift $a$ into the fourth register and $e$ into the eighth. Add the corresponding initial words as in `compress`. The low bit of a two-word sum is the XOR of the two low bits. This holds for every input state and every fixed block, including a single padding block. Wordwise and bitwise affinity under these encodings do not establish that the whole scalar function is affine modulo $n$.

The brief mentions loss of affine bits at round three and of modular-affine words at round one. The repository contains no phase measurements, variable definitions or measurement scripts to substantiate those thresholds. Its separate `arx.F` varies the block half at a fixed parent and then applies a second compression. Its implementation uses feedforward in both calls. A threshold for that map could not be transferred to a fixed-block, variable-state continuation by changing the label on the input. Lemma 11 directly contradicts the quoted thresholds if interpreted as absence of such coordinates for every continuation. Missing an approximation in a finite test would also leave both scalar injectivity and random-function hardness undecided. ∎

## Internal collisions

**Lemma 12 (E and its ideal cost).** A *witness pair* for $E$ gives equal final outputs for every common $m$. For $q$ distinct masks at fresh ideal block keys, the probability of finding at least one witness is

$$
1-\prod_{i=0}^{q-1}(1-i/N)\ \le\ {q\choose 2}/N.
$$

*Proof.* The post-mask state of the witness is identical and the remaining block sequence depends only on $m$. Determinism propagates the equality to the end. The existential event does not identify a witness or assert the property for all masks.

Under independent ideal keys the children are independent uniform draws. Conditioned on $i$ distinct draws, the next avoids them with probability $1-i/N$. Multiplication proves the formula and a pair union bound gives the inequality. With the specified single prefix key $T$, at most one mask key can equal $T$. Even if that particular child is sampled, the other fresh-key children are independent uniform conditional on the prefix-key permutation, so the same birthday formula holds for a fixed set of masks. The coupling in Lemma 4 describes other transcript conditioning. For all $N$ masks the ideal probability of $E$ is $1-N!/N^N$. For constant success the sampling scale is $\Theta(\sqrt N)$, as also follows from $\prod(1-i/N)\le\exp(-q(q-1)/(2N))$. Existence over a huge domain and the cost of finding one pair are separate quantities. ∎

**Lemma 13 (round counts and word width).** With eight ideal $u$-bit state words, the generic collision scale is $2^{4u}$ samples. At full width a $2^{40}$-evaluation budget gives success below $2^{-177}$ under the independent-child model. No ideal round count gives constant success at that budget.

*Proof.* Substitute $N=2^{8u}$ in Lemma 12. For $u=32$, $\binom{2^{40}}2/2^{256}<2^{-177}$ and the constant-success scale is $2^{128}$. For $u=8$ it is $2^{32}$, within budget. For $u=16$ it is $2^{64}$, outside budget. Four-bit **words** give a 32-bit state and scale $2^{16}$. A four-bit **total state** instead has only 16 values.

A round-reduced real function need not follow this model. For example at $0\le R<8$ the first $R$ rounds of the reference at fixed state depend on at most $R$ of the eight variable words. The shift and feedforward cannot introduce an unread message word. Hence the post-mask map is constant on each class fixing the read words, and equality within such a class costs at most two evaluations to verify. This disproves a round-independent birthday lower bound for real compression. The ideal calculation alone makes no classification of the other real round counts. At full width an ordinary birthday search at rounds 20–28 has no special cost advantage under the ideal hypothesis. A demonstrated *structural* saving at any such round count would be meaningful. A width experiment should specify the word size, total state size, sampled input domain and number of evaluations. It tests a different finite map. ∎
