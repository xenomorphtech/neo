# autoresearch — task cxinv (ROUNDS fixed per branch)

This is an experiment in having an LLM do its own research on a fixed benchmark:
**lower the validation loss — and raise the valid-inversion rate — of a learned
inversion of the ROUNDS-round ARX compression function with known chaining
value** (see TASK.md).
Read `TASK.md` for the problem definition and the structural facts; this file is the
operating protocol for the researcher.

## Setup

To set up a new experiment, work with the user to:

1. **Agree on a run tag**: propose a tag based on today's date (e.g. `dec17`). The branch `autoresearch/<tag>` must not already exist — this is a fresh run.
2. **Create the branch**: `git checkout -b autoresearch/<tag>` from current master.
3. **Read the in-scope files**: The repo is small. Read these files for full context:
   - `TASK.md` — the problem, the record layout, what is and is not learnable.
   - `prepare.py` — fixed constants, data generation, dataloader, evaluation. Do not modify.
   - `train.py` — the file you modify. Model architecture, optimizer, training loop.
4. **Verify data exists**: Check that `~/.cache/autoresearch-cxinv-r<ROUNDS>/` contains `train_<ROUNDS>r.npy` and `val_<ROUNDS>r.npy`. If not, run `.venv/bin/python prepare.py` (≈ 10 s, prints a self-test that must pass).
5. **Initialize results.tsv**: Create `results.tsv` with just the header row. The baseline will be recorded after the first run.
6. **Confirm and go**: Confirm setup looks good.

Once you get confirmation, kick off the experimentation.

## The metric

`val_bpb` = cross-entropy, in bits per byte, of the 4·ROUNDS output bytes given
(H, S), on the fixed validation set (65,536 instances). A uniform guesser scores
exactly **8.0**; the Bayes floor is 0 for ROUNDS ≤ 8 and 8·(ROUNDS−8)/ROUNDS above.
Lower is better. The (H, S) tokens themselves are never scored.

The **proof metrics** printed next to it are what the research is about:
`valid_rate` (greedy output is a verified preimage), `exact_rate` (all words right),
`word_true_rate`, `byte_acc`, per-word `bpb_w*` / `wordexact_w*`.  A val_bpb gain that
does not move byte_acc/word rates is a calibration change, not inversion; a change that
moves the per-word rates at the *last* words (which the walk determines first from the
output) before the first words is the hallmark of the walk being learned.

## Experimentation

Each experiment runs on a single GPU (here: an RTX 3050 with 6 GB). The training script
runs for a **fixed time budget of 5 minutes** (wall clock training time, excluding
startup/compilation). You launch it simply as: `.venv/bin/python train.py`.

**What you CAN do:**
- Modify `train.py` — this is the only file you edit. Everything is fair game: model architecture, optimizer, hyperparameters, training loop, batch size, model size, data augmentation that can be done on the GPU from the loaded batch, auxiliary losses, etc.

**What you CANNOT do:**
- Modify `prepare.py`. It is read-only. It contains the fixed evaluation, data loading and training constants (time budget, sequence length, etc).
- Install new packages or add dependencies. You can only use what is already in `pyproject.toml`.
- Modify the evaluation harness. The `evaluate_bpb` function in `prepare.py` is the ground truth metric. The model must keep the call interface `model(inputs, targets)` → scalar loss and `model(inputs)` → logits `(B, T, vocab)` over the 128 input positions.

**The goal is simple: get the lowest val_bpb.** Since the time budget is fixed, you don't need to worry about training time — it's always 5 minutes. Everything is fair game: change the architecture, the optimizer, the hyperparameters, the batch size, the model size. The only constraint is that the code runs without crashing and finishes within the time budget.

**VRAM** is a hard constraint on this machine: 6 GB. Runs that exceed it crash (OOM). The baseline uses ≈ 1 GB, so there is headroom, but a model must never assume more than ~5 GB.

**Simplicity criterion**: All else being equal, simpler is better. A small improvement that adds ugly complexity is not worth it. Conversely, removing something and getting equal or better results is a great outcome — that's a simplification win. When evaluating whether to keep a change, weigh the complexity cost against the improvement magnitude. A 0.001 val_bpb improvement that adds 20 lines of hacky code? Probably not worth it. A 0.001 val_bpb improvement from deleting code? Definitely keep. An improvement of ~0 but much simpler code? Keep.

**Noise**: differences below ~0.002 val_bpb between two runs of the *same* code are expected only through nondeterministic kernels; the seed, data order and val set are fixed. When a change is within that band, call it neutral (and prefer the simpler code) rather than "keep"ing it.

**The first run**: Your very first run should always be to establish the baseline, so you will run the training script as is.

## Output format

Once the script finishes it prints a summary like this:

