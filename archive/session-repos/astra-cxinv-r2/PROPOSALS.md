# Learning reduced-round inversion under a five-minute budget

**Start at R = 4 with a shared, supervised word subtractor.** There is a parallel solution here. The last four state words expose all four new E words, and the first message word needs only one S word. Test recovery of that word before spending another run adjusting the language model head. Then reuse the arithmetic at R = 8. Report separately how much of the computation was supplied by the architecture.

This is a repository-only review. No training, external references or new measurements. The estimates below are hypotheses and decision thresholds.

**Snapshot caveat.** In this checkout `prepare.py` jumps from its opening docstring to a `free_core(rounds):` fragment at line 18. Imports, definitions of constants, NumPy reference and walk are missing, and the quotes are broken. It cannot be imported as supplied. I used the visible `compress_torch`, loader and evaluation bodies, the task description and saved results. The plans assume the intact frozen harness for each branch. Do not patch the evaluator or infer missing constants from defaults in `GPTConfig`.

## Part 1. What the problem actually determines

### C1. Unique on the image through eight rounds, with a correction to the walk

All word arithmetic is modulo 2^32. Write A_t = a_t and E_t = e_t. Initialize A_0 through A_−3 with H's a,b,c,d and E_0 through E_−3 with e,f,g,h, in that order. Define

```text
F_t = Σ0(A_t) + Maj(A_t,A_{t−1},A_{t−2})
G_t = Σ1(E_t) + Ch(E_t,E_{t−1},E_{t−2})
U_t = T1_t = A_{t+1} − F_t
E_{t+1} = A_{t−3} + U_t
W_t = U_t − E_{t−3} − G_t − K_t .
```

Subtract H wordwise from S. The two halves give the last four A's and E's in descending time. For i from R down through max(5, R−3), use

```text
A_{i−4} = E_i − A_i + F_{i−1}.
```

The four A's on the right are already available at each step. This extends the A window back to A_1 for 5 ≤ R ≤ 8. For R ≤ 4 all needed A's were visible already. Compute all U's, fill earlier E's by the forward identity above, then read out W. Redundant output constraints at R < 8 hold for generated pairs. Arbitrary S may be unreachable then.

This is a backward pass for A followed by reconstruction. A descending loop cannot generally emit W immediately. For example h_7 = E_4 still needs earlier information at R = 8. The claimed shift identity for A_{t+1} uses E_{t+5} = h_{t+8}. At R = 9, t = 0, **h_8 is outside the final row**. Substituting E_5 = A_1 + U_4 gives a tautology. No contradiction or extra equation appears.

### C2. The count and entropy hold. The word claim needs a quantifier

For R = 8+k the same four steps fix A_{k+1} through A_R. Exactly A_1 through A_k remain, equivalently d_4 through d_{3+k}. Every choice fixes the rest by the identities above and satisfies both output windows. Different choices yield different W because a fixed H,W has one forward trajectory. This argument assumes independent input words for every round, as in the tested range, and does not extend past the 16 input words to a dependent schedule.

There is an even better parameterization for this evaluator. For fixed H the map from W_0 through W_{k−1} to A_1 through A_k is triangular with diagonal coefficient +1. Therefore **the first k message words themselves are a uniform free prefix** even given H,S. Each prefix has exactly one eight-word suffix. If the initial W is uniform, all 2^(32k) preimages are equiprobable. The autoregressive entropy is 32k bits, or 8k/R bpb (8/9 and 1.6 at R = 9 and 10). The first k words each cost 8 bpb and the rest cost zero given the true prefix. Through eight rounds the floor is zero. Uniform random guesses are valid with probability 2^(−32 min(R,8)), including 2^−128 at R = 4.

No fixed message index is recoverable for **all** inputs above eight rounds. But it is false that every word varies **on every instance**. At R = 9 only A_1 is free. E_6 through E_9 are fixed. In W_7 the only possible dependence is through Ch(E_7,E_6,E_5). If E_7 is all ones this is E_6, so W_7 is fixed. Such rows exist by the count above. Even one set bit in E_7 removes a bit of variation in the choice term.

For a witness to the first statement, take H = 0 and prescribe A_1 = x, A_6 = −1, all other positive A's zero through round 9. The final row is independent of x. With y = −Σ0(x), the E sequence starts x, y, 0, 0, x, −1, 1, 0, 0. Dropping additive constants independent of x, W_0 through W_8 are

```text
x, y−Σ1(x), −Σ1(y)−(y & x), −x, −x−y,
−y−Σ1(x), −x, −(x & ~1), −x .
```

Each varies (compare zero to 1 or all ones). The same nine-round window can start later after keeping the state zero, or be followed by common rounds. K only changes the constants. This covers each index for longer independent-word inputs.

### C3. Carry is one obstacle. R = 4 has a much shorter path

For t = 0..3 at R = 4, indexing H,S from zero,

```text
E_{t+1} = S[7−t] − H[7−t]
W_t = E_{t+1} − H[3−t] − H[7−t] − G_t − K_t .
```

All E operands are visible after one parallel subtraction. No F or round-by-round recursion is needed. In particular G_0 depends only on H. At R = 8 only four successive A recoveries are needed before parallel reconstruction. Counting R nested sums per word overstates the critical path in one case and hides the routing work in the other.

