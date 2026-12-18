# Research 1 · Frozen evaluation protocol

The estimand for each classifier f is p = Pr(f(D) = Y) on one fresh draw, conditional on all development. Advantage is expressed in percentage points (pp). The function H is SHA-256 [verified] as specified in `research_1.md`. [verified] denotes repository definitions. [memory] covers the methods and formulas in the marked sections. All choices below are binding before sampling.

Use three equal confirmatory claims. Retain the proposed fits and sizes [verified]. A single primary would lower the crossing from 380 to 311 extra correct but remove two claims. No classifier has stated priority. Extra feature searches and timing-based size selection have uncertain benefit. Adopt the independent boundary checks and expected-count reporting from `IDEAS.md` [verified].

## 1. Sampling and order [memory]

Use one serial reader of the operating system's cryptographic random byte source for **all** randomness, including development. No application seeds, fallback, reused buffers as random input, parallel readers or reseeding. Complete partial reads before consumption. An error or zero-length return on a requested read stops the run. The statistical assumption is independent uniform bytes. Archive development bytes for sets 1–6 and fitting in consumption order with offsets. Keep only diagnostic counters for permutation trials. Never archive evaluation bytes.

| Y | Tag | Exact hexadecimal bytes |
|---:|---|---|
| 0 | A | `74 61 67 2d 30 30 30 41` |
| 1 | B | `74 61 67 2d 30 30 30 42` |

Consume 33 consecutive bytes per row. Y is the low bit of byte 0. Bytes 1 through 32 form the independent uniform suffix. For ordinary rows, D is H applied once to the 40 raw bytes of the tag followed by the suffix, with nothing added. For planted rows use §3. Retain naturally repeated values. Never balance, pair, filter or reorder draws during generation.

| Order | Use | Rows |
|---:|---|---:|
| 1 | Ordinary training | 131,072 |
| 2 | Ordinary validation | 32,768 |
| 3 | Planted training | 131,072 |
| 4 | Planted validation | 32,768 |
| 5 | Planted evaluation | 100,000 |
| 6 | Ordinary pool for the permutation control | 100,000 |
| 7 | Ordinary held-out evaluation, checklist step 6 only | 100,000 |

Generate 1–6 in sequence before fitting. Next consume fitting randomness for ordinary C then planted C, then permutation randomness. Set 7 consumes exactly 3,300,000 new bytes after the freeze. The same rows within each set serve all three classifiers. No classifier receives anything except D at prediction. No state may change across prediction rows.

## 2. Classifiers in order of allocated cost [memory]

Within each classifier fit on 1 and validate on 2, then fit independently from scratch on 3 and validate on 4. Use no other rows for fitting or selection. Retain each selected fit without refitting. Index from zero in returned digest order, most significant bit first in each byte. Write b for bits, v for unsigned byte values, W for total set bits and t = 2Y−1. Convert to signed values before differences. Use signed 64-bit counters, binary64 real calculations, one numerical thread, fixed feature order and no reduced precision. All validation comparisons use integer correct counts. For B and C predict 1 at score ≥ 0, otherwise 0.

**A · Single rule.** Enumerate the following indicators in group order and ascending position within groups.

1. Each of 256 bits.
2. Each of 32 bytes in [64,191].
3. Each of 32 bytes with at least four set bits.
4. In order, W ≥ 128, sum of bytes ≥ 4,080, at least 16 distinct values among bytes with value < 128, and at least 128 unequal consecutive bit pairs among the 255 noncircular pairs.

For each indicator try its value then its complement as the predicted label. Keep the first of 648 rules attaining the maximum training count. Record its validation count for description only.

**B · Ridge regression.** The 337 columns in order are 256 bits, 32 bytes, 16 byte counts in [16j,16j+15] for j = 0,…,15, 31 absolute differences |vⱼ₊₁−vⱼ|, W and the number of distinct byte values. Center each by its training mean and divide by its training root mean squared deviation about that mean. Replace a zero divisor by one. Store and reuse the fitted transformations. With standardized training matrix X and n = 131,072, use intercept c = mean(t). For λ = 0.01, 0.1, 1, 10 in order solve
\[
 (X^\top X+nλI)w=X^\top(t-c)
\]
by Cholesky factorization. Score c+xᵀw on a standardized row. Keep the first validation maximizer.

**C · Neural classifier.** Use column input x = 2b−1, hidden vector h = tanh(W₁ᵀx+c₁) of length 32 and scalar score s = w₂ᵀh+c₂. Start biases at zero. For each random word use eight fresh bytes interpreted as an unsigned little-endian integer r. Fill the 256×32 then 32×1 weights in row-major order, one word per entry. Set u = ⌊r/2¹¹⌋/2⁵³ and weight (2u−1)√(6/(input width+output width)).

