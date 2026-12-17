# Offset-distribution measurements

Offsets are compress(S,B,R) minus compress(S,B′,R), wordwise modulo 2^u, at injection word j=8 and R=j+r. The common prefix is a bijection, so counting starts immediately after injection, with a uniform state and paired a,e shifted by q=((B[j] XOR 2^b)-B[j]) mod 2^u. The feedforward cancels. The base block is the final convention in WIDTH.md. Bits b are absolute word positions, starting at zero.

**Labels:** E means exact; S means sampled. Every probability-derived statistic below carries its source label; r and b are fixed parameter indices. The c column is a fitted coefficient derived from the identified E/S observations, not an exact population exponent. All deterministic r=1 laws are labelled E, including in otherwise sampled widths.

Exact enumeration covers every one of 2^24 states at u=3 and every one of 2^32 states at u=4, using at most eight native workers and batches no larger than 2^24 states. At u=4, r=5 was omitted under the continuation cutoff: the dispersed-state r=5 pilot used 2^20 states in 0.823604 seconds, projecting about 449.8 minutes for all eight cells (even one full cell projects about 56.2 minutes), exceeding 40 minutes. Thus u=4 covers r=1..4; all other widths cover r=1..5.

For u=5, a general exact class counter through five rounds was not implemented: the exhaustive domain has 2^40 states, and the two-round selector reduction does not preserve the joint state correlations needed for later rounds. The permitted fallback uses 2^26 pseudorandom states per bit and scaling. Widths 6, 7, and 8 use 2^24. The native sampler uses a reproducible 64-bit counter mixer with seed 20261216; its low 8u bits supply each state, and the same states are reused across bits, scalings, and r. The reported standard errors assume independent uniform samples; the generator supplies a pseudorandom numerical approximation, not a proof of independence.

For sampled rows, support is the number of observed atoms, entropy is the downward-biased empirical plug-in entropy, and P2 is the empirical sum of squared frequencies. The JSON also stores the unbiased collision estimator (sum count²-n)/(n(n-1)). The binomial standard error sqrt(p_max(1-p_max)/n) is evaluated at the selected empirical mode and excludes mode-selection bias; sparse later-round modes can be severely sample-limited.

The JSON stores each maximum offset and count, sample size, standard error, and case wall time. Exact rows through r=3 contain the complete sorted (eight-word offset,count) distribution. Ties in the maximum are resolved lexicographically.

| u | enumeration/sample plan | measured sum of case wall times (seconds) |
|---:|---|---:|
| 3 | exact | 7.559 measured |
| 4 | exact | 1804.405 measured |
| 5 | sampled | 267.457 measured |
| 6 | sampled | 71.635 measured |
| 7 | sampled | 72.884 measured |
| 8 | sampled | 105.941 measured |

The timing sums include native enumeration, histogram reduction/sorting, and native file output, but exclude Python distribution expansion; driver wall_seconds may reflect a resumed invocation. Exact per-cell enumeration_seconds are also retained.

## u = 3

| scaling | r | b | −log2 p_max | support | −log2 P2 | entropy (bits) | c | p_max standard error |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| floor | 1 | 0 | -0.000000 E | 1 E | -0.000000 E | 0.000000 E | -0.000000 fit(E) | 0 E |
| floor | 2 | 0 | 4.385290 E | 64 E | 4.938291 E | 5.277562 E | 0.732978 fit(E+S) | 0 E |
| floor | 3 | 0 | 7.215365 E | 3968 E | 9.680450 E | 10.654078 E | 2.263425 fit(E+S) | 0 E |
| floor | 4 | 0 | 9.620080 E | 185822 E | 13.848369 E | 15.785973 E | 2.546475 fit(E+S) | 0 E |
| floor | 5 | 0 | 9.620080 E | 3870458 E | 17.091708 E | 20.473497 E | 2.888391 fit(E+S) | 0 E |
| floor | 1 | 1 | -0.000000 E | 1 E | -0.000000 E | 0.000000 E | -0.000000 fit(E) | 0 E |
| floor | 2 | 1 | 4.415037 E | 56 E | 5.508147 E | 5.655639 E | 0.637573 fit(E+S) | 0 E |
| floor | 3 | 1 | 7.607683 E | 2416 E | 10.198721 E | 10.726238 E | 2.260107 fit(E+S) | 0 E |
| floor | 4 | 1 | 10.573735 E | 112997 E | 14.714484 E | 15.742594 E | 2.447582 fit(E+S) | 0 E |
| floor | 5 | 1 | 13.000000 E | 3134969 E | 19.179967 E | 20.552167 E | 2.085809 fit(E+S) | 0 E |
| floor | 1 | 2 | -0.000000 E | 1 E | -0.000000 E | 0.000000 E | -0.000000 fit(E) | 0 E |
| floor | 2 | 2 | 4.000000 E | 16 E | 4.000000 E | 4.000000 E | 0.866378 fit(E+S) | 0 E |
| floor | 3 | 2 | 7.415037 E | 704 E | 8.912537 E | 9.202820 E | 2.182533 fit(E+S) | 0 E |
| floor | 4 | 2 | 9.359755 E | 30202 E | 13.336465 E | 14.189429 E | 2.575825 fit(E+S) | 0 E |
| floor | 5 | 2 | 12.185418 E | 1318528 E | 17.726671 E | 19.249942 E | 2.337479 fit(E+S) | 0 E |
| round | 1 | 0 | -0.000000 E | 1 E | -0.000000 E | 0.000000 E | -0.000000 fit(E) | 0 E |
| round | 2 | 0 | 3.081137 E | 64 E | 4.180819 E | 4.858387 E | 1.032665 fit(E+S) | 0 E |
| round | 3 | 0 | 7.378864 E | 3936 E | 9.648854 E | 10.495270 E | 2.090946 fit(E+S) | 0 E |
| round | 4 | 0 | 11.565893 E | 178233 E | 14.728760 E | 15.816237 E | 2.150791 fit(E+S) | 0 E |
| round | 5 | 0 | 14.076673 E | 3377617 E | 19.286905 E | 20.568071 E | 1.759180 fit(E+S) | 0 E |
| round | 1 | 1 | -0.000000 E | 1 E | -0.000000 E | 0.000000 E | -0.000000 fit(E) | 0 E |
| round | 2 | 1 | 4.000000 E | 42 E | 5.093109 E | 5.250000 E | 0.787552 fit(E+S) | 0 E |
| round | 3 | 1 | 7.000000 E | 1708 E | 9.195062 E | 10.128803 E | 2.232938 fit(E+S) | 0 E |
| round | 4 | 1 | 8.830075 E | 83118 E | 13.862169 E | 15.408158 E | 2.712417 fit(E+S) | 0 E |
| round | 5 | 1 | 9.830075 E | 2824553 E | 17.846259 E | 20.351658 E | 2.771063 fit(E+S) | 0 E |
| round | 1 | 2 | -0.000000 E | 1 E | -0.000000 E | 0.000000 E | -0.000000 fit(E) | 0 E |
| round | 2 | 2 | 4.000000 E | 16 E | 4.000000 E | 4.000000 E | 0.629127 fit(E+S) | 0 E |
| round | 3 | 2 | 7.415037 E | 576 E | 8.520220 E | 8.827820 E | 2.193159 fit(E+S) | 0 E |
| round | 4 | 2 | 9.870717 E | 25086 E | 13.110767 E | 13.865990 E | 2.728177 fit(E+S) | 0 E |
| round | 5 | 2 | 12.351642 E | 998834 E | 17.641177 E | 18.867732 E | 2.357120 fit(E+S) | 0 E |