A byte lookup can encode bits. Attention can move them, and nonlinear layers can implement local Boolean operations. RoPE encodes position and imposes no whole-word Fourier representation. For subtraction the borrow map is b_out = g OR (p AND b_in), with g = [x < y] and p = [x = y] on a bit pair. Composing these maps at distances 1, 2, 4, 8, 16 gives a parallel prefix circuit. A 2^32-entry convolution is unnecessary. Six blocks do not guarantee discovery of that circuit, the byte addresses, non-byte rotations and multiple successive operations from a nearly balanced parity target. Width helps hold simultaneous operands. Depth helps compose them. Neither supplies the local teaching signal.

Prediction for the unassisted control is near chance in five minutes, consistent with the runs. Test the diagnosis by measuring bit zero on **one subtraction**, then accuracy by borrow length, then final W. Failure on bit zero cannot be blamed on a long borrow. Uniqueness alone says nothing about learnability in 2,000 updates.

### C4. Uniform marginals under the full-block assumptions, with a different conditional task

The record generator is absent. Assume three independent uniform 32-byte fields, one entirely unused, and exactly one full field in words 0..7 of each of the two active blocks. Assume a known starting state, eight rounds per block and only the final digest observed. Call the earlier active field B, the later one C, their intervening state H and the digest S. Field names in `record-level.tsv` do not establish the layout. Verify these assumptions before transferring this result.

By C1 each full block is a bijection in its eight message words at fixed input state. Hence H is uniform, and S is uniform given B. B remains jointly uniform given S. The count alone does **not** prove C's marginals. The following argument uses the actual rotations and feed-forward.

Fix S. H is still uniform, so the final row S−H is uniform. Equivalently A_1..A_8 of the last block are independent uniform words. Indeed the output A window gives A_5..A_8 and the E window bijectively gives A_4..A_1 by C1 without needing the initial row in that calculation. Reconstruct H from that row and S. In W_t of C, substituting for h_t gives

```text
W_t = 2 A_{t+1} − S[7−t] − F_t − G_t − K_t + J_t
J_t = A_{t+5} − F_{t+4}     for 0 ≤ t < 4
    = F_{t−4} − A_{t−3}     for 4 ≤ t < 8 .
```

For the first case h_t = S[7−t] − E_{t+5}. For the second, h_t = E_{t−3} = H[7−t] + A_{t−3} − F_{t−4}. In both cases **nothing else in the expression depends on A_{t+1}**. To check the indices, replace A_0..A_−3 by S[j]−A_{8−j} for j = 0..3, and use E_i = A_{i−4}+A_i−F_{i−1} for i > 0. Initial E_0,E_−1,E_−2 are S[4..6] minus E_8,E_7,E_6 respectively. In particular the subtraction defining E_−2 first involves A_2, and E_−2 is used in G only at t = 0. The same lower bound advances to A_3 for E_−1 and A_4 for E_0. For positive i ≤ t, E_i uses A_1..A_t and possibly initial A's. Any such initial A in E_t,E_{t−1},E_{t−2} maps to an index ≥ t+2.

Thus conditioning on the other seven A's gives a uniform word of a specified parity. Parity itself is fair.

* For t = 1..7 flip bit 25 (LSB is 0) of A_t. It flips bit 25 of E_t and leaves its lower bits unchanged. This flips bit zero of Σ1(E_t) via rotation 25. The other rotations use bits 6 and 11. The choice term at bit zero is unchanged, and Σ0 in F_t uses bits 2, 13 and 22. J_t has unchanged parity.
* For t = 0 flip bit 25 of A_4. It flips bit 25 of E_0 = S[4]−E_8 through E_8 = A_4+A_8−F_7. Lower bits of E_0, bit zero of E_−1,E_−2 and parity of F_0,J_0 are unchanged.

So every C word, hence every byte, is marginally uniform given S. This does not assert joint independence. An independent byte likelihood bottoms out at 8. A joint model can exploit dependence even without serial generation. The unused field and B together cost 512 bits. C costs zero given B,S. The joint floor is 512/96 = 5.333 bpb. In chronological order, process the earlier active block **forward**, then invert the last block. Teacher forcing supplies the earlier bytes in scoring. No particular internal algorithm is necessary. The observed 8.000293 alone proves none of these equalities.

### C5. Correct initial scale, unsupported optimizer diagnosis

Equal logits give log2(260) ≈ 8.02237. Small random logits perturb this. If q is mass on real bytes and p is normalized on them, byte loss is −log2 q − log2 p(true). Removing reserved mass is an easy early gain. The summaries contain no trajectory establishing what happened first. At d = 384 the nominal head LR is 0.00566. The joint head/embedding LR change reached 8.000005 with no exact words. It did not isolate the head. Noise in real-byte logits alone can keep loss above eight. A reproducible population gain below eight implies predictive information with a clean causal evaluation. A rounded finite-sample crossing can be noise or leakage. Conversely a weak predictor may improve likelihood before argmax moves.

## Part 2. Interventions in priority order

### 1. Fix the comparison and the interface first (P6)

The R = 4 baseline gives 8.000669, byte accuracy 0.003961 and zero exact words. The two bit-head runs give 8.000038 and 8.000000, with accuracies 0.003919 and 0.003882. Even the 4,866-step run gives 8.000862. All completed R = 4 runs are within the stated 0.002 band. R = 8 has one usable run, 8.000365. There is no learning result for 9 or 10. Exclude the setup and half-edited-tree crashes. Check the pending prefix-LM rerun before duplicating it.

**In train.py**, put a common adapter around every candidate.

