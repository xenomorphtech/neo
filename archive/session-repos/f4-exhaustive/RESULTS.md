# Measurement results

All exact rows cover the entire secret space, including the stated multiplicity when rounds do not read every secret word. Sampled rows use 2^24 independent uniform secrets with replacement. The two indices are 0 and 1 << floor(3u/4); the column labeled equal counts identical paired outputs.

The tags always use 64 rounds; each MD compression uses the row round count. The public words come from seed 20261216, with the same 32-bit draw truncated at each width. Word 0 is most significant in the packed integer. Every JSON row records aux, P, the tags, the XOR mask and intermediate constants.

| u | R | Status | Offset support | Top mass | −log₂ P₂ | Equal count | TV of k | Wall s |
|---:|---:|:---|---:|---:|---:|---:|---:|---:|
| 3 | 4 | exact | 1 | 1 | -0.00000000 | 16,777,216 | 0.9995117179 | 0.008 |
| 3 | 5 | exact | 1 | 1 | -0.00000000 | 0 | 0.9961069753 | 0.023 |
| 3 | 6 | exact | 16 | 0.0630531311 | 3.99997224 | 0 | 0.9694756916 | 0.480 |
| 3 | 7 | exact | 704 | 0.005941867828 | 8.91045719 | 0 | 0.7906008791 | 4.070 |
| 3 | 8 | exact | 30,202 | 0.001175820827 | 13.38098214 | 0 | 0.3868491124 | 1.979 |
| 3 | 10 | exact | 4,725,297 | 0.0001046657562 | 20.42499244 | 0 | 0.3863232804 | 2.511 |
| 3 | 12 | exact | 7,723,382 | 5.513429642e-05 | 22.31607450 | 0 | 0.386522837 | 2.041 |
| 3 | 16 | exact | 7,857,265 | 1.132488251e-06 | 22.41449717 | 0 | 0.3863675663 | 2.598 |
| 3 | 24 | exact | 6,276,695 | 1.549720764e-06 | 22.00018244 | 3 | 0.4683208102 | 2.131 |
| 3 | 32 | exact | 6,275,355 | 1.549720764e-06 | 21.99928563 | 0 | 0.4683992499 | 2.184 |
| 3 | 48 | exact | 6,277,026 | 1.490116119e-06 | 22.00032870 | 0 | 0.4684585568 | 2.740 |
| 3 | 64 | exact | 6,275,062 | 1.668930054e-06 | 21.99893389 | 0 | 0.4685308568 | 3.793 |
| 4 | 5 | exact | 1 | 1 | -0.00000000 | 0 | 0.9995119073 | 1.221 |
| 4 | 6 | exact | 16 | 0.06261944771 | 3.99999873 | 0 | 0.9922328163 | 28.486 |
| 4 | 64 | exact | 1,606,708,339 | 7.916241884e-09 | 30.00006675 | 0 | 0.4683559461 | 599.474 |
| 5 | 6 | sampled | 256 | 0.00884771347 | 7.35582813 | 0 | 0.9999697209 | 3.865 |
| 5 | 8 | sampled | 13,965,931 | 5.24520874e-06 | 23.36535676 | 0 | 0.9999694834 | 3.842 |
| 5 | 64 | sampled | 16,776,682 | 1.192092896e-07 | 23.99990816 | 0 | 0.9999694836 | 4.700 |

The sampled P₂ column above is the empirical plug-in P₂ for comparability. Population P₂ is estimated without diagonal self-pairs by `P2_unbiased`, with its U-statistic standard error in JSON. Empirical support, entropy, top mass and TV can have substantial sampling bias; in particular empirical TV near one at width 5 mostly reflects the sparse sample. The top-bin binomial standard error is conditional on the selected bin and does not remove maximizer selection bias. Marginal standard errors apply to probabilities; entropy uses the local plug-in delta approximation and does not account for unobserved bins.

| u | Tested R values | First tested support > half | First tested P₂ ≤ 2 × uniform |
|---:|:---|:---|:---|
| 3 | 4, 5, 6, 7, 8, 10, 12, 16, 24, 32, 48, 64 | None | None |
| 4 | 5, 6, 64 | None | None |
| 5 | 6, 8, 64 | None | None |

`None` means no tested round count met the condition. For sampled width 5, the P₂ threshold uses the unbiased estimate; observed support cannot establish full-population support. Width 4 tests only R = 6, 64 under the continuation budget; the earlier R = 5 result remains available separately; no claim is made about intervening rounds.

