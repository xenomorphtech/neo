# Research 1 — qualifications to the issued report

Status of `results/report.md`: issued once under the frozen protocol (`protocol.md`, step 7:
"no changes, additions or further evaluation" after the held-out stream was opened). It is
therefore left exactly as written. This note records the findings of the critic's review
(`archive/session-repos/r1-critic-review/REVIEW.md`, session `01a284ca-74aa-7761-9856-0e0e8453fc1c`)
so that the report is read with the corrections below.

## Review verdict

- **VERIFIED** — each of the three rows warrants "Inconclusive for this classifier at the stated
  budget". Every reported number (K, excess, accuracy, advantage, both Clopper–Pearson intervals
  at both levels, the two "excludes ±0.5 pp" fields, the symmetric two-sided probabilities) was
  re-derived independently by tail inversion and matches. All planted-signal and label-permutation
  counts meet their pass bands.
- **REFUTED — full conformance** with the protocol on procedural points below. None changes a
  selection, a count, an interval or a conclusion. The review's disposition: retain the three
  inconclusive findings with these qualifications; withhold a claim of full frozen compliance;
  no replacement run (step 6 forbids it).

## Corrections to the display in `results/report.md`

The "Expected excess per 100,000" column was displayed to the nearest tenth. Protocol §4 requires
interval endpoints rounded **outward**; the unrounded values used for the two yes/no fields were
correct. Corrected outward display (counts in 100,000 fresh rows):

| Classifier | Issued | Corrected |
|---|---|---|
| A | [−671.0, +87.0] | [−670.996446, +87.020749] |
| B | [−141.0, +617.0] | [−141.020669, +617.000859] |
| C | [−273.0, +485.0] | [−273.018613, +485.009790] |

The "Decision rule" paragraph stated the integer test as "120·T(K) < 2^N", conflating the tail
probability with the integer coefficient sum. The test actually applied (`run_frozen.py`,
`exact_upper_tail_times_120` and `conclusion`) is the correct one: the upper crossing requires
120·T₀.₅(K) < 1, checked as 120·Σ_{j≥K} C(N, j) < 2^N in exact integers; the lower crossing
replaces K by N − K.

The validation counts of B and C were labelled "description only"; they were used to select the
penalty and the epoch (training alone selected A's rule). They are selection counts, not evidence.

## Procedural departures found by the review (no effect on any count)

1. Set 6 was predicted jointly once, then each classifier was timed separately and its column
   overwritten in the cache without a comparison against the joint pass. Original labels never
   entered scoring.
2. The prediction-invariance check reversed row order and changed batch length but did not
   literally alter hidden labels or identifiers; prediction is a stateless function of the digest
   alone (`FitA/FitB/FitC.predict`), so there was nothing for such a change to act on.
3. Resource accounting: the wall timer started after imports and fingerprinting; the shared
   allowance was charged by residual; limit checks were made at stage boundaries rather than as
   hard stops inside every stage; there is no final memory gate and the report write-up is outside
   final enforcement. Recorded use (131.3 s of 22,500 s; 1.25 GB of 8 GB) is far inside every
   allocation, so no limit could have been reached.
4. Finiteness was asserted on selected quantities (solutions, losses, gradients, retained
   parameters), not on every intermediate array.
5. The stream audit in the run checked aggregate byte counts and one set's shape; per-set offset,
   shape and fitting-archive checks were added afterwards in `verify_replay.py` and all pass.
6. Permutation-control byte consumption (9,000,000,000) is the formula value; no key tie occurred,
   so no redraw bytes were consumed, but the redraw count was not separately recorded.
7. The report adds a list of classifiers crossing in each direction and the slate-wide sentence
   "Inconclusive for the full slate at the stated budget"; `summary.json` carries the symmetric
   two-sided probability fields. Neither is a separate confirmatory claim.
8. The first `verify_replay.py` imported the working copy `run.py` while fingerprinting
   `results/run_frozen.py`, did not check `fits.npz` against its manifest hash, and left two
   print-only checks outside its verdict. All three are corrected (see below).

## Changes made after the run (the sealed record is untouched)

- `results/run_frozen.py`, `results/fits.npz`, `results/manifest.json`, the two development
  byte archives and `results/report.md` are unchanged and read-only; their SHA-256 values are in
  the manifest and are re-checked by `verify_replay.py`.
- `run.py` (working copy, for any future run) differs from the sealed implementation only in
  report wording and display: outward rounding of the expected-excess endpoints, the exact form
  of the integer decision rule, and the description of the validation counts. Three preflight
  anchors now assert the corrected expected-excess strings above (151 checks in total).
- `verify_replay.py` now loads the sealed implementation, verifies the manifest hashes of the
  implementation, the protocol and `fits.npz`, and folds every check into its verdict.

## What the measurement establishes

Conditional on the development sets and on the sampling assumptions, each of the three frozen
classifiers — a single indicator rule, a ridge regression on 337 hand-made features, and a
256–32–1 tanh network — performed at chance on 100,000 fresh digests of `tag ‖ R`: the measured
advantages (−0.292, +0.238, +0.106 pp) are consistent with sampling noise (σ = 0.158 pp under the
null; symmetric two-sided p = 0.065, 0.133, 0.505). The simultaneous 95% intervals are
A [−0.671, +0.087], B [−0.141, +0.617] and C [−0.273, +0.485] pp: for A any true advantage of
+0.5 pp or larger is excluded; for B and C any true advantage of −0.5 pp or smaller is excluded;
advantages of a few tenths of a percentage point in the other direction remain compatible with
the data, and nothing is established about other classifiers, other tags or larger budgets. The
critic's suggested follow-up, if pursued, is a fresh pre-registered evaluation of the same three
frozen fits on one million new rows (standard error reduced by √10), with new integer boundaries
at the same family level.
