# Fixed single-bit block-offset measurements

Word and bit indices are zero based; bits count from the least significant bit. Output order is `(a,b,c,d,e,f,g,h)`. Signed offsets are first output minus paired output, wordwise modulo 2³², including feedforward. The input-state offset is exactly zero. The fixed base block is zero except w8=`80000000` and w15=`00000100`. Only the prescribed block bit changes; the expanded schedule is recomputed exactly.

Every W column below is **heuristic** unless explicitly marked exact. W is −log₂ of the product of local solution fractions, with the signed-output refinement from `paths.py`. It is not the score of the summed output distribution, a certified optimum, or a bound on its largest atom. The exact output score means −log₂ of the largest output-offset probability. Round indices, beam sizes, and hex vectors are exact experiment parameters or path identifiers; sample tallies estimate probabilities.

## Search method

Each endpoint R is searched independently using the unchanged `search_pair`, `refine`, and `result_key` conventions. The minimum found over these three settings is reported; beams with different widths need not be nested.

| Setting | State beam | Local breadth | Thorough | Signed orientation beam |
|---|---:|---:|---|---:|
| 1 | 3 | 2 | False | 4 |
| 2 | 12 | 4 | True | 4 |
| 3 | 64 | 6 | True | 16 |

The local addition fractions use the Lipmaa–Moriai rule; selector costs are the counts of free output bits. Chained additions and local signed refinements retain the earlier independence assumptions. The chosen path's local addition and selector costs are checked again before recording it.

## Exact deterministic output offsets

For R ≤ word the differing word has not entered: every output word has offset zero (exact). At R = word+1 it enters the last evaluated round: exactly a and e carry `−2^bit mod 2³²`, all other words are zero (exact). Thus the exact output score is 0 throughout R ≤ word+1. The single XOR path may still have positive heuristic W because carries divide this deterministic signed event into paths.

| Position (exact parameter) | R with all-zero output (exact) | Injection R (exact) | a and e offset at injection (exact) | Exact output W |
|---|---|---:|---|---:|
| (4, 24) | 4 | 5 | `ff000000` | 0 |
| (5, 16) | 4–5 | 6 | `ffff0000` | 0 |
| (10, 16) | 4–10 | 11 | `ffff0000` | 0 |

## Scores for every endpoint

An em dash means unknown here, not zero. Setting-score triples are heuristic W in the order listed above; XOR W belongs to the selected signed path.

