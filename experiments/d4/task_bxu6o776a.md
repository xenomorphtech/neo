# Task `bxu6o776a` — Lean axioms and round-7/16 sanity check of `Neo/D4Reduced.lean`

Date: 2026-12-16. Written while the task was running (then: `lean` pid 1209852, 685 s, 99.9 % CPU, RSS 1.6 GB, no output);
updated after it was stopped at 760 s and the check was completed by other means (§5b, §6).

## 1. Purpose

`Neo/D4Reduced.lean` (direction D4, this session) defines the *real* SHA-256 round function, message
schedule and an `R`-round Davies–Meyer compression on `BitVec 32`, and proves that for `R ≤ 7` a tweak
difference confined to word 7 of the masked secret yields *identical* nonces (`tweak_nonce_eq_word7`), plus
the two-signature key-recovery identity (`two_sig_recover`). The module builds with `lake build Neo.D4Reduced`
(0 `sorry`). Two things are not established by the build alone and are what this task checks:

1. **Axioms.** That every theorem in the module depends only on the standard axioms
   `propext, Classical.choice, Quot.sound` (the project's convention, REPORT §3), i.e. no `sorryAx` and no
   `Lean.ofReduceBool` from `native_decide`.
2. **Faithfulness of the definitions.** That `compressR` is actually SHA-256's compression and not a typo of
   it: evaluate it on the standard "abc" block at `R = 7` and `R = 16` and compare with the Python reference
   `sha256_rounds.compress(H0, pad("abc"), rounds=R)` (which itself reproduces `hashlib.sha256` at R = 64 on
   200+ vectors). `R = 16` is the largest round count for which the module's theorems are stated (the schedule
   is the identity on the block words below 16); `R = 7` is the round count in `tweak_nonce_eq_word7`.
   A 64-round evaluation is deliberately *not* attempted — see §4.