* Use T = MAX_SEQ_LEN, P = PREFIX_TOKENS = 65. The visible loader implies T = 64+4R, hence 80 and 96, despite the 128 in the protocol. Score logits at P−1+i against y at that position. W inputs start at x[:,P]. The final true byte exists only in y. Never treat padded zeros as a length indicator.
* Return (B,T,V) logits. Mask IDs ≥ 256 after any softcap, keeping BOS as an input. Return ordinary masked byte CE in **nats**, with `ignore_index=-1`, including the full per-position result for `reduction='none'`. Only training with mean reduction may add auxiliaries. Split prediction from target construction. Test that the mean of `bpb_w*` matches `val_bpb`.
* Before timing, check that replacing x after position P−1+i cannot change logit i, and changing y never changes predictions. Compare full-sequence and greedy-padded inputs at the same true prefix. Use a shuffled-S diagnostic on a small reserved training slice. A claimed gain that survives removing the relevant information needs investigation. Check word packing on asymmetric BE bytes. Keep the three frozen final evaluations intact.
* Log actual examples, scored bytes, steps/s, peak allocated memory, training time and total time. At T = 80 and device batch 64, the current floor division gives **3** microbatches for 2^14 and **1** for 2^13. At T = 96 it gives 2 and 1. Log `step × grad_accum_steps × DEVICE_BATCH_SIZE × T` for input tokens. The current counter multiplies by the requested budget. Check runtime T before inferring sample exposures from old logs.

**Selection rule.** Keep the best replicated bpb for the official comparison. Keep a separate exploratory parent with a predeclared intermediate target for at most two follow-ups. Near eight, call a difference under 0.002 neutral by default, prefer simpler code, and require a repeat for a small apparent win. Compare per-record loss differences on identical examples (mean ± twice the sample SE, or paired bootstrap by record). This measures validation uncertainty. Repeat the finalist and parent with a different matched initialization to measure training variability. Preselect the primary slice to avoid picking the largest of many fluctuations.

`byte_acc` and `wordexact_w*` are teacher-forced. Greedy `word_true_rate` in this snapshot checks **all** words per record, duplicating exactness for valid byte IDs. Report integer hits and actual denominators, using the evaluator's floor divisions, including the separate preimage sample size. On 65,536 independent records at R = 4 the independent-byte null SE is roughly 0.000061. A lone 0.0040 is weak evidence. Use record-level uncertainty in practice. A prespecified exact word has chance probability 2^−32 per record under uniform independent guessing. Audit any hit for leakage and repeat. With zero valid hits in N trials the approximate 95% upper limit is 3/N.

**Do not switch to a single accuracy metric.** Use bit/borrow probes first, then byte and exact-word counts. Once verified preimages appear, rank inversion demonstrations by replicated greedy validity with intervals and report bpb alongside. At R ≤ 8 require valid = exact. Failure of that equality is a debugging event. Cost is small extra logging and deliberate replication. Expect up to 0.02237 bpb at initialization from masking, essentially zero late gain and no accuracy change. The payoff is avoiding false keeps and discarding broken runs early.

### 2. Align operands by significance and share the readout (P1, P4)

**First choice for signal per FLOP** is 32 bit positions with word identity in channels. Use a registered byte-to-bits table, reverse byte order within each BE word and unpack least significant bit first. Transpose the prefix to (B,32,16) signed bit features, eight H and eight S. Add bit-index embeddings and a boundary flag. Project once. Let each column see all operands at that significance. Concatenate selected circular shifts of the word channels for the two rotation triples when needed. Mask or zero-fill ordinary shifts for carries. This preserves all 512 bits, gives every column the same local learning problem and makes a rotation a wire. Remove the generic byte and value embedding tables, their gates and RoPE from this path. Initialize any buffers after `to_empty`.

| Alternative | Cost and expected behavior |
|---|---|
| Byte lookup or sum of eight learned bit vectors | Cheap input baseline. The sum is an affine map of eight bits. It gives the network bit access but leaves positions and cross-byte carries implicit. The existing input-only result was 8.000631. |
| Two nibbles per byte | About 2× token projections, 4× dense attention pairs at fixed width. Four-bit arithmetic is easier to tabulate, but most rotations still split digits. First fallback if packed bit channels interfere. |
| One token per bit | About 8× byte positions and 64× attention pairs for a full unpack, 4× positions relative to nibbles. Expanding only the prefix gives 513 positions before any output queries. Avoid global dense attention here. |
| 32 aligned columns | With one stream, 32/80 as many positions at R = 4. Separate per-word streams multiply this by the number of active streams. Batched local gates can share parameters across all streams. Fixed routing trades generality for signal. |

**Readout.** For R ≤ 8 start with a prefix-only network producing (B,R,32) bit log odds. Pack groups of eight back to the original BE order. For byte v use logit `sum_j bit_j(v) * z_j` with j in LSB order inside a byte. Softmax over 256 then equals the product of Bernoullis. For training, sum eight BCE-with-logits terms per byte and average over scored bytes, checking equivalence to expanded FP32 CE. Remove the final tanh on joint logits, which breaks that equivalence. Expand only at evaluation when possible. A bit head loses within-byte correlations, so if bit accuracy rises but CE stalls compare a 16-way head per nibble. Do not repeat bit factorization alone.

**Order.** Never reverse external labels. The evaluator requests W_0 first and MSB first, including under greedy decoding. A prefix-only predictor is a valid causal special case. Compute internal carries low to high, schedule recovered A's high time to low and scatter outputs back. Reversing true W tokens internally would leak future answers. If using the original GPT, allow bidirectional attention only within the 65-token prefix, causal attention thereafter. A dense mask may slow SDPA. Neither changing order nor adding a mask alone is likely to clear 0.002 bpb. Look for a low-byte improvement followed by `wordexact_w0`, with `valid_rate` likely zero initially. At R = 4 one fully learned bit per word would save 0.25 bpb if the rest were uniform. This gives the scale of a meaningful gain.

