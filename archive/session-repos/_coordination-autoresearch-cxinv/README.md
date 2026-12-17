# Coordinator artifacts — autoresearch × learned inversion of reduced-round SHA-256 (2026-12-17)

Question: can a deep network invert 8-round SHA-256 on the public parts of a BIP-340 signature
(`SHA256(tag)‖SHA256(tag)‖R‖P‖m`) and does anything extend past round 8?

## Where the work lives

- Framework: karpathy/autoresearch, cloned to `/home/sdancer/autoresearch` (branch `autoresearch/dec17`,
  record-level task `r8inv`).  Compression-core task `cxinv` on branches `cxinv/r{1,2,4,8,9,10}` with
  worktrees `/home/sdancer/autoresearch-cxinv/r*` and experiment branches `exp/*`.  All branches are in
  `autoresearch-all-branches.bundle` (`git clone autoresearch-all-branches.bundle autoresearch`).
- Living report: `/home/sdancer/autoresearch/REPORT.md` (copied here as `results/REPORT.md` at archive time).
- Astra session repos: `../astra-cxinv-r1/` (round 1, session `01a2819a-a67a-7593-8b14-de70e17cd789`, 72,286 tokens)
  and `../astra-cxinv-r2/` (round 2, session `01a281cc-47c8-7543-bde5-3f5577332fa8`): sanitized mirrors +
  `PROPOSALS.md` + `session.log.gz`; both clean exits, no filter trips.

## This folder

| Path | What |
|---|---|
| `briefs/` | the astra briefs (`PROMPT_cxinv.md` round 1, `PROMPT_cxinv_r2.md` round 2; results injected by the mirror builder); `PROMPT_template.md` the earlier record-level draft (not launched) |
| `tools/make_astra_mirror_cxinv.py` | builds the sanitized mirror from `cxinv/r8` (strips protocol/primitive names; vocabulary gate) |
| `tools/walk_check.py` | standalone backward-walk analysis: fixpoint of the register identities; R ≤ 8 inverts exactly, R = 8+k has k free words, every core assignment is a valid preimage |
| `tools/runner.sh`, `tools/runner2.sh` | single-GPU experiment queue (directory-based; v2 pins a git sha per run) |
| `splices/*.py` | the experiment variants as code splices (BitOutGPT v1/v2, AlignedGPT, auxiliary E head, `SubCell` subtractor, long-run worktree) and their CPU tests (`test_cell.py`: standalone cell reaches exact subtraction in ≈600 updates) |
| `results/cxinv-r*/` | `results.tsv` + per-run summaries for each round count |
| `results/r8inv-record-level/` | same for the record-level task |

## Reproduction

```bash
cd /home/sdancer/autoresearch && uv sync && uv run prepare.py && uv run train.py > run.log   # record level
cd /home/sdancer/autoresearch-cxinv/r4 && .venv/bin/python prepare.py && .venv/bin/python train.py > run.log
python3 tools/walk_check.py                                                                     # structure, ~2 s
```

## Status at archive time

Record level at 8 rounds sits at the uniform floor (8.000293 bpb) exactly as the structure predicts.
Compression core: no byte-level transformer variant learns a single bit in 5 minutes at R = 1, 4 or 8
(bit-factorised readouts make the null exact: ln 256 to four decimals).  The aligned bit-column model
(astra's first choice) with direct supervision of the subtraction primitive learns *part* of a 32-bit
subtraction (per-bit BCE 0.693 → 0.520) but nothing transfers to the message words within 5 minutes.
A 30-minute long run (depth 16) is queued as `cxinv/r4-long`.  No verified preimage has been observed.