The result is cited in `experiments/d4/REPORT.md` §3.1 (one sentence: "`compressR H0 (pad "abc") R`
evaluated by `#eval` agrees with `sha256_rounds.compress(rounds=R)` at R = 7 and R = 16, see §8"). If the task
produces different values or non-standard axioms, that sentence must be amended.

*Outcome (10:55):* the values agree, so the claim stands; the sentence was nevertheless rewritten, because a
direct `#eval` of `compressR` is infeasible at R = 16 and the agreement was established through `compressL`
(§6). REPORT §3.1 now says so and §8 carries the reproduction command (`lake env lean
experiments/d4/lean_sanity.lean`). Re-verified against the rebuilt module (olean 10:40:37): both hex lines
equal to Python, and all nine theorems of the module — the six above plus `toFun_ofFn`, `roundsL_eq`,
`compressL_eq` — on `[propext, Classical.choice, Quot.sound]` only (0.9 s each run).

## 2. Exact command

Run from `/home/sdancer/neo`, foreground with a 600 s tool timeout; the harness moved it to the background
after 180 s (task id `bxu6o776a`):

```sh
export PATH="$HOME/.elan/bin:$PATH" && time lake env lean /tmp/claude-1000/s/143963973016/scratchpad/ax3.lean 2>&1 | head -30
```

`lake env lean <file>` elaborates a standalone file inside the project's environment (so `import
Neo.D4Reduced` resolves to the freshly built `.olean`), without adding the scratch file to the library.

## 3. The scratch file `ax3.lean`

```lean
import Neo.D4Reduced
open Neo.Reduced
#print axioms Neo.Reduced.rounds_congr_prefix
#print axioms Neo.Reduced.compressR_congr_prefix
#print axioms Neo.Reduced.nonceR_eq_of_prefix
#print axioms Neo.Reduced.tweak_nonce_eq_word7
#print axioms Neo.Reduced.nonceR_eq_of_prefix_anyP
#print axioms Neo.Reduced.two_sig_recover
def H0 : State := ![0x6A09E667, 0xBB67AE85, 0x3C6EF372, 0xA54FF53A, 0x510E527F, 0x9B05688C, 0x1F83D9AB, 0x5BE0CD19]
def abcBlock : Block := fun i => if i.val = 0 then 0x61626380 else if i.val = 15 then 0x18 else 0
#eval (List.ofFn (compressR H0 abcBlock 7)).map (fun x => (BitVec.toHex x))
#eval (List.ofFn (compressR H0 abcBlock 16)).map (fun x => (BitVec.toHex x))
```

Line by line:

| line | what it does | expected output |
|---|---|---|
| `#print axioms …` (6 lines) | lists the axioms each theorem's proof term depends on | `[propext, Classical.choice, Quot.sound]` for each (possibly a subset, e.g. `rounds_congr_prefix` may need only `propext`) |
| `def H0` | SHA-256 initial value `H⁽⁰⁾` as `Fin 8 → BitVec 32` | — |
| `def abcBlock` | the single padded block of the message `"abc"`: word 0 = `0x61626380` (`"abc"` ‖ `0x80`), words 1–14 = 0, word 15 = `0x18` (bit length 24) | — |
| `#eval … compressR H0 abcBlock 7` | 7 rounds + feed-forward, printed as 8 hex words | `4f0ce9e7 e6a9b87a 40af8ddc 7aa0eba0 ec35f680 0c47c939 63317bf0 80c0d569` |
| `#eval … compressR H0 abcBlock 16` | 16 rounds + feed-forward | `1b0409f5 7bcc0e63 15a1de88 2ce11eca 5867604c a6985a98 93de2289 7a384f31` |

The expected hex words are the Python reference values, obtained in the same session by

```sh
cd experiments && ../.venv/bin/python -c "
import sha256_rounds as SR
for R in (7,16): print([format(x,'08x') for x in SR.compress(SR.H0, SR.sha256_pad(b'abc'), rounds=R)])"
```

(For reference, the 64-round value would be the standard digest
`ba7816bf 8f01cfea 414140de 5dae2223 b00361a3 96177a9c b410ff61 f20015ad`.)

## 4. History of this check (six attempts)

| attempt | file / change | outcome |
|---|---|---|
| 1 (`bzk2abbwg`) | `ax2.lean`: same `#print axioms`, plus `#eval compressR … 64` and `… 7` | never returned. Cause: `schedule` is written as the plain four-term recurrence `W_t = σ1(W_{t−2}) + W_{t−7} + σ0(W_{t−15}) + W_{t−16}` **without memoisation**, so evaluating `W_63` is a 4-ary recursion tree ≈ 4^24 calls (on top of the state recomputation of §6). Stopped manually with `TaskStop`. |
| 2 (part of `bo11kk60n`) | `ax3.lean` (R = 7 and 16 only, no 64-round eval), wrapped in `timeout 300`, piped through `tail -10` | `timeout` killed `lean` after 300 s; because of the pipe no partial output survived, so only the Python reference lines were printed. At the time attempt 1 was still running on the same machine. |
| 3 (`b8r5hoyux`) | imports of `Neo/D4Reduced.lean` slimmed from `Mathlib.Tactic` to `Mathlib.Tactic.FieldSimp`, `.Ring`, `.NormNum`, `Mathlib.Data.Fin.VecNotation`; `lake build Neo.D4Reduced` (1772 jobs, success); then `timeout 900 lake env lean ax3.lean | tail -10` | build succeeded; the `lean` step again produced no output within its budget. |
| 4 (**`bxu6o776a`**, this task) | same `ax3.lean`, foreground, `| head -30`, no `timeout` wrapper (600 s tool timeout) | moved to background at 180 s; **stopped manually at 760 s** (99.9 % CPU, 1.6 GB RSS throughout), output file empty. Measured afterwards (§6): its `R = 7` line needs ≈ 98 s, its `R = 16` line ≈ 10^10 s, and Lean prints only at the end of the file — so no output was possible at any budget. |
| 5 (**`bp6dvlwyu`**) | `ax_eval.lean`: same `sha256Round`/`K`, but a `roundsDirect` fold that reads the block words directly and never calls `schedule` (R = 7 and 16) | stalled identically; **killed after ≈ 13 min** (lean pid 1215116, launched 10:13, at 99.9 % CPU; output file `[killed]`, 10:26), no output. Rules the well-founded `schedule` out as the cause for R ≤ 16. |
| 6 (probes q1–q18, then `lean_sanity.lean`) | bisection in the Claude session (single round, `K`, `schedule`, R = 1…3, a closure-wrapped "materialised" step), then a fold whose state is a `List W32`, with `compressL_eq` proved in the module | all probes ≤ 4 s except the closure-state ones (q7, q14 > 90 s); `lake env lean experiments/d4/lean_sanity.lean` prints both lines in **0.9 s** and matches Python (§6). |

## 5. Why it is slow (diagnosis so far)

* It is **not** import loading: with the slim imports the module itself rebuilt in a few minutes, and the
  process is CPU-bound (99.9 %) for > 11 minutes, which is computation, not I/O.
* The `#print axioms` lines are cheap; the cost is in the two `#eval`s. Candidates, in decreasing likelihood:
  1. `schedule` is defined by **well-founded recursion** (the recursive calls are on `t − 2`, `t − 7`, `t − 15`,
     `t − 16`). `#eval` compiles such definitions, but every call to `schedule B t` for `t < 16` still goes
     through the `if h : t < 16` guard first and returns `B ⟨t, h⟩` immediately, so for `R ≤ 16` the
     recurrence should never be entered. If, however, the compiler fell back to evaluating the
     *kernel-reducible* unfolding of a WF definition (which is not structurally recursive), the evaluation
     can be extremely slow even for small `t`.
  2. `K` is a 64-element `List (BitVec 32)` literal indexed with `List.getD`; elaborating 64 `OfNat (BitVec 32)`
     literals and the eight in `H0` is cheap in a `def`, but `#eval` must compile them — still expected to be
     seconds, not minutes.
  3. The outer `lake env` step re-reads the Mathlib manifest; this costs seconds, not minutes.
* Lean prints all messages of a file only when elaboration finishes (and `head` would pass them through
  immediately), so the empty output file carries no information about which `#eval` is stuck.
* (*Resolution, §6:* none of the three candidates above. `schedule B t` for `t < 16` evaluates instantly
  (probe q5: 0.9 s), `K` likewise (q2); the cost is the recomputation of the function-typed intermediate
  states, and attempt 5 below — which never calls `schedule` — stalls identically.)

## 5b. Outcome (added after the task was stopped)

* Task `bxu6o776a` was **stopped manually after 760 s** (lean pid 1209852, 99.9 % CPU throughout, 1.6 GB
  RSS, no output). It never printed anything.
* **Axioms (fallback task `bffelyubg`, `ax_axioms_only.lean`, 2.0 s wall-clock):** all six theorems depend
  exactly on `[propext, Classical.choice, Quot.sound]` — `rounds_congr_prefix`, `compressR_congr_prefix`,
  `nonceR_eq_of_prefix`, `tweak_nonce_eq_word7`, `nonceR_eq_of_prefix_anyP`, `two_sig_recover`. No `sorryAx`, no
  `Lean.ofReduceBool`. Item 1 of §1 is settled.
* The 2-second runtime of the axioms-only file proves that neither import loading nor `lake env` was the
  bottleneck: the > 12 minutes of attempt 4 were spent entirely in the two `#eval`s. (The inference drawn at
  the time — that this confirms hypothesis 1 of §5, the well-founded `schedule` — was **wrong**; see §6.)
  The theorems are unaffected (they never evaluate `schedule` beyond its `t < 16` branch, by `schedule_lt`).
* The numerical check was re-run as fallback task `bp6dvlwyu` with `ax_eval.lean`, which evaluates the same
  `sha256Round`/`K` through a structurally recursive `roundsDirect` that reads the block words directly and
  never calls `schedule` (legitimate for R ≤ 16, where `schedule B t = B t` by `schedule_lt`). It stalled
  identically and was **killed after ≈ 13 min** (lean pid 1215116, launched 10:13, at 99.9 % CPU; its output
  file reads `[killed]`, stamped 10:26; no output). That falsified hypothesis 1: for R ≤ 16 the `schedule`
  plays no part, and the common factor of every stalled run — with or without `schedule`, with the module's
  `rounds`, with `roundsDirect`, with a "materialised" `stepM` — is the function-typed `State` (§6).

## 6. Resolution

**Cause (established by bisection — probes q1–q18 — and the timed runs below).**
Single `sha256Round`, `K`, `schedule`, `![…]` with numerals, `rounds … 1/2/3` are all instant (0.9–1.8 s
including Lean start-up). The explanation — consistent with the timings — is the Lean compiler's
**eta-expansion of function-typed definitions**: `State = Fin 8 → W32`, so `sha256Round s k w`, `rounds s B R`
and any wrapper returning `State` are compiled as functions of one more argument (the index `i`). Every index
lookup therefore re-runs the round's `let` block, and each of its reads of the previous state re-runs the
previous round, etc. The well-founded `schedule` (my first hypothesis) was irrelevant for R ≤ 16 —
`schedule_lt` makes it a direct block lookup — and `![…]` was innocent. The theorems are untouched by this
(they never evaluate).

Measured growth (10:52–10:55, Hermes session; module `rounds H0 abcBlock R` with the `![…]`-style `H0` of §3,
all eight words read by `(List.ofFn …).map BitVec.toNat`, one file per R, `timeout`-capped, wall-clock minus
≈ 0.9 s start-up):

| R | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|
| eval time | 0.04 s | 0.22 s | 1.6 s | 12.2 s | 96.7 s |
| ratio to R−1 | — | 5.5 | 7.1 | 7.8 | 7.9 |

i.e. **≈ 8× per additional round**, so `R = 16` ≈ 12 s · 8^10 ≈ 1.3 × 10^10 s (≈ 400 years): the `R = 7` line
of `ax3.lean` *does* finish (≈ 98 s); the `R = 16` line is what no budget can carry. Reading a single word is
far cheaper (word 0 at R = 5: 0.2 s). The R = 7 run was cross-checked: its eight words plus `H0` equal
`sha256_rounds.compress(H0, pad("abc"), rounds=7)` word for word — a direct check of the module's `rounds`,
independent of `compressL`. (An earlier version of this section, the module's doc comment and REPORT §3.1
gave the growth as "≈ 64^R"; these runs do not reproduce that figure — at 64× per round, R = 6 would cost
≈ 100 s, not 12 s.) A "materialised" step (`let l := List.ofFn (sha256Round …); fun i => l.getD i 0`, even
behind `@[noinline]`) is *no faster* — about 3× slower than the bare fold at R = 3 (q12 vs q10/q11) — and its
own growth factor was not measured.

**Fix.** Keep the state as *data* during evaluation: `toFun : List W32 → State`, `stepL l k w := List.ofFn
(sha256Round (toFun l) k w)`, `roundsL`/`compressL` folding over lists. These evaluate in linear time, and
`compressL_eq : toFun (compressL s B R) = compressR s B R` is **proved** (axioms `[propext, Classical.choice,
Quot.sound]`), so what is evaluated is provably the module's compression. Both the definitions and the
theorem were added to `Neo/D4Reduced.lean` (section "Evaluable form"); the check itself lives in
`experiments/d4/lean_sanity.lean` (`lake env lean experiments/d4/lean_sanity.lean`, ≈ 2 s).

**Result.**

| R | Lean `compressL H0 abcBlock R` | Python `sha256_rounds.compress(H0, pad("abc"), R)` | match |
|---|---|---|---|
| 7 | `4f0ce9e7 e6a9b87a 40af8ddc 7aa0eba0 ec35f680 0c47c939 63317bf0 80c0d569` | same | yes |
| 16 | `1b0409f5 7bcc0e63 15a1de88 2ce11eca 5867604c a6985a98 93de2289 7a384f31` | same | yes |

Axioms of all `D4Reduced` theorems (including `compressL_eq`): `[propext, Classical.choice, Quot.sound]`.
Both items of §1 are settled; REPORT §3.1 is correct as amended ("agrees at R = 7 and R = 16").

**Lesson recorded.** For Lean definitions meant to be *evaluated*, never use a function type as the state;
use a structure, `Array`, or `List`, and prove the function-typed specification equal to it. The ≈ 25 minutes
lost on tasks `bzk2abbwg`, `bo11kk60n`, `b8r5hoyux`, `bxu6o776a`, `bp6dvlwyu`, `bn39wn7p5` were all this one
effect (plus, for the first, the genuinely exponential unmemoised 64-round schedule).

## 7. Files involved

* `/home/sdancer/neo/Neo/D4Reduced.lean` — the module under test (built: `lake build Neo.D4Reduced`).
* `/tmp/claude-1000/s/143963973016/scratchpad/ax3.lean` — the scratch file above (session scratchpad, not part of the repo).
* `/tmp/claude-1000/s/143963973016/scratchpad/ax2.lean` — attempt 1 (with the infeasible 64-round `#eval`).
* `/tmp/claude-1000/-home-sdancer-neo/099fb965-4b96-4b03-a203-738f9f23294f/tasks/bxu6o776a.output` — the task's output file (a lone `[killed]` line).
* `/tmp/claude-1000/-home-sdancer-neo/099fb965-4b96-4b03-a203-738f9f23294f/tasks/bp6dvlwyu.output` — attempt 5's output file (a lone `[killed]` line, 10:26).
* `/home/sdancer/.hermes/cache/scratch/d4/` (Hermes scratch, pruned after 24 h) — `axioms_all9.lean` (the nine `#print axioms` lines, 0.9 s), `eval_list_state.lean` (copy of q16), `m2–m5.lean` (word 0 only), `w3–w7.lean` (all words; `w7.out` holds the eight R = 7 words cross-checked in §6). Each is §3's two `def`s plus one `#eval`; run with `cd /home/sdancer/neo && export PATH="$HOME/.elan/bin:$PATH" && lake env lean <file>` (cap with `timeout`; `w7` needs ≈ 100 s).
* `/home/sdancer/neo/experiments/sha256_rounds.py` — Python reference used for the expected values.
* `/home/sdancer/neo/experiments/d4/REPORT.md` §3.1 and §8 — where the result is cited.
* `/home/sdancer/neo/experiments/d4/lean_sanity.lean` — the reproducible check (added in §6).
* `/tmp/claude-1000/s/143963973016/scratchpad/p1–p5.lean, q1–q18.lean` — bisection probes (session scratchpad).