### 3. Teach the operations the predictor actually reuses (P3)

**Use the aligned transformer first, then add structure if needed.** From the training batch build H,S from x and W from `y[:,P−1:]`. Under no-grad, mirror the short torch forward loop in int64 with 32-bit masking and store just new A,E,U. Cross-check the terminal row against S. Do not predict eight shifted copies per round. At R = 4 start even cheaper with E labels from S−H. Predict E from the first part of the network, feed the resulting signed probabilities into later layers alongside the original features, and predict W from those layers. Attach U next only if it localizes a failure. Use the same method at R = 8 for the missing A's and then the earlier E's.

```text
L = CE_bytes(W) + λ × 8 × mean_BCE(intermediate bits)
λ = 0.5 initially, falling to 0.1 over the last third
```

Normalize each family before averaging. Keep intermediate predictions on the actual path to W. Use only predicted intermediates on that path in evaluation. Training a separate (H,W) → S transformer roughly doubles model work, learns the wrong conditional and risks copying S if the prefix is unmasked. Drop it. Forward computation as a label generator is useful. Compare auxiliary accuracy against a detached readout if final loss never moves.

**Escalation for exactness.** If E stalls, replace an unconstrained arithmetic stage with a small shared transformer operating on pairs of 32-bit words. Use a narrow residual stream and attention restricted to the current and preceding group at distance 1, 2, 4, 8, 16 in successive blocks, with separate self and predecessor channels. After the fifth stage shift the outgoing borrow for input zero up by one position, padding bit zero with zero. Predict the difference with a local MLP on that incoming borrow and the two original operand bits. Use a shared pointwise MLP to learn how two groups combine. A fixed gather of the predecessor is a simpler ablation of the attention. Supply positions and the neighbor pattern. Learn the local functions and readout.

* From true operand pairs label the outgoing borrow for each group for incoming borrow 0 and 1. Both are simply comparisons of the masked substrings, with strict and non-strict inequality respectively. Train both cases even when one is rare. Include the difference bits. Sample groups from real pairs and oversample long equal runs using masked operand copies only for local training. Score the untouched batch on W throughout. A learned truth table for the group operation needs coverage of only the three feasible borrow maps per input. Test all nine pairs and both boundary inputs.
* Begin with S minus H. For R = 4 a useful **scaffolded** experiment supplies fixed rotations, Ch and the known offset H[3−t]+H[7−t]+K_t. Call the learned subtractor on (S,H), then on (predicted E, offset), then subtract G computed from predicted E and initial H. Batch all four words together at each stage. For discrete gates, train local operations on true operand pairs on a separate training-only path. Use a straight-through threshold on intermediate bits and keep final difference logits continuous for CE. Explicitly test hard intermediate predictions at evaluation. The gradient is biased and integer torch operations cut it off entirely. For a fixed G stage, detach that branch and rely on direct E supervision upstream. Keep a soft version only if it improves hard accuracy.
* To reduce scaffolding, replace Ch and rotated XOR by shared learned pointwise gates on the gathered bits, supervised on their truth tables from the batch. For R = 8 include Maj and Σ0. Implement addition via the same learned arithmetic with an add/subtract flag and appropriate local labels. Separate a learned-gate result from one with supplied Boolean functions. Never place a complete exact inverse in the prediction path.

This buys intermediate supervision and enough sequential computation for carries. It costs additional passes, activations and possible compile time. Flatten independent word pairs into the batch and share weights across stages. Watch for a teacher-forced primitive that fails on its own inputs. Expect E bit accuracy to move well above 50% first, with a target of >95% and then >99.9% on held-out subtractions. Exact W_0 is the first end-to-end gate because its G needs no predicted E. Perfect W_0 alone saves 2 bpb at R = 4 and raises overall byte accuracy to about 25.3% with uniform guesses elsewhere. If auxiliary gains leave all W probes flat for two runs, stop adding side heads and test the next operation with both true and predicted operands.

### 4. Spend width on composition and updates (P2)

Decouple width from `depth * ASPECT_RATIO` in `build_model_config`. For the 32-column model try **10 blocks, d = 192, three 64-wide heads**, a 4d ReLU² MLP, RMS and QK normalization and ordinary residuals. Tap E after block five. Drop the learned residual scales and the associated optimizer groups. At fixed sequence length the dominant dense block work scales as Ld², about 42% of 6 × 384². At 32 versus 80 positions the projection estimate falls to about 17% for one stream. This is no promise about GPU time. Small matmuls, extra launches, many word streams and 10 serial blocks can dominate. For repeated subtractor calls use a shared five-stage d = 64 or 128 cell and a small input/output MLP. Report both unrolled stages and unique layers.

Start with 128 records on device, one update per batch, no accumulation, and keep evaluation batch size 64. Fall back to 64 training records if peak approaches 5 GB or speed misses 2,000 steps in 300 s (150 ms/update). Preserve the baseline time accounting. Log examples/s and held-out primitive error versus both seconds and updates. The previous small-batch result already argues against buying steps alone.

For the compact model try fused AdamW on FP32 parameters with bf16 autocast, actual peak LR 0.001 for hidden weights and input projection, 0.002 for heads, betas (0.9,0.98), decay 0.01 on matrices only, grad norm clip 1. Warm up for 5% of timed training, hold through 75%, decay linearly to 10% of peak. Remove the custom Muon machinery if this wins or ties. For a controlled comparison retaining Muon start at 0.01 matrix LR, 0.02 for input embeddings if retained and 0.001 for Adam heads, all **after** any width scaling. Keep group assignments exhaustive. Do not apply the GPT embedding LR to a continuous bit projection.

