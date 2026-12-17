# Verification record for the finite geometry studies

Run on 17 December 2026 with Lean 4.37.0 and the project's pinned Mathlib v4.37.0. The library entry point is [Neo.Geometry](../Neo/Geometry.lean). It can be built separately from the other research in this workspace.

## Reproduce the checks

From the repository root use the following command for the full run.

```sh
python3 geometry/verify.py --export --fresh
```

The [runner](verify.py) needs Python 3.10 or later, the project toolchain and its dependencies. The default command without either option runs the build, axiom audit, local kernel replay and finite cross-checks. The extra flags use the verifier executables on the Lean toolchain path and create a temporary export outside the repository.

| Check | Coverage |
|---|---|
| Build | 71 study modules, 740 source theorem declarations including intermediate lemmas |
| [Axiom audit](Audit.lean) | 2,007 imported geometry declarations including definitions and automatically generated declarations |
| Kernel replay | Each compiled module checked in its import environment |
| [Portable export](ExportNames.lean) | 1,082 distinct public theorem names including generated lemmas, exported with dependencies |
| Lean4Lean | 12,961 declarations in the dependency-closed export checked by a second implementation |
| Additional kernel check | The same portable export passed `leanchecker-paranoid --from-export` |
| Fresh replay | `leanchecker --fresh` replays the whole imported library from an empty Lean environment |

The source count includes 200 named theorems through Section 12 and 540 in Sections 13–38. This counts intermediate lemmas as well as main results. The axiom audit uses the imported Lean environment directly. It checks that every source module is imported and rejects any transitive axiom outside `propext`, `Classical.choice` and `Quot.sound`. No proof uses `sorry` or `native_decide`.

The export selects public theorems by declaring module. Lean can generate a congruence lemma in a dependency's namespace or generate the same equation lemma independently in two imports. The runner validates the declaring module and exports each name once from the merged environment. Private dependencies are included when needed by public roots. The separate axiom and replay checks cover whole modules.

Direct loading of the compiled files in the bundled Lean4Lean executable reported an incompatible header. The runner uses the portable format emitted by the pinned Lean exporter instead. The full export was accepted. No headers or compiler artifacts were modified.

## Independent checks

The [original checks](crosscheck.py), [delayed-question checks](question_checks.py), [learning checks](learning_checks.py) and [affine erasure checks](affine_checks.py) use the Python standard library. They enumerate small instances, check exact counts and search finite decision trees independently of Lean.

| Case | Test |
|---|---|
| Three-bit cube | All 40,320 vertex permutations. All 48 edge-preserving ones were affine. No conjugate of the twist was affine. |
| Uniform edge sampling | Exact rational miss probabilities and the first 95% crossing for both changed maps. |
| Proper subsets | All 65,812 Boolean functions in dimensions one through four. Only two per dimension were hidden from every proper subset. Both stability bounds held. |
| Hard read limits | Every budget for zero through six ordinary bits plus the two controls. The dynamic program compares every possible next coordinate on each remaining subcube. |
| Reversible encoding | All pivot choices and all input pairs for one through six ordinary bits. Maximum additive distance error was one. |
| Approximate sufficiency | All 32,768 combinations of five weights from zero through three and a two-group assignment. Every binary question was scored. The largest ratio was two. |
| Two changed vertices | One through ten controls. Exact integer comparisons located each first 50% sample threshold. |
| Joint allocation | 11,011 pairs of labeled populations with at most four destinations, and all 512 one-read decoder triples in the dependent example. |
| Three-bit storage | All 40,320 permutations, all eight parity tasks, every budget and all eight local certificate costs per task. Exactly 8,064 layouts attain both one-read accuracy maxima. |
| Lossy storage | All 65,536 maps from three input bits to two stored bits. The best exact counts at budgets zero, one and two are 1, 3 and 4. |
| Nonuniform inputs | All 6,561 pairs of two-bit source weight assignments and three-symbol encodings with weights in the range 0–2. |
| One-bit storage | All 65,812 Boolean tables in dimensions one through four. The mean, minimum and translation characterizations were compared in dimensions two and four. Direct paired decoders were checked up to ten input bits. |
| Separation and changes | All 400,960 pairs of distinct optimal four-bit summaries, 384 constructed row codes, 14,336 single-entry edits and 53,760 exchanges of opposite labels. |
| Four probes | The shift identity and fourth-moment relation on every two-bit and four-bit table. At 16 states, an independent exact likelihood sum crosses 75% success at trial 465. |
| Five observation models | Exact success probabilities immediately before and at each 75% threshold. The cutoffs are 8, 11, 52, 192 and 465 records under the respective observation rules in [Section 26](26-comparison.md). |
| Classification | The five checks select exactly 2,048 quadratic tables. Exactly 896 are optimal. All 2,048 occur as differences of optimal tables. |
| Query sets | Every one of the 65,536 fixed sets was scored on 896 candidates. The two-round strategy has 128 paths of length nine and 768 of length ten. |
| One error | Direct repair on 557,056 combinations of quadratic, omitted input and error location or no error. A separate search checks 68,981 states after a specific three-answer prefix. The full adaptive lower bound is a Lean proof. |
| Critical locations | Constructed witnesses on all 6, 140 and 11,160 affine sets of the critical size on two, four and six input bits. A separate subspace recurrence verifies 3,212,592 on eight bits. |
| Mixed damage | All critical error budgets through six input bits. Directly constructed ambiguous patterns agree with the counts by smallest affine span. |
| Random erasures | All 896 optima and 140 planes, all 120 pairs per optimum, then all 1,630,720 combinations of optimum and four missing locations. Exactly 1,603,840 optimal decisions are possible. |

A repeated read cannot reveal new information on the same path. Skipping it in the dynamic program leaves the optimum unchanged. Integer counts and exact fractions avoid sampling uncertainty in these checks.

## Limits

The kernel verifies the mathematical statements encoded in the linked Lean files. The exposition, normalized probability interpretations, displayed rounded percentages and Python counts are separate. The 465-trial threshold is both a kernel theorem and an independent finite calculation. Accuracy uses deterministic labels and full knowledge of the finite input law. Uniformity, independence and access to labels are specified where needed. Costs count coordinate reads, two-input gate layers or sampled observations. None of these checks establishes an unrestricted runtime claim.

[Research index](../information-and-geometry.md)
