# Measurement task: learned classifiers on output pairs of a Davies–Meyer ARX map, versus a random table

You are an ML engineer. Work only inside this git repository; read only files in it: `arxw.py`
(word-width-parameterised reference; code authoritative), `WIDTH.md`, `fixtures.json`. Web search is
allowed; phrase queries as pure mathematics or machine learning (e.g. "neural distinguisher ARX Gohr
2019", "gradient boosting bit features", "MLP bit-level classification"), never with application,
product or protocol names. Interpreters: `/home/sdancer/.hermes/cache/scratch/mlvenv/bin/python`
(numpy 2.5, scipy, scikit-learn 1.10) and `/home/sdancer/neo/.venv/bin/python` (z3). Commit as you
go. Deliverables: `gen.py`, `features.py`, `train.py`, `results/*.json`, `RESULTS.md`, `REPORT.md`.
Budget: 120 minutes, up to 8 CPUs.

## Task: two-class classification
Class 1 ("real"): a uniform state `S ∈ (Z/2^u)^8`, a fixed block pair `(B, B' = B ⊕ e(j,b))`, and the
pair `Y = compress(S,B,R)`, `Y' = compress(S,B',R)` (`arxw.ARX(u)`, vectorised). Class 0 ("table"):
the same shapes from a seeded random table `T: {0,1}^{8u} × {0,1} → (Z/2^u)^8` (a PRF on
`(S, i)`), i.e. two independent uniform outputs per sample. Features: (F1) the `16u` raw bits of
`(Y, Y')`; (F2) the `8u` bits of `Y ⊕ Y'`; (F3) the `8u` bits of the signed offset `Y − Y'`; (F4)
F2 ∪ F3. Models: logistic regression, `HistGradientBoostingClassifier`, `MLPClassifier` (2 hidden
layers of 256, early stopping). 5 seeds; report mean test accuracy and the binomial standard error.

## Settings
Width `u = 32` with `N = 2^18` (MLP) / `2^20` (linear, boosting) samples; width `u = 8` with
`N = 2^18`. Active rounds `r = R − j ∈ {1,2,3,4,5,6,8,10,12,14,16,20}`. Injection `(j, b)`:
(i) top bit of the penultimate word (the pair with the exact 256-point law); (ii) bit 1 of the word
two positions before the end (the "low-bit" pair of the earlier sampling); (iii) top bit of the
LAST word (deterministic offset — the sanity anchor). Base block as in WIDTH.md; start at the
injection round with a uniform state (the prefix is a bijection).

## Tasks
1. Self-check: `arxw.py --selftest` prints `OK` (run it with the neo interpreter).
2. **Anchors.** `r = 1` must classify at 100 % on F3; `r = 2` (i) must classify at ≥ 99 % on F3
   (the offset has support 256 — the classifier has to learn a 256-way membership) — report what it
   actually reaches and on which features. If it cannot, say why (feature scaling? sample size?).
3. **Floor table.** Accuracy vs `r` for every (model × feature × injection); floor = the largest
   `r` with accuracy above `0.5 + 4·σ_binomial` on all 5 seeds. Put the GF(2) linear-mask baseline
   (logistic regression on F2 = the classical bit-pair correlation statistic) in the same table: the
   learned models must be reported alongside it, not instead of it.
4. **Sample-size curve** at `r = 8` and `r = 4`, `u = 32`, injection (i): `N ∈ {2^14, 2^16, 2^18,
   2^20}` for the best model.
5. **Width curve.** At `u = 8`, `r = 2..10`: accuracy vs `r`; compare with `u = 32` at the same `r`
   and report whether the floor moves with width.
6. **Null sanity.** Class 0 drawn from `hashlib.shake_256` instead of the PRF: accuracy must be at
   chance (report). Class 1 at `r = 20` with a DIFFERENT base block than the one used at training
   time: accuracy must drop to chance if the classifier learned the base block instead of the
   structure (report).

RESULTS.md: the floor table (model × feature × injection → floor, with the accuracy at the floor and
one round above), the sample-size and width curves as JSON; REPORT.md: five sentences on what the
learned models see beyond the GF(2) baseline, if anything.
No external product or protocol names anywhere in the repository.
