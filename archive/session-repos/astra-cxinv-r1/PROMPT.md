# Research review: how to make a transformer invert a reduced-round ARX compression function

You are reviewing a small, self-contained machine-learning research framework and
proposing improvements to it. Everything you need is in this repository; **read only
files in this repository** (no web search, no external lookups). If you cite literature,
label it clearly as from memory and unverified. No training needs to be run; this is an
analysis-and-proposal task.

## The benchmark (files: TASK.md, prepare.py, train.py, program.md)

A pure function-inversion problem with synthetic data. An instance is a 64-byte message
block `W[0..15]` (words `0..R-1` uniform, the rest zero) compressed `R` times from a
uniform chaining value `H` with a standard 256-bit ARX compression function
(Merkle–Damgård; 8 x 32-bit state words; per round `T1 = h + Σ1(e) + Ch(e,f,g) + K_t + W_t`,
`T2 = Σ0(a) + Maj(a,b,c)`; only the first R of the 64 standard rounds are kept; the
output is `S = H + C_R(H, W)` with the usual feed-forward). The round constants and the
vectorised reference implementation are in `prepare.py` (validated against the standard
library at R = 64 and against a scalar implementation).

A GPT-style model (nanochat-derived: RoPE, QK-norm, value embeddings, relu² MLP,
Muon+AdamW) reads `[BOS] H (32 byte tokens) S (32 byte tokens)` and must predict the
message words `W[0..R-1]` (4R bytes) autoregressively. Metric `val_bpb` = bits per byte
of the output (uniform = 8.000). Proof metrics: `valid_rate` (greedy output W' satisfies
`H + C_R(H, W') == S`, checked on the GPU by a torch implementation of the function),
`exact_rate` (W' == W), per-word rates. Training: a fixed 5-minute wall-clock budget on
one 6 GB consumer GPU (RTX 3050), ~2,000 optimizer steps of ~130 instances each at the
baseline configuration; only `train.py` may change; `prepare.py` is frozen. `program.md`
is the protocol the autonomous researcher follows. R is fixed per branch; results for
R = 4, 8, 9, 10 are below.

## Current state (files: results/*.tsv, results/*.txt)

## cxinv R=4  (columns: commit, val_bpb, memory_gb, status, description)
commit	val_bpb	memory_gb	status	description
554e531	0.000000	0.0	crash	baseline r4 (positive control): GPT d=384 L=6 byte tokens, TBS 2^14, DBS 64
df3771c	8.000669	0.6	keep	baseline r4 (positive control): GPT d=384 L=6 byte tokens, TBS 2^14, DBS 64 valid_rate=0.0000 exact_rate=0.0000 word_true_rate=0.0000 byte_acc=0.0040 word_exact_rate=0.0000 num_steps=2093
b783b73	8.000038	0.6	keep	r4: factorised bit head (byte logit = sum of 8 per-bit scores -> per-bit CE signal) valid_rate=0.0000 exact_rate=0.0000 word_true_rate=0.0000 byte_acc=0.0039 word_exact_rate=0.0000 num_steps=1798
30831b0	8.000000	0.7	keep	r4: bit-factorised embedding + factorised bit head valid_rate=0.0000 exact_rate=0.0000 word_true_rate=0.0000 byte_acc=0.0039 word_exact_rate=0.0000 num_steps=1580
5878f3e	8.000862	0.6	discard	r4: TOTAL_BATCH_SIZE 2^13 (2x optimizer steps per run) valid_rate=0.0000 exact_rate=0.0000 word_true_rate=0.0000 byte_acc=0.0040 word_exact_rate=0.0000 num_steps=4866
78a524c	8.000005	0.6	discard	r4: UNEMBEDDING_LR 0.02, EMBEDDING_LR 0.3 valid_rate=0.0000 exact_rate=0.0000 word_true_rate=0.0000 byte_acc=0.0040 word_exact_rate=0.0000 num_steps=2075
cad5401	8.000631	0.6	discard	r4: bit-factorised input embedding (sum of 8 per-bit vectors) valid_rate=0.0000 exact_rate=0.0000 word_true_rate=0.0000 byte_acc=0.0040 word_exact_rate=0.0000 num_steps=2075
f8f634c	0.000000	0.0	crash	r4: prefix-LM mask (bidirectional over [BOS] H S)
fa30e11	0.000000	0.7	invalid(leak)	r4 [INVALID: target leaked into the prediction position; superseded by bitout2]: BitOutGPT v1 valid_rate=0.0000 exact_rate=0.0000 word_true_rate=0.0000 byte_acc=0.9377 word_exact_rate=0.7509 num_steps=1579
8faa7e5	8.000029	1.0	discard	r4: BitOutGPT v2 (query/value positions per bit, no leak; per-bit CE), DBS 32 TBS 2^13 valid_rate=0.0000 exact_rate=0.0000 word_true_rate=0.0000 byte_acc=0.0039 word_exact_rate=0.0000 num_steps=1015

## cxinv R=8  (columns: commit, val_bpb, memory_gb, status, description)
commit	val_bpb	memory_gb	status	description
b520e1b	0.000000	0.0	crash	baseline r8: GPT d=384 L=6 byte tokens, TBS 2^14, DBS 64
f9bcf0d	8.000365	0.7	keep	baseline r8: GPT d=384 L=6 byte tokens, TBS 2^14, DBS 64 valid_rate=0.0000 exact_rate=0.0000 word_true_rate=0.0000 byte_acc=0.0040 word_exact_rate=0.0000 num_steps=2564

## cxinv R=9  (columns: commit, val_bpb, memory_gb, status, description)
commit	val_bpb	memory_gb	status	description
af96ecd	0.000000	0.0	crash	baseline r9: GPT d=384 L=6 byte tokens, TBS 2^14, DBS 64

## cxinv R=10  (columns: commit, val_bpb, memory_gb, status, description)
commit	val_bpb	memory_gb	status	description
602e24a	0.000000	0.0	crash	baseline r10: GPT d=384 L=6 byte tokens, TBS 2^14, DBS 64

(Raw per-run summaries are in results/*.txt.)

A companion record-level experiment (three chained blocks with a constant first block;
the second and third blocks carry the unknown words) sits at exactly the uniform floor
(8.000293 bpb on all three 32-byte fields) after a 5-minute run — as the structure
below predicts: one field never reaches a 8-round digest, and the other two are 512 bits
against a 256-bit digest, so every per-byte marginal is uniform.

## Part 1 — check or refute these claims (derivations, no computation needed)

C1. With the chaining value H known, the R-round compression is *uniquely invertible by a
    deterministic backward walk for R ≤ 8*: from S subtract H (register state), then for
    t = R-1..0 use `T2_t = Σ0(a_t)+Maj(a_t,b_t,c_t)` with `(a_t,b_t,c_t) = (b_{t+1},c_{t+1},d_{t+1})`,
    `T1_t = a_{t+1} − T2_t` where `a_{t+1}` is reachable by shifts from the output row
    (`a_u = b_{u+1} = c_{u+2} = d_{u+3}`, `e_u = f_{u+1} = g_{u+2} = h_{u+3}`) or by
    `a_{t+1} = (e|f|g|h)_R − T1_{t+4}`, then `d_t = e_{t+1} − T1_t`,
    `h_t = d_{t−4} + T1_{t−4}` (initial-state words for t < 4), and
    `W_t = T1_t − h_t − Σ1(e_t) − Ch(e_t,f_t,g_t) − K_t`.  For R = 9 the relation
    `a_{t+1} = h_{t+8} − T1_{t+4}` becomes circular for t = R−9 and the walk stalls.
C2. For R = 8+k the undetermined core is exactly the d-register words at times 4..4+k−1
    (k x 32 bits); every assignment of them completes the walk to a valid preimage, so
    each instance has exactly 2^(32k) preimages and no W word is individually determined.
    Bayes floor on val_bpb: 0 for R ≤ 8, 8k/R above (0.889 at R=9, 1.600 at R=10).
C3. Learning the walk means learning, per output word, a composition of ~R nested 32-bit
    modular additions/subtractions with XOR/AND/rotate terms — i.e. the model's real
    obstacle is exact 32-bit carry propagation, not information.  If a transformer can
    only represent modular addition through Fourier/circular-convolution features of
    the *whole* word, 32-bit words are out of reach; if it can do per-bit carry
    propagation across positions (grade-school addition), depth/positions matter more
    than width.  Which picture applies to this architecture (byte tokens, RoPE,
    6 layers, d=384), and what does it predict for the R=4 control?
C4. For the record-level companion experiment the per-byte marginals of the two
    determined-but-underdetermined fields are exactly uniform, so no non-autoregressive
    or marginal-guessing model can beat 8.000 there; an autoregressive model could in
    principle reach 8·(2/3)+0 ≈ 5.33 only by learning the second block's walk
    conditionally on its own previous outputs.  Confirm or refute.
C5. With a 260-symbol vocabulary and near-zero initial logits the loss starts at
    log2(260) = 8.022; the first thing the model learns is to suppress the 4 reserved
    symbols.  Any value below 8.000 is real structure.  The baseline's slow approach to
    8.000 from above is consistent with a too-slow output head (Adam lr 0.004·(d/768)^-½
    for the unembedding, tuned for smooth LM distributions), not with learning.

## Part 2 — proposals (the deliverable)

Propose concrete, prioritized improvements to the *learning framework*: input/output
representation, architecture, objective, optimization, training curriculum within the
rules, and the research protocol itself. Constraints:

- only `train.py` changes; data are fixed byte tokens in; `model(x, y)` → scalar loss and
  `model(x)` → logits over the fixed positions; the model may re-represent bytes
  internally (bit/nibble unpacking, learned per-bit embedders, extra positions through
  internal reshaping, auxiliary heads with targets computable from the batch on the GPU,
  including the *forward* function's intermediate states);
- 5-minute budget, ≈6 GB, one consumer GPU; say for each proposal whether it buys more
  steps, more depth per token, or a better-conditioned signal, and what it costs;
- simplicity is a criterion: say what to delete as well as what to add.

For each proposal give: mechanism (why it should lower val_bpb / raise valid_rate),
the concrete change in `train.py` (description or short pseudocode; do not implement),
expected effect size, risk, and the diagnostic that should move within one run
(`byte_acc`, `wordexact_w*`, `valid_rate`). Then give a suggested experiment order for
the next 8 runs, and a separate plan for one long run (30–60 minutes) that would
constitute a *demonstration of inversion* at R = 4 and then R = 8 (what has to be true
for a 32-bit-exact output to appear at all: capacity, steps, representation?).

Answer specifically:
P1. Input/output representation: byte tokens vs bit tokens (sequence grows ~4x) vs
    nibbles vs a learned per-bit linear embedding (current experiment: embedding =
    sum of 8 per-bit vectors).  For 32-bit modular arithmetic, which representation
    gives the best signal per FLOP at this scale, and should the output head be
    factorised over bits as well?
P2. Depth vs width vs steps for a task that is a deep arithmetic circuit (R ≤ 8 rounds
    of ARX on 256 bits): what model shape would you try at ~2,000 steps, and what batch
    size / LR / schedule (the LRs were tuned for 2^19 tokens/step; we use 2^13–2^14)?
P3. Auxiliary objectives computable on the GPU from the batch (the forward map is
    cheap to implement in torch): predicting the forward function (H, W) → S, or the
    intermediate register states / T1_t, as auxiliary heads.  Which of these would
    actually help the inversion rather than just consume compute?
P4. Should the decoder emit the words in a different order (W_{R-1} first, which the
    walk determines first from the output; or low bytes before high bytes), given C1/C3?
P5. A differentiable surrogate of the function for self-consistency training: modular
    addition is a circular convolution, XOR/AND act bitwise on bit probabilities.
    Is there a tractable differentiable relaxation of the R-round compression that
    could provide a "recompute-and-compare" loss on soft byte outputs, and would it
    be worth its compute at this scale?
P6. The research protocol in `program.md` (one idea per 5-minute run, keep/discard on
    val_bpb, noise band 0.002): what would you change so the loop converges faster and
    does not chase noise — in particular, should keep/discard be decided on valid_rate
    or byte_acc rather than val_bpb once the loss is near 8.0?
P7. Past round 8 (R = 9, 10): given C2, a correct model must choose a consistent core
    and walk the rest.  Is there a training signal that rewards *consistency* without
    prescribing the choice — e.g. sampling several valid preimages per instance and
    teaching the model the walk-conditional distribution p(W | H, S, core)?

## Output

Write `PROPOSALS.md` in this repository: Part 1 verdicts with derivations, Part 2
proposals numbered and ordered, a short "do not bother" list, the 8-run plan and the
long-run plan. Commit it (`git add PROPOSALS.md && git commit -m "proposals"`). Do not
modify any other file. Keep the document concrete; equations where they carry weight.
