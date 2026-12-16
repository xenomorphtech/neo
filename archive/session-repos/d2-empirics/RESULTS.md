# Residue measurements

Null PCG64 seeds: 31891, 85429, 113537, 156007, 211249, 292183, 393241, 502277. Each seed uses the numeric family ID as a second seed word. Each replicate independently redraws k, e and s and keeps row order, parity, group and length labels fixed.

SD is the sample standard deviation. Quantiles use linear interpolation of eight seed-level statistics. A tail flag marks an observed value beyond the directional quantile (upper q99.9, or lower q0.1† for R5). Eight controls cannot establish a 0.1% tail probability. Scan maxima and R5 minima are calibrated after taking the maximum or minimum.

Fourier and Walsh values are coefficient magnitudes. Bit and XOR bias are absolute differences from a bit's uniform probability of 0.5. Parity contrasts use absolute differences between parity strata. R4 mean deviations use |mean − 0.5|. R2 and the R4 matched comparison report absolute signed imbalance and the tie fraction. Bit and byte indices are zero-based from the least significant end.

R2 and the R4 matched comparison are inapplicable to F1. The F6 matched comparison applies only to F6. REPORT.md describes the scans and interpretation.

## F1_random

65,536 rows. R5 used 128 of 4,096 disjoint 16-row blocks.

| Statistic | Null mean | Null SD | Null q99.9 | Null q0.1† | Observed | Flag | Observed detail |
|---|---:|---:|---:|---:|---:|:---:|---|
| R1 k Fourier max | 0.00786512215 | 0.000758360391 | 0.00937907684 | — | 0.00790083596 | — | α=36 |
| R1 e Fourier max | 0.00909210336 | 0.00103482953 | 0.0105772235 | — | 0.010426498 | — | α=27 |
| R1 s Fourier max | 0.00821033924 | 0.000762331854 | 0.00917838257 | — | 0.00932044738 | tail | α=40 |
| R3 bit-pair max z | 4.44299754 | 0.345805708 | 4.93690143 | — | 4.28769113 | — | k bit 157, e bit 177 |
| R3 byte Walsh max | 0.0188903809 | 0.000737670981 | 0.020288208 | — | 0.0187683105 | — | k byte 11, e byte 24, mask 0xcb |
| R3 joint Fourier max | 0.00716292121 | 0.00111620751 | 0.00944720082 | — | 0.00760223194 | — | (α, β)=(3, 2) |
| R4 k parity 0 Fourier max | 0.0120347091 | 0.00203036563 | 0.0152244549 | — | 0.0114819831 | — | α=2 |
| R4 k parity 0 bit max | 0.00828113063 | 0.000698161018 | 0.00887679144 | — | 0.00777692895 | — | bit 97 |
| R4 k parity 0 mean deviation | 0.00104410641 | 0.000687642687 | 0.00191166177 | — | 0.00031096348 | — | mean=0.499689037, N=32,725 |
| R4 k parity 1 Fourier max | 0.0116753761 | 0.00141822164 | 0.0140141919 | — | 0.0137401381 | — | α=36 |
| R4 k parity 1 bit max | 0.00823275731 | 0.00048352514 | 0.00912355612 | — | 0.0101337966 | tail | bit 47 |
| R4 k parity 1 mean deviation | 0.00090860436 | 0.000780388026 | 0.00221091742 | — | 0.0012999871 | — | mean=0.498700013, N=32,811 |
| R4 k Fourier contrast max | 0.0176734205 | 0.00213175762 | 0.0209439043 | — | 0.0156667603 | — | α=57 |
| R4 k bit contrast max | 0.0121701619 | 0.00156209155 | 0.0140318672 | — | 0.0137854391 | — | bit 47 |
| R4 k mean contrast | 0.00154738064 | 0.00103246121 | 0.00297822627 | — | 0.000989023617 | — |  |
| R4 e parity 0 Fourier max | 0.0128032858 | 0.0016183696 | 0.0152401614 | — | 0.0127486741 | — | α=13 |
| R4 e parity 0 bit max | 0.00778074866 | 0.000589700408 | 0.00890221543 | — | 0.00945760122 | tail | bit 123 |
| R4 e parity 0 mean deviation | 0.00130114427 | 0.00106181941 | 0.00300836048 | — | 0.00141134076 | — | mean=0.501411341, N=32,725 |
| R4 e parity 1 Fourier max | 0.0128483466 | 0.0012205055 | 0.0149761661 | — | 0.0103419745 | — | α=54 |
| R4 e parity 1 bit max | 0.00888802536 | 0.00127968916 | 0.0104993143 | — | 0.00650696413 | — | bit 228 |
| R4 e parity 1 mean deviation | 0.00128560137 | 0.000755719551 | 0.00227388263 | — | 0.000396594201 | — | mean=0.499603406, N=32,811 |
| R4 e Fourier contrast max | 0.0172329103 | 0.00231945216 | 0.0203218032 | — | 0.0163627499 | — | α=4093 |
| R4 e bit contrast max | 0.0126829141 | 0.000797337719 | 0.0137325884 | — | 0.0101433469 | — | bit 123 |
| R4 e mean contrast | 0.00111992786 | 0.000821506908 | 0.00241696828 | — | 0.00180793496 | — |  |
| R5 k min ratio | 0.729630089 | 0.0589404746 | 0.796269439 | 0.603583925 | 0.674376092 | — | rows 25,793–25,808, rank=1, 128 blocks |
| R5 (k,e) min ratio | 0.721594632 | 0.0471361236 | 0.787113003 | 0.671582791 | 0.720404966 | — | rows 51,585–51,600, rank=2, 128 blocks |

