# Degree and integral results

Widths, round counts, bit indices, and counts are **exact**. Values in degree-bound columns are **certified bounds**. Measured degrees and XORs are **exact** on the enumerated domains. Word order is `a b c d e f g h`, with least-significant bit first.

## Width 32 saturation

The first round count at which every coarse bound is **at least 255** is R = 8. No coarse row in the tested range has every bound equal to 255. The bit-level model first gives exactly 255 as the certified bound on every coordinate at R = 8 and keeps that bound through R = 10.

| R | Bit-level bound range | Coordinates improved over coarse | Bounds equal to 255 | Bounds equal to 256 | Certified whole-output cube dimension |
| --- | --- | --- | --- | --- | --- |
| 1 | 0–32 | 90 | 0 | 0 | 33 |
| 2 | 1–64 | 186 | 0 | 0 | 65 |
| 3 | 56–96 | 147 | 0 | 0 | 97 |
| 4 | 118–128 | 83 | 0 | 0 | 129 |
| 5 | 157–160 | 40 | 0 | 0 | 161 |
| 6 | 191–192 | 19 | 0 | 0 | 193 |
| 7 | 224 | 0 | 0 | 0 | 225 |
| 8 | 255 | 248 | 256 | 0 | 256 |
| 9 | 255 | 248 | 256 | 0 | 256 |
| 10 | 255 | 248 | 256 | 0 | 256 |
| 11 | 255–256 | 68 | 76 | 180 | — |
| 12 | 255–256 | 64 | 72 | 184 | — |
| 13 | 255–256 | 56 | 64 | 192 | — |
| 14 | 255–256 | 48 | 56 | 200 | — |
| 15 | 255–256 | 0 | 8 | 248 | — |
| 16 | 255–256 | 0 | 8 | 248 | — |

Every primary SAT query needed to resolve the trail bound completed within the conflict budget. A second SAT engine ruled out weight-256 trails for all coordinates together at each of R = 8, 9, and 10. Every coordinate at those round counts has a weight-255 trail. The latter is an exact SAT feasibility result. The earlier full-width cube-tester floor is user-supplied and unverified here. No certified bound below 255 was found for R = 8 through 16.

## Width 32 coarse bounds by coordinate

Each entry applies to every bit of its word unless written as `255 / 256`, which gives 255 for bit 0 and 256 for bits 1–31.

| R | a | b | c | d | e | f | g | h |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 32 | 32 | 0 | 0 | 32 | 32 | 0 | 0 |
| 2 | 64 | 64 | 64 | 32 | 64 | 64 | 64 | 32 |
| 3 | 96 | 96 | 96 | 96 | 96 | 96 | 96 | 96 |
| 4 | 128 | 128 | 128 | 128 | 128 | 128 | 128 | 128 |
| 5 | 160 | 160 | 160 | 160 | 160 | 160 | 160 | 160 |
| 6 | 192 | 192 | 192 | 192 | 192 | 192 | 192 | 192 |
| 7 | 224 | 224 | 224 | 224 | 224 | 224 | 224 | 224 |
| 8 | 255 / 256 | 255 / 256 | 255 / 256 | 255 / 256 | 255 / 256 | 255 / 256 | 255 / 256 | 255 / 256 |
| 9 | 255 / 256 | 255 / 256 | 255 / 256 | 255 / 256 | 255 / 256 | 255 / 256 | 255 / 256 | 255 / 256 |
| 10 | 255 / 256 | 255 / 256 | 255 / 256 | 255 / 256 | 255 / 256 | 255 / 256 | 255 / 256 | 255 / 256 |
| 11 | 255 / 256 | 255 / 256 | 255 / 256 | 255 / 256 | 255 / 256 | 255 / 256 | 255 / 256 | 255 / 256 |
| 12 | 255 / 256 | 255 / 256 | 255 / 256 | 255 / 256 | 255 / 256 | 255 / 256 | 255 / 256 | 255 / 256 |
| 13 | 255 / 256 | 255 / 256 | 255 / 256 | 255 / 256 | 255 / 256 | 255 / 256 | 255 / 256 | 255 / 256 |
| 14 | 255 / 256 | 255 / 256 | 255 / 256 | 255 / 256 | 255 / 256 | 255 / 256 | 255 / 256 | 255 / 256 |
| 15 | 255 / 256 | 255 / 256 | 255 / 256 | 255 / 256 | 255 / 256 | 255 / 256 | 255 / 256 | 255 / 256 |
| 16 | 255 / 256 | 255 / 256 | 255 / 256 | 255 / 256 | 255 / 256 | 255 / 256 | 255 / 256 | 255 / 256 |

