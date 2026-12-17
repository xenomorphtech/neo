The measurements use a uniform state at the first injection, with injection word j=0 and total rounds R=r. The two sampled flips are bit 31 and bit 1 of that word. This is the active-round interpretation of WIDTH.md; the prompt's references to words near the end do not uniquely specify a compatible total round count. A literal flip at R−2 would always have two active rounds and would not define the requested active-round curve. At width 4, all four bit positions, both scalings and r=1,…,6 are exhaustive. Width 3 is exhaustive through six rounds and at every requested later curve round for the two flip bits. Width 5 through 8 combine sampled curves with the exact marginal class counts described below; full width-5 tables through six rounds were not computed.

All sampled cells contain 2^20 states. A word is numbered from zero, and α is an integer bit mask. Parentheses beside each magnitude give its ratio to 1/√N. The M2 columns are absolute z-scores, with denominator 1/(2√N); the first includes the product bits that are forced to zero. The literal parity family of weight at most two includes α=0, whose moment is identically one; both that maximum and the nonzero-mask maximum are shown. Ties use the first word and smallest multiplier in the stored order.

| r | flip bit | M1 max (ratio) | (word, m) | M2 max | M2 excluding forced bits | GF(2) incl α=0 | GF(2) nonzero max (ratio) | (word, α) |
|---:|---:|---:|:---|---:|---:|---:|---:|:---|
| 2 | 31 | 1 (1024) | (1, 1) | 1024 | 1024 | 1 (1024) | 1 (1024) | (0, 1) |
| 3 | 31 | 1 (1024) | (2, 1) | 1024 | 1024 | 1 (1024) | 1 (1024) | (1, 1) |
| 4 | 31 | 1 (1024) | (3, 1) | 1024 | 1024 | 1 (1024) | 1 (1024) | (2, 1) |
| 5 | 31 | 0.99518 (1019.06) | (7, 2) | 1024 | 1024 | 1 (1024) | 1 (1024) | (3, 1) |
| 6 | 31 | 0.456026 (466.97) | (7, 16) | 1024 | 899.928 | 1 (1024) | 0.879084 (900.182) | (7, 48) |
| 8 | 31 | 0.00253542 (2.59627) | (4, 62) | 1024 | 4.41602 | 1 (1024) | 0.00750923 (7.68945) | (7, 6144) |
| 10 | 31 | 0.0027103 (2.77535) | (0, 1048577) | 1024 | 4.41602 | 1 (1024) | 0.00353241 (3.61719) | (0, 1073741952) |
| 12 | 31 | 0.0027103 (2.77535) | (2, 1048577) | 1024 | 3.67773 | 1 (1024) | 0.00396156 (4.05664) | (1, 132096) |
| 16 | 31 | 0.00271503 (2.78019) | (1, 5) | 1024 | 4.40039 | 1 (1024) | 0.00409126 (4.18945) | (0, 1114112) |
| 2 | 1 | 1 (1024) | (1, 1) | 1024 | 1024 | 1 (1024) | 1 (1024) | (1, 1) |
| 3 | 1 | 1 (1024) | (2, 1) | 1024 | 1024 | 1 (1024) | 1 (1024) | (2, 1) |
| 4 | 1 | 1 (1024) | (3, 1) | 1024 | 1024 | 1 (1024) | 1 (1024) | (3, 1) |
| 5 | 1 | 0.89472 (916.193) | (7, 16) | 1024 | 962.182 | 1 (1024) | 0.999886 (1023.88) | (7, 6291456) |
| 6 | 1 | 0.502903 (514.972) | (7, 32) | 1024 | 338.977 | 1 (1024) | 0.697527 (714.268) | (7, 192) |
| 8 | 1 | 0.00287852 (2.9476) | (3, 40) | 1024 | 3.79883 | 1 (1024) | 0.00359344 (3.67969) | (6, 33280) |
| 10 | 1 | 0.0029089 (2.97871) | (5, 1048577) | 1024 | 3.79883 | 1 (1024) | 0.00376701 (3.85742) | (4, 536870944) |
| 12 | 1 | 0.0029089 (2.97871) | (7, 1048577) | 1024 | 4.0957 | 1 (1024) | 0.00411797 (4.2168) | (5, 4194432) |
| 16 | 1 | 0.00250907 (2.56928) | (6, 47) | 1024 | 4.20703 | 1 (1024) | 0.00357056 (3.65625) | (7, 335544320) |

At r≥8 the largest sampled M1 ratio is 2.97871, and the largest of the four M3 ratios is 1.79303. Both are within their uniform-reference family scales. The top-flip r=8 parity maximum is 7.68945, at word 7 and mask 6144; its conservative family Hoeffding bound is 2.20096e-08. This separates the measured parity signal from the additive moments tested here; it does not establish uniformity of the entire offset distribution.