## F2_fixed_da_bitflips

17,152 rows. R5 used 128 of 1,072 disjoint 16-row blocks.

| Statistic | Null mean | Null SD | Null q99.9 | Null q0.1† | Observed | Flag | Observed detail |
|---|---:|---:|---:|---:|---:|:---:|---|
| R1 k Fourier max | 0.0170307995 | 0.00185145804 | 0.0196516018 | — | 0.0153605755 | — | α=46 |
| R1 e Fourier max | 0.0177337118 | 0.003644216 | 0.0243816228 | — | 0.0184073252 | — | α=18 |
| R1 s Fourier max | 0.0165409327 | 0.000823503248 | 0.0175805006 | — | 0.0156533901 | — | α=26 |
| R2 all pairs Fourier max | 0.00153317962 | 0.000223018213 | 0.00191295579 | — | 0.00189361334 | — | α=48 |
| R2 all pairs XOR bit max | 0.00100178313 | 0.000163883083 | 0.00120897138 | — | 0.00152764967 | tail | bit 165 |
| R2 all pairs sign imbalance | 0.00079515956 | 0.000416673695 | 0.00118433203 | — | 3.49376712e-05 | — | +/−/0 counts 1,144,264/1,144,184/1,344 over 2,289,792 pairs |
| R2 all pairs zero fraction | 0 | 0 | 0 | — | 0.000586952876 | tail |  |
| R3 bit-pair max z | 4.39741514 | 0.265599118 | 4.87223093 | — | 4.70404984 | — | k bit 60, e bit 252 |
| R3 byte Walsh max | 0.0348647388 | 0.000819793097 | 0.0361449394 | — | 0.0403451493 | tail | k byte 9, e byte 13, mask 0x9f |
| R3 joint Fourier max | 0.0151423125 | 0.00363630933 | 0.0216978727 | — | 0.0187282226 | — | (α, β)=(4, 1) |
| R4 parity matched Fourier max | 0.0235501519 | 0.00272505341 | 0.0286958308 | — | 0.0227989691 | — | α=15 |
| R4 parity matched XOR bit max | 0.016070327 | 0.00121917829 | 0.0174574954 | — | 0.0181986428 | tail | bit 177 |
| R4 parity matched sign imbalance | 0.0123380629 | 0.00812333523 | 0.0286544109 | — | 0.0114743985 | — | +/−/0 counts 4,099/4,006/0 over 8,105 pairs |
| R4 parity matched zero fraction | 0 | 0 | 0 | — | 0 | — |  |
| R4 k parity 0 Fourier max | 0.0254305566 | 0.00273151164 | 0.0295066864 | — | 0.0259172518 | — | α=45 |
| R4 k parity 0 bit max | 0.0159280592 | 0.000895236053 | 0.0171010932 | — | 0.0179264135 | tail | bit 182 |
| R4 k parity 0 mean deviation | 0.00244005273 | 0.00173063787 | 0.00619598205 | — | 0.00152519831 | — | mean=0.501525198, N=8,507 |
| R4 k parity 1 Fourier max | 0.0249230993 | 0.00399430009 | 0.0310280762 | — | 0.0243234789 | — | α=50 |
| R4 k parity 1 bit max | 0.0158328514 | 0.000840840209 | 0.0171735107 | — | 0.0183342973 | tail | bit 71 |
| R4 k parity 1 mean deviation | 0.00356459585 | 0.00236401561 | 0.00737534853 | — | 0.00719682798 | — | mean=0.492803172, N=8,645 |
| R4 k Fourier contrast max | 0.0365374934 | 0.00425687338 | 0.0429584869 | — | 0.0325737324 | — | α=1 |
| R4 k bit contrast max | 0.0232229992 | 0.00274493163 | 0.0274395601 | — | 0.0287769002 | tail | bit 183 |
| R4 k mean contrast | 0.0049029789 | 0.00270913922 | 0.00850595482 | — | 0.00872202628 | tail |  |
| R4 e parity 0 Fourier max | 0.0253740431 | 0.00436238773 | 0.0316177871 | — | 0.0254996825 | — | α=8 |
| R4 e parity 0 bit max | 0.0180880451 | 0.00263145896 | 0.020864347 | — | 0.0182790643 | — | bit 109 |
| R4 e parity 0 mean deviation | 0.00292747869 | 0.00198964719 | 0.00574906427 | — | 0.00136453671 | — | mean=0.501364537, N=8,507 |
| R4 e parity 1 Fourier max | 0.023875451 | 0.00302897435 | 0.0279396478 | — | 0.0218112839 | — | α=18 |
| R4 e parity 1 bit max | 0.0159919028 | 0.00297090958 | 0.0208766917 | — | 0.0163678427 | — | bit 3 |
| R4 e parity 1 mean deviation | 0.0021860683 | 0.00118985422 | 0.00432607057 | — | 0.00493405571 | tail | mean=0.504934056, N=8,645 |
| R4 e Fourier contrast max | 0.0355325514 | 0.00649624071 | 0.04750462 | — | 0.034119549 | — | α=7 |
| R4 e bit contrast max | 0.0234909223 | 0.0027309432 | 0.0276253524 | — | 0.0266853895 | — | bit 238 |
| R4 e mean contrast | 0.00362367129 | 0.00156235166 | 0.00533487534 | — | 0.003569519 | — |  |
| R5 k min ratio | 0.691524611 | 0.0613019357 | 0.797159232 | 0.609944042 | 1.9713556e-05 | tail | rows 257–272, rank=1, 128 blocks |
| R5 (k,e) min ratio | 0.742039122 | 0.0362092672 | 0.802214598 | 0.678500366 | 3.00804993e-10 | tail | rows 257–272, rank=2, 128 blocks |

