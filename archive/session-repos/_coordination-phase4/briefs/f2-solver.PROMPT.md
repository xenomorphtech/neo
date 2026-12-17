# Measurement task: k-sum and off-set solvers over Z/pZ with a target known up to a bounded set

You are a numerical-software engineer benchmarking combinatorial solvers on planted instances. Work
only inside this git repository; read only files in it: `ksum.py` (a bounded-memory Wagner tree with
exhaustive two/four-list references; its docstrings and conventions are authoritative). Web search is
allowed; phrase queries as pure mathematics or problem/author names (e.g. "k-sum problem Wagner 2002",
"ROS problem Benhamouda Lepoint Loss Orrù Raykova 2021 lattice", "LLL sympy DomainMatrix"), never
with application, product or protocol names. Interpreter: `/home/sdancer/neo/.venv/bin/python` (numpy,
scipy; `sympy.polys.matrices.DomainMatrix` has `.lll()`). Commit as you go.
Deliverables: `ros.py`, `bounded.py`, `bench.py`, `results/*.json`, `RESULTS.md`. Budget: 75 minutes,
up to 6 CPUs.

## Problems (p prime, toy size p ≈ 2^57; find the largest 57-bit prime and record it)
**Off-set (ROS) problem.** Given `n` lists `L_1..L_n ⊆ Z/pZ` (size `2^ℓ`) and a symmetric matrix
`H ∈ (Z/pZ)^{n×n}`: find `z ∈ {0,±1}^n \ {0}` and `f_i ∈ L_i` with
`Σ_i z_i f_i + Σ_{i<j} z_i z_j H_ij ≡ 0 (mod p)`.
**Bounded-target variant.** The right-hand side is `T + E` with `T` known and `E` unknown,
`|E| < 2^s` (signed representative).

## Tasks
1. **Planted oracle.** `ros.py`: generate instances with a planted solution (choose `z`, `f_i`, then
   fix one free entry of `H` so the equation holds), with a verifier. Every solver must report its
   success rate on planted instances before any benchmark is trusted (≥ 19/20 on the smallest size).
2. **Wagner tree** (`ksum.py`): `k = 4, 8, 16` lists at `p ≈ 2^57`; minimum list size for ≥ 50 %
   success (10 trials each); compare with the asymptotic formula `2^(log₂ p /(1+log₂ k))` and report
   the constant factor. Then the off-set form with `n` lists and the matrix `H` (reduce to the k-sum
   by the standard merging of the quadratic term) for `n = 4, 8, 16`: same table.
3. **Lattice solver.** Build the lattice for the off-set problem (Benhamouda et al. 2021 §4, or your
   own construction: coordinates for `z`, the `f_i` as list-index combinations, the `H`-terms), run
   LLL (`DomainMatrix.lll()` or your own), and report the minimum `n` and list size at which the planted
   solution is recovered at ≥ 50 %, with runtime. State the dimension and determinant of your basis.
4. **Bounded target.** `bounded.py`: for `s ∈ {0, 4, 8, 12, 16, 24}` and the list sizes of Task 2:
   success rate of (a) plain tree with target `T` (treats `E` as noise — should fail unless `2^s` is
   below the tree's resolution), (b) enumeration over `E` when `2^s` is small, (c) the lattice with
   one extra bounded coordinate of weight `1/2^s`. Output the curve `s → extra cost in bits of list
   size` relative to `s = 0`.
5. **Threshold check.** Verify empirically that for `2^s ≥ p^(1/2)` enumeration over `E` is not
   cheaper than brute force on `p`, and that the tree's resolution is `2^(log₂ p /(1+log₂ k))` (i.e.
   plain trees absorb `E` for free exactly when `2^s` is below that).

RESULTS.md: one table per solver (rows: `n`, `ℓ`, `s`; columns: success rate, wall time, recovered
`z` correct?), every number a measurement with its trial count.
No external product or protocol names anywhere in the repository.