## u = 4

| scaling | r | b | −log2 p_max | support | −log2 P2 | entropy (bits) | c | p_max standard error |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| floor | 1 | 0 | -0.000000 E | 1 E | -0.000000 E | 0.000000 E | -0.000000 fit(E) | 0 E |
| floor | 2 | 0 | 6.365189 E | 256 E | 7.276712 E | 7.513524 E | 0.732978 fit(E+S) | 0 E |
| floor | 3 | 0 | 11.817761 E | 62848 E | 14.637939 E | 15.144505 E | 2.263425 fit(E+S) | 0 E |
| floor | 4 | 0 | 14.867681 E | 13149990 E | 21.692033 E | 22.578596 E | 2.546475 fit(E+S) | 0 E |
| floor | 1 | 1 | -0.000000 E | 1 E | -0.000000 E | 0.000000 E | -0.000000 fit(E) | 0 E |
| floor | 2 | 1 | 5.912537 E | 208 E | 7.105940 E | 7.386434 E | 0.637573 fit(E+S) | 0 E |
| floor | 3 | 1 | 10.565372 E | 41036 E | 13.971874 E | 14.712176 E | 2.260107 fit(E+S) | 0 E |
| floor | 4 | 1 | 14.415037 E | 8365203 E | 20.872039 E | 22.087709 E | 2.447582 fit(E+S) | 0 E |
| floor | 1 | 2 | -0.000000 E | 1 E | -0.000000 E | 0.000000 E | -0.000000 fit(E) | 0 E |
| floor | 2 | 2 | 5.415037 E | 96 E | 6.245112 E | 6.405639 E | 0.866378 fit(E+S) | 0 E |
| floor | 3 | 2 | 10.870717 E | 18944 E | 13.439098 E | 13.801488 E | 2.182533 fit(E+S) | 0 E |
| floor | 4 | 2 | 14.174519 E | 4036617 E | 20.522911 E | 21.244108 E | 2.575825 fit(E+S) | 0 E |
| floor | 1 | 3 | -0.000000 E | 1 E | -0.000000 E | 0.000000 E | -0.000000 fit(E) | 0 E |
| floor | 2 | 3 | 4.000000 E | 16 E | 4.000000 E | 4.000000 E | 1.093667 fit(E+S) | 0 E |
| floor | 3 | 3 | 10.830075 E | 4096 E | 11.801939 E | 11.895935 E | 2.089082 fit(E+S) | 0 E |
| floor | 4 | 3 | 15.740073 E | 1041920 E | 19.296256 E | 19.629392 E | 1.831427 fit(E+S) | 0 E |
| round | 1 | 0 | -0.000000 E | 1 E | -0.000000 E | 0.000000 E | -0.000000 fit(E) | 0 E |
| round | 2 | 0 | 4.873296 E | 256 E | 5.938885 E | 6.613803 E | 1.032665 fit(E+S) | 0 E |
| round | 3 | 0 | 8.322528 E | 64000 E | 12.254760 E | 13.830637 E | 2.090946 fit(E+S) | 0 E |
| round | 4 | 0 | 13.184454 E | 13914302 E | 19.172555 E | 21.189816 E | 2.150791 fit(E+S) | 0 E |
| round | 1 | 1 | -0.000000 E | 1 E | -0.000000 E | 0.000000 E | -0.000000 fit(E) | 0 E |
| round | 2 | 1 | 4.356144 E | 210 E | 5.938291 E | 6.702754 E | 0.787552 fit(E+S) | 0 E |
| round | 3 | 1 | 9.845182 E | 37768 E | 12.853411 E | 13.871557 E | 2.232938 fit(E+S) | 0 E |
| round | 4 | 1 | 14.445411 E | 7875670 E | 19.576501 E | 21.063745 E | 2.712417 fit(E+S) | 0 E |
| round | 1 | 2 | -0.000000 E | 1 E | -0.000000 E | 0.000000 E | -0.000000 fit(E) | 0 E |
| round | 2 | 2 | 5.000000 E | 110 E | 6.192645 E | 6.500000 E | 0.629127 fit(E+S) | 0 E |
| round | 3 | 2 | 9.000000 E | 17600 E | 11.824031 E | 13.089259 E | 2.193159 fit(E+S) | 0 E |
| round | 4 | 2 | 11.000000 E | 3955895 E | 17.276266 E | 20.288870 E | 2.728177 fit(E+S) | 0 E |
| round | 1 | 3 | -0.000000 E | 1 E | -0.000000 E | 0.000000 E | -0.000000 fit(E) | 0 E |
| round | 2 | 3 | 5.000000 E | 32 E | 5.000000 E | 5.000000 E | 0.868867 fit(E+S) | 0 E |
| round | 3 | 3 | 8.540568 E | 6272 E | 11.203707 E | 11.900872 E | 2.013122 fit(E+S) | 0 E |
| round | 4 | 3 | 12.573522 E | 1353404 E | 17.964891 E | 19.168847 E | 2.155415 fit(E+S) | 0 E |

## u = 5