| Position | R | Best signed path W (heuristic) | XOR W (heuristic) | W by setting (heuristic) | Exact output W |
|---|---:|---:|---:|---|---:|
| (4, 24) | 4 | 0 | 0 | 0, 0, 0 | 0 (exact) |
| (4, 24) | 5 | 5 | 3 | 5, 5, 5 | 0 (exact) |
| (4, 24) | 6 | 32 | 23 | 32, 32, 32 | — |
| (4, 24) | 7 | 84 | 67 | 96, 84, 84 | — |
| (4, 24) | 8 | 166 | 136 | 205, 166, 166 | — |
| (4, 24) | 9 | 227 | 197 | 283, 228, 227 | — |
| (4, 24) | 10 | 285 | 252 | 354, 285, 285 | — |
| (4, 24) | 11 | 365 | 335 | 454, 372, 365 | — |
| (4, 24) | 12 | 442 | 411 | 582, 442, 442 | — |
| (4, 24) | 13 | 541 | 497 | 699, 545, 541 | — |
| (4, 24) | 14 | 632 | 586 | 836, 632, 632 | — |
| (4, 24) | 15 | 730 | 675 | 952, 738, 730 | — |
| (4, 24) | 16 | 804 | 755 | 1062.415037499, 826, 804 | — |
| (4, 24) | 17 | 897 | 851 | 1192.607682577, 919, 897 | — |
| (4, 24) | 18 | 989 | 944 | 1313.415037499, 1014, 989 | — |
| (4, 24) | 19 | 1062 | 1018 | 1466.415037499, 1107, 1062 | — |
| (4, 24) | 20 | 1151 | 1104 | 1605, 1202, 1151 | — |
| (4, 24) | 21 | 1243 | 1194 | 1735, 1299, 1243 | — |
| (4, 24) | 22 | 1342 | 1292 | 1895.415037499, 1423, 1342 | — |
| (4, 24) | 23 | 1432 | 1383 | 2040.415037499, 1519, 1432 | — |
| (4, 24) | 24 | 1536 | 1484 | 2203, 1625, 1536 | — |
| (4, 24) | 25 | 1632 | 1580 | 2333, 1733, 1632 | — |
| (4, 24) | 26 | 1736 | 1683 | 2490, 1844, 1736 | — |
| (4, 24) | 27 | 1832 | 1782 | 2638.700791982, 1955, 1832 | — |
| (4, 24) | 28 | 1936 | 1893 | 2798.700791982, 2066, 1936 | — |
| (4, 24) | 29 | 2033 | 1988 | 2968.700791982, 2172, 2033 | — |
| (4, 24) | 30 | 2143 | 2094 | 3128, 2275, 2143 | — |
| (4, 24) | 31 | 2254 | 2202 | 3307, 2398, 2254 | — |
| (4, 24) | 32 | 2371 | 2316 | 3479, 2514, 2371 | — |
| (4, 24) | 33 | 2486 | 2435 | 3624, 2625, 2486 | — |
| (4, 24) | 34 | 2605 | 2551 | 3787, 2746, 2605 | — |
| (4, 24) | 35 | 2704 | 2654 | 3953, 2854, 2704 | — |
| (4, 24) | 36 | 2809 | 2762 | 4125, 2975, 2809 | — |
| (4, 24) | 37 | 2927 | 2876 | 4305, 3091, 2927 | — |
| (4, 24) | 38 | 3050 | 2997 | 4477.262578414, 3205, 3050 | — |
| (4, 24) | 39 | 3163 | 3111 | 4635.262578414, 3315, 3163 | — |
| (4, 24) | 40 | 3277 | 3223 | 4812.263987985, 3415, 3277 | — |
| (5, 16) | 4 | 0 | 0 | 0, 0, 0 | 0 (exact) |
| (5, 16) | 5 | 0 | 0 | 0, 0, 0 | 0 (exact) |
| (5, 16) | 6 | 5 | 3 | 5, 5, 5 | 0 (exact) |
| (5, 16) | 7 | 40 | 29 | 40, 40, 40 | — |
| (5, 16) | 8 | 92 | 73 | 104, 92, 92 | — |
| (5, 16) | 9 | 174 | 142 | 210, 174, 174 | — |
| (5, 16) | 10 | 236 | 203 | 280, 236, 236 | — |
| (5, 16) | 11 | 307 | 273 | 356, 320, 307 | — |
| (5, 16) | 12 | 384 | 355 | 459, 413, 384 | — |
| (5, 16) | 13 | 454 | 423 | 587, 504, 454 | — |
| (5, 16) | 14 | 542 | 508 | 699, 601, 542 | — |
| (5, 16) | 15 | 619 | 585 | 832, 688, 619 | — |
| (5, 16) | 16 | 681 | 643 | 942, 792, 681 | — |
| (5, 16) | 17 | 767 | 731 | 1083.415037499, 883, 767 | — |
| (5, 16) | 18 | 843 | 804 | 1230, 969, 843 | — |
| (5, 16) | 19 | 931 | 888 | 1397, 1051, 931 | — |
| (5, 16) | 20 | 1039 | 987 | 1508.093109404, 1136, 1039 | — |
| (5, 16) | 21 | 1130 | 1080 | 1645.186218809, 1239, 1130 | — |
| (5, 16) | 22 | 1242 | 1184 | 1777.093109404, 1335, 1242 | — |
| (5, 16) | 23 | 1351 | 1291 | 1945, 1432, 1351 | — |
| (5, 16) | 24 | 1443 | 1387 | 2096, 1530, 1443 | — |
| (5, 16) | 25 | 1547 | 1491 | 2241.607682577, 1626, 1547 | — |
| (5, 16) | 26 | 1647 | 1595 | 2368, 1716, 1647 | — |
| (5, 16) | 27 | 1752 | 1703 | 2509, 1827, 1752 | — |
| (5, 16) | 28 | 1844 | 1794 | 2655.415037499, 1925, 1844 | — |
| (5, 16) | 29 | 1932 | 1886 | 2806.607682577, 2035, 1932 | — |
| (5, 16) | 30 | 2029 | 1987 | 2963.028366640, 2173, 2029 | — |
| (5, 16) | 31 | 2131 | 2090 | 3131.415037499, 2300, 2131 | — |
| (5, 16) | 32 | 2238 | 2191 | 3295.904245328, 2419, 2238 | — |
| (5, 16) | 33 | 2355 | 2300 | 3454.904245328, 2547, 2355 | — |
| (5, 16) | 34 | 2469 | 2413 | 3616.290916187, 2667, 2469 | — |
| (5, 16) | 35 | 2585 | 2530 | 3788.830074999, 2796, 2585 | — |
| (5, 16) | 36 | 2702 | 2642 | 3949, 2907, 2702 | — |
| (5, 16) | 37 | 2790 | 2739 | 4111, 3017, 2790 | — |
| (5, 16) | 38 | 2882 | 2836 | 4294, 3132, 2882 | — |
| (5, 16) | 39 | 2982 | 2936 | 4456, 3246, 2982 | — |
| (5, 16) | 40 | 3089 | 3039 | 4622.607682577, 3370, 3089 | — |
| (10, 16) | 4 | 0 | 0 | 0, 0, 0 | 0 (exact) |
| (10, 16) | 5 | 0 | 0 | 0, 0, 0 | 0 (exact) |
| (10, 16) | 6 | 0 | 0 | 0, 0, 0 | 0 (exact) |
| (10, 16) | 7 | 0 | 0 | 0, 0, 0 | 0 (exact) |
| (10, 16) | 8 | 0 | 0 | 0, 0, 0 | 0 (exact) |
| (10, 16) | 9 | 0 | 0 | 0, 0, 0 | 0 (exact) |
| (10, 16) | 10 | 0 | 0 | 0, 0, 0 | 0 (exact) |
| (10, 16) | 11 | 5 | 3 | 5, 5, 5 | 0 (exact) |
| (10, 16) | 12 | 40 | 29 | 40, 40, 40 | — |
| (10, 16) | 13 | 92 | 73 | 104, 92, 92 | — |
| (10, 16) | 14 | 174 | 142 | 210, 174, 174 | — |
| (10, 16) | 15 | 236 | 203 | 280, 236, 236 | — |
| (10, 16) | 16 | 307 | 273 | 356, 320, 307 | — |
| (10, 16) | 17 | 384 | 355 | 459, 413, 384 | — |
| (10, 16) | 18 | 457 | 426 | 585, 508, 457 | — |
| (10, 16) | 19 | 547 | 512 | 714, 610, 547 | — |
| (10, 16) | 20 | 625 | 590 | 873.415037499, 715, 625 | — |
| (10, 16) | 21 | 691 | 655 | 992.415037499, 806, 691 | — |
| (10, 16) | 22 | 764 | 732 | 1110.415037499, 887, 764 | — |
| (10, 16) | 23 | 863 | 824 | 1254.415037499, 997, 863 | — |
| (10, 16) | 24 | 957 | 913 | 1403.415037499, 1105, 957 | — |
| (10, 16) | 25 | 1038 | 992 | 1523.415037499, 1203, 1038 | — |
| (10, 16) | 26 | 1138 | 1089 | 1684.415037499, 1316, 1138 | — |
| (10, 16) | 27 | 1228 | 1182 | 1817, 1430, 1228 | — |
| (10, 16) | 28 | 1338 | 1284 | 1983, 1560, 1338 | — |
| (10, 16) | 29 | 1437 | 1382 | 2137, 1664, 1437 | — |
| (10, 16) | 30 | 1556 | 1498 | 2283.022720077, 1779, 1556 | — |
| (10, 16) | 31 | 1654 | 1596 | 2431.022720077, 1907, 1654 | — |
| (10, 16) | 32 | 1765 | 1707 | 2588.215365154, 2019, 1765 | — |
| (10, 16) | 33 | 1866 | 1812 | 2753.285754482, 2144, 1866 | — |
| (10, 16) | 34 | 1982 | 1926 | 2922.192645078, 2268, 1982 | — |
| (10, 16) | 35 | 2093 | 2038 | 3098, 2398, 2093 | — |
| (10, 16) | 36 | 2207 | 2150 | 3247, 2532, 2207 | — |
| (10, 16) | 37 | 2315 | 2262 | 3423, 2650, 2315 | — |
| (10, 16) | 38 | 2421 | 2370 | 3576.478399560, 2748, 2421 | — |
| (10, 16) | 39 | 2522 | 2474 | 3719.478399560, 2863, 2522 | — |
| (10, 16) | 40 | 2630 | 2580 | 3885.478399560, 2966, 2630 | — |