## Width 32 bit-level bounds by coordinate

The four groups in each row contain the certified bounds for bits 0–7, 8–15, 16–23, and 24–31 in order. The bit-level model gives the same certified bound on every coordinate at R = 7 (224) and R = 8 (255).

### R = 1

```text
a   25  26  27  28  29  30  31  31 |  32  32  32  32  32  32  32  32 |  32  32  32  32  32  32  32  32 |  32  32  32  32  32  32  32  32
b    1   1   2   3   4   5   6   7 |   8   9  10  11  12  13  14  15 |  16  17  18  19  20  21  22  23 |  24  25  26  27  28  29  30  31
c    0   0   0   0   0   0   0   0 |   0   0   0   0   0   0   0   0 |   0   0   0   0   0   0   0   0 |   0   0   0   0   0   0   0   0
d    0   0   0   0   0   0   0   0 |   0   0   0   0   0   0   0   0 |   0   0   0   0   0   0   0   0 |   0   0   0   0   0   0   0   0
e   25  26  27  28  29  30  31  31 |  31  31  31  31  31  31  31  31 |  31  31  32  32  32  32  32  32 |  32  32  32  32  32  32  32  32
f    1   1   2   3   4   5   6   7 |   8   9  10  11  12  13  14  15 |  16  17  18  19  20  21  22  23 |  24  25  26  27  28  29  30  31
g    0   0   0   0   0   0   0   0 |   0   0   0   0   0   0   0   0 |   0   0   0   0   0   0   0   0 |   0   0   0   0   0   0   0   0
h    0   0   0   0   0   0   0   0 |   0   0   0   0   0   0   0   0 |   0   0   0   0   0   0   0   0 |   0   0   0   0   0   0   0   0
```

### R = 2

```text
a   64  64  64  64  64  64  64  64 |  64  64  64  64  64  64  64  64 |  64  64  64  64  64  64  64  64 |  64  64  64  64  64  64  64  64
b   56  57  58  59  60  61  62  63 |  64  64  64  64  64  64  64  64 |  64  64  64  64  64  64  64  64 |  64  64  64  64  64  64  64  64
c   25  26  27  29  31  33  35  37 |  38  40  41  42  43  44  45  46 |  47  48  49  50  51  52  53  54 |  55  56  57  58  59  60  61  62
d    1   1   2   3   4   5   6   7 |   8   9  10  11  12  13  14  15 |  16  17  18  19  20  21  22  23 |  24  25  26  27  28  29  30  31
e   63  63  63  63  63  63  63  63 |  63  63  63  63  63  63  63  63 |  63  63  64  64  64  64  64  64 |  64  64  64  64  64  64  64  64
f   56  57  58  59  60  61  62  63 |  63  63  63  63  63  63  63  63 |  63  63  63  63  63  63  63  63 |  63  63  63  63  63  63  63  63
g   25  26  27  29  31  33  35  37 |  38  39  40  41  42  43  44  45 |  46  47  48  49  50  51  52  54 |  55  56  57  58  59  60  61  62
h    1   1   2   3   4   5   6   7 |   8   9  10  11  12  13  14  15 |  16  17  18  19  20  21  22  23 |  24  25  26  27  28  29  30  31
```

### R = 3

```text
a   96  96  96  96  96  96  96  96 |  96  96  96  96  96  96  96  96 |  96  96  96  96  96  96  96  96 |  96  96  96  96  96  96  96  96
b   96  96  96  96  96  96  96  96 |  96  96  96  96  96  96  96  96 |  96  96  96  96  96  96  96  96 |  96  96  96  96  96  96  96  96
c   87  89  90  91  92  93  94  95 |  95  95  95  96  96  96  96  96 |  96  96  96  96  96  96  96  96 |  96  96  96  96  96  96  96  96
d   56  57  59  61  63  65  67  69 |  70  72  73  74  75  76  77  78 |  79  80  81  82  83  84  85  86 |  87  88  89  90  91  92  93  94
e   95  95  95  95  95  95  95  95 |  96  96  96  96  96  96  96  96 |  96  96  96  96  96  96  96  96 |  96  96  96  96  96  96  96  96
f   94  94  94  94  94  94  94  95 |  95  95  95  95  95  95  95  95 |  95  95  95  95  95  95  95  95 |  95  95  95  95  95  95  95  95
g   87  88  89  90  91  92  93  94 |  94  94  94  94  94  94  94  94 |  94  94  94  94  94  94  94  94 |  94  94  94  94  94  94  94  94
h   56  57  59  61  63  65  67  69 |  70  71  72  73  74  75  76  77 |  78  79  80  81  82  83  84  85 |  86  87  88  89  90  91  92  93
```