| scaling | r | b | −log2 p_max | support | −log2 P2 | entropy (bits) | c | p_max standard error |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| floor | 1 | 0 | -0.000000 E | 1 E | -0.000000 E | 0.000000 E | -0.000000 fit(E) | 0 E |
| floor | 2 | 0 | 7.493142 S | 1024 S | 8.887971 S | 9.338235 S | 0.732978 fit(E+S) | 9.06924e-06 S |
| floor | 3 | 0 | 13.388053 S | 986589 S | 17.928343 S | 18.878650 S | 2.263425 fit(E+S) | 1.17893e-06 S |
| floor | 4 | 0 | 18.005647 S | 56441651 S | 25.349077 S | 25.626744 S | 2.546475 fit(E+S) | 2.37952e-07 S |
| floor | 5 | 0 | 20.192645 S | 67059052 S | 25.997256 S | 25.998460 S | 2.888391 fit(E+S) | 1.1151e-07 S |
| floor | 1 | 1 | -0.000000 E | 1 E | -0.000000 E | 0.000000 E | -0.000000 fit(E) | 0 E |
| floor | 2 | 1 | 7.281858 S | 928 S | 8.397797 S | 9.007062 S | 0.637573 fit(E+S) | 9.75397e-06 S |
| floor | 3 | 1 | 14.573735 S | 755838 S | 17.809412 S | 18.469876 S | 2.260107 fit(E+S) | 7.81692e-07 S |
| floor | 4 | 1 | 17.500154 S | 55199866 S | 25.370137 S | 25.596852 S | 2.447582 fit(E+S) | 2.83513e-07 S |
| floor | 5 | 1 | 21.912537 S | 67066094 S | 25.998098 S | 25.998711 S | 2.085809 fit(E+S) | 6.14391e-08 S |
| floor | 1 | 2 | -0.000000 E | 1 E | -0.000000 E | 0.000000 E | -0.000000 fit(E) | 0 E |
| floor | 2 | 2 | 6.996987 S | 528 S | 8.292614 S | 8.673603 S | 0.866378 fit(E+S) | 1.07585e-05 S |
| floor | 3 | 2 | 13.569809 S | 454867 S | 16.931397 S | 17.887794 S | 2.182533 fit(E+S) | 1.10696e-06 S |
| floor | 4 | 2 | 18.320520 S | 49639193 S | 24.924049 S | 25.345178 S | 2.575825 fit(E+S) | 2.13352e-07 S |
| floor | 5 | 2 | 21.607683 S | 67024245 S | 25.996238 S | 25.997451 S | 2.337479 fit(E+S) | 6.82857e-08 S |
| floor | 1 | 3 | -0.000000 E | 1 E | -0.000000 E | 0.000000 E | -0.000000 fit(E) | 0 E |
| floor | 2 | 3 | 6.825747 S | 256 S | 7.356160 S | 7.622538 S | 1.093667 fit(E+S) | 1.14106e-05 S |
| floor | 3 | 3 | 12.895401 S | 207353 S | 15.869489 S | 16.769300 S | 2.089082 fit(E+S) | 1.3984e-06 S |
| floor | 4 | 3 | 17.620622 S | 41226662 S | 24.316184 S | 24.944183 S | 1.831427 fit(E+S) | 2.7192e-07 S |
| floor | 5 | 3 | 20.445411 S | 66954330 S | 25.992580 S | 25.995269 S | 1.398569 fit(S) | 1.02157e-07 S |
| floor | 1 | 4 | -0.000000 E | 1 E | -0.000000 E | 0.000000 E | -0.000000 fit(E) | 0 E |
| floor | 2 | 4 | 4.998309 S | 32 S | 4.999999 S | 5.000000 S | 1.038960 fit(S) | 2.12514e-05 S |
| floor | 3 | 4 | 9.987288 S | 20736 S | 12.718421 S | 13.662251 S | 2.809479 fit(S) | 3.82965e-06 S |
| floor | 4 | 4 | 15.084121 S | 12881767 S | 21.139883 S | 22.688047 S | 2.502066 fit(S) | 6.54964e-07 S |
| floor | 5 | 4 | 17.664610 S | 65442245 S | 25.827729 S | 25.942520 S | 2.100617 fit(S) | 2.67806e-07 S |
| round | 1 | 0 | -0.000000 E | 1 E | -0.000000 E | 0.000000 E | -0.000000 fit(E) | 0 E |
| round | 2 | 0 | 6.891111 S | 1024 S | 8.313805 S | 8.937078 S | 1.032665 fit(E+S) | 1.11573e-05 S |
| round | 3 | 0 | 12.853750 S | 949796 S | 17.496887 S | 18.464246 S | 2.090946 fit(E+S) | 1.41873e-06 S |
| round | 4 | 0 | 17.385290 S | 54579461 S | 25.251575 S | 25.556764 S | 2.150791 fit(E+S) | 2.95027e-07 S |
| round | 5 | 0 | 21.540568 S | 67052638 S | 25.997383 S | 25.998283 S | 1.759180 fit(E+S) | 6.98926e-08 S |
| round | 1 | 1 | -0.000000 E | 1 E | -0.000000 E | 0.000000 E | -0.000000 fit(E) | 0 E |
| round | 2 | 1 | 6.127327 S | 896 S | 7.911644 S | 8.760118 S | 0.787552 fit(E+S) | 1.44953e-05 S |
| round | 3 | 1 | 12.894910 S | 743058 S | 16.885248 S | 18.124169 S | 2.232938 fit(E+S) | 1.39863e-06 S |
| round | 4 | 1 | 18.123483 S | 50988466 S | 24.923581 S | 25.387658 S | 2.712417 fit(E+S) | 2.2843e-07 S |
| round | 5 | 1 | 21.830075 S | 67023887 S | 25.996093 S | 25.997412 S | 2.771063 fit(E+S) | 6.32203e-08 S |
| round | 1 | 2 | -0.000000 E | 1 E | -0.000000 E | 0.000000 E | -0.000000 fit(E) | 0 E |
| round | 2 | 2 | 6.996696 S | 480 S | 8.327434 S | 8.624893 S | 0.629127 fit(E+S) | 1.07596e-05 S |
| round | 3 | 2 | 13.309565 S | 379245 S | 17.025315 S | 17.822271 S | 2.193159 fit(E+S) | 1.21143e-06 S |
| round | 4 | 2 | 17.700792 S | 49732950 S | 24.863630 S | 25.346282 S | 2.728177 fit(E+S) | 2.64469e-07 S |
| round | 5 | 2 | 20.912537 S | 67015217 S | 25.995433 S | 25.997121 S | 2.357120 fit(E+S) | 8.68879e-08 S |
| round | 1 | 3 | -0.000000 E | 1 E | -0.000000 E | 0.000000 E | -0.000000 fit(E) | 0 E |
| round | 2 | 3 | 6.411029 S | 336 S | 7.732692 S | 8.061023 S | 0.868867 fit(E+S) | 1.31549e-05 S |
| round | 3 | 3 | 12.978326 S | 294349 S | 16.877464 S | 17.496749 S | 2.013122 fit(E+S) | 1.35878e-06 S |
| round | 4 | 3 | 18.099133 S | 48435106 S | 24.943520 S | 25.312807 S | 2.155415 fit(E+S) | 2.30366e-07 S |
| round | 5 | 3 | 21.830075 S | 67029071 S | 25.996443 S | 25.997595 S | 0.550978 fit(S) | 6.32203e-08 S |
| round | 1 | 4 | -0.000000 E | 1 E | -0.000000 E | 0.000000 E | -0.000000 fit(E) | 0 E |
| round | 2 | 4 | 5.997821 S | 64 S | 5.999999 S | 5.999999 S | 0.621494 fit(S) | 1.51504e-05 S |
| round | 3 | 4 | 14.096871 S | 65536 S | 15.625702 S | 15.802676 S | 0.479706 fit(S) | 9.22162e-07 S |
| round | 4 | 4 | 18.642448 S | 35629100 S | 24.377173 S | 24.783782 S | 0.710884 fit(S) | 1.90828e-07 S |
| round | 5 | 4 | 22.830075 S | 66986005 S | 25.994635 S | 25.996316 S | -0.066015 fit(S) | 4.47035e-08 S |

## u = 6

