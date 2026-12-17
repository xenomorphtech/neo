# Functional-graph measurements

The reference self-test printed `OK`; its absent optional width-32 comparison was skipped. All requested width-three enumerations, width-four samples, width-five samples, and constant controls are complete. Raw files contain seeds, blocks, constants, timing, and every sampled start; `results/summary.json` contains all comparisons.

The native implementation adds feedforward explicitly and is checked against `ARX.compress`; the supplied `compress_batch` returns the round state.

Packing is little-word order: state integer `x = sum(S[j] << (u*j), j=0..7)`. The default block is exactly `ARX(u).PAD`, with its top bit in word zero; the last word is reduced modulo the word modulus. Random blocks use seed 20261216, replacement constants use seed 20261217, and starts use seed 20261216. Every width-four parameter combination uses 4,096 starts; width five uses 1,024 starts per block for all three blocks.

Uniform reference maps use seeds 101, 202, and 303. Their width-three start streams use map seed XOR `0x91e10da5c79e7b1d`, independently of table generation. For the width-four lazy references, starts use the map seed and output assignment uses map seed XOR `0x7adf3219`.

## Reference law and derivation

Let T=ze^T be the exponential generating function of rooted labelled trees. The mapping decomposition gives F(z)=exp(sum(T^j/j,j>=1))=1/(1-T). Marking cyclic vertices gives F(z,v)=1/(1-vT). Applying Lagrange inversion gives q_m=(N)_m/N^m, p_m=P(M=m)=m q_m/N=q_m-q_(m+1). Here M is the number of cyclic vertices, and conditional on M=m the cyclic restriction is a uniform permutation on m vertices. These are the starting formulas of [Flajolet–Odlyzko, Random Mapping Statistics](https://www-users.cse.umn.edu/~odlyzko/doc/arch/random.mappings.pdf).

Consequently E[M]=sum(m p_m)=sum(q_m), E[M^2]=sum(m^2 p_m); E[C]=sum(p_m H_m) and E[C^2]=sum(p_m (H_m^2+H_m-H_m^(2))). C is also exactly the number of weakly connected components. Thus E[M]~sqrt(pi N/2), Var(M)~(2-pi/2)N, and E[C]~(log(2N)+gamma)/2.

For a permutation on m vertices, define a_n(k)=[z^n]exp(sum(z^j/j,j=1..k)). Then P(L_max<=k | M=m)=a_m(k); a_0..a_k=1 and a_n(k)=a_(n-1)(k)-a_(n-k-1)(k)/n for n>k. The exact mapping moments are E[L_max]=sum(k>=0)(1-sum(p_m a_m(k))) and E[L_max^2]=sum(k>=0)(2k+1)(1-sum(p_m a_m(k))). The width-three values below evaluate these finite-N formulas, truncating M at 12 sqrt(N); the discarded mass is below exp(-71), with ordinary floating-point rounding remaining.

For the asymptotic constants put E1(x)=integral(x..infinity) exp(-t)/t dt and g_r=(1/r!) integral(0..infinity) x^(r-1) exp(-x-E1(x)) dx. The [Shepp–Lloyd permutation moments](https://faculty.wharton.upenn.edu/wp-content/uploads/2012/04/Ordered-cycle-lengths-in-a-random-permutation.pdf) give E[L_perm^r]~g_r N^r. Mixing with M/sqrt(N) tending to a Rayleigh variable gives E[L_max]~g_1 sqrt(pi N/2)=0.78248160099 sqrt(N) and E[L_max^2]~2 g_2 N.

A random-start orbit has rho=mu+lambda with P(rho=m)=p_m and mu uniform on {0,...,m-1} conditional on rho=m. Thus E[mu]=(E[M]-1)/2, E[lambda]=(E[M]+1)/2, E[mu^2]=(2E[M^2]-3E[M]+1)/6, and E[lambda^2]=(2E[M^2]+3E[M]+1)/6. Both means are asymptotic to sqrt(pi N/8); sqrt(N) is their scale, rather than their mean.

The limiting individual-point CDF for either mu/sqrt(N) or lambda/sqrt(N) is G(x)=1-exp(-x^2/2)+x sqrt(pi/2) erfc(x/sqrt(2)), x>=0. The summary JSON reports each empirical distribution’s maximum distance from this CDF, as a descriptive quantity without an independence-based significance test.

To obtain the variance of a graph-wide mean, mark the sum D of all tail lengths. A depth-marked rooted tree satisfies T(z,v)=z exp(T(zv,v)). Differentiation at v=1 gives generating functions F_D=T^2/(1-T)^4 and F_D(D-1)=(7T^3-T^4+T^5)/(1-T)^7. For Q, the sum of reached cycle lengths over all starts, the corresponding functions are F_Q=T/(1-T)^4 and F_Q(Q-1)=(9T^2-T^3+T^4)/(1-T)^7. For any G(T)=sum a_m T^m with zero constant, Lagrange inversion yields (N!/N^N)[z^N]G(T)=sum a_m p_m. We evaluate those coefficient sums, add the first factorial moment to the second, and divide by N^2. In particular Var(D/N)~(7/15-pi/8)N and Var(Q/N)~(3/5-pi/8)N.

For k independent uniform starts on one random map, Var(sample mean)=Var(graph mean)+(Var(point statistic)-Var(graph mean))/k. This ensemble variance is used for the sampled-mean z-scores. It retains variation between maps; repeated starts do not provide independent random-map replications. All z-scores are descriptive standardized differences, with no normality or multiple-comparison claim.

For in-degree counts D_j, p_j=binom(N,j) N^(-j)(1-1/N)^(N-j) and p_jj=(N)_(2j)/(j!^2 N^(2j)) (1-2/N)^(N-2j). E[D_j]=N p_j and Var(D_j)=N p_j(1-p_j)+N(N-1)(p_jj-p_j^2). These are the exact occupancy formulas: vertex degrees are independent Poisson(1) variables conditioned on their sum being N, with individual marginal Binomial(N,1/N).

| u | Statistic | Expectation | Standard deviation |
|---:|---|---:|---:|
| 3 | cyclic_nodes | 5,133.241 | 2,683.120 |
| 3 | number_cycles | 8.953 | 2.778 |
| 3 | longest_cycle | 3,205.149 | 2,011.108 |
| 3 | mean_tail | 2,566.121 | 1,113.892 |
| 3 | mean_reached_cycle | 2,567.121 | 1,864.807 |
| 3 | point_tail | 2,566.121 | 2,143.725 |
| 3 | point_cycle | 2,567.121 | 2,143.725 |
| 4 | cyclic_nodes | 82,136.862 | 42,934.699 |
| 4 | number_cycles | 11.726 | 3.239 |
| 4 | longest_cycle (asymptotic) | 51,280.714 | 32,180.383 |
| 4 | mean_tail | 41,067.931 | 17,823.718 |
| 4 | mean_reached_cycle | 41,068.931 | 29,838.630 |
| 4 | point_tail | 41,067.931 | 34,302.597 |
| 4 | point_cycle | 41,068.931 | 34,302.597 |
| 5 | cyclic_nodes | 1,314,194.792 | 686,959.963 |
| 5 | number_cycles | 14.498 | 3.642 |
| 5 | longest_cycle (asymptotic) | 820,491.427 | 514,886.130 |
| 5 | mean_tail | 657,096.896 | 285,180.934 |
| 5 | mean_reached_cycle | 657,097.896 | 477,419.795 |
| 5 | point_tail | 657,096.896 | 548,844.537 |
| 5 | point_cycle | 657,097.896 | 548,844.537 |

## Exhaustive width three

Each cell below is `observed (z)`, with the expectations and standard deviations above. All rows have N=16,777,216; cycles equal connected components. Cycle and histogram data are complete in the linked raw files.

| u | R | Block | Constants / reference seed | Cyclic nodes | Cycles = components | Longest cycle | Mean tail |
|---:|---:|---|---|---:|---:|---:|---:|
| 3 | — | [uniform reference](results/random-table-u3-r0-padding-default-s101-n4096.json) | 101 | 3,690 (-0.54) | 3 (-2.14) | 3,613 (+0.20) | 1,815.459 (-0.67) |
| 3 | — | [uniform reference](results/random-table-u3-r0-padding-default-s202-n4096.json) | 202 | 6,337 (+0.45) | 13 (+1.46) | 3,032 (-0.09) | 2,080.174 (-0.44) |
| 3 | — | [uniform reference](results/random-table-u3-r0-padding-default-s303-n4096.json) | 303 | 8,376 (+1.21) | 9 (+0.02) | 5,981 (+1.38) | 1,341.888 (-1.10) |
| 3 | 1 | [padding](results/table-u3-r1-padding-default-s20261216-n4096.json) | default | 6,026 (+0.33) | 9 (+0.02) | 1,837 (-0.68) | 2,440.734 (-0.11) |
| 3 | 8 | [padding](results/table-u3-r8-padding-default-s20261216-n4096.json) | default | 6,622 (+0.55) | 6 (-1.06) | 3,606 (+0.20) | 1,625.175 (-0.84) |
| 3 | 16 | [padding](results/table-u3-r16-padding-default-s20261216-n4096.json) | default | 5,064 (-0.03) | 12 (+1.10) | 2,420 (-0.39) | 1,903.947 (-0.59) |
| 3 | 24 | [padding](results/table-u3-r24-padding-default-s20261216-n4096.json) | default | 11,492 (+2.37) | 10 (+0.38) | 4,833 (+0.81) | 1,226.975 (-1.20) |
| 3 | 32 | [padding](results/table-u3-r32-padding-default-s20261216-n4096.json) | default | 6,328 (+0.45) | 9 (+0.02) | 4,083 (+0.44) | 1,938.114 (-0.56) |
| 3 | 48 | [padding](results/table-u3-r48-padding-default-s20261216-n4096.json) | default | 3,301 (-0.68) | 10 (+0.38) | 2,075 (-0.56) | 4,553.236 (+1.78) |
| 3 | 64 | [padding](results/table-u3-r64-padding-default-s20261216-n4096.json) | default | 2,161 (-1.11) | 10 (+0.38) | 1,487 (-0.85) | 5,226.147 (+2.39) |
| 3 | 64 | [padding](results/table-u3-r64-padding-random-s20261216-n4096.json) | random | 5,919 (+0.29) | 12 (+1.10) | 4,312 (+0.55) | 4,639.653 (+1.86) |
| 3 | 64 | [padding](results/table-u3-r64-padding-zero-s20261216-n4096.json) | zero | 6,292 (+0.43) | 8 (-0.34) | 5,193 (+0.99) | 2,471.610 (-0.08) |
| 3 | 1 | [random](results/table-u3-r1-random-default-s20261216-n4096.json) | default | 6,026 (+0.33) | 9 (+0.02) | 1,837 (-0.68) | 2,440.734 (-0.11) |
| 3 | 8 | [random](results/table-u3-r8-random-default-s20261216-n4096.json) | default | 7,973 (+1.06) | 13 (+1.46) | 3,864 (+0.33) | 1,371.992 (-1.07) |
| 3 | 16 | [random](results/table-u3-r16-random-default-s20261216-n4096.json) | default | 10,164 (+1.87) | 13 (+1.46) | 2,822 (-0.19) | 1,398.442 (-1.05) |
| 3 | 24 | [random](results/table-u3-r24-random-default-s20261216-n4096.json) | default | 3,920 (-0.45) | 8 (-0.34) | 2,820 (-0.19) | 3,063.306 (+0.45) |
| 3 | 32 | [random](results/table-u3-r32-random-default-s20261216-n4096.json) | default | 2,874 (-0.84) | 7 (-0.70) | 2,591 (-0.31) | 2,061.491 (-0.45) |
| 3 | 48 | [random](results/table-u3-r48-random-default-s20261216-n4096.json) | default | 2,713 (-0.90) | 10 (+0.38) | 1,000 (-1.10) | 2,463.990 (-0.09) |
| 3 | 64 | [random](results/table-u3-r64-random-default-s20261216-n4096.json) | default | 4,155 (-0.36) | 9 (+0.02) | 2,515 (-0.34) | 2,208.544 (-0.32) |
| 3 | 64 | [random](results/table-u3-r64-random-random-s20261216-n4096.json) | random | 6,917 (+0.66) | 6 (-1.06) | 6,258 (+1.52) | 2,463.600 (-0.09) |
| 3 | 64 | [random](results/table-u3-r64-random-zero-s20261216-n4096.json) | zero | 6,617 (+0.55) | 11 (+0.74) | 3,107 (-0.05) | 2,639.500 (+0.07) |
| 3 | 1 | [zero](results/table-u3-r1-zero-default-s20261216-n4096.json) | default | 6,026 (+0.33) | 9 (+0.02) | 1,837 (-0.68) | 2,440.734 (-0.11) |
| 3 | 8 | [zero](results/table-u3-r8-zero-default-s20261216-n4096.json) | default | 6,622 (+0.55) | 6 (-1.06) | 3,606 (+0.20) | 1,625.175 (-0.84) |
| 3 | 16 | [zero](results/table-u3-r16-zero-default-s20261216-n4096.json) | default | 5,064 (-0.03) | 12 (+1.10) | 2,420 (-0.39) | 1,903.947 (-0.59) |
| 3 | 24 | [zero](results/table-u3-r24-zero-default-s20261216-n4096.json) | default | 2,562 (-0.96) | 8 (-0.34) | 1,273 (-0.96) | 3,044.421 (+0.43) |
| 3 | 32 | [zero](results/table-u3-r32-zero-default-s20261216-n4096.json) | default | 7,662 (+0.94) | 10 (+0.38) | 2,629 (-0.29) | 1,626.839 (-0.84) |
| 3 | 48 | [zero](results/table-u3-r48-zero-default-s20261216-n4096.json) | default | 8,230 (+1.15) | 7 (-0.70) | 6,637 (+1.71) | 1,138.530 (-1.28) |
| 3 | 64 | [zero](results/table-u3-r64-zero-default-s20261216-n4096.json) | default | 5,369 (+0.09) | 12 (+1.10) | 2,150 (-0.52) | 2,207.921 (-0.32) |
| 3 | 64 | [zero](results/table-u3-r64-zero-random-s20261216-n4096.json) | random | 8,071 (+1.09) | 6 (-1.06) | 5,586 (+1.18) | 1,282.954 (-1.15) |
| 3 | 64 | [zero](results/table-u3-r64-zero-zero-s20261216-n4096.json) | zero | 7,518 (+0.89) | 4 (-1.78) | 6,749 (+1.76) | 2,220.125 (-0.31) |

In-degree reference values:

| Degree | Expected count | Standard deviation |
|---:|---:|---:|
| 0 | 6,171,992.663 | 1,277.065 |
| 1 | 6,171,993.030 | 1,975.207 |
| 2 | 3,085,996.515 | 1,396.682 |
| 3 | 1,028,665.444 | 844.578 |
| 4 | 257,166.330 | 466.634 |
| 5 | 51,433.257 | 220.800 |
| 6 | 8,572.207 | 91.969 |
| 7 | 1,224.601 | 34.947 |
| 8 | 153.075 | 12.370 |
| 9 | 17.008 | 4.124 |
| 10 | 1.701 | 1.304 |
| 11 | 0.155 | 0.393 |

The histogram columns are counts for degrees 0,1,2,3,4,5, and at least 6; the last column is the degree-zero z-score. `results/summary.json` supplies the observed count, exact expectation, standard deviation, and z-score for every individual degree through 16.

| R | Block | Constants / seed | In-degree histogram (0,1,2,3,4,5,>=6) | z(D_0) |
|---:|---|---|---|---:|
| — | reference | 101 | 6171830, 6171809, 3086854, 1028485, 256636, 51580, 10022 | -0.13 |
| — | reference | 202 | 6169977, 6176407, 3083854, 1027611, 257959, 51587, 9821 | -1.58 |
| — | reference | 303 | 6172173, 6171658, 3086027, 1028967, 256865, 51497, 10029 | +0.14 |
| 1 | padding | default | 5761536, 6609920, 3263488, 937984, 195072, 9216, 0 | -321.41 |
| 8 | padding | default | 6177950, 6166412, 3082334, 1029859, 258495, 52018, 10148 | +4.66 |
| 16 | padding | default | 6173177, 6169899, 3086681, 1029023, 257005, 51360, 10071 | +0.93 |
| 24 | padding | default | 6174355, 6169204, 3084902, 1030343, 256400, 52085, 9927 | +1.85 |
| 32 | padding | default | 6173418, 6169821, 3086860, 1027853, 257705, 51603, 9956 | +1.12 |
| 48 | padding | default | 6170641, 6174146, 3085333, 1028515, 257510, 51231, 9840 | -1.06 |
| 64 | padding | default | 6170708, 6174133, 3084857, 1029174, 257316, 51164, 9864 | -1.01 |
| 64 | padding | random | 6169997, 6173861, 3087346, 1028290, 256369, 51419, 9934 | -1.56 |
| 64 | padding | zero | 6171580, 6174153, 3083503, 1028830, 257615, 51641, 9894 | -0.32 |
| 1 | random | default | 5761536, 6609920, 3263488, 937984, 195072, 9216, 0 | -321.41 |
| 8 | random | default | 6180005, 6163975, 3081975, 1029976, 258916, 52136, 10233 | +6.27 |
| 16 | random | default | 6175285, 6168823, 3083008, 1030744, 258124, 51345, 9887 | +2.58 |
| 24 | random | default | 6172036, 6172084, 3086132, 1028452, 256666, 51908, 9938 | +0.03 |
| 32 | random | default | 6169266, 6174438, 3087647, 1028506, 256174, 51325, 9860 | -2.14 |
| 48 | random | default | 6173322, 6170521, 3085321, 1029188, 257326, 51624, 9914 | +1.04 |
| 64 | random | default | 6173626, 6168711, 3087546, 1029445, 256255, 51374, 10259 | +1.28 |
| 64 | random | random | 6170457, 6174035, 3086346, 1028354, 256419, 51420, 10185 | -1.20 |
| 64 | random | zero | 6170726, 6174234, 3084821, 1028897, 257626, 50900, 10012 | -0.99 |
| 1 | zero | default | 5761536, 6609920, 3263488, 937984, 195072, 9216, 0 | -321.41 |
| 8 | zero | default | 6177950, 6166412, 3082334, 1029859, 258495, 52018, 10148 | +4.66 |
| 16 | zero | default | 6173177, 6169899, 3086681, 1029023, 257005, 51360, 10071 | +0.93 |
| 24 | zero | default | 6172339, 6172540, 3084394, 1029184, 257133, 51602, 10024 | +0.27 |
| 32 | zero | default | 6171207, 6173381, 3085568, 1028837, 256486, 51776, 9961 | -0.62 |
| 48 | zero | default | 6172294, 6170603, 3087224, 1028621, 257553, 50986, 9935 | +0.24 |
| 64 | zero | default | 6172815, 6171786, 3084291, 1029288, 257510, 51769, 9757 | +0.64 |
| 64 | zero | random | 6171260, 6172495, 3087041, 1028023, 256925, 51572, 9900 | -0.57 |
| 64 | zero | zero | 6172681, 6169607, 3088141, 1028387, 257155, 51493, 9752 | +0.54 |

## State bijection and the conditional permutation comparison

Each round without feedforward is invertible: the shifted words recover old a,b,c,e,f,g, then t2 is known, t1=new_a-t2, old_d=new_e-t1, and old_h=t1-Sigma1(old_e)-Ch(old_e,old_f,old_g)-K-w. For compress, R=0 already gives 2S and has 2^8 preimages per reachable output. The first positive round count, R=1, is also nonbijective, as the exhaustive witnesses below show. The assertion of a permutation regime through 16 rounds is therefore false for the specified object.

| u | R | Block | First input | Second input | Common output |
|---:|---:|---|---:|---:|---:|
| 3 | 1 | padding | 502507 | 2101248 | 2150404 |
| 3 | 1 | random | 502507 | 2101248 | 2150404 |
| 3 | 1 | zero | 502507 | 2101248 | 2134016 |

All requested R=8,16,64 maps have positive counts of missing outputs and outputs with in-degree at least two. Their cycle-length distributions follow below; their vertices also include trees. The conditional request to compare permutation maps does not apply. For a uniform permutation the exact formulas would be E[C]=H_N, Var(C)=H_N-H_N^(2), E[number of length-j cycles]=1/j, cyclic nodes=N, and tail lengths=0. The exact longest-cycle CDF is a_N(k) above, with E[L_max]~g_1 N and Var(L_max)~(g_2-g_1^2)N^2; here g_1=0.624329988544 and g_2=0.426695764660.

| R | Block | Cycle lengths, with multiplicity |
|---:|---|---|
| 8 | padding | 1×1, 3×1, 9×1, 1280×1, 1723×1, 3606×1 |
| 16 | padding | 1×1, 11×1, 20×1, 25×1, 33×1, 44×1, 87×1, 358×1, 503×1, 612×1, 950×1, 2420×1 |
| 64 | padding | 1×1, 2×1, 3×1, 5×1, 42×1, 47×1, 60×1, 228×1, 286×1, 1487×1 |
| 8 | random | 1×1, 2×1, 14×1, 18×1, 20×1, 65×1, 198×1, 257×1, 272×1, 397×1, 824×1, 2041×1, 3864×1 |
| 16 | random | 1×1, 4×1, 6×1, 12×1, 18×1, 33×1, 51×1, 852×1, 903×1, 1303×1, 1828×1, 2331×1, 2822×1 |
| 64 | random | 1×1, 17×1, 40×1, 52×1, 56×1, 139×1, 219×1, 1116×1, 2515×1 |
| 8 | zero | 1×1, 3×1, 9×1, 1280×1, 1723×1, 3606×1 |
| 16 | zero | 1×1, 11×1, 20×1, 25×1, 33×1, 44×1, 87×1, 358×1, 503×1, 612×1, 950×1, 2420×1 |
| 64 | zero | 1×1, 5×2, 18×1, 35×1, 66×1, 137×1, 332×1, 480×1, 784×1, 1356×1, 2150×1 |

## Iterated widths four and five

Every start is processed by Brent detection, followed by recovery of the exact tail and cycle length. The minimum packed state on a cycle is its identifier, so distinct cycles of equal length remain distinct. The reference at width four is a lazy uniform mapping: a previously unevaluated state receives an independent uniform output from a seeded generator, and every later lookup reuses it. Three reference maps use seeds 101, 202, and 303 and exactly the same start count and algorithm; they can be compared to every R because the reference law has no round parameter.

The sum of lengths of distinct observed cycles is a rigorous lower bound on cyclic nodes. No distribution-free upper bound below N follows from repeats: unvisited basins may contain arbitrary cycles. The additional estimate assumes the random-mapping model. For a specified l-cycle the exact basin-size probability is P(S=s)=binom(N-l,s-l) l s^(s-l-1) (N-s)^(N-s) / N^(N-l), s=l,...,N, with 0^0=1; this counts the rooted forest and the remaining mapping. Stirling expansion gives the limiting basin law used here. For a cycle of length l let a=l/sqrt(N); the limiting basin fraction conditional on that cycle is X=a^2/(a^2+Z^2), where Z is half-normal. We integrate pi_l=E[1-(1-X)^k] and use sum(observed distinct cycles l/pi_l), a Horvitz–Thompson estimate using asymptotic inclusion probabilities. Observed repeat frequencies identify distinct discoveries and give the Good–Turing unseen-basin-mass diagnostic f1/k. The estimate and its z-score are model dependent, lack a calibrated confidence interval, and are not an exact total. That z-score uses the ensemble standard deviation of total cyclic nodes and omits additional estimation uncertainty. Width-three reference maps additionally calibrate this estimator against known exhaustive cyclic-node totals in the summary JSON.

| u | R | Block / reference | Starts | Distinct cycles | Cyclic-node lower bound | Model estimate (model z) | Mean tail (ensemble z) | Mean reached cycle (ensemble z) | Above cap |
|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|
| 4 | — | [reference 101](results/random-walk-u4-r0-padding-default-s101-n4096.json) | 4096 | 6 | 77,890 | 79,636.16 (-0.06) | 34,838.08 (-0.35) | 65,150.11 (+0.81) | 0/4096 |
| 4 | — | [reference 202](results/random-walk-u4-r0-padding-default-s202-n4096.json) | 4096 | 2 | 35,733 | 35,746.47 (-1.08) | 37,547.10 (-0.20) | 31,486.26 (-0.32) | 0/4096 |
| 4 | — | [reference 303](results/random-walk-u4-r0-padding-default-s303-n4096.json) | 4096 | 2 | 129,820 | 130,280.35 (+1.12) | 36,956.75 (-0.23) | 128,955.84 (+2.95) | 0/4096 |
| 4 | 16 | [padding](results/walk-u4-r16-padding-default-s20261216-n4096.json) | 4096 | 6 | 20,766 | 21,871.48 (-1.40) | 86,949.61 (+2.57) | 8,964.98 (-1.08) | 0/4096 |
| 4 | 32 | [padding](results/walk-u4-r32-padding-default-s20261216-n4096.json) | 4096 | 4 | 84,071 | 84,400.69 (+0.05) | 43,628.37 (+0.14) | 68,034.94 (+0.90) | 0/4096 |
| 4 | 64 | [padding](results/walk-u4-r64-padding-default-s20261216-n4096.json) | 4096 | 5 | 59,465 | 60,424.44 (-0.51) | 29,132.96 (-0.67) | 37,129.48 (-0.13) | 0/4096 |
| 4 | 16 | [random](results/walk-u4-r16-random-default-s20261216-n4096.json) | 4096 | 4 | 71,996 | 72,192.79 (-0.23) | 58,677.86 (+0.99) | 45,901.36 (+0.16) | 0/4096 |
| 4 | 32 | [random](results/walk-u4-r32-random-default-s20261216-n4096.json) | 4096 | 7 | 125,673 | 126,153.81 (+1.03) | 17,814.11 (-1.30) | 30,270.43 (-0.36) | 0/4096 |
| 4 | 64 | [random](results/walk-u4-r64-random-default-s20261216-n4096.json) | 4096 | 8 | 82,703 | 84,246.56 (+0.05) | 33,381.47 (-0.43) | 31,254.37 (-0.33) | 0/4096 |
| 4 | 16 | [zero](results/walk-u4-r16-zero-default-s20261216-n4096.json) | 4096 | 6 | 20,766 | 21,871.48 (-1.40) | 87,364.19 (+2.60) | 8,927.69 (-1.08) | 0/4096 |
| 4 | 32 | [zero](results/walk-u4-r32-zero-default-s20261216-n4096.json) | 4096 | 4 | 106,942 | 106,974.40 (+0.58) | 23,948.41 (-0.96) | 42,165.93 (+0.04) | 0/4096 |
| 4 | 64 | [zero](results/walk-u4-r64-zero-default-s20261216-n4096.json) | 4096 | 7 | 106,339 | 106,635.01 (+0.57) | 26,634.71 (-0.81) | 41,194.26 (+0.00) | 0/4096 |
| 5 | 64 | [padding](results/walk-u5-r64-padding-default-s20261216-n1024.json) | 1024 | 4 | 193,184 | 228,422.26 (-1.58) | 1,146,007.80 (+1.71) | 36,005.16 (-1.30) | 0/1024 |
| 5 | 64 | [random](results/walk-u5-r64-random-default-s20261216-n1024.json) | 1024 | 6 | 764,315 | 808,076.57 (-0.74) | 461,943.80 (-0.68) | 303,921.94 (-0.74) | 0/1024 |
| 5 | 64 | [zero](results/walk-u5-r64-zero-default-s20261216-n1024.json) | 1024 | 5 | 850,193 | 869,447.63 (-0.65) | 569,885.58 (-0.31) | 205,771.41 (-0.95) | 0/1024 |

Calibration of the cyclic-node estimator on the three exhaustive width-three references, each using 4,096 independent starts:

| Reference seed | Exact cyclic nodes | Observed lower bound | Model estimate | Estimate minus exact |
|---:|---:|---:|---:|---:|
| 101 | 3,690 | 3,676 | 3,696.84 | +6.84 |
| 202 | 6,337 | 6,314 | 6,392.94 | +55.94 |
| 303 | 8,376 | 8,354 | 8,368.43 | -7.57 |

The following cycle-length distributions weight each cycle by its number of sampled starts. The raw cycle IDs and per-cycle hit counts distinguish equal-length cycles. Tail quantiles are minimum, 10%, 25%, median, 75%, 90%, maximum.

| u | R | Block / reference | Cycle length : start count | Tail quantiles |
|---:|---:|---|---|---|
| 4 | — | reference 101 | 212: 1, 485: 1, 582: 1, 1945: 17, 7002: 148, 67664: 3928 | 30.0, 5,574.0, 17,406.8, 32,978.0, 54,334.5, 65,119.0, 79,735.0 |
| 4 | — | reference 202 | 4153: 14, 31580: 4082 | 11.0, 7,968.5, 18,023.5, 33,634.5, 54,240.8, 72,256.0, 110,929.0 |
| 4 | — | reference 303 | 613: 8, 129207: 4088 | 0.0, 4,229.5, 14,543.5, 33,604.0, 52,803.8, 72,514.0, 131,486.0 |
| 4 | 16 | padding | 200: 154, 1078: 1, 2033: 5, 3803: 19, 4258: 37, 9394: 3880 | 1.0, 28,234.0, 54,487.5, 84,560.0, 119,361.0, 154,747.0, 178,680.0 |
| 4 | 32 | padding | 1071: 2, 4143: 10, 10348: 20, 68509: 4064 | 27.0, 8,149.5, 25,956.0, 42,211.5, 62,739.0, 77,338.0, 112,214.0 |
| 4 | 64 | padding | 166: 11, 1188: 1, 3457: 311, 12116: 312, 42538: 3461 | 15.0, 6,370.5, 15,213.8, 25,061.5, 42,697.2, 57,361.5, 80,064.0 |
| 4 | 16 | random | 1773: 1, 3470: 488, 14599: 48, 52154: 3559 | 9.0, 8,808.0, 23,151.0, 51,426.0, 93,884.8, 123,998.0, 156,491.0 |
| 4 | 32 | random | 566: 1, 5380: 49, 12833: 184, 16864: 614, 20074: 463, 28228: 1074, 41728: 1711 | 1.0, 3,299.0, 8,785.8, 15,354.5, 24,786.8, 36,161.5, 58,841.0 |
| 4 | 64 | random | 53: 1, 366: 2, 1230: 2, 4243: 7, 5949: 20, 10403: 195, 25917: 905, 34542: 2964 | 3.0, 7,015.5, 18,385.5, 32,057.5, 47,509.2, 59,677.5, 88,780.0 |
| 4 | 16 | zero | 200: 172, 1078: 1, 2033: 6, 3803: 20, 4258: 32, 9394: 3865 | 33.0, 28,734.0, 55,022.0, 85,815.5, 119,229.2, 155,326.5, 178,234.0 |
| 4 | 32 | zero | 3371: 7, 10049: 1478, 13512: 768, 80010: 1843 | 3.0, 3,813.0, 9,075.8, 19,171.5, 33,533.5, 51,681.5, 86,547.0 |
| 4 | 64 | zero | 1478: 3, 2593: 5, 6396: 33, 8031: 126, 12056: 219, 28897: 506, 46888: 3204 | 5.0, 3,857.0, 10,964.8, 25,220.5, 39,369.2, 52,660.0, 76,790.0 |
| 5 | 64 | padding | 9771: 1, 33794: 960, 66817: 50, 82802: 13 | 2,381.0, 306,082.8, 556,547.2, 1,033,485.5, 1,594,051.8, 2,321,925.4, 2,976,316.0 |
| 5 | 64 | random | 18814: 1, 21273: 149, 31351: 63, 70863: 94, 160318: 105, 461696: 612 | 3,213.0, 116,085.7, 261,871.0, 422,748.5, 657,188.5, 825,095.5, 1,508,320.0 |
| 5 | 64 | zero | 42175: 302, 43328: 196, 73769: 3, 292146: 181, 398775: 342 | 2,504.0, 107,593.8, 277,875.5, 537,518.0, 772,613.0, 1,122,729.8, 1,653,026.0 |

For width five the fractions exceeding 10,000,000 distinct orbit steps (rho=tail+cycle length) are padding: 0/1024 (0.000000%); random: 0/1024 (0.000000%); zero: 0/1024 (0.000000%); 0 starts were unresolved. The cap is on the first-repeat orbit length. Detection allows up to four times that many evaluations so that Brent overhead does not censor an orbit shorter than the cap; tail recovery and canonical cycle identification add further evaluations. For Brent detection alone, counts above ten million evaluations are padding: 0/1024; random: 0/1024; zero: 0/1024. Counting detection, tail recovery, and cycle identification together gives padding: 15/1024; random: 0/1024; zero: 0/1024 above ten million. Resolved above-cap orbits retain their measured lengths; unresolved records have zero lengths and are excluded from moment summaries.

## Constant controls and interpretation

Replacing constants changes the realized graph; the exhaustive control rows quantify the movement for each block. A single graph under each control cannot establish an ensemble shift. Round-eight degree-zero deviations should be assessed directly against the exact occupancy standard deviation, while large-cycle and tail measurements have much broader random-map variation. The padding and zero blocks have identical width-three graph statistics at R=8 and R=16; those repeated rows are dependent observations.

| Block | Constant control | Change in cyclic nodes | Change in cycles | Change in longest cycle | Change in mean tail |
|---|---|---:|---:|---:|---:|
| padding | zero | +4,131 | -2 | +3,706 | -2,754.537 |
| padding | random | +3,758 | +2 | +2,825 | -586.494 |
| zero | zero | +2,149 | -8 | +4,599 | +12.205 |
| zero | random | +2,702 | -6 | +3,436 | -924.966 |
| random | zero | +2,462 | +2 | +592 | +430.956 |
| random | random | +2,762 | -3 | +3,743 | +255.056 |

## Reproduction and checks

Use `/home/sdancer/neo/.venv/bin/python`; the engine compiles its embedded C++ source locally with `g++ -O3 -fopenmp`. Run long commands detached and poll their logs:

```sh
nohup setsid /home/sdancer/neo/.venv/bin/python run.py all > progress.log 2>&1 < /dev/null &
```

`run.py all` includes the self-test, parity checks, measurements, law calculations, audits, and both reports. For selective resumption the available phases include `u3`, `u4`, `u5`, `laws`, `audit`, and `report`; run the last three phases in that order after new measurements. The driver resumes completed jobs and restricts work to eight CPUs. Exhaustive analysis stores four uint32 arrays (256 MiB at width three), plus small cycle records. Width-four and width-five map walks use constant memory per start; the lazy random reference stores only revealed outputs. No width-four or width-five full table is allocated.

Validation includes 4,320 native/reference comparisons, scalar verification of every exhaustive collision witness, in-degree and basin conservation, 512 Brent walks matched against exhaustive results, and independent enumeration of all maps on one through five vertices to check the finite-size means and variances. `results/audit.json` records those checks, `results/validation.json` records the self-test, and `results/provenance.json` records source hashes, seeds, CPU affinity, and compiler version.
