import re, subprocess, sys
SECTION = """## This working copy — task `cxinv` (branch `cxinv/r{R}`)

Retargeted from the TinyStories LM benchmark to a **learned inversion of the
{R}-round SHA-256 compression function with known chaining value** — the per-block
core of the BIP-340 challenge hash (`TASK.md`).  Input `[BOS] H S`, output the message
words; metric `val_bpb` (uniform = 8.0; Bayes floor {floor} bpb) plus the proof metrics
`valid_rate` / `exact_rate` (the model's greedy output is checked against the function on the GPU).

- `TASK.md`      — problem, BIP-340 mapping, walk structure (read first)
- `prepare.py`   — fixed constants, vectorised generator (validated vs hashlib at 64 rounds),
                   symbolic backward walk, byte tokenizer, dataloader, fixed `evaluate_bpb`,
                   per-word diagnostics, greedy-decode preimage rates.  Data in
                   `~/.cache/autoresearch-cxinv-r{R}/`.
- `train.py`     — the file the researcher edits (nanochat GPT, SDPA attention, Muon+AdamW)
- `program.md`   — the research-loop protocol for the agent
- `exp.py`       — coordinator driver: run → parse summary → append to `results.tsv`
- `results.tsv`  — untracked experiment log (`commit  val_bpb  memory_gb  status  description`)

Quick start on this machine (RTX 3050 6 GB; `.venv` is a symlink to the main checkout's):

```bash
.venv/bin/python prepare.py            # one-time: self-test + train pool (2^21) + val set (2^16)
.venv/bin/python train.py > run.log    # one 5-minute experiment
grep "^val_bpb:\\|^valid_rate:" run.log
```

Everything below is the upstream README."""
for R in sys.argv[1:]:
    p = f"/home/sdancer/autoresearch-cxinv/r{R}/README.md"
    s = open(p).read()
    new = re.sub(r"## This working copy — task `r8inv`.*?Everything below is the upstream README\.",
                 SECTION.format(R=R, floor="0.000" if int(R) <= 8 else f"{8.0 * (int(R) - 8) / int(R):.3f}"), s, flags=re.S)
    assert new != s, p
    open(p, "w").write(new)
    subprocess.run(["git", "add", "README.md"], cwd=f"/home/sdancer/autoresearch-cxinv/r{R}", check=True)
    subprocess.run(["git", "-c", "user.name=hermes", "-c", "user.email=hermes@local", "commit", "-q", "-m", f"README: cxinv r{R} section"], cwd=f"/home/sdancer/autoresearch-cxinv/r{R}", check=True)
    print("README updated:", p)