## F3_fixed_dm_counter_aux

65,536 rows. R5 used 128 of 4,096 disjoint 16-row blocks.

| Statistic | Null mean | Null SD | Null q99.9 | Null q0.1† | Observed | Flag | Observed detail |
|---|---:|---:|---:|---:|---:|:---:|---|
| R1 k Fourier max | 0.00901368107 | 0.00191246457 | 0.0123256551 | — | 0.00855272097 | — | α=42 |
| R1 e Fourier max | 0.00819960011 | 0.00130100776 | 0.0100711864 | — | 0.00817729216 | — | α=32 |
| R1 s Fourier max | 0.00813291637 | 0.000504807232 | 0.00874646353 | — | 0.00674672269 | — | α=39 |
| R2 all pairs Fourier max | 0.000111595314 | 1.72183085e-05 | 0.00013642432 | — | 0.000110602673 | — | α=48 |
| R2 all pairs XOR bit max | 9.19821003e-05 | 1.32066138e-05 | 0.000113802204 | — | 9.50696231e-05 | — | bit 136 |
| R2 all pairs sign imbalance | 3.02735567e-05 | 2.51260559e-05 | 7.75641643e-05 | — | 1.70740476e-05 | — | +/−/0 counts 268,423,655/268,414,489/0 over 536,838,144 pairs |
| R2 all pairs zero fraction | 0 | 0 | 0 | — | 0 | — |  |
| R3 bit-pair max z | 4.50015885 | 0.312181196 | 4.9348144 | — | 4.11715815 | — | k bit 129, e bit 244 |
| R3 byte Walsh max | 0.018661499 | 0.00124893245 | 0.0206576233 | — | 0.0178222656 | — | k byte 18, e byte 0, mask 0x6b |
| R3 joint Fourier max | 0.00732059243 | 0.00102466642 | 0.00895329555 | — | 0.00857170532 | — | (α, β)=(1, 2) |
| R4 parity matched Fourier max | 0.0126139728 | 0.00144402089 | 0.0144617565 | — | 0.0117100831 | — | α=14 |
| R4 parity matched XOR bit max | 0.00810213602 | 0.00114137701 | 0.0096922109 | — | 0.00936042229 | — | bit 163 |
| R4 parity matched sign imbalance | 0.00421986251 | 0.00234066791 | 0.00748747852 | — | 0.00128897618 | — | +/−/0 counts 16,271/16,313/0 over 32,584 pairs |
| R4 parity matched zero fraction | 0 | 0 | 0 | — | 0 | — |  |
| R4 k parity 0 Fourier max | 0.0118392567 | 0.00252577612 | 0.0173112984 | — | 0.0113109349 | — | α=42 |
| R4 k parity 0 bit max | 0.00867580949 | 0.000805761408 | 0.00953705729 | — | 0.00965919446 | tail | bit 21 |
| R4 k parity 0 mean deviation | 0.00158791173 | 0.000977469204 | 0.00366611942 | — | 0.00235055257 | — | mean=0.497649447, N=32,922 |
| R4 k parity 1 Fourier max | 0.0120169917 | 0.00164929562 | 0.0148487737 | — | 0.0109112634 | — | α=61 |
| R4 k parity 1 bit max | 0.00848945238 | 0.00109532384 | 0.0106931992 | — | 0.00867725517 | — | bit 78 |
| R4 k parity 1 mean deviation | 0.00195463236 | 0.000516056234 | 0.00278082089 | — | 0.000503172197 | — | mean=0.499496828, N=32,614 |
| R4 k Fourier contrast max | 0.015768245 | 0.00189878776 | 0.0189491355 | — | 0.0149851951 | — | α=54 |
| R4 k bit contrast max | 0.0126002015 | 0.00173066802 | 0.0145323428 | — | 0.0120591558 | — | bit 73 |
| R4 k mean contrast | 0.00217575224 | 0.00143946616 | 0.00404781912 | — | 0.00184738038 | — |  |
| R4 e parity 0 Fourier max | 0.012335026 | 0.00168939354 | 0.0150814023 | — | 0.0119126589 | — | α=62 |
| R4 e parity 0 bit max | 0.00894158921 | 0.00177596738 | 0.011327471 | — | 0.00823157767 | — | bit 18 |
| R4 e parity 0 mean deviation | 0.00119896094 | 0.000907392168 | 0.00281971378 | — | 0.000379012959 | — | mean=0.500379013, N=32,922 |
| R4 e parity 1 Fourier max | 0.0122753284 | 0.00121743545 | 0.0149439501 | — | 0.0120612892 | — | α=8 |
| R4 e parity 1 bit max | 0.00870408414 | 0.00106245989 | 0.00965735574 | — | 0.00873857852 | — | bit 87 |
| R4 e parity 1 mean deviation | 0.0020630042 | 0.00117788786 | 0.00375263212 | — | 0.00274592723 | — | mean=0.502745927, N=32,614 |
| R4 e Fourier contrast max | 0.0172188061 | 0.00237998433 | 0.0218769125 | — | 0.019245389 | — | α=8 |
| R4 e bit contrast max | 0.011786659 | 0.000393250363 | 0.0123742631 | — | 0.0135564148 | tail | bit 80 |
| R4 e mean contrast | 0.00213309949 | 0.00136291637 | 0.00502746723 | — | 0.00236691428 | — |  |
| R5 k min ratio | 0.731602159 | 0.0330212108 | 0.769339269 | 0.669212142 | 0.745726227 | — | rows 10,833–10,848, rank=1, 128 blocks |
| R5 (k,e) min ratio | 0.732581194 | 0.0488667457 | 0.820633509 | 0.676904415 | 0.777485329 | — | rows 47,457–47,472, rank=2, 128 blocks |

