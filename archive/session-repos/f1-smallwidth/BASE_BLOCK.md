# Base-block dependence

All total variation distances are exact, obtained from the stored u=4 histograms by a proved state bijection. The bijection was also checked pointwise on 4096 states per scaling and bit. Blocks are default (0), zero except unchanged word j (1), and seeded random (2); their complete words are in the JSON. At u=4, blocks 0 and 1 coincide because the padding length truncates to zero.

| scaling | b | q for blocks 0,1,2 | TV(0,1) exact | TV(0,2) exact | TV(1,2) exact |
|---|---:|---|---:|---:|---:|
| floor | 0 | [1, 1, 15] | 0 | 1 | 1 |
| floor | 1 | [2, 2, 2] | 0 | 0 | 0 |
| floor | 2 | [4, 4, 12] | 0 | 1 | 1 |
| floor | 3 | [8, 8, 8] | 0 | 0 | 0 |
| round | 0 | [1, 1, 15] | 0 | 1 | 1 |
| round | 1 | [2, 2, 2] | 0 | 0 | 0 |
| round | 2 | [4, 4, 12] | 0 | 1 | 1 |
| round | 3 | [8, 8, 8] | 0 | 0 | 0 |

For three active rounds, changing later base words only translates a uniform entering h or cancels in the final subtraction. A changed injection-word bit can reverse q, reflecting the distribution. For a non-top bit the unchanged shifted copies of -q at output words c and g make the reflected support disjoint, giving TV=1; the top-bit shift equals its own negative and gives TV=0.