### R = 4

```text
a  128 128 128 128 128 128 128 128 | 128 128 128 128 128 128 128 128 | 128 128 128 128 128 128 128 128 | 128 128 128 128 128 128 128 128
b  128 128 128 128 128 128 128 128 | 128 128 128 128 128 128 128 128 | 128 128 128 128 128 128 128 128 | 128 128 128 128 128 128 128 128
c  128 128 128 128 128 128 128 128 | 128 128 128 128 128 128 128 128 | 128 128 128 128 128 128 128 128 | 128 128 128 128 128 128 128 128
d  118 121 122 123 124 125 126 127 | 127 127 127 128 128 128 128 128 | 128 128 128 128 128 128 128 128 | 128 128 128 128 128 128 128 128
e  128 128 128 128 128 128 128 128 | 128 128 128 128 128 128 128 128 | 128 128 128 128 128 128 128 128 | 128 128 128 128 128 128 128 128
f  127 127 127 127 127 127 127 127 | 128 128 128 128 128 128 128 128 | 128 128 128 128 128 128 128 128 | 128 128 128 128 128 128 128 128
g  125 125 125 125 125 125 125 126 | 126 126 127 127 127 127 127 127 | 127 127 127 127 127 127 127 127 | 127 127 127 127 127 127 127 127
h  118 119 120 121 122 123 124 125 | 125 125 125 125 125 125 125 125 | 125 125 125 125 125 125 125 125 | 125 125 125 125 125 125 125 125
```

### R = 5

```text
a  160 160 160 160 160 160 160 160 | 160 160 160 160 160 160 160 160 | 160 160 160 160 160 160 160 160 | 160 160 160 160 160 160 160 160
b  160 160 160 160 160 160 160 160 | 160 160 160 160 160 160 160 160 | 160 160 160 160 160 160 160 160 | 160 160 160 160 160 160 160 160
c  160 160 160 160 160 160 160 160 | 160 160 160 160 160 160 160 160 | 160 160 160 160 160 160 160 160 | 160 160 160 160 160 160 160 160
d  160 160 160 160 160 160 160 160 | 160 160 160 160 160 160 160 160 | 160 160 160 160 160 160 160 160 | 160 160 160 160 160 160 160 160
e  160 160 160 160 160 160 160 160 | 160 160 160 160 160 160 160 160 | 160 160 160 160 160 160 160 160 | 160 160 160 160 160 160 160 160
f  160 160 160 160 160 160 160 160 | 160 160 160 160 160 160 160 160 | 160 160 160 160 160 160 160 160 | 160 160 160 160 160 160 160 160
g  159 159 159 159 159 159 159 159 | 160 160 160 160 160 160 160 160 | 160 160 160 160 160 160 160 160 | 160 160 160 160 160 160 160 160
h  157 157 157 157 157 157 157 158 | 158 158 159 159 159 159 159 159 | 159 159 159 159 159 159 159 159 | 159 159 159 159 159 159 159 159
```

### R = 6

```text
a  192 192 192 192 192 192 192 192 | 192 192 192 192 192 192 192 192 | 192 192 192 192 192 192 192 192 | 192 192 192 192 192 192 192 192
b  192 192 192 192 192 192 192 192 | 192 192 192 192 192 192 192 192 | 192 192 192 192 192 192 192 192 | 192 192 192 192 192 192 192 192
c  192 192 192 192 192 192 192 192 | 192 192 192 192 192 192 192 192 | 192 192 192 192 192 192 192 192 | 192 192 192 192 192 192 192 192
d  192 192 192 192 192 192 192 192 | 192 192 192 192 192 192 192 192 | 192 192 192 192 192 192 192 192 | 192 192 192 192 192 192 192 192
e  192 192 192 192 192 192 192 192 | 192 192 192 192 192 192 192 192 | 192 192 192 192 192 192 192 192 | 192 192 192 192 192 192 192 192
f  192 192 192 192 192 192 192 192 | 192 192 192 192 192 192 192 192 | 192 192 192 192 192 192 192 192 | 192 192 192 192 192 192 192 192
g  192 192 192 192 192 192 192 192 | 192 192 192 192 192 192 192 192 | 192 192 192 192 192 192 192 192 | 192 192 192 192 192 192 192 192
h  191 191 191 191 191 191 191 191 | 191 191 191 191 191 191 191 191 | 191 191 191 192 192 192 192 192 | 192 192 192 192 192 192 192 192
```

### Extension at R = 9 through 16

Every coordinate has bound 255 at R = 9 and 10. For each subsequent row, a set bit in the hexadecimal word mask denotes a certified bound of 255, and every other bit has bound 256. Mask bit 0 denotes output bit 0.