For an even multiplier m, bits i<v₂(m) of mΔ are zero for every input. Consequently the requested M2 maximum is identically √N=1024 at width 32, and its nominal null model does not apply to those bits. The additional M2 column excludes precisely these bits. Early M1 maxima of one also include unchanged words or deterministic translations; variable-word maxima are stored separately. The parity family includes the least-significant-bit character, which equals additive multiplier 2^31 at width 32 and is absent from the specified additive multiplier set.

For M2, congruent operands modulo 2^(i+1) have congruent products modulo 2^(i+1), proving that bit i depends only on operand bits at or below i. The implementation uses integer multiplication with modular reduction, then counts each bit; it never forms product-bit estimates from floating-point products.

The uniform complex reference has mean squared magnitude 1/N, so the requested scale is 1/√N, rather than the mean Rayleigh magnitude √π/(2√N). For order-two characters the null is real and its magnitude is half-normal. Ratios near one and maxima over many tested characters do not by themselves establish a nonzero population moment. Under the complex asymptotic reference, a 5% Bonferroni family threshold is √log(K/0.05)=3.5834, with K=18×8×|M₃₂|. Finite-sample Hoeffding bounds give conservative 5% family thresholds 5.46403 for parity ratios and 5.83089 for informative bit z-scores. Reusing states across round counts makes those comparisons dependent; the union bounds remain valid.

For independent fair signs in Δ=T₀+Σᵢ(1−2σᵢ)2ⁱ, independence gives E exp(iθΔ)=exp(iθT₀)∏ᵢ[(exp(iθ2ⁱ)+exp(−iθ2ⁱ))/2]=exp(iθT₀)∏ᵢcos(θ2ⁱ), where θ=2πm/2ᵘ. This proves the stated abstract cosine identity. Its application to the actual second-round output must include the top-bit selectors and the cancellation of repeated rotations.

Let Q₁ and Q₀ be the effective projection sets: a position is present when an odd number of rotations reach it. ARX.projection instead returns the set of positions reached at least once. For example, at u=4 with round scaling, the Σ₁ rotations are (1,1,3), so ARX.projection returns {0,2} while the XOR has Q₁={0}. This discrepancy is retained as a documented input-model issue; the counter follows the code's XOR. At power-of-two widths, an odd number of rotations gives an invertible binary circulant map: its polynomial is nonzero at x=1, and xᵘ−1=(x+1)ᵘ over the binary field. Therefore all the selected output bits are independent fair signs.

Writing H(m)=(1+(−1)^m)/2 for the fair top-bit selector, the actual two-round marginal magnitudes are Aₑ(m)=|H(m)∏ᵢ∈Q₁cos(2πm2ⁱ/2ᵘ)| and Aₐ(m)=|H(m)∏ᵢ∈Q₁cos(2πm2ⁱ/2ᵘ)∏ᵢ∈Q₀cos(2πm2ⁱ/2ᵘ)|. The signs from the two maps are independent even when their positions overlap, so the products use a multiset. The selectors for the two nonlinear expressions are independent fair bits from the other state words; their sum modulo 2ᵘ is again a fair top-bit selector for word a. Equivalently, the selector is 2^(u−2) plus a fair sign times 2^(u−2), which puts this law in the abstract cosine form with one extra sign. Words b and f have constant offset 2^(u−1), and words c,d,g,h have zero offset, hence magnitude one for every m.

The selector cannot generally be omitted: at width 32 and m=1 the cosine product for word e alone is approximately 0.998794, while the actual population M1 is exactly zero. At width 4 some omitted or duplicate factors happen to leave the same magnitudes, so checking that width alone would not establish the uncorrected formula at width 32.

For 0<m<2ᵘ let d=v₂(m). A cosine at position i vanishes exactly when m2ⁱ=(2ℓ+1)2^(u−2), or equivalently d+i=u−2. Thus, under the independent-sign law, M1 in word e is exactly zero iff m is odd or u−2−d belongs to Q₁; in word a replace Q₁ by Q₁∪Q₀. If neither condition holds, every factor is nonzero, so the moment is nonzero. The unchanged or deterministically translated words never have a zero moment. The residue m=0 always has moment one.

At width 32 this gives zero valuations {0,5,10,24} for e and {0,1,5,10,12,21,24} for a; all other valuations are nonzero. At width 4 with floor scaling the sets are {0,2} for e and {0,1,2} for a; with round scaling they are {0,2} for e and {0,1,2} for a. In both width-4 scalings, the largest variable-word moment is one at m=8. Across all words at r=2, every multiplier attains the global maximum one in a deterministic word.