These are starting points. A square-root batch heuristic from 2^19 to 2^13–2^14 would shrink rates by roughly 6–8×, but the number and covariance of supervised bits changed too. Inspect update/weight RMS, clipping frequency and saturated bit logits. Halve LR on persistent clipping or unstable CE. Measure any schedule change at equal wall time. Expect extra depth at roughly 2,000 or more updates for the single stream, near-zero standalone bpb improvement on the old task, and better high-bit and exact-word accuracy if propagation was limiting. Retain a wider model only if it improves those at matched time.

### 5. Use the observed prefix as the choice at R = 9 and 10 (P7)

No enumeration, latent search or prescribed canonical label is needed. Use C2 directly.

```text
k = R−8
first 4k output positions     uniform byte logits
prefix words                 pack x[:, P : P+4k] in BE order
state                        advance H by k rounds using these words
suffix input                 state, terminal row S−H, round offset k
remaining 32 positions       learned eight-round conditional predictions
```

The effective feed-forward output for the suffix is state + (S−H). Use K starting at k. The forward prefix update is a disclosed fixed feature. The suffix may use the complete free prefix only from the first suffix prediction onward. Ignore all suffix inputs for a parallel suffix model. During training the true prefix is already a uniform sample from the conditional choices. During greedy decoding ties pick a reproducible prefix, usually zeros. During sampling any prefix is legal. The eight-word predictor must work for that same choice throughout. Oversample zero prefixes in auxiliary training only if the greedy tie case fails, for example by recomputing S for a zero prefix and the batch's suffix.

This factors the likelihood exactly. An ideal model has floor bpb and validity 1 while matching the generating message with probability 2^(−32k). A point mass on one completed answer would get poor likelihood on other labels. Never give a head the true hidden core before it is revealed by x. Additional same-pair completions require a trusted teacher, multiply training work and are unnecessary initially. For a consistency probe evaluate the same S under several supplied free prefixes on a diagnostic slice, checking each completion with the forward function. Keep official greedy evaluation unchanged. Random-prefix training plus conditional CE rewards a valid completion for **any** choice. A hard verifier reward alone is effectively always zero from scratch.

Cost is k forward steps and a suffix pass. The gain ceiling from eight is 64/R bpb. If a trained eight-round cell transfers, expect suffix `bpb_w*` and `wordexact_w*` to move while free words stay at chance. Look for validity without exactness. Test the offset and conditional input distribution before interpreting a transfer failure. Defer this until R = 8 works.

### 6. Keep differentiable recompression as a late ablation (P5)

A cheap local relaxation exists. Sum soft byte probabilities over values with each bit set to get marginal bit probabilities. With independent bit probabilities p,q,r use AND = pq, XOR = p+q−2pq, Ch = pq+(1−p)r and Maj = pq+pr+qr−2pqr. For a two-input adder with carry probability c use

```text
sum probability = XOR(XOR(p,q),c)
next carry      = pq + c(p+q−2pq) .
```

Rotate by permutation. Discard the final carry. Chain pairwise adders, or propagate a small distribution over carries for multi-operand sums. This is linear in bit width for fixed arity and never allocates a whole-word convolution. Under independence a single adder's marginals can be correct. Reusing operands, rotations and reconverging paths destroys independence. XOR has derivative 1−2q, zero at q = 1/2. A cascade of soft rounds tends toward uninformative marginals with tiny gradients. Teacher-forced logits from different true prefixes also need not describe a coherent sampled message.

If greedy words are already frequently correct, try 0.05 times mean bit BCE on one reconstructed register, using coherent prefix-only predictions, and compare at fixed time to local supervision. Full recompression adds many serial GPU operations and backward storage. Expected early gain is zero or negative. Drop unless greedy validity improves reproducibly without a bpb regression. Use the hard torch verifier for evidence.

## Eight five-minute runs

Stay on the R = 4 branch to remove a confound. Use the existing runs as historical controls. Apply the interface checks and corrected logging throughout. The first run establishes a new architecture baseline, so its change cannot be attributed to any one component. Keep a named parent for each comparison. Subsequent rows change one hypothesis at a time. Charge probes inside training to the budget and keep startup and final evaluation within the existing timeout.

| Run | Change and parent | Decision after one run |
|---|---|---|
| 1 | Aligned prefix-only 10 × 192 model, midpoint E predictions, bit head, compact AdamW recipe, W loss only | Check chance calibration, causal invariance, peak memory and steps. Record W_0 low-byte accuracy. |
| 2 | From 1, supervise the existing midpoint E bottleneck | Require held-out subtraction improvement by significance and borrow length. Check whether W_0 follows. |
| 3 | From 2, replace the first five blocks with the shared local subtraction cell and supervise group borrows | Test all group cases, exact E and high bits. Attribute gains to the supervised cell as a unit. |
| 4 | From 3, reuse that cell for the R = 4 offset and G subtractions with fixed Boolean features | Test hard `wordexact_w0`, then all four words and validity. Compare composed versus isolated accuracy. |
| 5 | From 4, introduce balanced long-borrow examples in the auxiliary stream | Demand fewer long-chain failures on ordinary untouched examples and more exact words. |
| 6 | From better of 4 and 5, change only training batch 128 → 64 (reverse if already at 64) | Compare examples/s, updates, exact E, `byte_acc` and valid hits. Retain the cheaper tie. |
| 7 | From best composed run, replace fixed Boolean gates by supervised pointwise gates if W_0 has hits. Otherwise use this slot for local true-operand training on the first failing stage | Measure the price of removing prior knowledge or close the isolated-to-composed gap. |
| 8 | Repeat the best candidate with a second initialization | Confirm bpb and hit counts. If no W signal, replicate the strongest primitive result and label it partial. |