| R | a | b | c | d | e | f | g | h |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 11 | `000001ff` | `000001ff` | `000001ff` | `000001ff` | `000003ff` | `000003ff` | `000003ff` | `000003ff` |
| 12 | `000001ff` | `000001ff` | `000001ff` | `000001ff` | `000001ff` | `000001ff` | `000001ff` | `000001ff` |
| 13 | `000000ff` | `000000ff` | `000000ff` | `000000ff` | `000000ff` | `000000ff` | `000000ff` | `000000ff` |
| 14 | `0000007f` | `0000007f` | `0000007f` | `0000007f` | `0000007f` | `0000007f` | `0000007f` | `0000007f` |
| 15 | `00000001` | `00000001` | `00000001` | `00000001` | `00000001` | `00000001` | `00000001` | `00000001` |
| 16 | `00000001` | `00000001` | `00000001` | `00000001` | `00000001` | `00000001` | `00000001` | `00000001` |

## Primitive validation at width 4

Each coordinate degree in the first table is both an exact Möbius result and the certified trail bound. The second table contains exact enumeration counts. ANF support was contained in the predicted trail support in every product checked.

| Primitive | Exact degree and certified bound, bits 0–3 |
| --- | --- |
| Addition sum | 1 2 3 4 |
| Addition carry-out | 2 3 4 5 |
| Choose | 2 2 2 2 |
| Majority | 2 2 2 2 |
| XOR | 1 1 1 1 |
| Upper Σ | 1 1 1 1 |
| Lower Σ | 1 1 1 1 |
| First schedule σ | 1 1 1 1 |
| Second schedule σ | 1 1 1 1 |

| Check | Exact input rows per case | Exact product checks |
| --- | --- | --- |
| Addition, all sum and carry products | 256 | 256 |
| Addition with each constant offset | 16 per offset × 16 offsets | 4096 |
| Packed operands and chained sum | 65536 | 257 |
| Mixed choose, majority, and XOR products | 4096 | 4096 |
| Linear layers | 16 per layer × 4 layers | 64 |

The adder CNF agreed with explicit trail enumeration on all 1,024 checked coordinate/input-mask pairs. The circuit also passed 128 exact point comparisons across the three widths, of which 72 compared the width-32 scalar output with the executable reference.

## Width 3 toy maps

Each row uses the full 16,777,216-row truth table. All 72 coordinate comparisons satisfy both certified bounds.

Each entry is `exact degree / coarse bound / bit-level bound`, with each tuple ordered from bit 0 upward.

| R | Exact rows | a | b | c | d | e | f | g | h |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 16,777,216 | 0,2,3 / 3,3,3 / 2,3,3 | 1,1,2 / 2,2,2 / 1,1,2 | 0,0,0 / 0,0,0 / 0,0,0 | 0,0,0 / 0,0,0 / 0,0,0 | 2,2,3 / 3,3,3 / 2,2,3 | 1,1,1 / 2,2,3 / 1,1,2 | 0,0,0 / 0,0,0 / 0,0,0 | 0,0,0 / 0,0,0 / 0,0,0 |
| 2 | 16,777,216 | 6,5,6 / 6,6,6 / 6,6,6 | 4,5,6 / 6,6,6 / 4,5,6 | 2,3,4 / 6,6,6 / 2,3,4 | 1,1,2 / 2,2,2 / 1,1,2 | 5,5,6 / 6,6,6 / 5,5,6 | 4,4,5 / 6,6,6 / 4,4,5 | 2,3,4 / 6,6,6 / 2,3,4 | 1,1,2 / 3,3,3 / 1,1,2 |
| 3 | 16,777,216 | 9,9,9 / 9,9,9 / 9,9,9 | 8,8,8 / 9,9,9 / 8,9,9 | 6,8,8 / 9,9,9 / 6,8,8 | 4,5,6 / 9,9,9 / 4,5,6 | 8,9,9 / 9,9,9 / 8,9,9 | 7,8,8 / 9,9,9 / 7,8,8 | 6,6,7 / 9,9,9 / 6,6,7 | 4,5,6 / 9,9,9 / 4,5,6 |

## Width 4 toy maps

Only the first R input words enter the map. The exact table enumerates all assignments to those words. All 128 coordinate comparisons satisfy both certified bounds.

Each entry is `exact degree / coarse bound / bit-level bound`, with each tuple ordered from bit 0 upward.

