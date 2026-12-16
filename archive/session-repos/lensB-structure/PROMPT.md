# Pure mathematics research task: structural analysis of a two-step tagged iterated hash

You are a mathematician. Work only inside this git repository; read only files in this
repository. Do NOT use web search; reason from first principles and your own knowledge.
Python with numpy/sympy/z3 is available for exhaustive small-width experiments.
Commit your work as you go (`git add -A && git commit`).

Deliverable: `REPORT.md` with rigorous arguments, plus `counterexamples.py` and
`RESULTS.md` for the ground-truth toy constructions of Q5.

## Abstract problem (structural lens)

A Merkle-Damgard hash with a 256-bit chaining state, 512-bit message blocks and a
compression function `C : {0,1}^{768} -> {0,1}^{256}`, with a fixed public IV and
Davies-Meyer-style `C(s, b) = E_b(s) XOR s` where `E` is a block cipher keyed by the
message block. Padding is Merkle-Damgard length padding (append 1, zeros, 64-bit length).

"Tagged" hashing: for a tag string `T` (about a dozen bytes) define
`tag(T) := SHA(T) || SHA(T)` (64 bytes = exactly one block), and
`TH_T(x) := MD(IV, tag(T) || pad(x))`, i.e. the first message block is `tag(T)` and
`x` follows. Two different tags `T1 != T2` give two instances.

The construction under study composes two instances:

    t := d XOR TH_{T1}(a)          d: fixed secret 32-byte value, a: fresh 32-byte value
    y := TH_{T2}(t || p || m)      after the tag block: first the masked 32-byte t,
                                   then public 32-byte p, then arbitrary m.

### Q1. State-level trace
Write the exact sequence of compression-function calls for `TH_{T1}(a)` and for
`TH_{T2}(t || p || m)` when `|m|` is 0, 31, 32, 33 and 1000 bytes. Identify precisely
at which block and bit positions the secret `d` enters the chaining state. Explain in
which sense the masking `t = d XOR TH_{T1}(a)` keeps the raw secret from ever being a
message block, and what the adversary (who knows `a`, `p`, `m`, `y`) does and does not
learn about `t`.

### Q2. Uniform-random-function model
Model `C` as a uniform random function. Prove that `y` is uniform on `{0,1}^256` and
independent of `d` conditioned on the adversary's view, where the adversary chooses
`a`, `p`, `m` adaptively and sees each `y`. Be careful about: (i) `a` appears inside
`TH_{T1}`, (ii) `t` may collide with a previous `t` - show what happens in that case,
(iii) `TH_{T1}(a)` and `TH_{T2}(...)` share the same `C` but different first blocks.
List every assumption consumed, numbered `B1, B2, ...`.

### Q3. Where structure could enter
For each of the following structural properties of real Merkle-Damgard/Davies-Meyer
constructions, analyse rigorously whether it can violate any of `B1..Bk`, and under
what conditions:
 (a) length extension - note that `TH_{T1}(a)` is a fixed 32-byte input, so show
     precisely why plain length extension does not apply, and what a "state-reuse"
     analogue would require;
 (b) Joux multicollisions on `C` - can an adversary who controls `a`, `p`, `m` exploit
     multicollisions to make two `t` values or two `y` values collide faster than the
     birthday bound?
 (c) related-key / slide / rotational / complementation properties of the block cipher
     inside Davies-Meyer - which ones would induce a relation between `TH_{T1}(a)` and
     `TH_{T1}(a')` for related `a, a'`, and what would that imply for `t`?
 (d) padding/length interactions between the tag block and the fixed-length data;
 (e) the fact that `tag(T1)` and `tag(T2)` are public constants forming the first
     block - does a public first block give the adversary anything (fixed points,
     "known-state" attacks)?
 (f) the PRF-vs-random-function gap: what can a distinguisher for `C` as a PRF imply in
     principle for the two-step construction, and what is the explicit reduction loss?

### Q4. Composition theorem
State and prove a composition theorem of the form: "if `C` is a `(q, eps)`-PRF (or an
ideal cipher) then the two-step construction is a `(q', eps')`-random function of
`(d, a, p, m)` for explicit `q', eps'`". Give explicit loss terms and explain where the
bound is loose and what a sharper analysis could improve.

### Q5. Ground-truth toy counterexamples (code)
Give explicit toy compression functions `C` with a small state (e.g. 8-bit state, 8-bit
blocks) that "look secure" (pass basic uniformity tests on random inputs) yet make the
two-step construction fail: `y` biased, or `y` correlated with `d`, or `t` collisions
across different `a`. For each toy `C`, state the planted weakness, give the exhaustive
Python enumeration (itertools/numpy; z3 optional) that exhibits the failure, and give the
test statistic that detects it. Commit `counterexamples.py` and a `RESULTS.md` table
(toy name, planted weakness, statistic, observed value, threshold). These are synthetic
ground-truth benchmarks; they must be small enough to enumerate exhaustively in seconds.

## Style requirements
- Every claim either proved, or labelled as a heuristic with the exact gap identified.
- Number all lemmas/theorems; precise notation.
- Self-contained: treat everything as abstract mathematics about iterated hash
  constructions; do not reference any external product, protocol or standard.