If run 3 cannot solve isolated subtraction, spend run 4 on a fixed predecessor gather in place of attention and delay composition one slot, dropping the batch test. If the primitive still fails, use the remaining slots for a one-bit full subtractor, then four-bit groups, then 32-bit composition and replication. Train on slices of the same records with the full W metric still reported. Do not escalate to R = 8 on the strength of auxiliary CE alone.

## Long-run demonstration

Use **one 45-minute training allocation per fixed-R branch**, first R = 4 and only after success R = 8. This is a separate research extension. A single official run cannot span two fixed branches or exceed 300 s. For one shared 60-minute training allocation, give R = 4 the first 20 minutes and reserve 40 for a separate R = 8 invocation only if R = 4 passes the demonstration check below. Otherwise finish at R = 4. Scale the phases proportionally. For the 45-minute version use nine consecutive five-minute training segments with model, optimizer, data position, RNG and schedule progress carried in memory in the research driver. Count all updates after the initial compilation allowance. The extension needs a longer external timeout. Report cumulative time and never submit that score as a five-minute result. No edits to `prepare.py`. At the historical 2,000 steps per five minutes this buys about 18,000 updates. Reforecast from measured cell throughput, especially at R = 8.

1. **0–10 min.** Train the shared operation on local operands and all feasible group transitions. Keep full-width and final W losses active. Verify boundaries, long borrows, wraparound and hard bit predictions. Require near-perfect isolated word arithmetic before attributing a plateau to model size.
2. **10–30 min.** At R = 4 train all four word paths together with predicted E. Track W_0, then W_1..3 split by error in their input E's. At R = 8 reuse the proven cell design. Recover A_4,A_3,A_2,A_1 successively from E_8..E_5, then reconstruct U,E and W in parallel where possible. Supervise each recovered A and measure the first wrong stage. Use a fresh initialization for an independent budget claim. If transferring weights instead, declare the prior R = 4 compute and report it as transfer.
3. **30–45 min.** Remove any true operands from composed paths, retain local labels at low weight, anneal LR and evaluate hard rollouts. Keep the original full-precision word packing and frozen tests. If local accuracy is saturated but errors compound, widen the cell only after checking shift wiring and the distribution of rare long propagations. A deterministic solver run outside the model would establish only a reference ceiling.

**What counts.** Under independent equal bit accuracy p, an exact word occurs with probability p^32 and a whole answer with p^(32R). At chance expect only 65,536/2^32 ≈ 0.000015 exact hits for one word. One expected hit at that sample size takes p ≈ 0.707. This estimate depends on independence. Fully correlated errors can change it dramatically. At p = 0.99 the independent whole-answer rates are about 28% and 7.6% for R = 4 and 8. For 90% success the analogous targets are 99.918% and 99.959% per bit. With no independence assumption, the sum of marginal bit error probabilities bounds record failure from above. Budget error over the whole unrolled computation.

A demonstration requires multiple fresh held-out **greedy** preimages verified by `compress_torch`, valid = exact, counts and binomial intervals, and a passed causality audit. Aim for a lower 95% validity bound above 90% for a reliable inverter. Report lesser rates honestly. Repeat on a disjoint validation slice if available as a supplemental check, without substituting it for the fixed evaluation. State which rotations, state routing, arithmetic and Boolean operations were supplied. Remove or randomize the trained cell as a negative control. A learned subtractor inside a supplied walk demonstrates learned arithmetic in a structured inverter. Claim discovery of the walk only if the routing was learned too.

## Do not bother yet

* More head-LR sweeps or `keep` decisions based on the sixth decimal around eight.
* Global attention over hundreds of individual bits, whole-word FFT tables or a second full forward predictor.
* Reversing the scored targets, letting auxiliary labels reach prediction inputs, or optimizing verification by random search.
* Longer unmodified GPT runs before a single held-out arithmetic primitive and a message-word probe improve.

## Round 2

**Next run at R = 4.** Measure E by word and bit. Route one predicted E bit through the known sign change in Q3 as a positive control. Then try the shared cell in Q2 with the same readout. The first test asks whether the model already knows anything useful for W. The second asks whether it can learn the rest of a subtraction.

The current `prepare.py` includes the generator and evaluator missing in the earlier snapshot. This checkout has the baseline `train.py` and the aligned run summaries. I use the supplied description for the midpoint tap and training trace. All proposals below concern the four-round task with independent uniform message words and a known arithmetic solution.

### Q1. Bit zero first, then a test for borrow propagation

Let X = S[7−t], Y = H[7−t], with bit 0 least significant. Conditional on H and earlier rounds, fresh uniform W_t enters E_{t+1} additively, so E_{t+1} and hence X are uniform. In particular X and Y are independent uniform words. Write x_i, y_i for their bits and b_i for the borrow **into** i. The difference bit is x_i XOR y_i XOR b_i. For the low i bits there are equally many strict comparisons in either direction, and ties have probability 2^(−i). Thus

```text
b_0 = 0
q_i = P(b_i = 1) = P(X mod 2^i < Y mod 2^i) = (1 − 2^(−i))/2.
```

