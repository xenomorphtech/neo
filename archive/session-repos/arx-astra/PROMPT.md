# Pure mathematics research task: algebraic and differential structure of an ARX state update

You are a mathematician. Work only inside this git repository; read only files in this
repository (`arx.py` is the reference module; its code and constants are authoritative).
Do NOT use web search; reason from first principles and your own knowledge. Python with
numpy is at `/home/sdancer/neo/.venv/bin/python`. Commit your work as you go
(`git add -A && git commit -m ...`). Deliverable: `REPORT.md` with complete proofs, plus
`checks.py` (numpy) that numerically confirms every proven bound on the actual function for
small round counts and on planted weakened variants (ground truth).

## Object of study (abstract; no protocol context)

`arx.py` defines a 256-bit-state ARX compression function: state = 8 words of 32 bits,
block = 16 words, round update

    S1 = rotr(e,6)^rotr(e,11)^rotr(e,25),  Ch = (e&f)^(~e&g),  t1 = h + S1 + Ch + K[t] + w[t]
    S0 = rotr(a,2)^rotr(a,13)^rotr(a,22),  Maj = (a&b)^(a&c)^(b&c),  t2 = S0 + Maj
    (a,b,c,d,e,f,g,h) -> (t1+t2, a, b, c, d+t1, e, f, g)                       (all additions mod 2^32)

with message schedule `w[t] = w[t-16] + s0(w[t-15]) + w[t-7] + s1(w[t-2])`, where
`s0(x) = rotr(x,7)^rotr(x,18)^(x>>3)`, `s1(x) = rotr(x,17)^rotr(x,19)^(x>>10)`.

Two public constants are given: a state `S1` and a 256-bit block half `C`. Define

    F_R : (F_2^32)^8 -> (F_2^32)^8,   F_R(x) = compress(rounds(S1, x||C, R), PAD, R)

(see `F` in `arx.py`; `PAD` is a fixed block). This is a deterministic function of 256 input
bits. The question is purely structural: which exact algebraic, linear-approximation and
differential properties F_R has as a function of R, with proofs where possible and with the
sharp threshold round counts. R = 64 is the "full" function; small R are studied to locate
thresholds.

## Questions

Q1 (Affinity threshold). A bit of the output is an affine function of the 256 input bits iff
the three-point criterion f(x)^f(y)^f(z)^f(x^y^z) = 0 holds for all x,y,z. Determine, with
proof, the exact largest R for which some output bit of F_R is affine in the inputs, and the
largest R for which some output bit is constant. (Empirically, via sampling, the answer is
R = 2 for affinity and R = 1 for constancy on the real constants; *prove* it from the
structure: a bit strictly above the lowest bit of a modular addition is a nonlinear function
of the summands unless carries cancel; make this precise and propagate.)

Q2 (Linear approximations). Give the exact correlation of the best nontrivial linear
approximation of `Ch`, `Maj`, of `x + y mod 2^32` (the "linear approximation table" entries
with the largest absolute correlation), and of one full round. Then derive an upper bound on
the best correlation of any linear approximation over R rounds (correlation-matrix /
piling-up argument, taking the schedule's linearity into account), and state the data
complexity needed to distinguish F_R from a uniform random function for R = 8, 12, 16, 64.
Be explicit about which steps are rigorous and which are heuristic.

Q3 (Differential structure). Using the carry-based differential probability of modular
addition (Lipmaa–Morandi / Wallén style), give the best single-round differential
characteristic of this round update, the minimal number of "active additions" per round in
any characteristic with nonzero probability, and a rigorous upper bound on the probability
of any R-round characteristic. Determine the largest R for which a characteristic with
probability above 2^-256 can exist. Also treat the schedule: which input differences
(x||C with C fixed, so differences only in the first 8 words) lead to low-weight schedule
differences over the first 16 rounds.

Q4 (Symmetries and slides). The round update is invariant under the cyclic word shift
combined with a shift in the round index. Formalize this slide relation, and determine
whether it induces any nontrivial relation between F_R(x) and F_R(x') for related inputs or
between different public states (a relation of the form F(s, x) = L F(L' s, g x) for linear
L, L' and a block map g would be the only transport mechanism; prove it does or does not
exist for the given constants).

Q5 (Entry geometry and mixing). Input word j enters only at round j (via w[j]); prove the
exact dependency triangle (output word i after R rounds depends on input word j iff
j <= R-1-i), prove that R = 8 is the first round count at which every output word depends on
every input word, and bound the number of rounds until every output *bit* depends on every
input *bit* (from below by the argument of Q1 and from above by sampling reported in
`checks.py`).

Q6 (Planted ground truth). In `checks.py`, build three planted variants of the function
(altered rotation constants in `s0`, a weakened `Ch`, a schedule without the modular
additions) whose structural defects are known by construction, and show that the tests
implementing Q1–Q3 detect them at the expected round counts. Then run the same tests on the
real function for R up to 16 (or as far as 20 minutes of CPU allows) and report the tables.

## Style requirements
- Number all lemmas/theorems; mark every non-rigorous step as a heuristic with the exact gap.
- All numeric claims from `checks.py` must be reproducible by running it; include the
  measured tables in `REPORT.md`.
- Treat everything as abstract mathematics about the given function; do not reference any
  external product, protocol or standard.
