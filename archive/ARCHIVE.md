# Archive

Historic record of every tool/report produced in this investigation. Session repos were
run by astra (`codex exec -m gpt-6.3-astra`, see the `codex` skill) in isolated git
repositories under `~/.hermes/cache/scratch/bip340-research/<name>/`; `.git/` was stripped
on copy. Coordinator artifacts (this repo) are the Lean library under `Neo/` and the
Python experiments under `experiments/`.

## Session repos (`session-repos/`)

| Repo | Lens | Deliverables | Reproduction |
|---|---|---|---|
| `lensA-rom/` | information-theoretic / random-oracle model | `REPORT.md` (Thm 1–21, finite counting measure), `checks.py` (rational-arithmetic checks of the TV bounds) | `python checks.py` |
| `lensB-structure/` | iterated-hash structure (random compression function) | `REPORT.md` (trace, Lemmas 1–16, composition theorem with explicit loss), `counterexamples.py` + `RESULTS.md` (three 8-bit toy compression functions with planted weaknesses, exhaustive) | `python counterexamples.py` |
| `lensC-detection/` | statistical detection theory | `detect.py`, `planted.py` (reduced-round SHA-256 validated against hashlib), `run_tests.py`, `test_sha256.py`, `RESULTS.md`, `measurements.jsonl`, `REPORT.md` | `/home/sdancer/neo/.venv/bin/python -m unittest -v && /home/sdancer/neo/.venv/bin/python run_tests.py --render` |
| `lensD-lean/` | Lean 4 formalisation (core + Std, no Mathlib) | `MaskedOracle/Basic.lean` (T1–T5, zero `sorry`), `REPORT.md` | `export PATH="$HOME/.elan/bin:$PATH"; lake build; lake exe maskedoracle` |
| `arx-astra/` | schedule algebra of the compression on `(S1, t‖P)` — proofs (gpt-6.2-astra) | `arx.py` (sanitised reference, verified against my model), `REPORT.md` (Thm 3, 6–7, 11, 13–16; Lemma 10 bijection of rounds 0–7), `checks.py` | `/home/sdancer/neo/.venv/bin/python -B checks.py` |
| `arx-sol/` | same object — measurements (gpt-6.2-sol) | `analyze.py`, `run.py`, `RESULTS.md` (M1–M5 tables, planted detection), `REPORT.md` | `/home/sdancer/neo/.venv/bin/python -B run.py` (≈ 40 s) |

Session ids (for `codex exec ... resume <id>` if ever needed): lensA `01a27c04-2a85-7631-9c50-02134b352481`,
lensB `01a27c04-2a96-79e1-8b90-26b28e012733`, lensC `01a27c04-2abc-7021-b62d-fb96ff2424cf`,
lensD `01a27c04-2ad5-7702-b1f5-f44fa0df4709`, arx-astra `01a27c7d-fa65-7e70-9296-5f22f75c22d5`
(gpt-6.2-astra), arx-sol `01a27c7d-fa80-7b53-97bf-478531c5f80a` (gpt-6.2-sol). All six finished
normally; none were flagged.

## Coordinator artifacts

| Path | Content |
|---|---|
| `../Neo/Probability.lean` | counting probability on finite spaces (Mathlib), instance-free `P`/`fibers` |
| `../Neo/Nonce.lean` | the BIP-340 construction abstracted: `nonce h H d = H (d ⊕ h)` |
| `../Neo/Rom.lean` | T1–T6 random-oracle theorems |
| `../Neo/Bias.lean` | T8: law of `int(rand) mod n`, exact TV, kernel-checked bounds |
| `../Neo/Adversarial.lean` | T7: adversarial mask breaks independence (kernel `decide`, width 2) |
| `../Neo/Reduction.lean`, `../Neo/Composition.lean` | earlier-session lemmas (fibre counts of the mod-n reduction; permutation-composition toy), now building under Mathlib |
| `../experiments/bip340.py` | faithful nonce derivation (8/8 official signing vectors) |
| `../experiments/sha256_rounds.py` | round-parameterised SHA-256 (matches hashlib on 207 vectors) |
| `../experiments/study.py` | studies 1–4 (distribution, SAC, planted ground truth, bias formula) |
| `../experiments/recheck_t3b.py`, `null_t3b.py` | seed replication and synthetic-null calibration of the T3b statistic |
| `../experiments/z3_structure.py` | Z3 bit-vector model of the tagged hash; per-output-bit affinity/dependency with UNSAT proofs |
| `../experiments/z3_minweight.py` | Z3 minimum differential weight per input bit and round (UNSAT lower bounds, SAT witnesses) |
| `../experiments/geometry.py` | exact geometry of the shape: relations among public tag states, fixed points/constant reuse, reach triangle of the key words (results/geometry.json) |
| `../experiments/results/` | `main.log`, `main.json`, `t3b_seeds.json`, `z3_structure.json`, `z3_minweight.json` |
| `bip-0340.mediawiki` | the BIP text used as the specification (bips repo, master) |
| `session-repos/lensC-detection/` also carries the official test vectors CSV copy used by `experiments/test_vectors.py` |

Build everything: `export PATH="$HOME/.elan/bin:$PATH" && lake build && lake exe neo`
(Lean 4.37.0, Mathlib v4.37.0; ~10 000 jobs, zero `sorry`).
Empirics: `cd experiments && ../.venv/bin/python -W ignore study.py --n 22 --n3 14 --trials 256 --studies 1,2,3,4`.
| `../experiments/check_affinity_py.py`, `check_translation.py` | cross-check of the two reduced-round conventions (tag block reduced vs S1 fixed at 64 rounds); exact translation constants of words b, f |
