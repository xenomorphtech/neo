# Where the ARX map exposes structure

**S1, S2, S3 exceeded the R = 3 control-separation benchmark.** A1, A2, S4 matched or fell short of that benchmark. S1 separated V1 as late as R = 4. S2 separated V1 as late as R = 4. S3 separated V1 as late as R = 6. The control table gives all four endpoints. [Measurement results](RESULTS.md)

V2 and V3 first change the map at R = 17, when the round chains first use a schedule word beyond the initial 16 entries.

## Exact affine structure

Whole-word affinity over Z/2³² survives through R = 2 and first disappears at R = 3. GF(2) bit affinity survives through R = 2 and first disappears at R = 3. The supplied earlier GF(2) result gives a ceiling of R = 3. The coordinate test here finds no affine output bits at R = 3 itself.

At R = 1, `b` and `f` are the two nonconstant affine words. The state shifts also leave `c`, `d`, `g`, and `h` constant. At R = 2 the shifted words `d` and `h` carry the surviving affine dependence on `x0`. Adding a fixed offset to a variable word is affine over Z/2³². Carry propagation can make the higher output bits of the same word nonlinear over GF(2).

| R | Reference word | Exact form mod 2³² |
|---|---|---|
| 1 | b | `x0` + `0x73a181c4` |
| 1 | c | `0xcf6ea194` |
| 1 | d | `0xb73dc78c` |
| 1 | f | `x0` + `0xa8ed5f24` |
| 1 | g | `0x302f1c96` |
| 1 | h | `0x032b3e55` |
| 2 | d | `x0` + `0x5f010604` |
| 2 | h | `x0` + `0xa8907dd1` |

For A1 the runner subtracts one of nine random input equations to remove the intercept, uses binary Gaussian elimination on the 8×8 matrix, then lifts one binary digit at a time to 32 bits. An invertible fit fixes the only possible affine coefficients. A failing verification input is an exact certificate against that candidate. For A2, a failed identity `f(x) ⊕ f(y) ⊕ f(x ⊕ y) ⊕ f(0) = 0` is an exact witness. For a candidate that survives sampling, the runner asks a bit-vector solver whether any input violates the candidate. For A2, zero and the unit inputs fix the candidate. Every surviving candidate was proved by an unsatisfiable query. The reported A1 and A2 classifications are exact.

## Statistical structure and loss of separation

**S1.** The last S1 control separation is at R = 4. The signed-weight minimum rises from 0 at R = 7 to 9 at R = 8. At R = 8 the signed median is 13, the centered-magnitude median is 19, and the XOR median is 20. These weights measure different representations of the same sampled changes. Each base contributes its full 256-flip cumulative weight distribution. Control testing uses paired per-base differences at each of 16 signed weight cutoffs with a two-sided Student calibration and familywise adjustment. The paired tests for S1 and S2 require at least 64 nonzero paired differences for the Student approximation and use a sign tail for a fixed nonzero difference. The minima and medians are sample statistics. The uniform-table reference ranges come from the exact single-word weight distributions and the eighth power of their CDFs for the maximum across words.

**S2.** The reference first passes all checks for d = 4 at R = 6, d = 8 at R = 8, d = 12 at R = 8, d = 16 at R = 8. The last departures are d = 4 at R = 5, d = 8 at R = 7, d = 12 at R = 7, d = 16 at R = 7. At R = 4, V1 separates on integer affinity for output bits in set 2 at d = 8. The two sums probe different algebras. The integer sum captures balance and real affine dependence on the non-cube bits. The mod-2 sum is the higher-order GF(2) derivative. Each word parity is the XOR of its 32 bits before summing. A nonconstant derivative can occur for a uniform table, so the largest such dimension alone gives weak evidence of residual structure.

The cube directions are shared across maps and rounds. Each set uses 256 uniform bases with its cube axes cleared. For the three-point tests, a uniform non-cube mask is split into two disjoint masks and applied to a random anchor, together with their union. For the integer test, the sums at the first two points must add to the sum at their union and the anchor. For the mod-2 test the four sums must XOR to zero. These are sample constancy and affinity checks.

For the uniform benchmark, counting ones in each channel of an independent table gives an exact binomial law with success probability 1/2. NumPy multinomial draws sample the frequency tables from that law. The calibration uses 131,072 draws per dimension, axis set, and channel family. It compares mean absolute and squared balance across both sets, with separate bit and word-parity families. The histogram simulation drops bins below probability 10⁻¹⁹ and renormalizes. Per-channel balance limits use Chernoff bounds. Constant or affine sample passes also reject the uniform model. For a single mod-2 channel, a constant pattern has probability 2⁻²⁵⁵ and all affine trials pass with probability 2⁻²⁵⁶. The integer probabilities are bounded by powers of the largest binomial point mass.

S2 control tests pair the trial-level balance moments, constancy mismatches, and three-point violations within each set and channel family. Integer constancy uses two distinct bases on each trial. The integer affine comparison subtracts the expected violation rate under the uniform model conditional on the fixed anchor. This accounts for different anchor counts having different equality probabilities even for uniform tables. The resulting Student calibration is approximate and adjusted across dimensions, rounds, controls, sets, and summaries.

**S3.** In the reference the last measurable uniform-table departure in the flagged counts or energy is R = 7. The last control separation is R = 6. S3 measures bias in a first GF(2) derivative, which can persist after coordinate affinity disappears. The first chain directly takes only `x0` through `x(R−1)` for R ≤ 8, so the remaining input words give exact zero-flip output differences at those rounds. Those inactive bits have correlation 1/2. The 99.9th-percentile cutoff applies per input–output pair. An input bit is flagged if any of its 256 output pairs exceeds the cutoff, so dozens of flagged input bits are typical under the null. The energy and control contrasts use normal approximations to the uniform-table count and energy nulls.

**S4.** Across the reference and controls there were 0 exact 256-bit zero sums in the sampled quadruples through R = 12. The uniform expectation per map and round is 2⁻²³⁴. Separation uses the signs of control-minus-reference hit counts across the 64 change pairs. At this sample size, an all-zero hit table has very little resolving power.

## Reproduction and limits

Run `./run.py` from the repository root. It uses the specified Python environment, a single logical CPU, and deterministic NumPy seed streams. A local C helper uses eight 32-bit SIMD lanes for map evaluation. The affine-bit test uses NumPy arrays of 64-input `uint64` bit planes. The larger cube and influence reductions fuse bit transposition and accumulation in the helper to keep memory use bounded. The runner checks the kernel against the executable reference and scalar variants at eight round counts, including the schedule boundary. It uses the first feedforward in the executable `arx.F` and applies each control to both chains.

Use `./run.py --checkpoint .arx-measurements` to retain the per-channel cube summaries and round-level results. In each cube record the `channels` array is ordered by axis set, then by the 256 output bits and eight word parities. Its columns are mean absolute balance, mean squared balance, mod-2 constancy, integer constancy, mod-2 affinity, and integer affinity. Through R = 16, use the reference channel data for V2 and V3. `./run.py --render .arx-measurements` rebuilds the Markdown.

A1 and A2 use exact finite-word arithmetic and symbolic confirmation. S1 through S4 give exact reductions over their sampled inputs. Their inferences about other inputs use the stated statistical calibrations. The tested cube axes and the observed minima limit the scope of the corresponding estimates. Treating a passing round as a diffusion boundary is a heuristic tied to the chosen tests, sample sizes, and thresholds.
