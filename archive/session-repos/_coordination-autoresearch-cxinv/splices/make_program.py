p_in = "/home/sdancer/autoresearch/program.md"
p = "/home/sdancer/.hermes/cache/scratch/cxinv-docs/program.md"
s = open(p_in).read()
reps = [
("""This is an experiment in having an LLM do its own research on a fixed benchmark:
**lower the validation loss of a learned inversion of 8-round SHA-256 over BIP-340
challenge records** (the publicly known input parts R, P, m of a Schnorr signature).
Read `TASK.md` for the problem definition and the structural facts; this file is the
operating protocol for the researcher.""",
"""This is an experiment in having an LLM do its own research on a fixed benchmark:
**lower the validation loss — and raise the valid-inversion rate — of a learned
inversion of the ROUNDS-round SHA-256 compression function with known chaining
value** (the per-block core of the BIP-340 challenge hash; see TASK.md).
Read `TASK.md` for the problem definition and the structural facts; this file is the
operating protocol for the researcher."""),
("""4. **Verify data exists**: Check that `~/.cache/autoresearch-r8inv/` contains `train_8r.npy` and `val_8r.npy`. If not, run `uv run prepare.py` (≈ 20 s, prints a self-test that must pass).""",
"""4. **Verify data exists**: Check that `~/.cache/autoresearch-cxinv-r<ROUNDS>/` contains `train_<ROUNDS>r.npy` and `val_<ROUNDS>r.npy`. If not, run `.venv/bin/python prepare.py` (≈ 10 s, prints a self-test that must pass)."""),
("""## The metric

`val_bpb` = cross-entropy, in bits per byte, of the 96 target bytes (A || B || C) given
the 32-byte digest, on the fixed validation set (65,536 records). A uniform guesser
scores exactly **8.0**. Lower is better. The digest tokens themselves are never scored.

Keep in mind what the number means: the three fields have different floors (see
TASK.md). A change that only reshapes the loss on an unlearnable field is not progress
on the learnable structure — always read the per-field lines (`bpb_A`, `bpb_B`, `bpb_C`,
`acc_*`, `exactA_*`) that the summary prints next to `val_bpb`.""",
"""## The metric

`val_bpb` = cross-entropy, in bits per byte, of the 4·ROUNDS output bytes given
(H, S), on the fixed validation set (65,536 instances). A uniform guesser scores
exactly **8.0**; the Bayes floor is 0 for ROUNDS ≤ 8 and 8·(ROUNDS−8)/ROUNDS above.
Lower is better. The (H, S) tokens themselves are never scored.

The **proof metrics** printed next to it are what the research is about:
`valid_rate` (greedy output is a verified preimage), `exact_rate` (all words right),
`word_true_rate`, `byte_acc`, per-word `bpb_w*` / `wordexact_w*`.  A val_bpb gain that
does not move byte_acc/word rates is a calibration change, not inversion; a change that
moves the per-word rates at the *last* words (which the walk determines first from the
output) before the first words is the signature of the walk being learned."""),
("""Each experiment runs on a single GPU (here: an RTX 3050 with 6 GB). The training script
runs for a **fixed time budget of 5 minutes** (wall clock training time, excluding
startup/compilation). You launch it simply as: `uv run train.py`.""",
"""Each experiment runs on a single GPU (here: an RTX 3050 with 6 GB). The training script
runs for a **fixed time budget of 5 minutes** (wall clock training time, excluding
startup/compilation). You launch it simply as: `.venv/bin/python train.py`."""),
("""```
---
val_bpb:          7.987654
acc_A             0.004321
...
training_seconds: 300.1""", """```
---
val_bpb:          7.987654
rounds:           8
valid_rate:       0.000000
exact_rate:       0.000000
word_true_rate:   0.001234
byte_acc:         0.004321
...
training_seconds: 300.1"""),
("""grep "^val_bpb:\\|^bpb_\\|^acc_\\|^peak_vram_mb:" run.log""",
 """grep "^val_bpb:\\|^valid_rate:\\|^exact_rate:\\|^word_true_rate:\\|^byte_acc:\\|^peak_vram_mb:" run.log"""),
("""4. Run the experiment: `uv run train.py > run.log 2>&1`""", """4. Run the experiment: `.venv/bin/python train.py > run.log 2>&1`"""),
("""5. Read out the results: `grep "^val_bpb:\\|^bpb_\\|^acc_\\|^exactA_\\|^peak_vram_mb:" run.log`""",
 """5. Read out the results: `grep "^val_bpb:\\|^valid_rate:\\|^exact_rate:\\|^word_true_rate:\\|^byte_acc:\\|^peak_vram_mb:" run.log`"""),
("""5. short text description of what this experiment tried (include the per-field bpb_A/bpb_C if informative)""",
 """5. short text description of what this experiment tried (include valid_rate / byte_acc if informative)"""),
("""a1b2c3d	8.000000	1.0	keep	baseline
b2c3d4e	7.995000	1.1	keep	two decoder-only passes over the digest prefix
c3d4e5f	8.004000	1.0	discard	switch to GeLU activation
d4e5f6g	0.000000	0.0	crash	4x model width (OOM)""", """a1b2c3d	8.000000	1.0	keep	baseline
b2c3d4e	7.995000	1.1	keep	bit-token inputs for H and S (byte_acc 0.0039 -> 0.0061)
c3d4e5f	8.004000	1.0	discard	switch to GeLU activation
d4e5f6g	0.000000	0.0	crash	4x model width (OOM)"""),
("""The experiment runs on a dedicated branch (e.g. `autoresearch/dec17`).""", """The experiment runs on a dedicated branch (e.g. `cxinv/r8`)."""),
("""Architecture: the model must move 256 bits of digest information into 768 bit-decisions;
think about how many sequential steps of computation that needs (depth vs width), how the
digest is presented (byte tokens vs bit tokens vs learned embedders), whether the
autoregressive decoder should see the digest through a prefix-LM mask or a separate
encoder, positional encodings (the fields are positional by construction), and whether
the 96 output positions should share computation (parallel heads) rather than a
serial decode.  Optimization: the batch is tiny (128 records/step) relative to the LR
schedule that was tuned for 32K records/step, so LR, warmup and warmdown shapes matter.
Curriculum: auxiliary tasks (predict the digest from the record = the forward function;
predict intermediate state words) can be added in `train.py` only if computable from the
batch on the GPU — no extra data files.""",
"""Representation: the model must move 512 bits (H, S) into 4·ROUNDS exact byte decisions
through 32-bit modular arithmetic; think about how (H, S) are presented (byte tokens vs
bit tokens vs nibbles vs learned per-bit embedders), whether word structure (4 bytes =
one 32-bit word) should be explicit, and the order in which output words are emitted
(TASK.md, Structure: the walk recovers later words first).  Architecture: depth vs width
for a fixed FLOP budget; prefix-LM (bidirectional over [BOS] H S) vs causal; whether
intermediate forward states (T1_t, register words — computable on the GPU from the
batch) make useful auxiliary targets.  Optimization: the batch is tiny (128-170
instances/step) relative to the LR schedule tuned for 2^19 tokens/step, so LR, warmup
and warmdown shapes matter; the step rate is the binding constraint (~6,900 steps/run)."""),
]
missing = []
for a, b in reps:
    if a not in s:
        missing.append(a[:70])
    s = s.replace(a, b)
s = s.replace("# autoresearch — task r8inv", "# autoresearch — task cxinv (ROUNDS fixed per branch)")
open(p, "w").write(s)
print("program.md written:", len(s), "chars; leftover r8inv:", "r8inv" in s, "; leftover 'uv run':", "uv run" in s, "; missing:", missing)
