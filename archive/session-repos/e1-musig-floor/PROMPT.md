# Transition-count search with a prescribed single-bit block offset at a fixed word

Numerical task. The repository contains `paths.py`, `run.py`, `arx.py`, `charsearch.py` from a previous
transition-count search (their conventions are authoritative: Lipmaa–Moriai addition rule, selector
counts, beam search over offset paths with the input-state offset ZERO; `RESULTS.md` shows the previous
tables). Do NOT use web search. Python `/home/sdancer/neo/.venv/bin/python`. Commit as you go. Budget:
40 minutes, one CPU.

## Task

For each position `(word, bit)` in `{(4, 24), (5, 16), (10, 16)}` and rounds `R = 4 … 40`: restrict the
block offset to exactly that single bit (every other word has zero offset) and run the beam search with
the input-state offset zero. Report per `(position, R)`:

1. the best `−log₂` of the product of solution fractions over offset paths (heuristic — flag it);
2. the exact value where known: for `R ≤ word + 1` the offset word is injected in the last evaluated
   round, so the output offset is deterministic (score 0; state which output words carry the offset);
3. the first `R` at which the best score exceeds 20 and the first at which it exceeds 128, per position;
4. the best output offset vector at `R = word + 2` and `R = word + 3`.

Cross-check `(4, 24)` at `R = 5, 6, 7`: sample `2²²` uniform states with the exact compression
(`arx.py`; batch with numpy as `run.py` does) and report the top output-offset fraction, the mass of
the top 2, 4, …, 2¹⁶ offsets, and the equal-offset pair fraction `Σ p_x²`, against the path score.

## Deliverables

`floor.py` (reproducible: `python floor.py`), `RESULTS.md` (tables, every number labelled exact /
sampled / heuristic), `REPORT.md` (one page). No product or protocol names.
