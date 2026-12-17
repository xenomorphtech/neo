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
f8f634c	8.000714	0.6	discard	r4: prefix-LM mask (bidirectional over [BOS] H S) -- rerun, previous run executed a half-edited working tree valid_rate=0.0000 exact_rate=0.0000 word_true_rate=0.0000 byte_acc=0.0040 word_exact_rate=0.0000 num_steps=2066
9ee62fb	0.000000	0.0	crash	r4: AlignedGPT (astra #2) bit-aligned columns + rotated wires, full attention, bit-product readout, AdamW recipe; 10xd192 B128
92e6497	8.000035	0.4	discard	r4: AlignedGPT (astra #2) bit-aligned columns + rotated wires, full attention, bit-product readout, AdamW recipe; 10xd192 B128 valid_rate=0.0000 exact_rate=0.0000 word_true_rate=0.0000 byte_acc=0.0039 word_exact_rate=0.0000 num_steps=11256
8808198	8.000017	0.4	discard	r4: AlignedGPT + midpoint auxiliary head on new E-register words (astra run 2), lambda 0.5->0.1 valid_rate=0.0000 exact_rate=0.0000 word_true_rate=0.0000 byte_acc=0.0040 word_exact_rate=0.0000 num_steps=11168

## cxinv R=8  (columns: commit, val_bpb, memory_gb, status, description)
commit	val_bpb	memory_gb	status	description
b520e1b	0.000000	0.0	crash	baseline r8: GPT d=384 L=6 byte tokens, TBS 2^14, DBS 64
f9bcf0d	8.000365	0.7	keep	baseline r8: GPT d=384 L=6 byte tokens, TBS 2^14, DBS 64 valid_rate=0.0000 exact_rate=0.0000 word_true_rate=0.0000 byte_acc=0.0040 word_exact_rate=0.0000 num_steps=2564
166f259	0.000000	0.0	crash	r8: AlignedGPT (astra #2) bit-aligned columns + rotated wires, full attention, bit-product readout, AdamW recipe; 10xd192 B128
b62f81b	8.000030	0.4	keep	r8: AlignedGPT (astra #2) bit-aligned columns + rotated wires, full attention, bit-product readout, AdamW recipe; 10xd192 B128 valid_rate=0.0000 exact_rate=0.0000 word_true_rate=0.0000 byte_acc=0.0039 word_exact_rate=0.0000 num_steps=11372

## cxinv R=9  (columns: commit, val_bpb, memory_gb, status, description)
commit	val_bpb	memory_gb	status	description
af96ecd	0.000000	0.0	crash	baseline r9: GPT d=384 L=6 byte tokens, TBS 2^14, DBS 64

## cxinv R=10  (columns: commit, val_bpb, memory_gb, status, description)
commit	val_bpb	memory_gb	status	description
602e24a	0.000000	0.0	crash	baseline r10: GPT d=384 L=6 byte tokens, TBS 2^14, DBS 64
