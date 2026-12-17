# Prescribed-bit transition-count experiment

The block offset was restricted to exactly one prescribed bit, at (word,bit) (4,24), (5,16), or (10,16), with zero input-state offset. The base block, exact schedule expansion, addition transition rule, selector counts, beam ranking, and signed-output refinement follow the existing code. Each endpoint R=4…40 was searched independently. The minimum over state/local/orientation beams 3/2/4, 12/4/4, and 64/6/16 is a heuristic best-found path score, not a certified optimum.

The exact output score is zero through R=word+1. Before entry (R≤word), all eight output offsets are zero. At entry (R=word+1), only a and e carry the modular offset: `ff000000` for (4,24), and `ffff0000` for the other positions. This follows because the last-round message change adds the same signed difference to a and e; the identical feedforward cancels. A positive single-path score can coexist with this deterministic output, since the XOR paths split by carries.

| Position | First R with heuristic W>20 | First R with heuristic W>128 |
|---|---:|---:|
| (4, 24) | 6 | 8 |
| (5, 16) | 7 | 9 |
| (10, 16) | 12 | 14 |

The complete per-round score table and the selected output vectors at R=word+2 and R=word+3 are in `RESULTS.md`; selected paths and integer counts are retained in `floor-data.json`.

The exact compression was sampled on 2^22 uniform states per R at (4,24), reusing the same states at R=5,6,7. All empirical probabilities below are sampled estimates; the path column is heuristic.

| R | Path W (heuristic) | Largest sampled atom | Sampled Σ p̂² |
|---:|---:|---:|---:|
| 5 | 5 | 1 | 1 |
| 6 | 32 | 0.00215387344 | 0.000431935849 |
| 7 | 84 | 2.38418579e-07 | 2.38418579e-07 |

At R=5 the population atom and pair fraction are both exactly 1, despite the positive heuristic path score. At R=6 the sampled top fraction has score 8.858850802, versus heuristic path W=32; the sampled top-2¹⁶ mass is 0.680727243. At R=7, 4,194,304 distinct offsets were observed among 4,194,304 states. The complete top-k masses for k=1,2,4,…,2¹⁶ are in `RESULTS.md`.

The empirical pair statistic includes self-pairs and a 1/N contribution; the distinct-index statistic removes it. At R=7 its sampled value is 0. An absence of observed collisions leaves smaller population probabilities unresolved. Empirical top-k ranking also introduces selection bias. Shared dependencies and accumulation of paths affect the output law; the heuristic path scores do not establish probability bounds for the exact compression.

Reproduce with `/home/sdancer/neo/.venv/bin/python floor.py`. The run uses one CPU, deterministic search ordering, and a fixed PCG64 seed. Every selected path's addition and selector costs are rechecked, and scalar compression checks validate representative array evaluations. No exactness claim is made beyond the deterministic output cases.