At widths that are not powers of two, selected sign bits can be dependent, so multiplying their marginal cosines is not generally valid. The class counter enumerates the image of the selected binary linear forms instead of assuming independence. An exact general zero test is as follows: put t=u−2−v₂(m); the rotation contribution is zero iff t is selected and its binary linear form is independent of the selected forms below t. To prove this, write the signed offset as a constant minus twice the integer of the selected output bits. After reduction to the character order, a sum of roots of unity of order 2^L vanishes exactly when the integer coefficients of xʲ and x^(j+2^(L−1)) agree, by the minimal polynomial x^(2^(L−1))+1. For a uniform binary linear image those counts agree precisely when the highest retained selected bit is fair conditional on the lower selected bits. The selector factor still kills every odd m; the independent-sign case reduces to the stated projection-and-cosine criterion.

The minimal-polynomial identity is the p=2 case of the [prime-power cyclotomic formula, equation (5)](https://www.m-hikari.com/imf-2011/29-32-2011/damianouIMF29-32-2011.pdf).

The corrected width-4 cosine law agrees with the exhaustive table to maximum absolute error 2.22045e-16. Exact two-round class counts agree with the integer histograms with maximum count error 0; their whole-state complex moments differ by at most 6.80331e-11. Exact zeros in the marginal tables are recognized by integer count equalities, rather than a floating-point tolerance.

The width curves hold the winning width-32 integer m and word w fixed, reduce m modulo 2ᵘ, and change the top flip to u−1 while keeping the low flip at bit 1. They use exact counts wherever available. The fitted equation is log₂(M1)=−cu+k, using positive values; exact zeros are listed and excluded rather than replaced with an arbitrary positive number. A reduced multiplier of zero is a trivial character, and sampled values near their reference scale measure the estimator floor. The recorded six-width fit is descriptive; a second fit excludes trivial aliases and sampled ratios below five, and is omitted when fewer than three points remain.

Additional exact class counts cover the top-flip three-round e marginal through width 8. Conditional on the original e,f,g, the new e after the second round is uniform because the original d and h enter bijectively. The second-round e offset depends on e and a fair selector C=f_top xor g_top, which is independent of (e,f). The next e offset therefore depends only on that fresh word, e,f and C: 2q³ equiprobable classes. Shifting this marginal into word h gives the exact six-round curve when its winning word is h. Shifting the two-round class law similarly gives an exact five-round curve. In particular, the top-flip r=5, m=2, word 7 curve has exact zeros at several widths, so no finite positive exponential fits all six points; a reported c for its positive points is not a decay law for the full curve.

| flip | r | scaling | fixed (word, m₃₂) | c | k | R² | positive widths | resolved nontrivial c |
|:---|---:|:---|:---|---:|---:|---:|:---|---:|
| top | 2 | floor | (1, 1) | 0 | 0 | — | 3,4,5,6,7,8 | 0 |
| top | 2 | round | (1, 1) | 0 | 0 | — | 3,4,5,6,7,8 | 0 |
| top | 3 | floor | (2, 1) | 0 | 0 | — | 3,4,5,6,7,8 | 0 |
| top | 3 | round | (2, 1) | 0 | 0 | — | 3,4,5,6,7,8 | 0 |
| top | 4 | floor | (3, 1) | 0 | 0 | — | 3,4,5,6,7,8 | 0 |
| top | 4 | round | (3, 1) | 0 | 0 | — | 3,4,5,6,7,8 | 0 |
| top | 5 | floor | (7, 2) | 0 | -0.5 | — | 4,5 | — |
| top | 5 | round | (7, 2) | — | — | — | 4 | — |
| top | 6 | floor | (7, 16) | 0.457092 | 1.38442 | 0.51579 | 3,4,5,7,8 | 0.213731 |
| top | 6 | round | (7, 16) | 1.39127 | 5.02792 | 0.857688 | 3,4,6,7,8 | 2.29375 |
| top | 8 | floor | (4, 62) | -0.15718 | -11.3267 | 0.253194 | 3,4,5,6,7,8 | — |
| top | 8 | round | (4, 62) | -0.362188 | -12.009 | 0.530029 | 3,4,5,6,7,8 | — |
| top | 10 | floor | (0, 1048577) | -0.342267 | -12.4411 | 0.631652 | 3,4,5,6,7,8 | — |
| top | 10 | round | (0, 1048577) | -0.18497 | -11.89 | 0.0816962 | 3,4,5,6,7,8 | — |
| top | 12 | floor | (2, 1048577) | -0.342267 | -12.4411 | 0.631652 | 3,4,5,6,7,8 | — |
| top | 12 | round | (2, 1048577) | -0.18497 | -11.89 | 0.0816962 | 3,4,5,6,7,8 | — |
| top | 16 | floor | (1, 5) | -0.350163 | -12.5862 | 0.272311 | 3,4,5,6,7,8 | — |
| top | 16 | round | (1, 5) | -0.226353 | -11.7025 | 0.285597 | 3,4,5,6,7,8 | — |
| bit1 | 2 | floor | (1, 1) | 0 | 0 | — | 3,4,5,6,7,8 | 0 |
| bit1 | 2 | round | (1, 1) | 0 | 0 | — | 3,4,5,6,7,8 | 0 |
| bit1 | 3 | floor | (2, 1) | 0 | 0 | — | 3,4,5,6,7,8 | 0 |
| bit1 | 3 | round | (2, 1) | 0 | 0 | — | 3,4,5,6,7,8 | 0 |
| bit1 | 4 | floor | (3, 1) | 0 | 0 | — | 3,4,5,6,7,8 | 0 |
| bit1 | 4 | round | (3, 1) | 0 | 0 | — | 3,4,5,6,7,8 | 0 |
| bit1 | 5 | floor | (7, 16) | 0.616519 | 1.01772 | 0.0980688 | 3,4,5,6,7,8 | 0.131575 |
| bit1 | 5 | round | (7, 16) | 0.56281 | 0.591517 | 0.0845015 | 3,4,5,6,7,8 | -0.27417 |
| bit1 | 6 | floor | (7, 32) | 2.13886 | 7.03144 | 0.53942 | 3,4,5,6,7,8 | — |
| bit1 | 6 | round | (7, 32) | 1.71078 | 5.44761 | 0.433952 | 3,4,5,6,7,8 | — |
| bit1 | 8 | floor | (3, 40) | 1.38889 | -0.481607 | 0.424121 | 3,4,5,6,7,8 | — |
| bit1 | 8 | round | (3, 40) | 1.14947 | -3.00965 | 0.186788 | 3,4,5,6,7,8 | — |
| bit1 | 10 | floor | (5, 1048577) | -0.266954 | -11.7201 | 0.158603 | 3,4,5,6,7,8 | — |
| bit1 | 10 | round | (5, 1048577) | -0.311974 | -12.6637 | 0.190534 | 3,4,5,6,7,8 | — |
| bit1 | 12 | floor | (7, 1048577) | -0.266954 | -11.7201 | 0.158603 | 3,4,5,6,7,8 | — |
| bit1 | 12 | round | (7, 1048577) | -0.311974 | -12.6637 | 0.190534 | 3,4,5,6,7,8 | — |
| bit1 | 16 | floor | (6, 47) | -0.357606 | -12.9022 | 0.26421 | 3,4,5,6,7,8 | — |
| bit1 | 16 | round | (6, 47) | -0.297843 | -12.2969 | 0.249536 | 3,4,5,6,7,8 | — |

Through the early rounds, deterministic output words give every multiplier the largest possible moment, one. For the top-bit flip at width 32, the later selected winners are r=5: m=2; r=6: m=16; r=8: m=62; r=10: m=1048577; r=12: m=1048577; r=16: m=5. For the bit-1 flip, the later selected winners are r=5: m=16; r=6: m=32; r=8: m=40; r=10: m=1048577; r=12: m=1048577; r=16: m=47. In the two-round top-bit law, all odd multipliers vanish in the variable words, while the largest width-4 variable-word moment is carried by m=8. Later winners should be read with their ratios and the number of comparisons, since changing the maximizing multiplier alone does not establish a persistent width-decay law.

Reproduction uses /home/sdancer/neo/.venv/bin/python. Run arxw.py --selftest, run.py selftest, run.py exact --workers 7, run.py exact3 --workers 1, run.py sampled --workers 1, run.py curve --workers 1, and run.py report. Set OPENBLAS_NUM_THREADS=1 and OMP_NUM_THREADS=1 when overlapping jobs. Exact and sampled work may overlap with at most seven plus one workers; the remaining commands can run sequentially. Generated counter source and checkpoints live under results/build and can be regenerated. The integer state counter uses disjoint half-open ranges, and each shard verifies that every marginal histogram sums to its range size. The first active round is a bijection with a fixed translation in words 0 and 4, so replacing its output by a uniform state enumerates every original input state once. Whole-state multiplication uses integer limbs and carries before angle conversion. Exactness refers to exhaustive integer counting; roots of unity and their sums use floating arithmetic. The supplied self-test printed OK; its optional external-reference comparison was skipped because that module is absent.
