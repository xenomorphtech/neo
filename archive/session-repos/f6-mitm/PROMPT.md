# Theory task: the cost of computing a preimage of a keyed iterated ARX map at reduced round counts

You are a mathematician (derivations plus small exact checks; no large computation). Work only
inside this git repository; read only files in it: `arx.py` (32-bit reference), `arxw.py`
(width-parameterised version, `--selftest`), `WIDTH.md`. Web search is allowed; phrase queries as
pure mathematics or author names ("meet in the middle preimage cost", "neutral bits", "Sasaki Aoki
preimage SHA-256 reduced rounds", "biclique preimage step count"), never with application or product
names beyond the primitive's. Interpreter:
`/home/sdancer/neo/.venv/bin/python`. Commit as you go. Deliverables: `DERIVATION.md`, `invert.py`,
`results/cost_curve.json`, `POSITION.md`. Budget: 75 minutes. Nothing longer than ~5 s in the
foreground.

## Object
`F_R(t) = compress(compress(S1, t ‖ C, R), PAD, R)` with a fixed public state `S1`, eight free words
`t`, eight public words `C` and a public padding block (arx.py). Rounds are indexed `0..R−1`; round
`i` reads the schedule word `w[i]`, with `w[0..7] = t`, `w[8..15] = C`, and `w[16..]` from the
schedule expansion (linear part + three modular additions). Given `y = F_R(t)` for an unknown `t`,
the question is the cost of computing a preimage `t`.

## Tasks
1. **Decomposition and dependence table.** Show: rounds 0–7 are a bijection `π` of the eight free
   words onto the state after round 7 (give the explicit inverse: from the state after round 7 and the
   known `S1`, recover `w[7]` and the state before round 7, recursively). Rounds 8–15 read only `C`
   and are a known bijection `G₁`. For rounds `16 ≤ i ≤ 63` give the exact table of which free words
   `w[i]` depends on (through the expansion), and the first round at which every word read depends on
   all eight free words. Identify the largest interval of rounds with no dependence on `t`, and the
   "neutral" free words per round (words that the round's schedule word does not read).
2. **Inversion cost curve.** Derive `cost(R)`, the number of operations of the best
   guess-then-invert procedure: for `R ≤ 15`, `t = π⁻¹(G₁⁻¹(y'))` with `y'` the state before the
   feedforward — give the exact cost (O(1)) and state that this is a full inversion. For `R ≥ 16`,
   round 16 reads `w[16] = t_0 + σ0(t_1) + C_1 + σ1(C_6)`: a guess of `(t_0, t_1)` makes round 16 a
   known bijection; invert down to round 16, read off a candidate state, continue with `π⁻¹`, and
   CHECK the recovered `t_0, t_1` against the guess. Derive the cost for `R = 16 … 24` in terms of
   the dependency table (which pairs of free words must be guessed so that rounds 16..R−1 are all
   known under the guess), and the general form for `R ≥ 25` (where expanded words depend on 3, then
   4, … free words: the guess set is a vertex cover of the dependency hypergraph). Express every
   cost as `2^(g(R)·u)` at word width `u`, with `g(R)` tabulated for `R = 16..64`, and the point at
   which `g(R) = 8` (no saving over exhaustive).
3. **Meet-in-the-middle across the public interval.** Instead of guessing, split at round 8 (or 15):
   enumerate the `2^(8u)` states after round 7 that are consistent with the output by inverting from
   the top under guesses of the few free words the later rounds read, and matching against the
   forward images of the free words — show that this costs `2^(8u)` (no gain) at `R = 16` and explain
   precisely why (the public interval is a bijection, so both sides have the same size; a gain needs a
   matching criterion on partial words — give the partial-matching count: how many output bits of
   round `i` are determined by a guess of `k` free words, for `i = 16..24`).
4. **Exact check at small width** (`invert.py`): at `u = 3` and `u = 4`, for `R ∈ {15, 16, 17, 18,
   20, 24}`, invert `F_R` for 50 random `t` with the procedure of Task 2; report the number of guesses
   actually needed and the success rate; confirm `cost(R)`.
5. **POSITION.md**: the published preimage results on this primitive (step counts and the free-word
   budget logic: how many message words the published technique needs free and why), and one
   sentence on what the staggered-dependency structure does that the published setting does not
   cover. Mark each literature item verified / memory.

Label every number exact / measured / heuristic. No application or product names beyond the primitive.