## F4_fixed_dm_halfzero_aux

65,536 rows. R5 used 128 of 4,096 disjoint 16-row blocks.

| Statistic | Null mean | Null SD | Null q99.9 | Null q0.1† | Observed | Flag | Observed detail |
|---|---:|---:|---:|---:|---:|:---:|---|
| R1 k Fourier max | 0.00790378612 | 0.000613692929 | 0.00861364611 | — | 0.00749151578 | — | α=62 |
| R1 e Fourier max | 0.00855670515 | 0.00111968902 | 0.0106813587 | — | 0.00706237875 | — | α=44 |
| R1 s Fourier max | 0.00883438872 | 0.0015164979 | 0.0112209958 | — | 0.00938797514 | — | α=56 |
| R2 all pairs Fourier max | 0.000103815684 | 1.4480816e-05 | 0.000128253062 | — | 0.000138338225 | tail | α=13 |
| R2 all pairs XOR bit max | 9.10821549e-05 | 1.63933002e-05 | 0.000108831987 | — | 0.000108265407 | — | bit 1 |
| R2 all pairs sign imbalance | 2.34330406e-05 | 1.04386564e-05 | 3.95309466e-05 | — | 1.68505165e-05 | — | +/−/0 counts 268,423,595/268,414,549/0 over 536,838,144 pairs |
| R2 all pairs zero fraction | 0 | 0 | 0 | — | 0 | — |  |
| R3 bit-pair max z | 4.36553999 | 0.312772519 | 4.82474098 | — | 5.30914757 | tail | k bit 224, e bit 95 |
| R3 byte Walsh max | 0.0184593201 | 0.000876844728 | 0.0195613403 | — | 0.0171813965 | — | k byte 27, e byte 26, mask 0xb9 |
| R3 joint Fourier max | 0.00831834383 | 0.000974212938 | 0.00970282813 | — | 0.00834334331 | — | (α, β)=(2, -1) |
| R4 parity matched Fourier max | 0.0118875305 | 0.00141291583 | 0.0144129804 | — | 0.0099062126 | — | α=9 |
| R4 parity matched XOR bit max | 0.00822449673 | 0.00166638033 | 0.0120770965 | — | 0.00913918735 | — | bit 150 |
| R4 parity matched sign imbalance | 0.00446924787 | 0.00271443552 | 0.00734710387 | — | 0.00382857849 | — | +/−/0 counts 16,256/16,132/0 over 32,388 pairs |
| R4 parity matched zero fraction | 0 | 0 | 0 | — | 0 | — |  |
| R4 k parity 0 Fourier max | 0.0123193634 | 0.0012829311 | 0.0145890947 | — | 0.0116832556 | — | α=20 |
| R4 k parity 0 bit max | 0.00922043011 | 0.000565159535 | 0.0102555453 | — | 0.00850998464 | — | bit 71 |
| R4 k parity 0 mean deviation | 0.000795502975 | 0.000802193862 | 0.00233573783 | — | 0.000442350875 | — | mean=0.499557649, N=32,550 |
| R4 k parity 1 Fourier max | 0.0115994828 | 0.00107613905 | 0.0128009714 | — | 0.0107407504 | — | α=14 |
| R4 k parity 1 bit max | 0.00872718729 | 0.00100917091 | 0.0100339235 | — | 0.00676044382 | — | bit 238 |
| R4 k parity 1 mean deviation | 0.00110399462 | 0.000640872684 | 0.00178124787 | — | 0.000758183391 | — | mean=0.500758183, N=32,986 |
| R4 k Fourier contrast max | 0.0181581624 | 0.00291246894 | 0.0240623918 | — | 0.0134109535 | — | α=4 |
| R4 k bit contrast max | 0.0131067807 | 0.00183052986 | 0.0153975528 | — | 0.0115220822 | — | bit 200 |
| R4 k mean contrast | 0.00114144381 | 0.000709422386 | 0.00229291519 | — | 0.00120053427 | — |  |
| R4 e parity 0 Fourier max | 0.0115290031 | 0.00112702519 | 0.0127632897 | — | 0.0122281195 | — | α=15 |
| R4 e parity 0 bit max | 0.00830261137 | 0.00120838184 | 0.0109840553 | — | 0.00795698925 | — | bit 120 |
| R4 e parity 0 mean deviation | 0.00129674249 | 0.000776877471 | 0.00236915386 | — | 1.90988092e-05 | — | mean=0.500019099, N=32,550 |
| R4 e parity 1 Fourier max | 0.0119758093 | 0.00122554382 | 0.0134549159 | — | 0.00973966703 | — | α=47 |
| R4 e parity 1 bit max | 0.00894697751 | 0.000898502226 | 0.0104545262 | — | 0.00715455042 | — | bit 182 |
| R4 e parity 1 mean deviation | 0.00138835137 | 0.00107441993 | 0.00386593658 | — | 0.00243494937 | — | mean=0.497565051, N=32,986 |
| R4 e Fourier contrast max | 0.0168831933 | 0.00218790921 | 0.0209480884 | — | 0.0146298036 | — | α=50 |
| R4 e bit contrast max | 0.0123120687 | 0.00140003957 | 0.0150001629 | — | 0.0109333523 | — | bit 182 |
| R4 e mean contrast | 0.00147454903 | 0.00130447286 | 0.00326679023 | — | 0.00245404818 | — |  |
| R5 k min ratio | 0.737404813 | 0.0831913501 | 0.842112111 | 0.573147609 | 0.799929833 | — | rows 59,329–59,344, rank=1, 128 blocks |
| R5 (k,e) min ratio | 0.736392655 | 0.0403496983 | 0.796431309 | 0.665737509 | 0.771321841 | — | rows 47,969–47,984, rank=2, 128 blocks |

