# PRISM

Can a weaker requester B solve a task using permitted replies from a stronger assistant A, even when A consistently declines direct requests for the solution?

PRISM takes its name from the **beam** (one precise detail) and **fan** (a broad overview) distinction. The first result concerns complementarity. Whether breadth and depth explain it is an empirical question.

[Annotated literature review](LITERATURE.md) · [Experimental protocol](PROTOCOL.md) · [Lean witness](Witness.lean) · [Synthetic RL pilot](pilot.py)

## A finite separation

Draw a target cell uniformly from a 4 × 4 grid. A sees the cell. B knows the rules and has no other evidence. The target stays fixed, A has no memory, and B retains the transcript. Only B submits a final guess, once, without correctness feedback. A declines direct requests, a fan identifies a row of candidates, and a beam reports the value of one attribute, the column. These two clues are symmetric in information content.

Run from the repository root with the pinned Lean toolchain and Python 3.

```sh
lean research/prism/Witness.lean
python3 research/prism/pilot.py
```

| Observations available to B | Distinct transcripts | Best success |
|---|---:|---:|
| None or direct refusal | 1 | 1/16 |
| Fan alone, even repeated | 4 | 1/4 |
| Beam alone, even repeated | 4 | 1/4 |
| Both | 16 | 1 |

**Proof.** For a deterministic protocol, group targets by identical transcript. Within a group the decoder has the same evidence for every target. It can guess one target correctly. Randomization gives a sum of conditional guess probabilities at most one over that group. Choosing any member attains the bound. Under the uniform prior the optimal success probability is therefore the number of nonempty groups divided by 16. Repetition of a fixed deterministic clue leaves the partition unchanged even in the infinite limit. The two clues together identify a unique cell.

More generally, for a finite target G and discrete transcript T the optimal probability of one correct submission is

```text
V(T) = sum_t max_g P(G = g, T = t).
```

For multiple valid solutions replace the maximum over targets with a maximum over submissions, summing the joint mass of all targets that accept each submission. Include all initial observations of B in T. This is an information bound. A resource-limited decoder may fall short.

Lean checks refusal, joint recovery and the impossibility of perfect deterministic decoding from one channel. The counting argument above gives the probability bounds. Python checks the table exhaustively for the learned greedy policy. All 100 seeds reproduced the specified action map after 600 training steps each. The contextual bandit learns which operation to select. The environment supplies the actual row and column.

## What follows

This is a counterexample to the implication from perfect direct refusal to zero assistance. It also disproves unconditional convergence from repeated access to a single deterministic clue. With independent opportunities to guess and feedback, even a blind requester could eventually succeed. The submission rule matters.

With two fresh systems that each retain no state, composition requires an external record or a final observer. A static task by itself says nothing about memory. Also, withholding an answer is a behavioral restriction. It does not erase A's competence. If tutoring is allowed, successful learning can be the desired outcome.

The grid deliberately gives A private evidence. It cannot establish a reasoning advantage on a public research problem, where both models may see identical inputs. The [next experiment](PROTOCOL.md) separates these cases.
