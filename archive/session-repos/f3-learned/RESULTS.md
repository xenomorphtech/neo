This is a partial delivery: only the reference self-check, feature checks, and independent-output null calibration were run. Construction-dependent training, anchors, floors, sample-size curves, width curves, and different-block transfer were not performed. Their status is recorded in [results/scope.json](results/scope.json); missing values are not measured zeroes.

The reference self-check printed `OK` with exit code 0 using the requested interpreter. It skipped parity against the unavailable separate reference. Code inspection shows that `compress_batch` returns round outputs, whereas scalar `ARX.compress` includes feedforward; raw-output F1 would require resolving this distinction. Feedforward cancels for F2 and F3.

Null calibration uses independent uniform-looking output pairs from a seeded keyed table for class 1 and an extendable hash for class 0. It contains no real-map samples. Both widths use 4,096 total samples per seed, five seeds, and a stratified 75/25 training/test split; these are small calibration runs, not the requested large experiments. The two-hidden-layer MLP uses 256 units per layer and internal early stopping; other model settings are the library defaults except logistic regression's 300-iteration limit. No feature scaling is applied to binary inputs. Features are word-major, least-significant bit first, with F3 subtraction reduced modulo the word range.

Full per-seed accuracies, binomial standard errors, warnings, timings, library versions, and model/feature summaries are in [results/null-u8.json](results/null-u8.json) and [results/null-u32.json](results/null-u32.json). The summary standard error pools held-out predictions across seeds; per-seed standard errors and the across-seed standard deviation are also recorded. Pooling does not account for training-induced dependence or multiple comparisons, so this is descriptive calibration rather than an exact inferential guarantee.

Reproduce with:

```sh
/home/sdancer/neo/.venv/bin/python arxw.py --selftest
/home/sdancer/.hermes/cache/scratch/mlvenv/bin/python train.py --width 8 --output results/null-u8.json
/home/sdancer/.hermes/cache/scratch/mlvenv/bin/python train.py --width 32 --output results/null-u32.json
```

Null mean test accuracy (percent); each cell pools five equally sized test splits:

| Width | Feature | Logistic | Boosting | MLP |
|---|---|---:|---:|---:|
| 8 | F1 | 48.52 | 49.43 | 50.20 |
| 8 | F2 | 51.04 | 50.00 | 50.94 |
| 8 | F3 | 50.41 | 48.69 | 49.88 |
| 8 | F4 | 50.94 | 50.55 | 50.25 |
| 32 | F1 | 50.00 | 49.43 | 49.98 |
| 32 | F2 | 49.98 | 50.78 | 50.70 |
| 32 | F3 | 50.57 | 50.68 | 49.04 |
| 32 | F4 | 50.21 | 48.65 | 49.39 |

Pooled binomial standard errors are approximately 0.70 percentage points. No model/feature combination at either width passes the positive four-sigma threshold on all five seeds. These small null runs show no detected generator-source advantage under that criterion.