| scaling | r | b | −log2 p_max | support | −log2 P2 | entropy (bits) | c | p_max standard error |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| floor | 1 | 0 | -0.000000 E | 1 E | -0.000000 E | 0.000000 E | -0.000000 fit(E) | 0 E |
| floor | 2 | 0 | 6.496826 S | 4096 S | 8.101403 S | 9.425346 S | 0.732978 fit(E+S) | 2.55477e-05 S |
| floor | 3 | 0 | 13.187823 S | 3833761 S | 17.976401 S | 20.268305 S | 2.263425 fit(E+S) | 2.52727e-06 S |
| floor | 4 | 0 | 17.590609 S | 16461431 S | 23.909438 S | 23.957176 S | 2.546475 fit(E+S) | 5.49526e-07 S |
| floor | 5 | 0 | 21.192645 S | 16776666 S | 23.999891 S | 23.999931 S | 2.888391 fit(E+S) | 1.57699e-07 S |
| floor | 1 | 1 | -0.000000 E | 1 E | -0.000000 E | 0.000000 E | -0.000000 fit(E) | 0 E |
| floor | 2 | 1 | 6.328051 S | 3392 S | 8.143028 S | 9.647020 S | 0.637573 fit(E+S) | 2.70678e-05 S |
| floor | 3 | 1 | 14.873296 S | 3957263 S | 18.599551 S | 20.375130 S | 2.260107 fit(E+S) | 1.40922e-06 S |
| floor | 4 | 1 | 19.245112 S | 16570478 S | 23.958732 S | 23.974087 S | 2.447582 fit(E+S) | 3.09715e-07 S |
| floor | 5 | 1 | 22.000000 S | 16776959 S | 23.999954 S | 23.999969 S | 2.085809 fit(E+S) | 1.19209e-07 S |
| floor | 1 | 2 | -0.000000 E | 1 E | -0.000000 E | 0.000000 E | -0.000000 fit(E) | 0 E |
| floor | 2 | 2 | 6.914133 S | 2880 S | 8.402432 S | 9.757428 S | 0.866378 fit(E+S) | 2.21387e-05 S |
| floor | 3 | 2 | 13.453106 S | 4120046 S | 18.396835 S | 20.488801 S | 2.182533 fit(E+S) | 2.3053e-06 S |
| floor | 4 | 2 | 18.476438 S | 16531642 S | 23.942130 S | 23.967999 S | 2.575825 fit(E+S) | 4.04258e-07 S |
| floor | 5 | 2 | 22.000000 S | 16776930 S | 23.999949 S | 23.999965 S | 2.337479 fit(E+S) | 1.19209e-07 S |
| floor | 1 | 3 | -0.000000 E | 1 E | -0.000000 E | 0.000000 E | -0.000000 fit(E) | 0 E |
| floor | 2 | 3 | 6.407915 S | 1064 S | 8.085687 S | 9.006332 S | 1.093667 fit(E+S) | 2.63378e-05 S |
| floor | 3 | 3 | 12.191036 S | 2565329 S | 17.210447 S | 19.805455 S | 2.089082 fit(E+S) | 3.56993e-06 S |
| floor | 4 | 3 | 17.192645 S | 16292020 S | 23.832016 S | 23.930888 S | 1.831427 fit(E+S) | 6.30794e-07 S |
| floor | 5 | 3 | 20.678072 S | 16776058 S | 23.999763 S | 23.999855 S | 1.398569 fit(S) | 1.88486e-07 S |
| floor | 1 | 4 | -0.000000 E | 1 E | -0.000000 E | 0.000000 E | -0.000000 fit(E) | 0 E |
| floor | 2 | 4 | 6.671246 S | 512 S | 7.732201 S | 8.298107 S | 1.038960 fit(S) | 2.40645e-05 S |
| floor | 3 | 4 | 13.541593 S | 1516057 S | 17.707616 S | 19.220902 S | 2.809479 fit(S) | 2.23568e-06 S |
| floor | 4 | 4 | 18.142019 S | 16387368 S | 23.909949 S | 23.949228 S | 2.502066 fit(S) | 4.53935e-07 S |
| floor | 5 | 4 | 22.000000 S | 16776723 S | 23.999913 S | 23.999941 S | 2.100617 fit(S) | 1.19209e-07 S |
| floor | 1 | 5 | -0.000000 E | 1 E | -0.000000 E | 0.000000 E | -0.000000 fit(E) | 0 E |
| floor | 2 | 5 | 4.996150 S | 32 S | 4.999998 S | 4.999999 S | 1.473998 fit(S) | 4.25336e-05 S |
| floor | 3 | 5 | 11.045985 S | 67072 S | 13.750212 S | 14.883638 S | 3.669652 fit(S) | 5.30824e-06 S |
| floor | 4 | 5 | 15.950151 S | 13214283 S | 22.853820 S | 23.450443 S | 3.524924 fit(S) | 9.70286e-07 S |
| floor | 5 | 5 | 20.000000 S | 16765643 S | 23.997023 S | 23.998441 S | 2.000000 fit(S) | 2.38418e-07 S |
| round | 1 | 0 | -0.000000 E | 1 E | -0.000000 E | 0.000000 E | -0.000000 fit(E) | 0 E |
| round | 2 | 0 | 7.433723 S | 4096 S | 9.008939 S | 10.164751 S | 1.032665 fit(E+S) | 1.85137e-05 S |
| round | 3 | 0 | 14.590609 S | 5079502 S | 19.760068 S | 21.201996 S | 2.090946 fit(E+S) | 1.55427e-06 S |
| round | 4 | 0 | 19.045804 S | 16703220 S | 23.985181 S | 23.990839 S | 2.150791 fit(E+S) | 3.31864e-07 S |
| round | 5 | 0 | 22.415037 S | 16777162 S | 23.999990 S | 23.999993 S | 1.759180 fit(E+S) | 1.03238e-07 S |
| round | 1 | 1 | -0.000000 E | 1 E | -0.000000 E | 0.000000 E | -0.000000 fit(E) | 0 E |
| round | 2 | 1 | 6.336004 S | 3968 S | 8.501225 S | 9.928076 S | 0.787552 fit(E+S) | 2.69943e-05 S |
| round | 3 | 1 | 13.495181 S | 4493811 S | 18.876835 S | 20.850615 S | 2.232938 fit(E+S) | 2.27193e-06 S |
| round | 4 | 1 | 18.299560 S | 16633484 S | 23.966580 S | 23.981556 S | 2.712417 fit(E+S) | 4.29815e-07 S |
| round | 5 | 1 | 22.000000 S | 16777045 S | 23.999968 S | 23.999979 S | 2.771063 fit(E+S) | 1.19209e-07 S |
| round | 1 | 2 | -0.000000 E | 1 E | -0.000000 E | 0.000000 E | -0.000000 fit(E) | 0 E |
| round | 2 | 2 | 7.671658 S | 2688 S | 9.330026 S | 10.231103 S | 0.629127 fit(E+S) | 1.70558e-05 S |
| round | 3 | 2 | 14.766380 S | 4653454 S | 19.864406 S | 21.154839 S | 2.193159 fit(E+S) | 1.46241e-06 S |
| round | 4 | 2 | 19.540568 S | 16709549 S | 23.987276 S | 23.991715 S | 2.728177 fit(E+S) | 2.7957e-07 S |
| round | 5 | 2 | 23.000000 S | 16777173 S | 23.999993 S | 23.999995 S | 2.357120 fit(E+S) | 8.42937e-08 S |
| round | 1 | 3 | -0.000000 E | 1 E | -0.000000 E | 0.000000 E | -0.000000 fit(E) | 0 E |
| round | 2 | 3 | 6.826255 S | 1440 S | 8.674404 S | 9.485171 S | 0.868867 fit(E+S) | 2.28173e-05 S |
| round | 3 | 3 | 13.521230 S | 3362458 S | 18.719132 S | 20.456033 S | 2.013122 fit(E+S) | 2.25151e-06 S |
| round | 4 | 3 | 18.117357 S | 16602315 S | 23.958418 S | 23.977473 S | 2.155415 fit(E+S) | 4.57831e-07 S |
| round | 5 | 3 | 22.000000 S | 16777029 S | 23.999966 S | 23.999977 S | 0.550978 fit(S) | 1.19209e-07 S |
| round | 1 | 4 | -0.000000 E | 1 E | -0.000000 E | 0.000000 E | -0.000000 fit(E) | 0 E |
| round | 2 | 4 | 7.082348 S | 768 S | 8.606174 S | 9.085024 S | 0.621494 fit(S) | 2.08945e-05 S |
| round | 3 | 4 | 15.069263 S | 2351226 S | 19.220061 S | 20.207419 S | 0.479706 fit(S) | 1.31669e-06 S |
| round | 4 | 4 | 19.540568 S | 16664342 S | 23.979138 S | 23.986232 S | 0.710884 fit(S) | 2.7957e-07 S |
| round | 5 | 4 | 22.415037 S | 16777139 S | 23.999987 S | 23.999991 S | -0.066015 fit(S) | 1.03238e-07 S |
| round | 1 | 5 | -0.000000 E | 1 E | -0.000000 E | 0.000000 E | -0.000000 fit(E) | 0 E |
| round | 2 | 5 | 5.994781 S | 64 S | 5.999996 S | 5.999998 S | 0.500554 fit(S) | 3.03322e-05 S |
| round | 3 | 5 | 14.607683 S | 262136 S | 17.416702 S | 17.732003 S | -0.401220 fit(S) | 1.5451e-06 S |
| round | 4 | 5 | 21.000000 S | 16472172 S | 23.946226 S | 23.963051 S | -1.196159 fit(S) | 1.68587e-07 S |
| round | 5 | 5 | 23.000000 S | 16777065 S | 23.999974 S | 23.999982 S | -0.792481 fit(S) | 8.42937e-08 S |