Train eight epochs. At each start shuffle a fresh ascending list of row indices by descending swaps. At index i from n−1 through 1 let m=i+1. Discard words r ≥ m⌊2⁶⁴/m⌋ until one is accepted. Swap i with r modulo m. Process consecutive batches of 512, 256 updates per epoch. Use mean binary cross-entropy with stable per-row value max(s,0)−Ys+log(1+exp(−|s|)). For s ≥ 0 set z = 1/(1+exp(−s)), otherwise z = exp(s)/(1+exp(s)). Set δ = z−Y and g = δw₂ elementwise multiplied by (1−h²). Gradients for W₁,c₁,w₂,c₂ are batch means of xgᵀ,g,δh,δ. Simultaneously subtract 0.05 times each gradient using pre-update weights. No other updates, penalties or randomness. Validate after every epoch. Continue from the latest weights and retain the earliest validation maximizer.

## 3. Controls and scoring [memory]

For every 100,000-row scoring pass use 97 consecutive batches of 1,024 and a final 672. Keep labels separate until all three prediction vectors for the batch are final. Sum equality indicators in integers. Use §4 for all decisions. Lock the three ordinary fits before scoring either control. Any failed gate stops the run without an evaluation claim.

**Planted signal.** In sets 3–5 copy the suffix as D. Replace its first, most significant bit by Y if ⌊byte 0 of the 33-byte draw / 2⌋ < 96 and by 1−Y otherwise. Leave the other 255 bits unchanged. The selector above the low bit is independent of Y, giving agreement 96/128 = 0.75. Score the three planted fits once on set 5. Require A to select the first bit directly and score 74,000–76,000 inclusive. Require B and C each to score 60,000–76,000 inclusive. All three must receive the above-chance conclusion. This gate tests strong signal recovery only.

**Label permutation.** Disregard the original labels of set 6. Predict once with the locked ordinary fits and cache the three prediction vectors. Use 10,000 repetitions. In each, first draw 100,000 bytes and take their low bits as fresh fair labels. Then draw one new unsigned 64-bit little-endian key per index. Sort indices in ascending key order. If any keys tie, redraw the entire key vector only until distinct. Verify that each index occurs once and that indexed keys strictly increase. The ordering is uniform by symmetry.

Read the labels in that order and use this same permuted vector for all three classifiers against the cached predictions in original order. Require that scattering the scorer's label vector back to the sorted indices recovers the original vector exactly. Run the batch scorer and integer decisions. Discard each repetition's arrays after counting. Fresh counts preserve random imbalance. The permutation audit matters because fresh labels alone would also have the null law.

Use ten counters with the following inclusive pass bands. These fixed conservative bands replace the proposal's quantile calculations to make every diagnostic limit explicit.

| Counter over repetitions | Number of counters | Pass band for each |
|---|---:|---:|
| Above and below separately per classifier | 6 | 41–129 |
| Either direction per classifier | 3 | 106–227 |
| At least one classifier in either direction | 1 | 106–598 |

Under independent fair labels, conditional on predictions, each counter is binomial over repetitions. Directional means are between 81.93 and 81.94, either-direction means between 163.87 and 163.88, and the family mean between 163.87 and 491.62 by containment and summation. For mean μ, lower and upper deviations d have probability bounded by exp(−d²/(2μ)) and exp(−d²/(2(μ+d/3))) respectively by the bounded-sum inequalities [memory]. At the first failing integers use the smallest mean for the lower tail and largest for the upper. Every bound is below 0.00005, giving combined false alarm probability below 0.001. This diagnostic cannot establish independence of the actual tag and digest.

## 4. Inference and fixed report [memory]

For each ordinary classifier use N = 100,000, K correct, excess K−50,000, accuracy K/N and estimated advantage 100(K/N−0.5) pp [verified]. Under the null hypothesis p=0.5, K is binomial with parameters N,0.5 conditional on development. No independence between classifiers is assumed.

Use equal-tailed Clopper–Pearson intervals. With Q the beta quantile, compute
\[
 L=Q_{α/2}(K,N-K+1),\qquad U=Q_{1-α/2}(K+1,N-K).
\]
Set L=0 at K=0 and U=1 at K=N without evaluating the undefined quantile. Transform both ends by x ↦ 100(x−0.5). Report the individual 95% interval at α=0.05 and the simultaneous 95% family at α=0.05/3 per classifier by Bonferroni correction. Only the latter determines the conclusion. Each tail receives 1/120. With \(T_p(k)=\Pr_p(K≥k)\), the upper crossing requires \(T_{0.5}(K)<1/120\), and the lower uses N−K in place of K. Use these exact integer decisions and literal wording in each classifier's row.

| K | Conclusion |
|---:|---|
| 50,380–100,000 | “Evidence above chance performance for this classifier at the stated budget.” |
| 0–49,620 | “Evidence below chance performance for this classifier at the stated budget.” |
| 49,621–50,379 | “Inconclusive for this classifier at the stated budget.” |