## F5_deterministic_structured_keys

1,799 rows. R5 used 112 of 112 disjoint 16-row blocks.

| Statistic | Null mean | Null SD | Null q99.9 | Null q0.1† | Observed | Flag | Observed detail |
|---|---:|---:|---:|---:|---:|:---:|---|
| R1 k Fourier max | 0.0536316693 | 0.0077725941 | 0.0672753055 | — | 0.0685495552 | tail | α=28 |
| R1 e Fourier max | 0.0530187075 | 0.00567844963 | 0.0608583404 | — | 0.0611980376 | tail | α=14 |
| R1 s Fourier max | 0.0513922274 | 0.00582764095 | 0.0600927368 | — | 0.057516628 | — | α=63 |
| R2 all pairs Fourier max | 0.00501652284 | 0.000628486408 | 0.00576214347 | — | 0.00477294432 | — | α=11 |
| R2 all pairs XOR bit max | 0.00434703307 | 0.000789503364 | 0.00533871248 | — | 0.00673117009 | tail | bit 27 |
| R2 all pairs sign imbalance | 0.00183261534 | 0.000998338549 | 0.00397497742 | — | 0.00116384102 | — | +/−/0 counts 115,270/115,002/0 over 230,272 pairs |
| R2 all pairs zero fraction | 0 | 0 | 0 | — | 0 | — |  |
| R3 bit-pair max z | 4.43911709 | 0.192878271 | 4.73964341 | — | 4.96195313 | tail | k bit 57, e bit 35 |
| R3 byte Walsh max | 0.115063924 | 0.00754011115 | 0.129454141 | — | 0.118399111 | — | k byte 20, e byte 11, mask 0xa7 |
| R3 joint Fourier max | 0.0501963796 | 0.00671152322 | 0.0617543359 | — | 0.0577722891 | — | (α, β)=(2, 3) |
| R4 parity matched Fourier max | 0.0695539605 | 0.00807423154 | 0.0781439353 | — | 0.0734429555 | — | α=10 |
| R4 parity matched XOR bit max | 0.0518149883 | 0.00763372647 | 0.0678501171 | — | 0.0585480094 | — | bit 243 |
| R4 parity matched sign imbalance | 0.0304449649 | 0.0340988754 | 0.0935456674 | — | 0.0281030445 | — | +/−/0 counts 439/415/0 over 854 pairs |
| R4 parity matched zero fraction | 0 | 0 | 0 | — | 0 | — |  |
| R4 k parity 0 Fourier max | 0.0750998212 | 0.0127708573 | 0.0922300292 | — | 0.0892283282 | — | α=18 |
| R4 k parity 0 bit max | 0.04844098 | 0.00390322754 | 0.0556403118 | — | 0.0556792873 | tail | bit 111 |
| R4 k parity 0 mean deviation | 0.00921843237 | 0.00577055451 | 0.0162836088 | — | 0.013493666 | — | mean=0.513493666, N=898 |
| R4 k parity 1 Fourier max | 0.0807008569 | 0.012290582 | 0.101699408 | — | 0.0734127681 | — | α=58 |
| R4 k parity 1 bit max | 0.0520255272 | 0.00523738406 | 0.0582530522 | — | 0.0571587125 | — | bit 20 |
| R4 k parity 1 mean deviation | 0.00592653482 | 0.00767142901 | 0.0221823625 | — | 0.00208627177 | — | mean=0.502086272, N=901 |
| R4 k Fourier contrast max | 0.10999258 | 0.0148909274 | 0.134048661 | — | 0.111889066 | — | α=47 |
| R4 k bit contrast max | 0.072260715 | 0.0103225594 | 0.0938161323 | — | 0.072793407 | — | bit 73 |
| R4 k mean contrast | 0.0112538471 | 0.00596483495 | 0.0187896977 | — | 0.0114073942 | — |  |
| R4 e parity 0 Fourier max | 0.0729486939 | 0.0122526568 | 0.092030587 | — | 0.0851657767 | — | α=35 |
| R4 e parity 0 bit max | 0.0502505568 | 0.00378513863 | 0.0545579065 | — | 0.0567928731 | tail | bit 179 |
| R4 e parity 0 mean deviation | 0.00626195261 | 0.00441621273 | 0.013997644 | — | 0.00299069982 | — | mean=0.5029907, N=898 |
| R4 e parity 1 Fourier max | 0.0716284161 | 0.007167767 | 0.08196394 | — | 0.080060577 | — | α=14 |
| R4 e parity 1 bit max | 0.0514705882 | 0.00904470246 | 0.0703917869 | — | 0.0649278579 | — | bit 127 |
| R4 e parity 1 mean deviation | 0.00668232147 | 0.00384197019 | 0.0121371318 | — | 0.00594143815 | — | mean=0.505941438, N=901 |
| R4 e Fourier contrast max | 0.100865962 | 0.0082190941 | 0.114964504 | — | 0.122020892 | tail | α=39 |
| R4 e bit contrast max | 0.0746062282 | 0.0104698888 | 0.0927582827 | — | 0.0683946815 | — | bit 250 |
| R4 e mean contrast | 0.0105140352 | 0.00692459067 | 0.0196484491 | — | 0.00295073833 | — |  |
| R5 k min ratio | 0.708058162 | 0.0583907351 | 0.798207668 | 0.641509556 | 0.638187466 | tail | rows 1,729–1,744, rank=1, 112 blocks |
| R5 (k,e) min ratio | 0.706564358 | 0.0843164619 | 0.836938972 | 0.592728653 | 0.69153328 | — | rows 1,201–1,216, rank=2, 112 blocks |