## First strict threshold crossings

These are first crossings among the evaluated R = 4…40 of the **heuristic best-found signed path score**, not certified crossings for a global optimum.

| Position | First R with W > 20 (heuristic) | First R with W > 128 (heuristic) |
|---|---:|---:|
| (4, 24) | 6 | 8 |
| (5, 16) | 7 | 9 |
| (10, 16) | 12 | 14 |

## Selected early output-offset vectors

These identify the best-found **heuristic path**, not a proven modal output. Hex words are exact values of the selected vector.

| Position | R | Signed path W (heuristic) | Output offset (a through h) |
|---|---:|---:|---|
| (4, 24) | 6 | 32 | `80442804 ff000000 00000000 00000000 80042000 ff000000 00000000 00000000` |
| (4, 24) | 7 | 84 | `10110224 80440804 ff000000 00000000 00001044 80042000 ff000000 00000000` |
| (5, 16) | 7 | 40 | `04804428 ffff0000 00000000 00000000 00800420 ffff0000 00000000 00000000` |
| (5, 16) | 8 | 92 | `24101102 04804408 ffff0000 00000000 44000010 00800420 ffff0000 00000000` |
| (10, 16) | 12 | 40 | `04804428 ffff0000 00000000 00000000 00800420 ffff0000 00000000 00000000` |
| (10, 16) | 13 | 92 | `24101102 04804408 ffff0000 00000000 44000010 00800420 ffff0000 00000000` |