## u = 7

| scaling | r | b | −log2 p_max | support | −log2 P2 | entropy (bits) | c | p_max standard error |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| floor | 1 | 0 | -0.000000 E | 1 E | -0.000000 E | 0.000000 E | -0.000000 fit(E) | 0 E |
| floor | 2 | 0 | 8.340255 S | 16313 S | 10.137011 S | 11.527223 S | 0.732978 fit(E+S) | 1.35405e-05 S |
| floor | 3 | 0 | 18.573735 S | 11271309 S | 22.581997 S | 23.101589 S | 2.263425 fit(E+S) | 3.90853e-07 S |
| floor | 4 | 0 | 22.415037 S | 16775534 S | 23.999710 S | 23.999799 S | 2.546475 fit(E+S) | 1.03238e-07 S |
| floor | 5 | 0 | 24.000000 S | 16777216 S | 24.000000 S | 24.000000 S | 2.888391 fit(E+S) | 5.96046e-08 S |
| floor | 1 | 1 | -0.000000 E | 1 E | -0.000000 E | 0.000000 E | -0.000000 fit(E) | 0 E |
| floor | 2 | 1 | 7.336609 S | 13952 S | 9.196916 S | 10.945597 S | 0.637573 fit(E+S) | 1.91436e-05 S |
| floor | 3 | 1 | 17.154510 S | 9729878 S | 22.022230 S | 22.733406 S | 2.260107 fit(E+S) | 6.39186e-07 S |
| floor | 4 | 1 | 21.678072 S | 16774279 S | 23.999486 S | 23.999648 S | 2.447582 fit(E+S) | 1.3328e-07 S |
| floor | 5 | 1 | 23.000000 S | 16777215 S | 24.000000 S | 24.000000 S | 2.085809 fit(E+S) | 8.42937e-08 S |
| floor | 1 | 2 | -0.000000 E | 1 E | -0.000000 E | 0.000000 E | -0.000000 fit(E) | 0 E |
| floor | 2 | 2 | 8.592002 S | 11648 S | 10.268933 S | 11.580758 S | 0.866378 fit(E+S) | 1.24123e-05 S |
| floor | 3 | 2 | 17.660150 S | 11189976 S | 22.571063 S | 23.090422 S | 2.182533 fit(E+S) | 5.36441e-07 S |
| floor | 4 | 2 | 22.415037 S | 16775491 S | 23.999703 S | 23.999794 S | 2.575825 fit(E+S) | 1.03238e-07 S |
| floor | 5 | 2 | 24.000000 S | 16777216 S | 24.000000 S | 24.000000 S | 2.337479 fit(E+S) | 5.96046e-08 S |
| floor | 1 | 3 | -0.000000 E | 1 E | -0.000000 E | 0.000000 E | -0.000000 fit(E) | 0 E |
| floor | 2 | 3 | 8.081533 S | 6816 S | 9.652024 S | 10.936200 S | 1.093667 fit(E+S) | 1.48062e-05 S |
| floor | 3 | 3 | 16.616296 S | 10034846 S | 21.743538 S | 22.725829 S | 2.089082 fit(E+S) | 7.70258e-07 S |
| floor | 4 | 3 | 21.415037 S | 16771916 S | 23.999062 S | 23.999362 S | 1.831427 fit(E+S) | 1.46001e-07 S |
| floor | 5 | 3 | 24.000000 S | 16777216 S | 24.000000 S | 24.000000 S | 1.398569 fit(S) | 5.96046e-08 S |
| floor | 1 | 4 | -0.000000 E | 1 E | -0.000000 E | 0.000000 E | -0.000000 fit(E) | 0 E |
| floor | 2 | 4 | 7.822756 S | 4248 S | 9.612940 S | 10.713854 S | 1.038960 fit(S) | 1.61896e-05 S |
| floor | 3 | 4 | 17.460841 S | 9622672 S | 22.003673 S | 22.738981 S | 2.809479 fit(S) | 5.74805e-07 S |
| floor | 4 | 4 | 22.415037 S | 16774411 S | 23.999516 S | 23.999665 S | 2.502066 fit(S) | 1.03238e-07 S |
| floor | 5 | 4 | 24.000000 S | 16777216 S | 24.000000 S | 24.000000 S | 2.100617 fit(S) | 5.96046e-08 S |
| floor | 1 | 5 | -0.000000 E | 1 E | -0.000000 E | 0.000000 E | -0.000000 fit(E) | 0 E |
| floor | 2 | 5 | 8.397707 S | 1024 S | 9.218861 S | 9.561368 S | 1.473998 fit(S) | 1.32744e-05 S |
| floor | 3 | 5 | 18.714598 S | 8121648 S | 22.167572 S | 22.583923 S | 3.669652 fit(S) | 3.7223e-07 S |
| floor | 4 | 5 | 22.415037 S | 16775125 S | 23.999640 S | 23.999751 S | 3.524924 fit(S) | 1.03238e-07 S |
| floor | 5 | 5 | 24.000000 S | 16777216 S | 24.000000 S | 24.000000 S | 2.000000 fit(S) | 5.96046e-08 S |
| floor | 1 | 6 | -0.000000 E | 1 E | -0.000000 E | 0.000000 E | -0.000000 fit(E) | 0 E |
| floor | 2 | 6 | 5.994743 S | 64 S | 5.999994 S | 5.999997 S | 2.664225 fit(S) | 3.03326e-05 S |
| floor | 3 | 6 | 16.437758 S | 996137 S | 18.932162 S | 19.357639 S | 2.754888 fit(S) | 8.19424e-07 S |
| floor | 4 | 6 | 21.415037 S | 16740792 S | 23.993626 S | 23.995627 S | 1.584963 fit(S) | 1.46001e-07 S |
| floor | 5 | 6 | 23.000000 S | 16777212 S | 23.999999 S | 24.000000 S | 1.000000 fit(S) | 8.42937e-08 S |
| round | 1 | 0 | -0.000000 E | 1 E | -0.000000 E | 0.000000 E | -0.000000 fit(E) | 0 E |
| round | 2 | 0 | 7.676101 S | 16362 S | 9.546055 S | 11.395583 S | 1.032665 fit(E+S) | 1.70297e-05 S |
| round | 3 | 0 | 17.258533 S | 10762285 S | 21.921638 S | 22.881186 S | 2.090946 fit(E+S) | 6.16553e-07 S |
| round | 4 | 0 | 22.000000 S | 16773824 S | 23.999413 S | 23.999595 S | 2.150791 fit(E+S) | 1.19209e-07 S |
| round | 5 | 0 | 23.000000 S | 16777215 S | 24.000000 S | 24.000000 S | 1.759180 fit(E+S) | 8.42937e-08 S |
| round | 1 | 1 | -0.000000 E | 1 E | -0.000000 E | 0.000000 E | -0.000000 fit(E) | 0 E |
| round | 2 | 1 | 7.192268 S | 15360 S | 9.351426 S | 11.134100 S | 0.787552 fit(E+S) | 2.0119e-05 S |
| round | 3 | 1 | 17.167110 S | 10295292 S | 21.715671 S | 22.769279 S | 2.232938 fit(E+S) | 6.36401e-07 S |
| round | 4 | 1 | 22.415037 S | 16773080 S | 23.999287 S | 23.999506 S | 2.712417 fit(E+S) | 1.03238e-07 S |
| round | 5 | 1 | 24.000000 S | 16777216 S | 24.000000 S | 24.000000 S | 2.771063 fit(E+S) | 5.96046e-08 S |
| round | 1 | 2 | -0.000000 E | 1 E | -0.000000 E | 0.000000 E | -0.000000 fit(E) | 0 E |
| round | 2 | 2 | 7.165529 S | 15360 S | 9.340853 S | 11.333743 S | 0.629127 fit(E+S) | 2.0305e-05 S |
| round | 3 | 2 | 18.272080 S | 10679847 S | 22.223061 S | 22.924963 S | 2.193159 fit(E+S) | 4.33928e-07 S |
| round | 4 | 2 | 22.000000 S | 16775077 S | 23.999631 S | 23.999745 S | 2.728177 fit(E+S) | 1.19209e-07 S |
| round | 5 | 2 | 24.000000 S | 16777216 S | 24.000000 S | 24.000000 S | 2.357120 fit(E+S) | 5.96046e-08 S |
| round | 1 | 3 | -0.000000 E | 1 E | -0.000000 E | 0.000000 E | -0.000000 fit(E) | 0 E |
| round | 2 | 3 | 7.910777 S | 8448 S | 9.764701 S | 11.140550 S | 0.868867 fit(E+S) | 1.57053e-05 S |
| round | 3 | 3 | 17.093109 S | 10755588 S | 22.383908 S | 23.002066 S | 2.013122 fit(E+S) | 6.52934e-07 S |
| round | 4 | 3 | 22.415037 S | 16775129 S | 23.999641 S | 23.999751 S | 2.155415 fit(E+S) | 1.03238e-07 S |
| round | 5 | 3 | 24.000000 S | 16777216 S | 24.000000 S | 24.000000 S | 0.550978 fit(S) | 5.96046e-08 S |
| round | 1 | 4 | -0.000000 E | 1 E | -0.000000 E | 0.000000 E | -0.000000 fit(E) | 0 E |
| round | 2 | 4 | 6.409998 S | 4464 S | 8.754677 S | 10.365530 S | 0.621494 fit(S) | 2.63191e-05 S |
| round | 3 | 4 | 15.054556 S | 9218211 S | 20.950640 S | 22.470022 S | 0.479706 fit(S) | 1.32342e-06 S |
| round | 4 | 4 | 21.678072 S | 16769171 S | 23.998599 S | 23.999036 S | 0.710884 fit(S) | 1.3328e-07 S |
| round | 5 | 4 | 23.000000 S | 16777215 S | 24.000000 S | 24.000000 S | -0.066015 fit(S) | 8.42937e-08 S |
| round | 1 | 5 | -0.000000 E | 1 E | -0.000000 E | 0.000000 E | -0.000000 fit(E) | 0 E |
| round | 2 | 5 | 7.816655 S | 2048 S | 9.371248 S | 10.133203 S | 0.500554 fit(S) | 1.62237e-05 S |
| round | 3 | 5 | 16.385290 S | 8457968 S | 21.766744 S | 22.516702 S | -0.401220 fit(S) | 8.3446e-07 S |
| round | 4 | 5 | 22.000000 S | 16773307 S | 23.999322 S | 23.999532 S | -1.196159 fit(S) | 1.19209e-07 S |
| round | 5 | 5 | 24.000000 S | 16777216 S | 24.000000 S | 24.000000 S | -0.792481 fit(S) | 5.96046e-08 S |
| round | 1 | 6 | -0.000000 E | 1 E | -0.000000 E | 0.000000 E | -0.000000 fit(E) | 0 E |
| round | 2 | 6 | 5.992743 S | 64 S | 5.999994 S | 5.999997 S | 2.241557 fit(S) | 3.03533e-05 S |
| round | 3 | 6 | 15.548789 S | 891366 S | 18.612750 S | 19.174718 S | 0.514573 fit(S) | 1.11509e-06 S |
| round | 4 | 6 | 22.000000 S | 16734622 S | 23.992621 S | 23.994904 S | -1.169925 fit(S) | 1.19209e-07 S |
| round | 5 | 6 | 23.000000 S | 16777211 S | 23.999999 S | 23.999999 S | 1.000000 fit(S) | 8.42937e-08 S |

