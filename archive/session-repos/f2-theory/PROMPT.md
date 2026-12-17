# Theory task: when does a bounded-offset linear system over Z/pZ determine its global unknown?

You are a mathematician. Derivations, small exhaustive checks at tiny moduli, and precise statements;
no reduction algorithm needs to be run (do not implement lattice reduction — construct the bases and
state the inequalities only). Work only inside this git repository. Web search is allowed; phrase
queries as pure mathematics or as problem/author names (e.g. "k-sum problem Wagner 2002", "ROS problem
Benhamouda Lepoint Loss Orrù Raykova", "Boneh Venkatesan 1996 bounded error", "bounded error
modular system lattice"), never with application, product or protocol names.
Interpreter: `/home/sdancer/neo/.venv/bin/python`. Commit as you go.
Deliverables: `THEORY.md`, `counting.py` (exhaustive checks at p = 7, 11, 13), `STATEMENT.md`
(Lean-ready statements with every hypothesis explicit). Budget: 60 minutes.

## The system
Over Z/pZ (`p` prime; think `p ≈ 2^256`, or a toy `p ≈ 2^57`). Unknowns: one global `x`; per session
`j = 1..n` a full unknown `k_j`; per session an unknown offset `Δ_j` known to lie in a set
`S ⊆ Z/pZ`, `|S| = q`. Public: `A_j, B_j, C_j, s_j` with

    s_j = A_j·k_j + B_j·Δ_j + C_j·x     (mod p),     j = 1..n,     A_j C_j ≠ 0.

Three structural variants:
- **V-indep**: the `k_j` are independent and distinct across sessions.
- **V-reuse**: the same `(k, Δ)` appears in `m ≥ 2` sessions with different `(A_j, C_j)`:
  `s_j = A_j·k + B_j·Δ + C_j·x`, `j = 1..m`.
- **V-sum**: the adversary only needs a linear combination `Σ_j λ_j s_j ≡ T` with coefficients `λ_j`
  chosen after seeing `(A_j, C_j)` but before seeing the `s_j`, such that `Σ_j λ_j A_j k_j = 0` and
  `Σ_j λ_j C_j x = 0` for ALL `(k_j, x)`; the residual unknown is `Σ_j λ_j B_j Δ_j`, which lies in a
  set of size at most `q^n`.

## Known single-share statement (for context; do not reprove)
*Theorem P.* For one share `s = (1+b)k + bδ + c·x` with `δ ∈ S` undetermined, the unknown part
`(1+b)k + bδ` has coefficient vector `(1+b, b)` on `(k, δ)`; no single-share collapse follows.
Question this brief answers: does Theorem P say anything about multi-session information? Prove the
positive or the negative for each variant.

## Tasks
1. **Counting lemma.** For each variant, the number of `(k_1..k_n, x, Δ_1..Δ_n)` consistent with a
   given transcript, as a function of `(n, q, m, p)`. Prove it; verify exhaustively at `p = 7, 11, 13`
   for every `S ⊆ Z/pZ` and `n ≤ 3` (`counting.py`). For **V-indep** give the information-theoretic
   threshold: I expect a clean negative — for every candidate `x` the fibre is non-empty, of size
   `|S|^n · p^{n−…}`; state the exact fibre size and why no `(n, q)` ever determines `x`. If I am
   wrong, exhibit the regime where it does.
2. **V-reuse.** With `m = 2`: for each guess `δ ∈ S` the system in `(k, x)` is 2×2; give the exact
   condition on `(A_j, C_j)` for a unique solution, the resulting algorithm (`≤ q` guesses, one 2×2
   solve each, `x` checked against a public injective function of `x`), the success probability (1 if
   the true `δ ∈ S`), the cost `q·O(1)`, and the number of spurious candidates when the true `δ ∉ S`.
   With `m ≥ 3`: show the consistency check that rejects wrong `δ` without the injective function.
3. **V-sum.** The residual unknown lies in a set of size `≤ q^n`; prove that for `q^n ≥ p` it is all
   of `Z/pZ` (no saving over the plain off-set problem) and for `q^n < p` the adversary faces the
   off-set (ROS) problem with a target known up to a set of size `q^n`: give the solution-count
   formula (expected number of solutions as a function of list size and `n`) with and without the
   unknown set, and the inequality `q^n < p` together with the list-size condition under which
   enumeration over the set is cheaper than enlarging the lists. State whether any `(n, q, p)` with
   `q ≤ 2^6`, `n ≤ 2^7`, `p ≈ 2^57` satisfies it.
4. **Magnitude-bounded embedding (construction only).** For V-reuse with `m = 2` and `|Δ| < 2^s` as a
   signed representative (not set-bounded): write the lattice in `Z^{m+3}` whose short vectors reveal
   `(k, x)` up to the bounded error; give its dimension and determinant; state the Gaussian-heuristic
   inequality the planted vector must satisfy to be the unique shortest; express it as a bound on `s`
   in terms of `log₂ p`. Then the same for V-indep with `n` sessions and show the inequality cannot
   hold (the `k_j` coordinates are full-size) — this is the lattice form of Task 1's negative.
5. **STATEMENT.md.** Lean-ready statements: (a) V-indep: no information about `x` for any `(n, q)`
   [Task 1]; (b) V-reuse: `x` determined by `≤ q` 2×2 solves if `Δ ∈ S` [Task 2]; (c) V-sum: the extra
   cost is the enumeration of a `q^n`-set unless `q^n < p` [Task 3]; (d) Theorem P's exact scope:
   what it proves about a single share and what it does not claim about sessions. Each with hypotheses
   explicit and a one-line proof sketch.

No external product or protocol names anywhere in the repository.