| u | R | Status | Output support | Output max load | Output P₂ | Offset entropy (bits) | Offset top words |
|---:|---:|:---|---:|---:|---:|---:|:---|
| 3 | 4 | exact | 4,096 | 4,096 | 0.000244140625 | -0.00000000 | [0, 0, 0, 0, 0, 0, 0, 0] |
| 3 | 5 | exact | 32,693 | 1,024 | 3.065727651e-05 | -0.00000000 | [4, 0, 0, 0, 4, 0, 0, 0] |
| 3 | 6 | exact | 258,089 | 256 | 3.934459528e-06 | 3.99998613 | [0, 4, 0, 0, 5, 4, 0, 0] |
| 3 | 7 | exact | 1,859,702 | 48 | 5.962383511e-07 | 9.20186006 | [0, 0, 4, 0, 4, 5, 4, 0] |
| 3 | 8 | exact | 7,854,203 | 17 | 1.790719324e-07 | 14.20593432 | [5, 0, 0, 4, 5, 0, 5, 4] |
| 3 | 10 | exact | 7,861,601 | 19 | 1.787861521e-07 | 21.55248449 | [4, 0, 0, 0, 4, 4, 0, 4] |
| 3 | 12 | exact | 7,857,837 | 17 | 1.789575066e-07 | 22.61998880 | [4, 0, 0, 0, 4, 0, 0, 4] |
| 3 | 16 | exact | 7,860,508 | 20 | 1.787780306e-07 | 22.65371240 | [0, 5, 1, 0, 7, 1, 6, 7] |
| 3 | 24 | exact | 6,276,265 | 30 | 2.383142643e-07 | 22.27481912 | [5, 7, 6, 3, 3, 7, 5, 0] |
| 3 | 32 | exact | 6,276,940 | 28 | 2.383718609e-07 | 22.27423221 | [3, 1, 0, 4, 5, 6, 2, 4] |
| 3 | 48 | exact | 6,275,432 | 24 | 2.385077664e-07 | 22.27495763 | [7, 2, 3, 1, 5, 4, 5, 6] |
| 3 | 64 | exact | 6,275,084 | 28 | 2.385210749e-07 | 22.27407530 | [6, 6, 0, 7, 6, 3, 5, 4] |
| 4 | 5 | exact | 1,048,310 | 8,192 | 9.541581676e-07 | -0.00000000 | [8, 0, 0, 0, 8, 0, 0, 0] |
| 4 | 6 | exact | 16,712,230 | 768 | 6.006801812e-08 | 3.99999937 | [5, 8, 0, 0, 11, 8, 0, 0] |
| 4 | 64 | exact | 1,606,706,165 | 36 | 9.312891803e-10 | 30.27469510 | [11, 4, 0, 11, 8, 1, 13, 1] |
| 5 | 6 | sampled | 16,646,236 | 4 | 6.053991086e-08 | 7.62238876 | [24, 24, 0, 0, 27, 24, 0, 0] |
| 5 | 8 | sampled | 16,776,811 | 2 | 5.960752247e-08 | 23.60877450 | [13, 0, 0, 24, 21, 0, 21, 24] |
| 5 | 64 | sampled | 16,776,673 | 2 | 5.960850302e-08 | 23.99993634 | [0, 1, 8, 30, 26, 26, 23, 7] |

Exact histograms are summarized by integer count spectra: each pair [c, f] means f bins have count c, including empty bins. P₂ is also supplied as an exact integer numerator and denominator, and TV as an exact rational. Per-word marginals are integer count arrays in the row JSON. Top-word ties use the smallest packed value. `equal_output_count` is relevant to the offset histogram; the generic summary also records zero-bin counts for other histograms.

Feedforward is included after every compression. The scalar oracle is `arxw.ARX.compress`; `compress_batch` in the original file returns rounds without feedforward. The native implementation passed 612 scalar pair comparisons and a histogram-counter overflow check. The original self-test status is recorded separately in `results/selftest.json`.

Reproduction: build the native library with the command in exhaustive.py, then run `exhaustive.py suite`, `exhaustive.py reference`, and `exhaustive.py render` using the specified interpreter. Long runs must be launched using nohup with redirected input/output and polled; at most four compute workers are supported.

The exact seeded reference covers 4,294,967,296 entries: the identical-table offset is always zero; the independent-table offset has support 2,714,982,759, top count 12, −log₂ P₂ 31.00003515, and 0 zero offsets. Its wall time was 490.217 s. Uniformity for independent tables is an ensemble statement, whereas the realized fixed-table histogram has occupancy fluctuations; its expected P₂ is (2 − 1/N)/N.
