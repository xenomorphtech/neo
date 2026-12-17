# Round 2 — from evidence to the next implementation

This is a fresh session in the same repository (round-1 review: `PROPOSALS.md`). Read only files
in this repository; no web search; no training. New evidence since round 1 is in the results
tables below (the R = 1, 4, 8 rows labelled `aligned`, `aligned-auxE`, `bitout2`).

## What the new runs show

1. Every byte-token variant is an *exact* null: with bit-factorised readouts the validation loss is
   ln 256 to four decimals after 1,000–11,000 updates (R = 1, 4, 8).  The leak-free bit-level
   autoregressive output (query/value positions per bit) is also an exact null at R = 1 and R = 4.
2. The aligned bit-column model (your proposal #2: 32 significance columns, 16 words × 7 rotations
   as channels, full attention, no RoPE, bit-product readout, 10 blocks × d = 192, clipped AdamW
   0.001/0.002, 128 records per update, 27 ms/update → ~11,300 updates per 5-minute run) is an
   exact null on the message words at R = 4 and R = 8.
3. **The same model with a midpoint auxiliary head supervised on the new E-register words**
   (labels E_{t+1} = e-register after round t, computed by a torch forward loop on the true H, W;
   loss = CE(W) + λ·8·BCE(E), λ = 0.5 → 0.1) **learns part of the subtraction**: the training total
   moves 8.318 → 7.626 nats/byte and plateaus from update ~2,800, i.e. per-bit BCE on E falls
   0.693 → 0.520 (≈ 0.75 bits/bit) while the W loss stays at ln 256.  The aux target at R = 4 is
   four parallel 32-bit subtractions `E_{t+1} = S[7−t] − H[7−t]`.

### Result tables

### cxinv R=1 (commit, val_bpb, memory_gb, status, description)
    commit	val_bpb	memory_gb	status	description
    5675c12	8.002019	0.6	keep	baseline r1 (ultimate control): GPT d=384 L=6 byte tokens, TBS 2^14, DBS 64 valid_rate=0.0000 exact_rate=0.0000 word_true_rate=0.0000 byte_acc=0.0041 word_exact_rate=0.0000 num_steps=2278
    436377f	8.000004	0.5	keep	r1: BitOutGPT v2 (query/value positions per bit, no leak; per-bit CE), DBS 32 TBS 2^13 valid_rate=0.0000 exact_rate=0.0000 word_true_rate=0.0000 byte_acc=0.0039 word_exact_rate=0.0000 num_steps=2317

### cxinv R=4 (commit, val_bpb, memory_gb, status, description)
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
    f8f634c	8.000714	0.6	discard	r4: prefix-LM mask (bidirectional over [BOS] H S) -- rerun, previous run executed a half-edited working tree valid_rate=0.0000 exact_rate=0.0000 word_true_rate=0.0000 byte_acc=0.0040 word_exact_rate=0.0000 num_steps=2066
    9ee62fb	0.000000	0.0	crash	r4: AlignedGPT (astra #2) bit-aligned columns + rotated wires, full attention, bit-product readout, AdamW recipe; 10xd192 B128
    92e6497	8.000035	0.4	discard	r4: AlignedGPT (astra #2) bit-aligned columns + rotated wires, full attention, bit-product readout, AdamW recipe; 10xd192 B128 valid_rate=0.0000 exact_rate=0.0000 word_true_rate=0.0000 byte_acc=0.0039 word_exact_rate=0.0000 num_steps=11256
    8808198	8.000017	0.4	discard	r4: AlignedGPT + midpoint auxiliary head on new E-register words (astra run 2), lambda 0.5->0.1 valid_rate=0.0000 exact_rate=0.0000 word_true_rate=0.0000 byte_acc=0.0040 word_exact_rate=0.0000 num_steps=11168

### cxinv R=8 (commit, val_bpb, memory_gb, status, description)
    commit	val_bpb	memory_gb	status	description
    b520e1b	0.000000	0.0	crash	baseline r8: GPT d=384 L=6 byte tokens, TBS 2^14, DBS 64
    f9bcf0d	8.000365	0.7	keep	baseline r8: GPT d=384 L=6 byte tokens, TBS 2^14, DBS 64 valid_rate=0.0000 exact_rate=0.0000 word_true_rate=0.0000 byte_acc=0.0040 word_exact_rate=0.0000 num_steps=2564
    166f259	0.000000	0.0	crash	r8: AlignedGPT (astra #2) bit-aligned columns + rotated wires, full attention, bit-product readout, AdamW recipe; 10xd192 B128
    b62f81b	8.000030	0.4	keep	r8: AlignedGPT (astra #2) bit-aligned columns + rotated wires, full attention, bit-product readout, AdamW recipe; 10xd192 B128 valid_rate=0.0000 exact_rate=0.0000 word_true_rate=0.0000 byte_acc=0.0039 word_exact_rate=0.0000 num_steps=11372

## Questions (derivations and specs, no computation)

Q1. **Which bits of a 32-bit difference does a 10-block full-attention column model learn first, and
    what does a plateau at 0.520 nats/bit predict about the per-bit accuracy profile?**  Give the
    expected accuracy as a function of bit significance under (a) independent per-bit learning of
    XOR-only structure (no borrow), (b) borrow chains handled up to length L by depth D.  What
    per-bit accuracy profile would distinguish "depth-limited" from "signal-limited"?
Q2. **Specify the shared local subtractor cell** (your round-1 §3 escalation) precisely enough to
    implement in ~150 lines of PyTorch inside `train.py`: the operand layout, the attention/gather
    pattern over bit groups (distances 1, 2, 4, 8, 16), the borrow labels and how to compute them
    from the batch, the pointwise MLPs, how several 32-bit subtractions are batched and shared,
    and how the cell's output is fed into the aligned trunk.  State the minimal version first.
Q3. **Why does nothing transfer from E to W** in run `aligned-auxE`, given that at R = 4
    `W_t = E_{t+1} − H[3−t] − H[7−t] − Σ1(E_t) − Ch(E_t,E_{t−1},E_{t−2}) − K_t` with E_t (t ≤ 0) known
    from H?  Is the W head starved (shared trunk, midpoint tap), is the remaining composition
    (Σ1/Ch + three more subtractions) simply harder, or is there a reason the W gradient carries no
    signal until E is near-exact?  Propose the smallest change that would let partial E skill
    reduce the W loss.
Q4. **Long run.** A 30-minute depth-16 run of `aligned-auxE` at R = 4 is in progress (~10× the
    updates).  Predict its outcome under your model of the bottleneck, and state what result would
    falsify that model.
Q5. **Keep/discard rule near the floor.** With exact nulls, `val_bpb` differences of 1e-5 are
    meaningless; propose the concrete acceptance rule (metric, replicate count, paired comparison)
    the loop should use from now on, in one paragraph.

## Output

Append a section `## Round 2` to `PROPOSALS.md` (do not edit round-1 text), commit
(`git commit -am "round 2"`). Keep it concrete; pseudocode for Q2 is welcome.