## u = 8

| scaling | r | b | −log2 p_max | support | −log2 P2 | entropy (bits) | c | p_max standard error |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| floor | 1 | 0 | -0.000000 E | 1 E | -0.000000 E | 0.000000 E | -0.000000 fit(E) | 0 E |
| floor | 2 | 0 | 8.530358 S | 58986 S | 10.510198 S | 12.427011 S | 0.732978 fit(E+S) | 1.26796e-05 S |
| floor | 3 | 0 | 19.045804 S | 14304025 S | 23.350801 S | 23.632293 S | 2.263425 fit(E+S) | 3.31864e-07 S |
| floor | 4 | 0 | 23.000000 S | 16776894 S | 23.999945 S | 23.999962 S | 2.546475 fit(E+S) | 8.42937e-08 S |
| floor | 5 | 0 | 24.000000 S | 16777216 S | 24.000000 S | 24.000000 S | 2.888391 fit(E+S) | 5.96046e-08 S |
| floor | 1 | 1 | -0.000000 E | 1 E | -0.000000 E | 0.000000 E | -0.000000 fit(E) | 0 E |
| floor | 2 | 1 | 8.214369 S | 61990 S | 10.079172 S | 12.177066 S | 0.637573 fit(E+S) | 1.41424e-05 S |
| floor | 3 | 1 | 19.415037 S | 14185620 S | 23.351720 S | 23.620197 S | 2.260107 fit(E+S) | 2.92002e-07 S |
| floor | 4 | 1 | 23.000000 S | 16776957 S | 23.999955 S | 23.999969 S | 2.447582 fit(E+S) | 8.42937e-08 S |
| floor | 5 | 1 | 24.000000 S | 16777216 S | 24.000000 S | 24.000000 S | 2.085809 fit(E+S) | 5.96046e-08 S |
| floor | 1 | 2 | -0.000000 E | 1 E | -0.000000 E | 0.000000 E | -0.000000 fit(E) | 0 E |
| floor | 2 | 2 | 8.175041 S | 51135 S | 9.962513 S | 12.036169 S | 0.866378 fit(E+S) | 1.43358e-05 S |
| floor | 3 | 2 | 18.642448 S | 14154896 S | 23.352919 S | 23.617892 S | 2.182533 fit(E+S) | 3.81655e-07 S |
| floor | 4 | 2 | 22.415037 S | 16777067 S | 23.999974 S | 23.999982 S | 2.575825 fit(E+S) | 1.03238e-07 S |
| floor | 5 | 2 | 24.000000 S | 16777216 S | 24.000000 S | 24.000000 S | 2.337479 fit(E+S) | 5.96046e-08 S |
| floor | 1 | 3 | -0.000000 E | 1 E | -0.000000 E | 0.000000 E | -0.000000 fit(E) | 0 E |
| floor | 2 | 3 | 8.840444 S | 29374 S | 10.583576 S | 12.195862 S | 1.093667 fit(E+S) | 1.13906e-05 S |
| floor | 3 | 3 | 19.415037 S | 14617780 S | 23.508848 S | 23.698905 S | 2.089082 fit(E+S) | 2.92002e-07 S |
| floor | 4 | 3 | 23.000000 S | 16777096 S | 23.999979 S | 23.999986 S | 1.831427 fit(E+S) | 8.42937e-08 S |
| floor | 5 | 3 | 24.000000 S | 16777216 S | 24.000000 S | 24.000000 S | 1.398569 fit(S) | 5.96046e-08 S |
| floor | 1 | 4 | -0.000000 E | 1 E | -0.000000 E | 0.000000 E | -0.000000 fit(E) | 0 E |
| floor | 2 | 4 | 8.077671 S | 19840 S | 9.773033 S | 11.630126 S | 1.038960 fit(S) | 1.4826e-05 S |
| floor | 3 | 4 | 18.045804 S | 13385331 S | 22.972568 S | 23.452353 S | 2.809479 fit(S) | 4.69327e-07 S |
| floor | 4 | 4 | 22.000000 S | 16776710 S | 23.999912 S | 23.999940 S | 2.502066 fit(S) | 1.19209e-07 S |
| floor | 5 | 4 | 24.000000 S | 16777216 S | 24.000000 S | 24.000000 S | 2.100617 fit(S) | 5.96046e-08 S |
| floor | 1 | 5 | -0.000000 E | 1 E | -0.000000 E | 0.000000 E | -0.000000 fit(E) | 0 E |
| floor | 2 | 5 | 7.944146 S | 5184 S | 9.741903 S | 10.903353 S | 1.473998 fit(S) | 1.55254e-05 S |
| floor | 3 | 5 | 18.385290 S | 12467163 S | 22.671936 S | 23.275045 S | 3.669652 fit(S) | 4.17232e-07 S |
| floor | 4 | 5 | 23.000000 S | 16776525 S | 23.999881 S | 23.999918 S | 3.524924 fit(S) | 8.42937e-08 S |
| floor | 5 | 5 | 24.000000 S | 16777216 S | 24.000000 S | 24.000000 S | 2.000000 fit(S) | 5.96046e-08 S |
| floor | 1 | 6 | -0.000000 E | 1 E | -0.000000 E | 0.000000 E | -0.000000 fit(E) | 0 E |
| floor | 2 | 6 | 8.658968 S | 2048 S | 9.734033 S | 10.299147 S | 2.664225 fit(S) | 1.21282e-05 S |
| floor | 3 | 6 | 19.192645 S | 13542752 S | 23.310877 S | 23.548400 S | 2.754888 fit(S) | 3.15398e-07 S |
| floor | 4 | 6 | 23.000000 S | 16777069 S | 23.999975 S | 23.999982 S | 1.584963 fit(S) | 8.42937e-08 S |
| floor | 5 | 6 | 24.000000 S | 16777216 S | 24.000000 S | 24.000000 S | 1.000000 fit(S) | 5.96046e-08 S |
| floor | 1 | 7 | -0.000000 E | 1 E | -0.000000 E | 0.000000 E | unavailable (one width) | 0 E |
| floor | 2 | 7 | 5.992463 S | 64 S | 5.999994 S | 5.999997 S | unavailable (one width) | 3.03561e-05 S |
| floor | 3 | 7 | 16.142019 S | 2885092 S | 19.889102 S | 20.594864 S | unavailable (one width) | 9.07865e-07 S |
| floor | 4 | 7 | 21.192645 S | 16767230 S | 23.998194 S | 23.998788 S | unavailable (one width) | 1.57699e-07 S |
| floor | 5 | 7 | 23.000000 S | 16777214 S | 24.000000 S | 24.000000 S | unavailable (one width) | 8.42937e-08 S |
| round | 1 | 0 | -0.000000 E | 1 E | -0.000000 E | 0.000000 E | -0.000000 fit(E) | 0 E |
| round | 2 | 0 | 8.519588 S | 62067 S | 10.518770 S | 12.615023 S | 1.032665 fit(E+S) | 1.27269e-05 S |
| round | 3 | 0 | 16.306513 S | 14051627 S | 22.370262 S | 23.500571 S | 2.090946 fit(E+S) | 8.57556e-07 S |
| round | 4 | 0 | 21.000000 S | 16775794 S | 23.999668 S | 23.999812 S | 2.150791 fit(E+S) | 1.68587e-07 S |
| round | 5 | 0 | 23.000000 S | 16777214 S | 24.000000 S | 24.000000 S | 1.759180 fit(E+S) | 8.42937e-08 S |
| round | 1 | 1 | -0.000000 E | 1 E | -0.000000 E | 0.000000 E | -0.000000 fit(E) | 0 E |
| round | 2 | 1 | 7.769454 S | 62743 S | 10.144605 S | 12.391354 S | 0.787552 fit(E+S) | 1.64901e-05 S |
| round | 3 | 1 | 18.117357 S | 13966530 S | 23.116536 S | 23.559475 S | 2.232938 fit(E+S) | 4.57831e-07 S |
| round | 4 | 1 | 23.000000 S | 16776868 S | 23.999940 S | 23.999959 S | 2.712417 fit(E+S) | 8.42937e-08 S |
| round | 5 | 1 | 24.000000 S | 16777216 S | 24.000000 S | 24.000000 S | 2.771063 fit(E+S) | 5.96046e-08 S |
| round | 1 | 2 | -0.000000 E | 1 E | -0.000000 E | 0.000000 E | -0.000000 fit(E) | 0 E |
| round | 2 | 2 | 6.969581 S | 42492 S | 9.535753 S | 11.923401 S | 0.629127 fit(E+S) | 2.17207e-05 S |
| round | 3 | 2 | 16.912537 S | 13322963 S | 22.688941 S | 23.412627 S | 2.193159 fit(E+S) | 6.95101e-07 S |
| round | 4 | 2 | 22.000000 S | 16776469 S | 23.999867 S | 23.999910 S | 2.728177 fit(E+S) | 1.19209e-07 S |
| round | 5 | 2 | 24.000000 S | 16777216 S | 24.000000 S | 24.000000 S | 2.357120 fit(E+S) | 5.96046e-08 S |
| round | 1 | 3 | -0.000000 E | 1 E | -0.000000 E | 0.000000 E | -0.000000 fit(E) | 0 E |
| round | 2 | 3 | 8.594460 S | 50176 S | 10.912424 S | 12.888625 S | 0.868867 fit(E+S) | 1.24017e-05 S |
| round | 3 | 3 | 16.548789 S | 14526700 S | 22.821599 S | 23.621208 S | 2.013122 fit(E+S) | 7.88491e-07 S |
| round | 4 | 3 | 21.192645 S | 16776458 S | 23.999835 S | 23.999902 S | 2.155415 fit(E+S) | 1.57699e-07 S |
| round | 5 | 3 | 23.000000 S | 16777215 S | 24.000000 S | 24.000000 S | 0.550978 fit(S) | 8.42937e-08 S |
| round | 1 | 4 | -0.000000 E | 1 E | -0.000000 E | 0.000000 E | -0.000000 fit(E) | 0 E |
| round | 2 | 4 | 8.293585 S | 18144 S | 10.454380 S | 11.954943 S | 0.621494 fit(S) | 1.37606e-05 S |
| round | 3 | 4 | 15.700792 S | 13321627 S | 22.132612 S | 23.354829 S | 0.479706 fit(S) | 1.05787e-06 S |
| round | 4 | 4 | 20.299560 S | 16775157 S | 23.999540 S | 23.999733 S | 0.710884 fit(S) | 2.14908e-07 S |
| round | 5 | 4 | 22.415037 S | 16777213 S | 23.999999 S | 24.000000 S | -0.066015 fit(S) | 1.03238e-07 S |
| round | 1 | 5 | -0.000000 E | 1 E | -0.000000 E | 0.000000 E | -0.000000 fit(E) | 0 E |
| round | 2 | 5 | 6.995889 S | 14472 S | 9.534078 S | 11.494742 S | 0.500554 fit(S) | 2.15251e-05 S |
| round | 3 | 5 | 13.805243 S | 12820801 S | 20.891324 S | 23.152101 S | -0.401220 fit(S) | 2.04046e-06 S |
| round | 4 | 5 | 18.607683 S | 16767872 S | 23.994344 S | 23.998465 S | -1.196159 fit(S) | 3.86282e-07 S |
| round | 5 | 5 | 21.415037 S | 16777170 S | 23.999987 S | 23.999993 S | -0.792481 fit(S) | 1.46001e-07 S |
| round | 1 | 6 | -0.000000 E | 1 E | -0.000000 E | 0.000000 E | -0.000000 fit(E) | 0 E |
| round | 2 | 6 | 8.234300 S | 2816 S | 10.023516 S | 10.711240 S | 2.241557 fit(S) | 1.40453e-05 S |
| round | 3 | 6 | 16.063362 S | 12615774 S | 22.232983 S | 23.290343 S | 0.514573 fit(S) | 9.32953e-07 S |
| round | 4 | 6 | 20.830075 S | 16775719 S | 23.999658 S | 23.999804 S | -1.169925 fit(S) | 1.78814e-07 S |
| round | 5 | 6 | 24.000000 S | 16777216 S | 24.000000 S | 24.000000 S | 1.000000 fit(S) | 5.96046e-08 S |
| round | 1 | 7 | -0.000000 E | 1 E | -0.000000 E | 0.000000 E | unavailable (one width) | 0 E |
| round | 2 | 7 | 6.992283 S | 128 S | 6.999992 S | 6.999996 S | unavailable (one width) | 2.15518e-05 S |
| round | 3 | 7 | 14.792986 S | 3883174 S | 18.857657 S | 20.701282 S | unavailable (one width) | 1.44899e-06 S |
| round | 4 | 7 | 19.299560 S | 16758172 S | 23.993825 S | 23.997312 S | unavailable (one width) | 3.03925e-07 S |
| round | 5 | 7 | 21.415037 S | 16777175 S | 23.999991 S | 23.999995 S | unavailable (one width) | 1.46001e-07 S |