**(a) Current pair only.** The best hard prediction is XOR. Accuracy is 1 − q_i = 1/2 + 2^(−i−1). The correlation of the signed XOR with the signed label is 2^(−i). I expect bit 0 first, then bits 1 and 2 if learning depends on this local signal. A shared rule that also reads the preceding pair can improve all high bits together.

**(b) A window of L lower pairs.** Count the deciding unequal pair in L. An unequal pair sets the outgoing borrow to [x < y]. An equal pair passes the incoming borrow through. For i ≤ L the boundary is visible. For i > L only a run of L equal pairs leaves uncertainty, with probability 2^(−L). Guess zero there and miss with conditional probability q_{i−L}. Hence

```text
A_i(L) = 1                                      for i ≤ L
       = 1 − 2^(−L) q_{i−L}
       = 1 − 2^(−L−1) + 2^(−i−1)                for i > L.
```

| Lower pairs L | Bit 0 | Bit 1 | Bit 2 | Bit 3 | High-bit limit |
|---|---:|---:|---:|---:|---:|
| 0 | 1 | .75 | .625 | .5625 | .50 |
| 1 | 1 | 1 | .875 | .8125 | .75 |
| 2 | 1 | 1 | 1 | .9375 | .875 |

With D one-hop propagation steps L = D. With D doubling merges after singleton encoding and a final shift L = 2^D, capped at word width. The midpoint sees five blocks, enough for five merges **if** encoding and readout are separate. Full attention can reach any column in one step. Block count alone implies no particular L.

**What 0.520 says.** At λ = .5 and W CE = ln 256, (7.626 − ln 256)/4 ≈ .520. This inference applies only during that weight phase. Log unweighted held-out BCE and accuracy separately. With h the binary entropy in nats, the optimal window predictor's mean BCE is

```text
C(L) = 2^(−L) / 32 × sum_{j=1}^{31−L} h(q_j).
```

Only unresolved windows contribute. C(0) ≈ .666 and C(1) ≈ .322. So on fresh data .520 would beat even calibrated XOR-only prediction, yet leave much of the first neighbor's information unused. It does **not** identify a chain length or an accuracy. Eight perfect low bits and 24 fair guesses give .75 ln 2 ≈ .520 and 62.5% mean accuracy. So does solving one entire E word and guessing the other three. Uniform calibrated confidence with h(error) = .520 gives about 78.5% accuracy everywhere. My working prediction is a strong low end and weaker, uneven gains elsewhere. Check all four rows before averaging.

On held-out records plot accuracy and BCE by (t,i), then split each column by distance to the nearest lower unequal pair, with a separate all-equal boundary bin. **Depth limitation** predicts nearly perfect decisions within reach, errors concentrated beyond a common distance, and a cutoff that moves outward with depth at comparable updates. At high i even a short window gives a flat above-chance tail. **Weak learning signal** predicts misses even at distance one, word-to-word disparities or a rapid slide toward chance with no moving cutoff. Compare at matched updates and track the same probes over time. A low-to-high slope alone cannot decide this.

### Q2. Minimal shared subtractor

Use three small MLPs and five fixed gathers. Replace the first five blocks of the aligned model, retain the original aligned input projection and the last five blocks. Each group emits two logits for the borrow **out** given incoming borrow 0 or 1. Those two probabilities are the entire state. No learned attention scores, stage embeddings or extra hidden stream are needed.

* Unpack `x[:,1:33]` and `x[:,33:65]` with `pack_words_torch` from `prepare.py`, transposing each result to (B,8). Select columns [7,6,5,4] of S and H in that order for X and Y. Flatten (B,4) to N = 4B, keep nonnegative int64 and unpack bits with shifts 0..31 into (N,32,2) floats in [X,Y] order. The same call accepts any number of independent pairs. Never shift across flattened rows.
* Each MLP is Linear → SiLU → Linear with biases and 32 hidden units. Use `leaf(2→32→2)`, `merge(4→32→2)` and `diff(3→32→1)`. Share parameters across rows and columns, and reuse one merge at every distance. Use logits for BCE and sigmoid probabilities between stages. Keep gradients through the whole cell.
* At width d the group at i ends at i and covers up to d bits toward zero. Its predecessor ends at i−d. Concatenate **current high group first**, lower group second. The desired map is high(low(b)). The gather is equivalent to two separate attention heads each restricted to one source. Copy the current group at i < d. Wrapping would corrupt the boundary.

```text
# X,Y are [N], i = arange(32) on device. bits(U) = ((U[:,None] >> i) & 1).float()
xy = stack([bits(X), bits(Y)], -1)
z = leaf(xy)                                    # [N,32,2]
stages = [(1,z)]
for d in (1,2,4,8,16):
    p = sigmoid(z)
    joined = cat([p[:,d:,:], p[:,:-d,:]], -1)
    z = cat([z[:,:d,:], merge(joined)], 1)
    stages.append((2*d,z))
out0 = sigmoid(z[...,0])                        # borrow out of bits 0..i
incoming = cat([zeros_like(out0[:,:1]), out0[:,:-1]], 1)
e = diff(cat([xy, incoming[...,None]], -1)).squeeze(-1)
return e.view(B,4,32), stages                   # discard final overflow
```

**Labels only, under no-grad.** For each saved width w including 1, use the same endpoint i as above. A borrow out for incoming c occurs iff U < V+c. Use int64 for the mask including width 32.

```text
lo = clamp(i + 1 - w, min=0)
mask = (ones_like(i) << (i + 1 - lo)) - 1
U = (X[:,None] >> lo) & mask
V = (Y[:,None] >> lo) & mask
target[w] = stack([U < V, U <= V], -1).float()
target_E = bits((X - Y) & 0xffffffff).view(B,4,32)
```