## F6_pad_extension_pairs

6,144 rows. R5 used 128 of 384 disjoint 16-row blocks.

| Statistic | Null mean | Null SD | Null q99.9 | Null q0.1† | Observed | Flag | Observed detail |
|---|---:|---:|---:|---:|---:|:---:|---|
| R1 k Fourier max | 0.0239733642 | 0.00272812912 | 0.0281050726 | — | 0.0338244513 | tail | α=42 |
| R1 e Fourier max | 0.0271279477 | 0.0029959851 | 0.0313074995 | — | 0.050013085 | tail | α=38 |
| R1 s Fourier max | 0.0274023682 | 0.00110441632 | 0.0286922401 | — | 0.0431481065 | tail | α=16 |
| R2 all pairs Fourier max | 0.0079619123 | 0.000877198434 | 0.00933641841 | — | 0.0559878501 | tail | α=43 |
| R2 all pairs XOR bit max | 0.00609466995 | 0.0011221154 | 0.00793373528 | — | 0.0290845788 | tail | bit 182 |
| R2 all pairs sign imbalance | 0.00289784307 | 0.00180703531 | 0.00562935915 | — | 0.00373641304 | — | +/−/0 counts 33,924/33,660/3,072 over 70,656 pairs |
| R2 all pairs zero fraction | 0 | 0 | 0 | — | 0.0434782609 | tail |  |
| R2 F6 matched Fourier max | 0.0367064548 | 0.00245701056 | 0.0400423666 | — | 0.0415388206 | tail | α=28 |
| R2 F6 matched XOR bit max | 0.0264078776 | 0.00225149575 | 0.0309016927 | — | 0.029296875 | — | bit 104 |
| R2 F6 matched sign imbalance | 0.0159505208 | 0.00853123683 | 0.0356842448 | — | 0.029296875 | — | +/−/0 counts 1,581/1,491/0 over 3,072 pairs |
| R2 F6 matched zero fraction | 0 | 0 | 0 | — | 0 | — |  |
| R3 bit-pair max z | 4.42454355 | 0.27253812 | 4.95604665 | — | 5.92890162 | tail | k bit 249, e bit 236 |
| R3 byte Walsh max | 0.0598551432 | 0.00415574413 | 0.0670458984 | — | 0.0934244792 | tail | k byte 8, e byte 19, mask 0xb7 |
| R3 joint Fourier max | 0.0268692883 | 0.00494124956 | 0.0338625495 | — | 0.0348901078 | tail | (α, β)=(3, 3) |
| R4 parity matched Fourier max | 0.0445429874 | 0.00472502342 | 0.0488423641 | — | 0.0627561092 | tail | α=40 |
| R4 parity matched XOR bit max | 0.0297444491 | 0.00374037943 | 0.0345534143 | — | 0.034562212 | tail | bit 229 |
| R4 parity matched sign imbalance | 0.0167574361 | 0.0110704216 | 0.0322521994 | — | 0.0414746544 | tail | +/−/0 counts 1,243/1,144/0 over 2,387 pairs |
| R4 parity matched zero fraction | 0 | 0 | 0 | — | 0 | — |  |
| R4 k parity 0 Fourier max | 0.0379949681 | 0.00394927868 | 0.0437523461 | — | 0.0714360518 | tail | α=60 |
| R4 k parity 0 bit max | 0.0287636184 | 0.0030714484 | 0.0318563882 | — | 0.0401122483 | tail | bit 33 |
| R4 k parity 0 mean deviation | 0.00370487407 | 0.00228839695 | 0.00676241812 | — | 0.00587388722 | — | mean=0.494126113, N=3,029 |
| R4 k parity 1 Fourier max | 0.036821074 | 0.00165291693 | 0.0394105509 | — | 0.0565565881 | tail | α=35 |
| R4 k parity 1 bit max | 0.0285313002 | 0.00188707178 | 0.0306558587 | — | 0.044141252 | tail | bit 10 |
| R4 k parity 1 mean deviation | 0.00365002168 | 0.00236526936 | 0.00760880486 | — | 0.00148256786 | — | mean=0.498517432, N=3,115 |
| R4 k Fourier contrast max | 0.0559227357 | 0.00837966958 | 0.0665906671 | — | 0.121179387 | tail | α=60 |
| R4 k bit contrast max | 0.0379903575 | 0.00696998573 | 0.0515747223 | — | 0.0509982952 | — | bit 140 |
| R4 k mean contrast | 0.00515775947 | 0.00414190058 | 0.0132776244 | — | 0.00439131935 | — |  |
| R4 e parity 0 Fourier max | 0.0377601702 | 0.00369818141 | 0.042273088 | — | 0.0528195863 | tail | α=38 |
| R4 e parity 0 bit max | 0.0259161439 | 0.00276779715 | 0.0298616705 | — | 0.0374711126 | tail | bit 181 |
| R4 e parity 0 mean deviation | 0.00272850282 | 0.00299355756 | 0.0082025861 | — | 0.0016810494 | — | mean=0.498318951, N=3,029 |
| R4 e parity 1 Fourier max | 0.0392941709 | 0.00475726023 | 0.044349516 | — | 0.0547863893 | tail | α=65537 |
| R4 e parity 1 bit max | 0.026565008 | 0.00220919827 | 0.0296882825 | — | 0.0357945425 | tail | bit 185 |
| R4 e parity 1 mean deviation | 0.00439088293 | 0.0033536252 | 0.0101868802 | — | 0.00701617046 | — | mean=0.50701617, N=3,115 |
| R4 e Fourier contrast max | 0.0512299805 | 0.00429083091 | 0.056800242 | — | 0.0736210647 | tail | α=40 |
| R4 e bit contrast max | 0.0384618962 | 0.00550017087 | 0.0500448887 | — | 0.0470457064 | — | bit 251 |
| R4 e mean contrast | 0.0049926096 | 0.00338322771 | 0.0100904459 | — | 0.00869721986 | — |  |
| R5 k min ratio | 0.733914718 | 0.0504260229 | 0.785243749 | 0.631835838 | 1.9713556e-05 | tail | rows 1–16, rank=1, 128 blocks |
| R5 (k,e) min ratio | 0.764376435 | 0.047679826 | 0.822045982 | 0.6866765 | 3.00804993e-10 | tail | rows 1–16, rank=2, 128 blocks |

