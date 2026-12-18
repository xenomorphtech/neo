# Research 1 — computational distinguishability of tagged SHA-256 digests

[Follow-up results and Lean proofs](FOUNDATIONS.md) cover the full-digest evaluations and the separate structural analysis through round 24.

[What can an observation tell us?](INFORMATION.md) connects the neo2, neo3 and neo4 results on support overlap, finite maps and repeated observations.

The repository includes the study documents. Replay commands below require the original local archive, which contains the scripts, fitted models and raw data.

Goal (`../../research_1.md`): from 100,000 independently generated digests `SHA256(tag ‖ R)` — the tag
chosen fairly between two fixed public strings, `R` a fresh uniform 32-byte suffix — estimate how
many more than 50,000 tags a computationally bounded classifier can identify, and decide whether the
advantage over chance is consistent with sampling noise.

## Result (run of 2026-12-17, 23:10 +07)

| Classifier | K / 100,000 | Advantage | Simultaneous 95% (pp) | Conclusion |
|---|---:|---:|---|---|
| A — single indicator rule (first maximiser of 648 training counts) | 49,708 | −0.292 pp | [−0.671, +0.087] | Inconclusive |
| B — ridge regression, 337 standardised features, λ = 1 | 50,238 | +0.238 pp | [−0.141, +0.617] | Inconclusive |
| C — 256–32–1 tanh network, SGD 8 epochs, epoch 1 retained | 50,106 | +0.106 pp | [−0.273, +0.485] | Inconclusive |

Under chance performance K ~ Binomial(100,000, ½), so one count is 0.001 pp and the standard
deviation is 158 counts (0.158 pp). The three measured advantages are within 1.9 σ of zero
(symmetric two-sided p = 0.065, 0.133, 0.505; Bonferroni ×3 = 0.20, 0.40, 1.0). No classifier
crossed the pre-registered integer boundaries (K ≥ 50,380 above, K ≤ 49,620 below). The result is
**inconclusive for the full slate at the stated budget**: consistent with sampling noise; it does not
establish independence of tag and digest, nor bound other classifiers or larger budgets. The
simultaneous intervals exclude a true advantage of +0.5 pp or larger for A and of −0.5 pp or smaller
for B and C.

Controls (all run before the held-out stream was opened): a planted 75 %-signal was recovered at
74,953 / 74,953 / 74,942 (gates 74,000–76,000 / 60,000–76,000 / 60,000–76,000); ten label-permutation
counters over 10,000 fresh-label draws fell inside their pre-set bands (family 492 in 106–598).

## How the protocol was made

Three astra turns in separate sessions, in order, each a one-deliverable brief
(`../../archive/session-repos/_coordination-r1/PROMPT_*.md`):

1. **Proposer** — `archive/session-repos/r1-proposer/PROPOSAL.md`: estimand, data generation,
   the three-classifier slate, Bonferroni-corrected Clopper–Pearson inference, controls, power.
2. **Ideator** — `archive/session-repos/r1-ideator/IDEAS.md`: wider feature families, training-size
   scaling laws, the total-variation bound (no informative distribution-free upper bound from
   sample counts alone), joint-null alternatives.
3. **Critic** — `archive/session-repos/r1-critic/CRITIQUE.md` (every claim VERIFIED / REFUTED with the
   derivation; integer boundaries confirmed by exact integer comparison) and `FINAL_PROTOCOL.md`,
   copied verbatim as `protocol.md` and frozen (SHA-256 in `results/manifest.json`).

A fourth astra turn reviewed the run against the protocol
(`archive/session-repos/r1-critic-review/REVIEW.md`): every reported number VERIFIED by independent
tail inversion; full conformance REFUTED on procedural points, none affecting a count — recorded
with the corrected displays in `QUALIFICATIONS.md` (the issued report is left untouched, as the
protocol's step 7 requires).

## What the frozen protocol fixes

Randomness from one serial `/dev/urandom` reader, no seeds; 33 bytes per row (low bit of byte 0 =
tag, bytes 1–32 = suffix); tags `74 61 67 2d 30 30 30 41` / `… 42`; training 131,072 / validation
32,768 rows for each of the ordinary and planted fits; a 100,000-row permutation pool; the
held-out set of 100,000 rows drawn once, after a read-only manifest sealed the fits, hashed in
batches of 1,024 (+672), scored with labels kept apart until predictions were final, and discarded.
Decision: equal-tailed Clopper–Pearson at α = 0.05/3 per classifier; upper crossing iff
120·Σ_{j≥K} C(N, j) < 2^N (K ≥ 50,380), reflected for the lower (K ≤ 49,620). Budget: one core, one
thread, ≤ 8 GB, wall allowances per stage inside a 22,500 s hard stop (used: 131 s, 1.25 GB).

## Files

| Path | Content |
|---|---|
| `protocol.md` | the frozen protocol (critic's `FINAL_PROTOCOL.md`, verbatim) |
| `run.py` | implementation; `--stage checks` runs the 151 deterministic preflight checks without touching randomness; `--dry-run` exercises every code path on a seeded fixture (never a result) |
| `results/run_frozen.py` | the exact implementation that ran (read-only; SHA-256 in the manifest) |
| `results/report.md` | the fixed report, issued once |
| `results/manifest.json`, `results/fits.npz` | sealed record: offsets, hashes, fits, selections, control counters, timing; read-only |
| `results/dev_random_sets1-6.bin`, `results/dev_random_fitting.bin` | archived development randomness (17.4 MB + 16.9 MB); the held-out bytes were never stored |
| `results/summary.json` | the three counts with intervals and symmetric p-values |
| `verify_replay.py`, `replay.log` | replays sets 1–6 and all six fits from the archived bytes with the sealed implementation; selections, counts and every development-row prediction agree (parameters within 1.4e-14) |
| `run.log` | full run log (preflight, generation, fits, controls, seal, evaluation, report) |
| `QUALIFICATIONS.md` | the review's findings and the corrected displays |
| `../../archive/session-repos/r1-*/` | the four astra sessions (proposer, ideator, critic, review) and `../_coordination-r1/` (briefs, logs, coordinator checks) |

Reproduce the verifiable parts:

    cd research/research_1
    ../../.venv/bin/python run.py --stage checks      # 151 checks, 0.2 s, no randomness
    ../../.venv/bin/python verify_replay.py           # replay from archived bytes, ≈ 15 s

`run.py --stage full` refuses to run while `results/report.md` exists: the held-out evaluation was
performed once and the protocol forbids a replacement run. A follow-up would need a new frozen
protocol and fresh rows (the review suggests one million rows with the same three fits, which
divides the standard error by √10).
