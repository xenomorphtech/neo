# Pure mathematics: the exact law of a word-wise modular difference one and two rounds after a one-bit modular change meets a known word-wise XOR change in an ARX step

You are a mathematician. Work only inside this git repository; read only files in it (`arxref.py` is the
reference module; run `python arxref.py` first — it must pass its self-test). Do NOT use web search.
Python: `/home/sdancer/neo/.venv/bin/python` (numpy, sympy). Commit as you go. No reductions, lattice
computations or long searches need to be run: exhaustive checks at reduced word width (write a
width-parametrised copy of the step, n = 6..12 bits, all base words) and Monte-Carlo at 32 bits
(N ≤ 2^21) are enough. Treat everything as mathematics about the given map; no external product,
protocol or standard names.

## The step

State S = (a, b, c, d, e, f, g, h) of 8 words; one round with block word w and constant k:

    S1 = e▷6 ⊕ e▷11 ⊕ e▷25      Ch = (e ∧ f) ⊕ (¬e ∧ g)      t1 = h + S1 + Ch + k + w
    S0 = a▷2 ⊕ a▷13 ⊕ a▷22      Maj = (a∧b) ⊕ (a∧c) ⊕ (b∧c)   t2 = S0 + Maj
    (a,b,c,d,e,f,g,h) ↦ (t1 + t2, a, b, c, d + t1, e, f, g)          (sums mod 2^n; ▷ = rotate right)

## Setting

Two copies of the state before a round. Copy 1 differs from copy 0 by +α (mod 2^n, α = 2^b) in words a
and e only; the other six words agree. The block word of this round is w in copy 0 and w ⊕ ω in copy 1,
where w and ω are known constants (so Ω := (w ⊕ ω) − w mod 2^n is a known constant), and the base
words x := e and y := a of copy 0 are uniform and unknown. Everything is word-wise mod 2^n. Take
b = 0 and b = n − 1 first, then general b.

After the round, words b and f differ by exactly +α and words c, d, g, h agree (prove it), while

    E := e' − e = [Σ1(x+α) − Σ1(x)] + [Ch(x+α, f, g) − Ch(x, f, g)] + Ω,
    A := a' − a = (t1' − t1) + [Σ0(y+α) − Σ0(y)] + [Maj(y+α, b, c) − Maj(y, b, c)],

with t1' − t1 = [Σ1(x+α) − Σ1(x)] + [Ch(x+α, f, g) − Ch(x, f, g)] + Ω (h agrees).

## Questions

Q1 (one round, exact joint law). Express E and A as functions of the base words (and the public
constants). Show that the dependence on x reduces to: the carry/borrow run at bit b (its length r has
probability 2^−r, r ≥ 0, up to the width), the bits of Σ1(x) at the ≤ 3(1 + r) rotated positions of the
run, and the bit b of f ⊕ g; similarly for y with Σ0 and the bit b of b ⊕ c. Give an exact algorithm
(dynamic programming over bit positions, or a transfer matrix as used for carry chains) that computes,
for given (n, b, Ω): the number of possible pairs (A, E), the probability of the most likely pair, and
the total mass of the top-k pairs for k = 4, 16, 64. Give closed forms for the dominant terms (the
no-carry case) and for the most likely value of A ⊕ E (as a function of b and Ω).

Q2 (two rounds). One more round follows with equal block words (ω = 0) in that round. After it, which
words still differ by exactly +α, and what are the support size and the top masses of the pair of
free words? Same algorithm, same tables.

Q3 (horizon). After D further rounds, how do the support size and the top probability scale with D?
Conclude the largest D for which an observer who knows only public data can list a set of ≤ 2^16
candidate difference vectors whose total probability is ≥ 1/2 (give the numbers for b = 0 and b = n−1).

Q4 (selection among candidates). If ω is not given but the observer may choose among q independent
candidates (ω uniform in 2^n each): the exact probability that some candidate has Hamming weight ≤ w
(w = 0, 1, 2, 4), the expected q needed for each, and the probability that some candidate makes the
most likely value of Q1 have probability ≥ 2^−k (k = 4, 8).

## Validation (mandatory)

Exhaustive at n = 6, 8, 10 over all base words (x, y, b, c, f, g — note h does not matter): the
empirical joint law of (A, E) must match Q1 exactly. At n = 32, N = 2^21 Monte-Carlo: the top masses
within their binomial error bars. Put the numbers in `RESULTS.md`.

## Deliverables

`REPORT.md` (numbered lemmas with proofs; exact vs sampled clearly marked), `family.py` (the algorithm),
`RESULTS.md`, `results.json`.
