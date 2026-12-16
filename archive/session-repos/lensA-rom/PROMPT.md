# Pure mathematics research task: uniformity of a masked two-step hash composition

You are a mathematician. Work only inside this git repository; read only files in this
repository. Do NOT use web search; reason from first principles and your own knowledge.
Small numeric sanity checks in Python (sympy/numpy are available) are welcome but no
large computation is required. Commit your work as you go (`git add -A && git commit`).

Deliverable: `REPORT.md` with complete proofs (finite probability spaces, counting
measure), plus optional `checks.py` with the numeric sanity checks.

## Abstract problem (information-theoretic lens)

Let `D = {0,1}^256`. Let

    H1 : D -> D
    H2 : D x D x {0,1}^* -> D

be two functions. Define the two-step construction

    t = d XOR H1(a)          d in D is a fixed secret value, a in D is an auxiliary value
    y = H2(t, p, m)          p in D public, m arbitrary message
    k = y mod n              n a fixed integer just below 2^256

Model H1 and H2 as independent uniform random functions: each output is uniform on D
and independent across distinct inputs.

### Q1. One-time-pad lemma and uniformity
Prove in full detail (counting measure on finite spaces): if `a` is uniform on D and
independent of `d`, then `t` is uniform on D and independent of `d`; then `y` is uniform
on D and independent of `(d, p, m)`. Give the proof for finite probability spaces, not
intuition. Then prove the stronger pairwise statement: for two evaluations with distinct
inputs to H2 (different `a` or different `m`), the two outputs are independent and
uniform.

### Q2. Modulo reduction distance
Compute the exact total-variation distance between the law of `k = y mod n` and the
uniform law on `Z_n`, as a closed-form function of `n` and `2^256`. Specialize to
`n = 2^256 - r` with `r = 2^129 + 2^32 + 977`. Give exact integer numerators and the
log2 of the distance. Also compute the bias of the single most-favoured value and of the
least-favoured value.

### Q3. Adversarial auxiliary value
Let an adversary choose `a` as any (randomized) function of everything it can see:
`p`, `m`, the full truth tables of `H1` and `H2` (they are public functions), and any
previous outputs `y` - everything except `d`. Characterize precisely whether any such
choice of `a` can make `y` biased, or correlated with `d`, or correlated with previous
outputs. Prove that under the uniform-random-function model the answer is no, and
identify exactly which properties of H1 and H2 the proof consumes. Produce a numbered
list `A1, A2, ...` of every assumption used, each stated as a formal property of H1/H2,
and for each one give a concrete counterexample (an explicit H1 or H2, possibly a toy
small-width one) showing that dropping it breaks uniformity or independence.

### Q4. Masked versus plain composition
Compare (i) `y = H2(d XOR H1(a), p, m)` [masked] with (ii) `y = H2(d, a, p, m)` [plain
concatenation]. Prove or disprove: under the uniform-random-function model both yield
exactly the same output distribution for every adversary, so the XOR mask buys nothing in
that model. Then explain what the mask DOES buy once H1, H2 are real iterated hash
functions: which of A1..Ak in Q3 does the mask relax, and why? State the relaxed property
as a formal condition (e.g. robustness under a non-uniform or repeated `a`, independence
of the first hash block from the secret, tolerance to side-channel leakage of `a`).

### Q5. Low-entropy auxiliary value and algebraic relations
Suppose `a` is NOT uniform but has min-entropy `h <= 256`. Bound the conditional
min-entropy of `y` given `(a, p, m)` in terms of `h` under the random-function model,
and separately without it (what is the best bound one can prove with no assumption on
H2 beyond it being a deterministic function?). Then prove the purely algebraic lemma:
for scalars `s1, s2` in `Z_n`, exponents `e1 != e2` in `Z_n`, and a shared unknown `y`,
the system `s1 = y + e1*d`, `s2 = y + e2*d` (mod n) determines `d` and `y` uniquely.
Give the closed-form solution and state when it exists (which values of `e2 - e1`).

## Style requirements
- Every claim either proved or explicitly labelled as a conjecture/heuristic.
- Number all lemmas/theorems; use precise notation.
- Keep the report self-contained; do not reference any external product, protocol or
  standard. Treat everything as abstract mathematics.