## Supplemental all-row collision audit

Counts of unordered row pairs with equal k, including pairs in different groups. The controls reproduce the k draws from the primary analysis.

| Statistic | Null mean | Null SD | Null q99.9 | Null q0.1† | Observed | Flag | Observed detail |
|---|---:|---:|---:|---:|---:|:---:|---|
| F1_random tied k pairs | 0 | 0 | 0 | — | 0 | — |  |
| F2_fixed_da_bitflips tied k pairs | 0 | 0 | 0 | — | 1344 | tail |  |
| F3_fixed_dm_counter_aux tied k pairs | 0 | 0 | 0 | — | 0 | — |  |
| F4_fixed_dm_halfzero_aux tied k pairs | 0 | 0 | 0 | — | 0 | — |  |
| F5_deterministic_structured_keys tied k pairs | 0 | 0 | 0 | — | 257 | tail |  |
| F6_pad_extension_pairs tied k pairs | 0 | 0 | 0 | — | 3072 | tail |  |

## F6 supplemental repeat-matched controls

This follow-up assigns fresh independent residues to each of 4,096 distinct observed (k, e, s) triples, then expands them back to the original rows by class membership. The seed words are the published seed, 6 and 1. It checks whether the repeated rows account for the Fourier, dependence and parity excursions. The primary F6 section uses the same independent-row null as the other families.