Publish all three rows in A, B, C order, including mixed directions. Include K, signed excess, accuracy as a proportion to five decimals, signed advantage to three decimals in pp and both pp intervals. Multiply the simultaneous pp endpoints by 1,000 for the interval of expected excess correct in 100,000 new rows. Report two separate yes/no fields, “Excludes +0.5 pp or larger” if the upper pp endpoint is strictly below +0.5, and “Excludes −0.5 pp or smaller” if the lower is strictly above −0.5. Use unrounded values. Display interval endpoints rounded outward to six decimals. Report the selected rule, penalty and epoch, validation counts, control outcomes and resource use alongside the rows. No pooled decision, best-only summary, reversal or follow-up analysis.

End the report with “These results concern the frozen classifiers, tags, suffix distribution and budget. Expected excess counts describe means over fresh draws. An inconclusive result leaves open a smaller advantage or better performance by another classifier.”

## 5. Resource limits and checks [memory]

One CPU core, one process, one thread, no accelerator, at most 8,000,000,000 resident bytes including arrays and stored fits. Release temporary matrices between fits. Use compiled array operations, one permutation trial at a time. Start the monotonic wall timer before setup. Each second below is a wall second and allows at most one CPU-second. No transfers between allocations.

| Work | Before evaluation | During evaluation and reporting |
|---|---:|---:|
| Shared setup, checks, generation, freeze, scoring and report | 2,400 | 1,500 |
| A, all features, fits, validation and predictions | 900 | 300 |
| B, same scope | 2,400 | 600 |
| C, same scope | 6,000 | 1,200 |
| Permutation draws, audit and repeated scoring | 7,200 | 0 |
| Total | 18,900 | 3,600 |

Charge classifier work to its own row, shared overhead once to the shared row and repeated cached scoring to the permutation row. Hard stop at any exceeded limit or 22,500 seconds total (6 h 15 min), including reporting. Completion is unbenchmarked. Before evaluation require twice each classifier's set 6 prediction time to fit its final allowance. Require twice the sum of set 6 generation time and one full set 5 shared scoring time to fit the final shared allowance. Never reduce work to meet a cap.

The following checks are mandatory. Any disagreement, failed solve, nonfinite parameter, feature, gradient, score or interval, source failure, interruption or limit breach invalidates the run. Record the reason and stage only for an interrupted evaluation. No partial counts or replacement run.

- Compare two independently implemented evaluations of H byte for byte for both literal tags with 32 zero suffix bytes and with suffix bytes 0 through 31 in ascending order. Check each 40-byte input, 32-byte output, selector extremes 0,1,254,255 and planted selector transition 191 to 192.
- Verify unpacking, A indicators and B raw columns against direct scalar definitions on constant bytes 0, 63, 64, 191, 192, 255, alternating-bit bytes 170 and 85, and ascending bytes 0 through 31. Verify first and last bit separately. For each locked fit repeat prediction on the first 2,048 validation rows in reverse order with batch length 257 and changed hidden labels and row identifiers. Restore order and require exact agreement with the recorded predictions.
- Drive the scorer with fixed zero predictions and labels having the first k zeros and remaining ones for k = 0, 49,620, 49,621, 50,000, 50,379, 50,380, 100,000. Require streamed and direct counts k, complemented count N−k and the stated conclusion. Require reflected interval endpoints to agree within 10⁻¹² in probability units, correct endpoint handling and strict agreement of interval signs with inclusive tails at the respective tail levels 1/40 and 1/120.
- Independently verify the upper boundary by comparing \(120\sum_{j=k}^{N}{N\choose j}\) with \(2^N\) using exact integers at 50,379 and 50,380. Require greater at the former and smaller at the latter. Reflect for the lower boundary. Record upper and either-direction planning power as \(T_p(50380)\) and \(T_p(50380)+T_{1-p}(50380)\) for p = 0.503, 0.505, 0.510 using direct binomial tails.
- Audit the reader, set offsets, sizes, separate label storage and budget counters. Exercise the report on the fixed scoring fixtures before the freeze.

## 6. Implementation checklist

1. Start accounting. Lock this protocol, implementation, arithmetic settings, dependency versions and checks before drawing any samples. Run the deterministic input, feature, scoring and interval checks.
2. Generate sets 1–6 in order and audit the streams. Keep set 7 unopened.
3. Fit A, B and C in order, ordinary then planted within each. Record all candidate counts and selections. Lock the fits and complete prediction invariance checks.
4. Score set 5, predict on set 6 and run the permutation control. Require every gate, accounting check and timing reserve to pass.
5. Seal a read-only record of the implementation, settings, development offsets, fitted parameters, transforms, choices, control results, resource counters, three claims, row count and reporting rules.
6. **Sole held-out generation and evaluation.** Open set 7 once. Generate and immediately score one batch at a time as in §3. Discard each batch including tags, suffixes, digests, labels and predictions after updating three private integer counts. Reveal only the three completed counts after verifying exactly N rows. No preview, saved rows, second pass, interruption recovery or retry. From the first byte onward nothing in the design, implementation, fits, checks, budget, analysis or wording may change.
7. Issue only the fixed §4 report within the remaining allowance. After step 6 no changes, additions or further evaluation are permitted.