## Uniform-state cross-check for (4, 24)

Each R uses 4,194,304 = 2^22 independent uniform 256-bit states. The same states are reused across R by restarting PCG64 with seed `0xf100422`. Batches contain at most 65,536 states. Each pair uses the exact `arx.compress` evaluation and identical input states; grouping uses all eight modular offset words. Several scalar evaluations also check each vectorized run. All fractions and tallies in this section are **sampled**, even when a tally is written as an integer ratio. At R=5 the population value is separately exact: one offset with probability 1.

| R | Path W (heuristic) | 2^−W (heuristic) | Distinct offsets (sampled) | Top fraction (sampled) | −log₂ top fraction (sampled) | Selected-vector hits (sampled) |
|---:|---:|---:|---:|---|---:|---|
| 5 | 5 | 0.03125 | 1 | 4194304/4194304 = 1 | 0 | 4194304/4194304 |
| 6 | 32 | 2.32830643654e-10 | 1,217,193 | 9034/4194304 = 0.0021538734436 | 8.858850802 | 8616/4194304 |
| 7 | 84 | 5.16987882846e-26 | 4,194,304 | 1/4194304 = 2.38418579102e-07 | 22 | 0/4194304 |

The following cumulative masses rank offsets by their empirical counts. If fewer than k offsets occur, top-k includes the entire sample. Ranking on the same data can overestimate population top-k mass.