| Statistic | Null mean | Null SD | Null q99.9 | Null q0.1† | Observed | Flag | Observed detail |
|---|---:|---:|---:|---:|---:|:---:|---|
| R1 k Fourier max | 0.0363700186 | 0.00521609734 | 0.044177078 | — | 0.0338244513 | — | α=42 |
| R1 e Fourier max | 0.0391653687 | 0.00245953915 | 0.0421182388 | — | 0.050013085 | tail | α=38 |
| R1 s Fourier max | 0.0409392695 | 0.00288215117 | 0.0451716689 | — | 0.0431481065 | — | α=16 |
| R2 F6 matched Fourier max | 0.0406590746 | 0.00423651061 | 0.048708934 | — | 0.0415388206 | — | α=28 |
| R2 F6 matched XOR bit max | 0.0268961589 | 0.00250302026 | 0.0309222005 | — | 0.029296875 | — | bit 104 |
| R2 F6 matched sign imbalance | 0.0223795573 | 0.0132464526 | 0.0428867188 | — | 0.029296875 | — | +/−/0 counts 1,581/1,491/0 over 3,072 pairs |
| R2 F6 matched zero fraction | 0 | 0 | 0 | — | 0 | — |  |
| R3 bit-pair max z | 6.22827533 | 0.444486969 | 7.19103483 | — | 5.92890162 | — | k bit 249, e bit 236 |
| R3 byte Walsh max | 0.0856933594 | 0.00542960832 | 0.0934130859 | — | 0.0934244792 | tail | k byte 8, e byte 19, mask 0xb7 |
| R3 joint Fourier max | 0.0345133787 | 0.00462427709 | 0.0415627579 | — | 0.0348901078 | — | (α, β)=(3, 3) |
| R4 parity matched Fourier max | 0.0494652262 | 0.00429055769 | 0.0569184832 | — | 0.0627561092 | tail | α=40 |
| R4 parity matched XOR bit max | 0.030058651 | 0.00295172549 | 0.0345475492 | — | 0.034562212 | tail | bit 229 |
| R4 parity matched sign imbalance | 0.0235651445 | 0.0219631917 | 0.0631361542 | — | 0.0414746544 | — | +/−/0 counts 1,243/1,144/0 over 2,387 pairs |
| R4 parity matched zero fraction | 0 | 0 | 0 | — | 0 | — |  |
| R4 k parity 0 Fourier max | 0.0559506631 | 0.0109166668 | 0.0756272115 | — | 0.0714360518 | — | α=60 |
| R4 k parity 0 bit max | 0.0392456256 | 0.00517487839 | 0.0483380654 | — | 0.0401122483 | — | bit 33 |
| R4 k parity 0 mean deviation | 0.00955493883 | 0.0067203235 | 0.0225821001 | — | 0.00587388722 | — | mean=0.494126113, N=3,029 |
| R4 k parity 1 Fourier max | 0.0531872599 | 0.00464388697 | 0.0591267619 | — | 0.0565565881 | — | α=35 |
| R4 k parity 1 bit max | 0.0408105939 | 0.00560502323 | 0.0530536116 | — | 0.044141252 | — | bit 10 |
| R4 k parity 1 mean deviation | 0.00466058386 | 0.00298970255 | 0.0111750738 | — | 0.00148256786 | — | mean=0.498517432, N=3,115 |
| R4 k Fourier contrast max | 0.0776375455 | 0.00934471956 | 0.0904548317 | — | 0.121179387 | tail | α=60 |
| R4 k bit contrast max | 0.0545394785 | 0.00786858367 | 0.0680924995 | — | 0.0509982952 | — | bit 140 |
| R4 k mean contrast | 0.010574495 | 0.0103345468 | 0.0337082784 | — | 0.00439131935 | — |  |
| R4 e parity 0 Fourier max | 0.0537088081 | 0.00523023119 | 0.0592499756 | — | 0.0528195863 | — | α=38 |
| R4 e parity 0 bit max | 0.0366457577 | 0.00245791902 | 0.0391195114 | — | 0.0374711126 | — | bit 181 |
| R4 e parity 0 mean deviation | 0.00464431974 | 0.00383521165 | 0.011440556 | — | 0.0016810494 | — | mean=0.498318951, N=3,029 |
| R4 e parity 1 Fourier max | 0.0532299394 | 0.00669239099 | 0.0609353416 | — | 0.0547863893 | — | α=65537 |
| R4 e parity 1 bit max | 0.0376805778 | 0.00451542067 | 0.0466712681 | — | 0.0357945425 | — | bit 185 |
| R4 e parity 1 mean deviation | 0.00307462343 | 0.00277153809 | 0.00903155529 | — | 0.00701617046 | — | mean=0.50701617, N=3,115 |
| R4 e Fourier contrast max | 0.077527534 | 0.00405804329 | 0.0835374998 | — | 0.0736210647 | — | α=40 |
| R4 e bit contrast max | 0.0512007125 | 0.0050302347 | 0.0612793439 | — | 0.0470457064 | — | bit 251 |
| R4 e mean contrast | 0.00738121464 | 0.00567630186 | 0.0157038809 | — | 0.00869721986 | — |  |