## Width fits

[FITS.md](FITS.md) lists every (scaling,r,b) coefficient, residual, available width set, and every observed failure of strict decrease. [results/width_fits.json](results/width_fits.json) retains the exact/sampled observations used by each fit. Fitting uses unweighted least squares on log2(p_max)=-c*u+k. Only bits 0..2 exist throughout u=3..8, and r=5 additionally lacks u=4; higher bits are fitted only over available widths, with no extrapolated observations.

There are 91 observed non-decrease transitions, including exact equalities, and 15 series nondecreasing at every available transition. These are descriptive sample comparisons, not significance tests.

## Projection-set formula

[PROJECTION.md](PROJECTION.md) tabulates P1, P0, their total size and overlap, and p_max against 2^(-(|P1|+|P0|+1)) for every measured r=2 case. Exact selector class counting supplies the comparison even where the main table is sampled. The two independent marginal laws D1 and D2 map bijectively to output (a,e)=(D1+D2,D1), so projection overlap alone does not cause joint collisions. The reduction is independently calibrated against every exact u=3 and u=4 r=2 table.

The formula fails in 62 of 66 exact class comparisons; every failing case and its reason appear in PROJECTION.md and [results/projection.json](results/projection.json). Lower-bit injection produces carry-dependent XOR differences; duplicate rotations cancel in the actual XOR although ARX.projection deduplicates them; top-position signs coincide modulo 2^u; and projected sign bits can have deficient rank.