| k (exact rank parameter) | R=5 mass (sampled) | R=6 mass (sampled) | R=7 mass (sampled) |
|---:|---|---|---|
| 1 | 4194304/4194304 = 1 | 9034/4194304 = 0.0021538734436 | 1/4194304 = 2.38418579102e-07 |
| 2 | 4194304/4194304 = 1 | 17986/4194304 = 0.00428819656372 | 2/4194304 = 4.76837158203e-07 |
| 4 | 4194304/4194304 = 1 | 35806/4194304 = 0.00853681564331 | 4/4194304 = 9.53674316406e-07 |
| 8 | 4194304/4194304 = 1 | 71254/4194304 = 0.0169882774353 | 8/4194304 = 1.90734863281e-06 |
| 16 | 4194304/4194304 = 1 | 141635/4194304 = 0.033768415451 | 16/4194304 = 3.81469726562e-06 |
| 32 | 4194304/4194304 = 1 | 281476/4194304 = 0.0671091079712 | 32/4194304 = 7.62939453125e-06 |
| 64 | 4194304/4194304 = 1 | 557958/4194304 = 0.133027553558 | 64/4194304 = 1.52587890625e-05 |
| 128 | 4194304/4194304 = 1 | 840146/4194304 = 0.200306415558 | 128/4194304 = 3.0517578125e-05 |
| 256 | 4194304/4194304 = 1 | 1152945/4194304 = 0.274883508682 | 256/4194304 = 6.103515625e-05 |
| 512 | 4194304/4194304 = 1 | 1290809/4194304 = 0.307752847672 | 512/4194304 = 0.0001220703125 |
| 1,024 | 4194304/4194304 = 1 | 1443296/4194304 = 0.344108581543 | 1024/4194304 = 0.000244140625 |
| 2,048 | 4194304/4194304 = 1 | 1714942/4194304 = 0.408874034882 | 2048/4194304 = 0.00048828125 |
| 4,096 | 4194304/4194304 = 1 | 2073362/4194304 = 0.494328022003 | 4096/4194304 = 0.0009765625 |
| 8,192 | 4194304/4194304 = 1 | 2286398/4194304 = 0.545119762421 | 8192/4194304 = 0.001953125 |
| 16,384 | 4194304/4194304 = 1 | 2439031/4194304 = 0.581510305405 | 16384/4194304 = 0.00390625 |
| 32,768 | 4194304/4194304 = 1 | 2630412/4194304 = 0.627139091492 | 32768/4194304 = 0.0078125 |
| 65,536 | 4194304/4194304 = 1 | 2855177/4194304 = 0.680727243423 | 65536/4194304 = 0.015625 |

For empirical p̂x=cx/N, the requested equal-offset fraction is Σ p̂x² = Σ cx²/N² (sampling two indices with replacement). Its diagonal includes a 1/N contribution. The distinct-index estimator Σ cx(cx−1)/[N(N−1)] is also reported; it is unbiased for the population pair fraction. A zero estimate does not prove the population pair fraction is zero.

| R | Σ p̂x² (sampled) | Distinct-index pair fraction (sampled) |
|---:|---|---|
| 5 | 17592186044416/17592186044416 = 1 | 17592181850112/17592181850112 = 1 |
| 6 | 7598695810/17592186044416 = 0.000431935848724 | 7594501506/17592181850112 = 0.000431697533069 |
| 7 | 4194304/17592186044416 = 2.38418579102e-07 | 0/17592181850112 = 0 |

## Reproduction and limits

Run `/home/sdancer/neo/.venv/bin/python floor.py` from this directory. The script pins itself to one CPU and sets array-library thread limits to one. It regenerates `floor-data.json`, this file, and `REPORT.md`. The JSON records every selected intermediate path, per-setting scores, seeds, and integer sample tallies. `--stage search`, `--stage sample`, and `--stage report` allow staged reproduction; the default `--stage all` recomputes everything. `--output-dir` permits a separate verification directory.

No completeness certificate or exact enumeration is claimed after the deterministic prefix. Local transition fractions need not multiply to the true probability of a jointly consistent path; many paths can lead to one output. Finite samples cannot resolve probabilities far below the sample scale.