Check target_E against the forward trace from H and true W on a training batch. Compute losses **outside** no-grad. Average BCE-with-logits over both cases, rows and columns, then average the six stage losses to get B_group. Start with `CE_W_bytes + 8 λ (BCE_E + B_group)/2` for training means only, keeping the previous λ schedule. Log all three components. Evaluate W alone with the existing masked byte interface.

**Connection.** Transpose `2*sigmoid(e)-1` to (B,32,4), project 4→192 and add to the original (B,32,192) aligned H,S projection with positions before the remaining blocks. Keep the bit-product W head and external BE byte order. No true intermediate, comparison result or W token enters prediction. If needed later, concatenate additional operand pairs on the N axis for independent calls and reuse the same module sequentially for dependent calls.

Before widening, test the four input pairs, the nine ordered combinations of the three feasible maps (00, 01, 11), and all eight local difference cases. Check 0−1, equality and a borrow across a byte boundary. Report exact E words as well as per-stage errors. A good local truth table with poor composed accuracy calls for checking soft probabilities and shift indexing first.

### Q3. A one-bit transfer test

Run `8808198` has `bpb_w0 = 8.000023` and zero exact words. Even W_0, whose Boolean terms use only H, shows no detectable gain. I would first suspect the difficulty of learning the remaining operations. A midpoint loss rewards a readable E representation but gives the later blocks no instructions for combining it with H. The summaries cannot establish gradient starvation or even whether the later blocks directly consume the E logits.

There is an exact masking effect. The four new words E_1 through E_4 are jointly uniform conditional on H by the fresh-word argument in Q1. Given those words and all H words except H[3−t], the missing uniform word still masks W_t additively. Even **perfect** E alone therefore gives no marginal W advantage. At zero logit the expected BCE gradient on a readout weight for feature f is E[(1/2 − target) f]. It vanishes for functions of the true new E words alone. Predicted E and the shared hidden state may also encode H. The per-example gradient remains nonzero, and a feature combining the right operands can correlate with W immediately.

For later words, independent symmetric bit errors with accuracy p would give a three-bit rotated XOR accuracy of `(1 + (2p−1)^3)/2`. At p = .75 that is only .5625 before Ch or borrows. This illustrates attenuation. Actual errors can be correlated, and earlier E errors can affect many columns. There is no threshold requiring near-exact E. At t = 0 even that rotated XOR can be supplied from H.

**Smallest change.** Replace just the W_0 bit-zero logit, at the low bit of its **fourth** BE byte. Let z be the predicted E_1 bit-zero logit. Compute one fixed mask from the prefix, using the definitions in `compress_torch`.

```text
m = lowbit(H[3] XOR H[7] XOR Σ1(H[4]) XOR Ch(H[4],H[5],H[6]) XOR K_LIST[0])
W_logits[:,0,0] = (1 − 2*m) * z
```

Modulo two, subtraction is XOR and no borrow enters. This signed logit has exactly the same BCE against W_0[0] as z has against E_1[0], including its gradient to z. Score it first as a paired readout on the same predictions. If that E bit costs c nats, the saving versus a uniform bit is `(1 − c/ln 2)/16` bpb across the 16 output bytes, up to .0625 bpb. The aggregate E plateau gives no guarantee about this particular bit. Check the equality record by record. This supplies a known part of the solution and demonstrates transfer only on that bit.

To diagnose the original head, freeze the first half and E predictor. Fit matched nonlinear W heads on the midpoint features, then on those features plus predicted E logits, then with the mask added as well. A gain from direct access implicates routing. A gain only with the mask implicates composition. If E_1[0] itself is at chance, fix that primitive first. For a full-word extension, supply the H-only offset for W_0 and reuse the learned cell on predicted E_1 and that offset.

### Q4. Forecast for 30 minutes at depth 16

I expect the extra depth and updates to help E more than W. My forecast for the unchanged midpoint design is held-out E BCE around .45–.55 nats/bit with residual errors even on short chains, W validation within .002 bpb of eight, byte accuracy near 1/256 and zero greedy hits in 8,192 records. Record actual updates and epochs. Thirty minutes is six times the time budget and the deeper step cost is unknown. A falling weighted total as λ decays is weak evidence.

A sustained, leak-checked W gain of at least .002 bpb with E still in that range would falsify my prediction that the unaided downstream layers cannot exploit partial skill at this budget. Check W_0 first and repeat the gain. If E instead becomes nearly exact (over 99% exact words) while W stays flat, the forecast for E fails and downstream composition becomes the priority. A clean shift of the borrow-distance cutoff with depth at matched updates would favor propagation depth over weak local signal. The single long run changes both factors.

### Q5. Keep/discard near the uniform baseline

Predeclare full W `val_bpb` at fixed R and budget as primary. Screen once, then confirm a candidate on three fresh matched candidate/parent seed pairs with identical data order within each pair. On the same 65,536 validation records compute parent minus candidate bpb per record, averaging all scored bytes of each record first. Require a positive gain in every pair, a mean gain of at least .002 bpb and mean candidate bpb ≤ 7.998. Also require a positive lower 95% paired bootstrap bound on the gain, resampling whole record indices jointly across the three pairs after averaging their differences by record. This interval measures validation uncertainty only. Report the three seed gains separately. Reject leaks and failed runs, treat smaller changes as ties and prefer simpler code. Track E, individual bits and word hits as diagnostics only. Reserve inversion claims for replicated, verified greedy hits with counts and denominators.
