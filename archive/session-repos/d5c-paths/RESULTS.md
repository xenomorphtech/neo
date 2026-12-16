# Modular offset results

The XOR control scored higher than the reference at every tested round count. The rotation control scored lower through the tested \(R=20\) runs and higher at \(R=24\). Z3 returned **unsat** for each selected reference path at \(R\le12\). The reference exponents and control comparisons are heuristic. The four infeasibility results are exact for the selected paths.

## Exact run settings and schedule

The schedule anchor was the all-zero input, with bit \(b=0\) toggled in word \(x_7\). The brief left the bit and base unspecified. The same pair, sample seed \(0\), \(2^{14}\) draws per sampled row, and beam width \(2{,}048\) were used for each variant. The XOR control uses \(e\mathbin{\oplus}f\mathbin{\oplus}g\) for the selector. The rotation control assigns \(2\) to the two shifts \(13,22\) in \(S_0\), so its \(S_0\) reduces to a single rotation by \(2\).

| Block | Zero-based round indices | Exact message offset |
|---|---|---|
| One | \(0\) through \(6\) | \(0\) |
| One | \(7\) | \(+1\) |
| One | \(8\) through \(21\) | \(0\) |
| One | \(22\) | \(\mathtt{0x02004000}\) |
| One | \(23\) | \(+1\) |
| One | \(24\) through \(63\) | Nonzero at every index for this anchor |
| Two | \(0\) through \(63\) | \(0\) |

The exact expanded nonzero support for the anchor is \(22\) through \(63\), inclusive. The dependency graph gives the same set of possible affected rounds for an arbitrary base. The schedule adds words modulo \(2^{32}\). Toggling bit \(0\) from base \(x_7=0\) and from base \(x_7=2\), with the other words zero, gives respective round-\(24\) modular offsets \(\mathtt{0x17fb7450}\) and \(\mathtt{0x17ff8050}\), and XOR offsets \(\mathtt{0x181c9cb0}\) and \(\mathtt{0xf8008070}\). These exact offsets show why expanded message values depend on the base.

## Transition table

The exact number of distinct nonzero signed residues is \(63\) because the two signs at bit \(31\) coincide. The reference table covers \(1+8\cdot63+\binom{8}{2}63^2=\mathbf{111{,}637}\) input rows of signed weight at most two, exact. All frequencies are exact in \(87{,}823\) rows. In the other \(23{,}814\) rows one triple is sampled. The run audited both factors.

| Factor | Exact frequency rows | Rows with sampled frequencies, exact number | Occupied bins summed over sampled histograms, sampled |
|---|---:|---:|---:|
| \(L\) | 190 | 11,907 | 102,522,492 |
| \(H\) | 190 | 11,907 | 108,672,932 |

The table is represented by its factors. To query a transition, supply the input offset vector and the two intermediate offsets. An example with a deterministic exact count is the zero state offset, \(\delta w=1,\ \delta t_1=1,\ \delta t_2=0\). Its exact count is \(2^{256}\) and its exact fraction is \(1\).

## Reference paths

Exponents are heuristic and rounded to six decimal places. Digits are exact signed weights along the selected heuristic paths. The slash marks the block boundary. All reference edges in the selected paths have exact local counts.

| \(R\), exact | Heuristic \(-\log_2\) product | Signed weights, block one / block two | Z3 reachability |
|---:|---:|---|---|
| 8 | 207.253360 | 2 / 22322223 | unsat, exact |
| 9 | 215.849485 | 22 / 232222111 | unsat, exact |
| 10 | 291.423214 | 222 / 3222211123 | unsat, exact |
| 12 | 347.359051 | 22232 / 232232221112 | unsat, exact |
| 14 | 430.114008 | 2223222 / 21112223222211 | — |
| 16 | 514.868826 | 222322221 / 1122232222111222 | — |
| 20 | 647.548456 | 2223222211122 / 23222211122232222111 | — |
| 24 | 783.057870 | 22232222111222322 / 232221111111122232222111 | — |

The paths ranked \(2\) through \(4\) at each of the four checked round counts were also unsatisfiable. All twelve additional statuses are exact.

For example, the exact intermediate offsets in the selected \(R=8\) path are listed below. The slash separates block one from block two. Applying the round offset equations to these pairs gives the complete state-offset sequence from zero.

    (1, 0) / (0, 0) (0, 0) (0, 1) (1, -1) (0, 0) (0, 0) (0, 0) (0x200000, 0)

## Controls

The edge columns count exactly how many edges in each selected path have sampled frequencies. All exponent columns are heuristic.

| \(R\), exact | XOR exponent | XOR sampled edges | Rotation exponent | Rotation sampled edges |
|---:|---:|---:|---:|---:|
| 8 | 247.924812 | 3 | 168.849555 | 0 |
| 9 | 290.094737 | 3 | 213.189405 | 0 |
| 10 | 331.094737 | 5 | 241.979207 | 2 |
| 12 | 428.111532 | 5 | 317.061103 | 4 |
| 14 | 498.019549 | 7 | 374.963843 | 0 |
| 16 | 622.774437 | 8 | 434.473618 | 0 |
| 20 | 790.114287 | 12 | 586.648104 | 4 |
| 24 | 969.623357 | 14 | 799.594180 | 5 |

At the smaller exact beam width \(1{,}024\), the rotation-control \(R=24\) frontier emptied at round \(0\) of block two. The reported wider beam recovered a path. With the same \(2^{14}\) draw budget and direct uniform sampling, the XOR-control beam emptied before any requested endpoint. Conditional averaging for that selector recovers sampled scores at every endpoint.

## Visibility comparison

The stipulated sample size \(N=2^{19}\) and cutoff \(2^{-18.4}\) are exact comparison settings. The first crossings below compare heuristic reference exponents with the exact thresholds. For \(R<8\), both lanes consume identical message words and the exact tracked offset is zero.

| Threshold, exact | First \(R\) exceeding it, heuristic |
|---:|---:|
| 18.4 | 8 |
| 32 | 8 |
| 64 | 8 |
| 128 | 8 |

## Reproduce

Full path vectors, intermediate offsets, count labels, and dyadic products are available in the JSON output.

    /home/sdancer/neo/.venv/bin/python run.py audit-table
    /home/sdancer/neo/.venv/bin/python run.py measure
    /home/sdancer/neo/.venv/bin/python run.py measure --json
    /home/sdancer/neo/.venv/bin/python run.py measure --rounds 8 9 10 12 --variants reference --verify-top 4
    /home/sdancer/neo/.venv/bin/python run.py entry 0 0 0 0 0 0 0 0 1 0 --word 1
