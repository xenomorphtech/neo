# Research review: how to lower the loss of a learned inversion benchmark

You are reviewing a small, self-contained machine-learning research framework and
proposing improvements to it. Everything you need is in this repository; **read only
files in this repository** (no web search, no external lookups). If you cite literature,
label it clearly as from memory and unverified.

## The benchmark (files: TASK.md, prepare.py, train.py, program.md)

A pure function-inversion problem with synthetic data. Records are
`PREFIX(64 fixed bytes) | A(32) | B(32) | C(32)`, the three fields independent uniform
256-bit strings. The target function F8 is an 8-round ARX compression function of the
SHA-256 family (standard IV, round constants and padding; 3 chained 64-byte blocks). A
GPT-style model reads `[BOS] digest(32 byte tokens)` and must predict the 96 bytes
`A|B|C` autoregressively. Metric: `val_bpb` = bits per byte of the 96 target bytes
(uniform = 8.000; information floor ≈ 5.333, see TASK.md). Training runs for a fixed
5-minute wall-clock budget on one 6 GB GPU (RTX 3050); only `train.py` may change;
`prepare.py` (data, masking, `evaluate_bpb`) is frozen. `program.md` is the protocol
the autonomous researcher follows.

## Current state (files: results.tsv, runs/*.txt)

RESULTS_PLACEHOLDER

## Part 1 — check or refute these claims (no training needs to be run)

Give a verdict (confirmed / refuted / partially, with the derivation) for each:

C1. With 8 rounds only message words W[0..7] of each block reach the digest; block 2 is
    `A|B` so B is independent of the digest and its Bayes floor is exactly 8.000 bpb.
C2. A and C carry 512 bits against a 256-bit digest, so H(A, C | digest) ≈ 256 bits and
    the floor is ≈ 4 bpb on each of A and C (≈ 5.333 overall).
C3. An autoregressive decoder is essential here, not optional: because the posterior
    over (A, C) given a digest is spread over ≈ 2^256 modes, every *marginal*
    p(byte_i | digest) is ≈ uniform, so a non-autoregressive model that predicts each
    byte independently is stuck at 8 bpb, while an autoregressive model can in
    principle approach 4 bpb by learning p(byte_i | digest, byte_<i). If true, say what
    this implies for a model that can only afford a tiny number of gradient steps: is
    there *any* first-order signal at 8 rounds, or is the gradient signal on the
    learnable structure second-order (only visible once the model already tracks
    earlier bytes)?
C4. Bit-level dependency of the 8-round output: addition mod 2^32 propagates information
    upward (carries) but never downward, XOR/AND are bitwise, and rotations move bits
    across positions. Derive, for the digest bytes, which output bits are functions of
    the fewest input bits of A and C, and therefore which target bytes (and which bit
    order within a byte) a decoder should predict first to see the strongest signal.
    In particular: is the *last* compression (block 3, fixed padding words W[8..15])
    easier to read than block 2, and does the chaining value H2 (which the model must
    recover before anything about A) make A strictly harder than C?
C5. "Zero skill = 8.000": with a 260-token vocabulary and near-zero initial logits the
    loss starts at log2(260) = 8.022 and the first thing the model learns is to never
    emit the 4 reserved tokens; any value below 8.000 is real structure.

## Part 2 — proposals (the actual deliverable)

Propose concrete, prioritized improvements to the *learning framework* — architecture,
input/output representation, objective, optimization, and the research protocol itself.
Constraints that every proposal must respect:

- only `train.py` changes; data are fixed byte tokens in, `model(x, y)` → scalar loss and
  `model(x)` → logits over 128 positions; the model may re-represent bytes internally
  (e.g. unpack to bits/nibbles, add auxiliary heads, compute auxiliary targets from the
  batch on the GPU);
- 5-minute budget, ≈ 6 GB of memory, one consumer GPU; a proposal must say whether it
  buys more *steps*, more *depth per token*, or a *better-conditioned signal*;
- simplicity is a criterion: say what to delete as well as what to add.

For each proposal give: the mechanism (why it should lower val_bpb), the concrete change
in `train.py` (a few lines of description or pseudocode is enough — do not implement),
the expected size of the effect, the risk, and how to tell within one 5-minute run
whether it worked (which per-field diagnostic should move). Then give a suggested
experiment order for the next 8 runs.

Also answer specifically:
P1. Input representation: byte tokens vs bit tokens (8× sequence) vs nibbles vs a learned
    per-bit linear embedding of the 256 digest bits with 32-bit-word structure. Which
    gives the best signal per FLOP at this scale?
P2. Depth vs width vs steps on a 3050 for a task that is inherently sequential
    (invert 3 chained compressions): what model shape would you try, and what batch
    size / LR schedule (the current LRs were tuned for 2^19 tokens/step; we use 2^14)?
P3. Auxiliary objectives computable on the GPU from the batch alone (the forward map
    record → digest is cheap to implement in torch): which auxiliary loss, if any,
    would actually help the inversion rather than just consume compute?
P4. Should the decoder predict the fields in a different order (C before A, low bits
    before high bits, or interleaved), given C4?
P5. The research protocol in `program.md` (one idea per 5-minute run, keep/discard on
    val_bpb, noise band 0.002): what would you change so that the loop converges faster
    and does not chase noise?

## Output

Write `PROPOSALS.md` in this repository: Part 1 verdicts with derivations, Part 2
proposals numbered and ordered, a short "do not bother" list, and the 8-run plan.
Commit it (`git add PROPOSALS.md && git commit -m "proposals"`). Do not modify any
other file. Do not run training. Keep the document concrete; equations where they
carry weight, no padding.