```
---
val_bpb:          7.987654
rounds:           8
valid_rate:       0.000000
exact_rate:       0.000000
word_true_rate:   0.001234
byte_acc:         0.004321
...
training_seconds: 300.1
total_seconds:    325.9
peak_vram_mb:     1024.2
mfu_percent:      39.80
total_tokens_M:   49.6
num_steps:        3800
num_params_M:     10.7
depth:            6
```

Note that the script is configured to always stop after 5 minutes, so depending on the computing platform of this computer the numbers might look different. You can extract the key metrics from the log file:

```
grep "^val_bpb:\|^valid_rate:\|^exact_rate:\|^word_true_rate:\|^byte_acc:\|^peak_vram_mb:" run.log
```

## Logging results

When an experiment is done, log it to `results.tsv` (tab-separated, NOT comma-separated — commas break in descriptions).

The TSV has a header row and 5 columns:

```
commit	val_bpb	memory_gb	status	description
```

1. git commit hash (short, 7 chars)
2. val_bpb achieved (e.g. 8.000000) — use 0.000000 for crashes
3. peak memory in GB, round to .1f (e.g. 1.0 — divide peak_vram_mb by 1024) — use 0.0 for crashes
4. status: `keep`, `discard`, or `crash`
5. short text description of what this experiment tried (include valid_rate / byte_acc if informative)

Example:

```
commit	val_bpb	memory_gb	status	description
a1b2c3d	8.000000	1.0	keep	baseline
b2c3d4e	7.995000	1.1	keep	bit-token inputs for H and S (byte_acc 0.0039 -> 0.0061)
c3d4e5f	8.004000	1.0	discard	switch to GeLU activation
d4e5f6g	0.000000	0.0	crash	4x model width (OOM)
```

## The experiment loop

The experiment runs on a dedicated branch (e.g. `cxinv/r8`).

LOOP FOREVER:

1. Look at the git state: the current branch/commit we're on
2. Tune `train.py` with an experimental idea by directly hacking the code.
3. git commit
4. Run the experiment: `.venv/bin/python train.py > run.log 2>&1` (redirect everything — do NOT use tee or let output flood your context)
5. Read out the results: `grep "^val_bpb:\|^valid_rate:\|^exact_rate:\|^word_true_rate:\|^byte_acc:\|^peak_vram_mb:" run.log`
6. If the grep output is empty, the run crashed. Run `tail -n 50 run.log` to read the Python stack trace and attempt a fix. If you can't get things to work after more than a few attempts, give up.
7. Record the results in the tsv (NOTE: do not commit the results.tsv file, leave it untracked by git)
8. If val_bpb improved (lower), you "advance" the branch, keeping the git commit
9. If val_bpb is equal or worse, you git reset back to where you started

The idea is that you are a completely autonomous researcher trying things out. If they work, keep. If they don't, discard. And you're advancing the branch so that you can iterate. If you feel like you're getting stuck in some way, you can rewind but you should probably do this very very sparingly (if ever).

**Timeout**: Each experiment should take ~5 minutes total (+ a few seconds for startup, compilation and eval overhead). If a run exceeds 10 minutes, kill it and treat it as a failure (discard and revert).

**Crashes**: If a run crashes (OOM, or a bug, or etc.), use your judgment: If it's something dumb and easy to fix (e.g. a typo, a missing import), fix it and re-run. If the idea itself is fundamentally broken, just skip it, log "crash" as the status in the tsv, and move on.

**NEVER STOP**: Once the experiment loop has begun (after the initial setup), do NOT pause to ask the human if you should continue. Do NOT ask "should I keep going?" or "is this a good stopping point?". The human might be asleep, or gone from a computer and expects you to continue working *indefinitely* until you are manually stopped. You are autonomous. If you run out of ideas, think harder — read papers referenced in the code, re-read the in-scope files for new angles, try combining previous near-misses, try more radical architectural changes. The loop runs until the human interrupts you, period.

As an example use case, a user might leave you running while they sleep. If each experiment takes you ~5 minutes then you can run approx 12/hour, for a total of about 100 over the duration of the average human sleep. The user then wakes up to experimental results, all completed by you while they slept!

## Idea space (not exhaustive)

Representation: the model must move 512 bits (H, S) into 4·ROUNDS exact byte decisions
through 32-bit modular arithmetic; think about how (H, S) are presented (byte tokens vs
bit tokens vs nibbles vs learned per-bit embedders), whether word structure (4 bytes =
one 32-bit word) should be explicit, and the order in which output words are emitted
(TASK.md, Structure: the walk recovers later words first).  Architecture: depth vs width
for a fixed FLOP budget; prefix-LM (bidirectional over [BOS] H S) vs causal; whether
intermediate forward states (T1_t, register words — computable on the GPU from the
batch) make useful auxiliary targets.  Optimization: the batch is tiny (128-170
instances/step) relative to the LR schedule tuned for 2^19 tokens/step, so LR, warmup
and warmdown shapes matter; the step rate is the binding constraint (~6,900 steps/run).
