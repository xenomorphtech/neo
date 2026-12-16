# Modular offset measurement

The local transition counts split into two independent operand groups. This makes singleton offsets countable exactly and gives a common transition table for both blocks. The product of the local fractions is a heuristic path score for the two-block map. [RESULTS.md](RESULTS.md) gives the scores, signed-weight profiles, and Z3 checks.

## Round equations

Word sizes, round indices, table dimensions, and run settings in this report are exact. Write \(\delta u=u'-u\bmod 2^{32}\). Let \(L(a,b,c)=S_0(a)+\operatorname{Maj}(a,b,c)\) and \(H(e,f,g)=S_1(e)+\operatorname{Ch}(e,f,g)\), where \(S_0\) and \(S_1\) here are the round rotation functions. Then

\[
\begin{aligned}
\delta t_2&=\delta L,\\
\delta t_1&=\delta h+\delta w+\delta H,\\
\delta s_{\mathrm{out}}&=(\delta t_1+\delta t_2,\delta a,\delta b,\delta c,\delta d+\delta t_1,\delta e,\delta f,\delta g).
\end{aligned}
\]

All sums are modular. The round constant cancels. The carries in additions of intermediate values cancel from the modular offset equations. Carries in forming an operand from its base word and its prescribed offset still matter because they determine which bits change at the selectors and rotations.

For a uniform base state, \(L\) and \(H\) depend on disjoint triples. Their local probabilities multiply, and the unconstrained base values of \(d,h\) contribute a factor of \(2^{64}\) to the count. The table is factored by triple, with \(\delta w\) and \(\delta h\) translating the \(H\) bins. Every round of the reference uses the same table. The first feedforward adds the same fixed state to both lanes, so the block boundary preserves the working-state offset. The second feedforward adds the block-entry offset to the last working-state offset. The profiles stop at the last round.

## Exact and sampled counts

An offset of either sign at bit \(b\) fixes a carry or borrow chain starting at \(b\). A case specifying \(\ell\) base bits has exact mass \(2^{-\ell}\). A chain reaching the top bit splits into the two possible base-bit values there. For a fixed case, each affected rotation output bit is an affine function of the free base bits. The counter uses the affine image to count allowable base rotation values in numerical ranges. It combines those counts with selector probabilities by counting compatible ranges and, for the triangular \(\operatorname{Ch}\) distribution, summing the rotation values within them. This accounts for long chains without truncation.

With two or more changed operands in the same triple, the default estimator stratifies the first two changed operands by their carry cases. It draws a total of \(2^{14}\) base triples per estimated row, gives each stratum its exact carry-case mass, and leaves the free bits uniform. For the XOR control's right triple, the estimator also averages exactly over the free selector bits of \(f,g\) conditional on the sampled rotation input and carry cases. Its resulting transition estimates remain sampled. Plain uniform draws and stratified draws with no conditional averaging are also available. Sampled zero bins provide no certificate of impossibility.

The exact count and sampled estimate for a table cell both use the full base-state population \(2^{256}\). For a sampled cell, the displayed count is the estimated fraction scaled to that population. The reference table audit checks the probability mass of each sampled histogram. Independent enumeration checked high-bit singleton cases and affine range counts. A separate high-bit enumeration checked the conditional XOR estimator in cases where its stratum contributions are constant.

## Search and reachability

Each nonzero word offset must be a signed power of two. The beam allows at most three such words. It enumerates the admissible output choices for \(a,e\), derives \(\delta t_1,\delta t_2\), and keeps the best scoring prefix per state before applying the beam width. The all-zero prefix enters round \(7\) of block one, and the known message offset fixes that round's output.

For the Z3 check, the state just after round \(7\) parametrizes the eight free message words. The first eight rounds are invertible with respect to those words. In particular, \(e_{t+1}=a_{t-3}+a_{t+1}-t_{2,t}\) recovers the earlier \(a\) values from the final four \(a\) values and final four \(e\) values. Each successive \(a\) then determines its message word. The solver constrains the recovered bit of \(x_7\), propagates the base lane, and enforces each specified offset with bit-vector equations. For singleton factors it also constrains the base operand to a carry case that can realize the local offset. It uses a timeout of \(20{,}000\) ms per check. A timeout is **unknown**. A satisfiable model is replayed against the concrete map. Pinned concrete paths exercised this reconstruction and replay.

Local transition counts use uniform bases within each round. A path conditions the next round's state, and the fixed initial state and message schedule impose further relations across rounds. The resulting product and the beam's selection are heuristic even when every selected transition count is exact.
