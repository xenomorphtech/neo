# Algebraic degree of the fixed-layout ARX map

At width 32 the bit-level model certifies degree **at most 255 for every output bit at R = 8, 9, and 10**. The independent top-degree check reproduced all three bounds. No coordinate at R = 8 through 16 received a certified bound below 255. The word-level model first reaches the 255 threshold on every coordinate at R = 8, with bounds of 255 on the eight least-significant coordinates and 256 on the others. [RESULTS.md](RESULTS.md) has the coordinate tables.

Widths, round counts, bit positions, dimensions, and enumeration counts are exact throughout. Exact degrees come from Möbius transforms. All reported model degrees are certified upper bounds. The earlier cube-tester floor is a user-supplied comparison whose witnesses were unavailable in this run.

## Circuit and degree rules

The implementation follows the executable `F` in `arx.py`. It uses an addition feedforward in **both** compressions, including the one with the fixed initial state. For the toy widths it truncates each constant, reduces rotation distances modulo the width, and keeps the original logical shift distances. Additions form a binary chain with word truncation, which preserves the modular sum. Bit positions within each output word run from least to most significant.

Write arithmetic in Boolean polynomials over GF(2). A binary addition uses the exact one-bit identities

\[
s_j=x_j+y_j+c_j,\qquad c_0=0,\qquad
c_{j+1}=x_jy_j+x_jc_j+y_jc_j.
\]

Choose is \(g+ef+eg\), majority is \(ab+ac+bc\), and rotations, shifts, and XOR layers are linear. The word-level envelope keeps a maximum coordinate degree per operand word and a set of possibly involved input words. A sum of polynomials takes the maximum of the operand bounds and a product takes their sum, capped by support. For addition these rules give a carry bound at each position and retain the per-bit bounds on the word produced. A known constant word supplies its literal bits to the carry recurrence. A coordinate with no input support has degree zero by convention, including the zero function.

The bit-level model stores local ANFs and uses \(u^2=u\) for every Boolean wire. Start from a demanded output wire and process demanded gates in reverse topological order. For each gate, select one of its local ANF terms and demand every wire in that term. A shared wire is demanded by the OR of all requests. This union implements the squarefree product, including when requests come through separate fanout branches. XOR contributes a choice of a term and a carry can demand the two wires of a majority term. A surviving input ANF monomial must occur along at least one such trail. Multiple trails to the same monomial may cancel, so the maximum possible trail weight is an upper bound on degree.

In the SAT encoding, an active gate chooses exactly one term, an active term demands its factors, and each active wire has a demand from a chosen term or the output. The cardinality constraint counts distinct demanded input bits. UNSAT for a threshold of \(k\) proves degree at most \(k-1\). SAT certifies only the existence of a trail. Before SAT, a separate envelope propagates bit supports and degree bounds both globally and within each input word. Any unresolved query keeps its last certified upper bound. An independent SAT engine checked the top-degree question with one selectable output and every relevant input demanded.

## A separate parity bound for least-significant bits

For R = 8 through 16 the first compression is a permutation of the input words. To see this, let \(a_t,e_t\) be the state words after \(t\) rounds. In the first eight rounds, \(a_{t+1}\) is the new input word plus a function of earlier words, so the sequence \(a_1,\ldots,a_8\) is in bijection with the input. The state after eight rounds contains \(a_8,\ldots,a_5\) and \(e_8,\ldots,e_5\). With all operations modulo the word modulus, the recurrence

\[
a_{t-3}=e_{t+1}-a_{t+1}+t_2(a_t,a_{t-1},a_{t-2})
\]

recovers \(a_4,\ldots,a_1\) in descending order. Each remaining round through R = 16 uses a fixed message word. A fixed-word round is reversible. Its shifted words reveal old \(a,b,c,e,f,g\). The new \(a\) and the reconstructed \(t_2\) give \(t_1\), and then the new \(e\) gives old \(d\) and the expression for \(t_1\) gives old \(h\). The first feedforward is a fixed translation. The second round core is also a permutation because its message block is fixed. Each final least-significant bit is therefore the XOR of two balanced permutation coordinates. Each coordinate has an even number of ones, so the full-degree coefficient of the XOR vanishes. Both tables include this certified cap.

## Validation and the earlier floor

For two width-4 operands there are exactly \(2^8\) pairs. The primitive checks exhaust these pairs and all \(2^{16}\) pairs of packed operands, with two width-4 words in each packed operand. They compare Möbius-derived ANF support against the predicted trails for products of outputs, including sums and carries from the same chain. They also cover all fixed addition offsets and the choose, majority, XOR, and rotation/shift rules. The SAT encoding was checked against direct trail enumeration on the width-4 adder.

The width-3 comparison transforms **all \(2^{24}\) rows** for each of R = 1 through 3 and checks every coordinate against both models. The width-4 R = 1 through 4 checks additionally transform the full table on the active inputs. At those round counts only the first R input words can enter the circuit, so fixing the remaining words preserves the exact ANF degree.

For a uniform random Boolean truth table on 256 input bits, degree 256 has exact probability \(1/2\). Its top ANF coefficient is the XOR over the full domain. Conditional on that coefficient being zero, the probability of degree 255 is exactly \(1-2^{-256}\). A nonzero 255-dimensional cube XOR from the earlier phase would give degree at least 255 for its coordinate. Combined with the certified upper bound at R = 8 through 10, such a witness would give exact degree 255 for that coordinate. A full-domain nonzero XOR at those rounds would contradict the certification. The comparison uses the supplied account of the earlier full-width floor.

## Integral consequence

If a coordinate has certified degree bound \(d\), substitute the affine parametrization of any cube of dimension \(m\). The resulting polynomial still has degree at most \(d\). The XOR over the cube is the coefficient of the product of all \(m\) parameters. It is zero for every \(m\ge d+1\) within the domain dimension, regardless of the fixed bits. Equivalently, each coordinate's integer sum is even. The theorem applies to each round count with the certified bound at that round count.

At full width, a 3-dimensional cube test for \(b[2]\) and a 16-dimensional cube test for \(d[15]\) each gave zero at the predicted round and a nonzero result on some of the same cubes one round later. For R = 8 through 10 the certified dimension for the whole output is 256. Direct empirical enumeration there would require \(2^{256}\) evaluations, so the full-width result is a proof only. At width 3 the full 24-dimensional cube was enumerated. Its XOR was zero at R = 8 through 12, and nonzero at R = 13 and 16. Exact cube totals and reproducible witnesses are in [RESULTS.md](RESULTS.md).

## Reproduction

Run from the repository root. The truth comparison uses the requested interpreter and the installed SAT library. The SAT conflict limit shown is the exact per-query setting for the full-width bit table.

```sh
python=/home/sdancer/neo/.venv/bin/python
"$python" -B run.py validate
"$python" -B run.py verify-toys
"$python" -B run.py coarse --rounds {1..16}
"$python" -B run.py bits --rounds {1..16} --conflicts 160000
"$python" -B run.py check-top --rounds {8..16}
"$python" -B run.py truth --width 3 --rounds 8 9 10 11 12 13 16
"$python" -B run.py integrals
```