| R | Exact rows | a | b | c | d | e | f | g | h |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 16 | 3,2,3,3 / 4,4,4,4 / 3,3,3,4 | 1,1,1,1 / 4,4,4,4 / 1,1,2,3 | 0,0,0,0 / 0,0,0,0 / 0,0,0,0 | 0,0,0,0 / 0,0,0,0 / 0,0,0,0 | 3,3,3,3 / 4,4,4,4 / 3,3,3,4 | 1,1,1,1 / 3,3,4,4 / 1,1,2,3 | 0,0,0,0 / 0,0,0,0 / 0,0,0,0 | 0,0,0,0 / 0,0,0,0 / 0,0,0,0 |
| 2 | 256 | 7,8,7,7 / 8,8,8,8 / 7,8,8,8 | 6,6,7,7 / 8,8,8,8 / 6,6,7,7 | 3,4,5,6 / 8,8,8,8 / 3,4,5,6 | 1,1,1,1 / 4,4,4,4 / 1,1,2,3 | 7,7,7,7 / 8,8,8,8 / 7,7,7,8 | 6,5,6,7 / 8,8,8,8 / 6,6,7,7 | 3,4,5,6 / 8,8,8,8 / 3,4,5,6 | 1,1,2,3 / 4,4,4,4 / 1,1,2,3 |
| 3 | 4,096 | 11,11,11,12 / 12,12,12,12 / 11,12,12,12 | 10,10,11,12 / 12,12,12,12 / 10,11,12,12 | 9,9,10,11 / 12,12,12,12 / 9,10,10,11 | 6,7,8,9 / 12,12,12,12 / 6,7,8,9 | 11,11,11,12 / 12,12,12,12 / 11,11,11,12 | 10,10,11,11 / 12,12,12,12 / 10,10,11,11 | 9,9,9,10 / 12,12,12,12 / 9,9,10,10 | 6,7,8,9 / 12,12,12,12 / 6,7,8,9 |
| 4 | 65,536 | 16,16,15,15 / 16,16,16,16 / 16,16,16,16 | 14,15,16,15 / 16,16,16,16 / 15,16,16,16 | 13,14,15,16 / 16,16,16,16 / 14,15,15,16 | 12,13,13,15 / 16,16,16,16 / 12,13,14,15 | 15,16,15,15 / 16,16,16,16 / 15,16,16,16 | 14,15,15,15 / 16,16,16,16 / 14,15,15,15 | 13,13,14,14 / 16,16,16,16 / 14,14,14,14 | 12,12,12,13 / 16,16,16,16 / 12,12,13,14 |

## Cube XORs

The following exact finite tests use 16 pseudorandom assignments of the fixed bits per row (reproducible seed 340). The axis list is the stated interval of bits in input word 0. The certificate covers every choice of the fixed bits at the predicted round.

| Width | Coordinate | Certified bound | Cube dimension | Axes in word 0 | Predicted R and nonzero count | Next R and nonzero count |
| --- | --- | --- | --- | --- | --- | --- |
| 32 | `b[2]` | 2 | 3 | 0–2 | 1, 0/16 | 2, 5/16 |
| 32 | `d[15]` | 15 | 16 | 0–15 | 2, 0/16 | 3, 9/16 |

One exact witness base per row, in input-word order and hexadecimal. The listed axis bits are overwritten when enumerating each cube. Direct enumeration with `arx.F` reproduced the zero and nonzero XORs for both witnesses.

```text
b[2]   fa10dab8 8c2f6a55 4133b706 4cf21346 27a4470b 8feb8a5b f87ab9f2 748e38a9
d[15]   6dfa320f de1c5745 0a99609e 1714d868 74ed8f18 36771b63 1e3fbf56 a6422231
```

At width 3 the 24-dimensional cube is the entire domain. The following XORs are exact, in output-word order. The first nonzero full-domain XOR in this interval occurs at R = 13. A separate full Möbius transform at each of R = 8, 9, and 10 gave exact degree 23 on every width-3 output coordinate.

| Width | R | Dimension | Exact word XORs |
| --- | --- | --- | --- |
| 3 | 8 | 24 | `0 0 0 0 0 0 0 0` |
| 3 | 9 | 24 | `0 0 0 0 0 0 0 0` |
| 3 | 10 | 24 | `0 0 0 0 0 0 0 0` |
| 3 | 11 | 24 | `0 0 0 0 0 0 0 0` |
| 3 | 12 | 24 | `0 0 0 0 0 0 0 0` |
| 3 | 13 | 24 | `0 0 0 0 0 0 0 4` |
| 3 | 16 | 24 | `4 0 0 4 6 6 0 4` |

At full width the 256-dimensional zero-sum at R = 8 through 10 is certified by the degree bound. The empirical tests above cover complete smaller cubes.