## Base-block dependence

[BASE_BLOCK.md](BASE_BLOCK.md) gives all pairwise total variation distances at u=4,r=3 for both scalings and every injection bit. [results/base_dependence.json](results/base_dependence.json) contains all three actual blocks and the state-bijection proof. The default and zero-except-word-j blocks coincide at this width. Changing later words preserves the law by a translation of uniform entering h; changing the sign of q reflects the law. This gives exact distances from the stored enumeration, with an additional pointwise verification on 4096 states per bit and scaling.

## Validation

The background arxw.py --selftest printed OK; arx.py is absent, so its optional external parity branch was skipped. [results/validation.json](results/validation.json) records independent native/vectorized summaries at every width and both scalings, scalar ARX.rounds parity after inverting injection, and validation of the salvaged u=3 distributions.

The seeded width-32 sample has 256 observed atoms (S) in 1,048,576 states (S). Every atom count was compared against the Poisson pointwise 95% interval [3971.0, 4222.0], computed from fixtures.json in code. 10 atom counts lie outside that interval (S), as is expected when testing 256 pointwise intervals. All counts lie inside the Bonferroni simultaneous 95% intervals (S); individual counts, offsets, and failed indices are stored in the JSON.

[REFERENCE.md](REFERENCE.md) and [results/reference.json](results/reference.json) give the seeded random-table check using the same summary function: T(S)-T(S) is always zero, while the separately keyed table offsets are compared with the uniform ensemble using collision counts and eight word-marginal checks. A fixed finite random table pair does not have exactly equal empirical atom counts.

## Reproduction

Use /home/sdancer/neo/.venv/bin/python. All long commands must be detached with `nohup … > .work/<name>.log 2>&1 < /dev/null &`, followed by a brief launch delay and short polls. Start with `arxw.py --selftest`, then `checks.py`; run `run.py --widths 4 --max-r 4 --threads 8` and `run.py --widths 5 6 7 8 --threads 8`. The exact u=3 table is reproducible with `run.py --widths 3 --threads 8`. Per-cell done JSON files support resumption; final JSON output is written atomically. After all widths, run `analyze.py fits`, `analyze.py projection`, `analyze.py base`, `analyze.py reference`, then `render.py`.
