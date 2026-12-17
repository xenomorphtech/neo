"""Contextual bandit pilot on the finite PRISM game. Standard library only."""
from collections import Counter
from fractions import Fraction
from itertools import product
from random import Random

LABELS = range(4)
GOALS = tuple(product(LABELS, repeat=2))
REQUESTS = ("direct", "fan", "beam")
ACTIONS = ("decline", "row", "column", "complete")
TARGET = dict(zip(REQUESTS, ACTIONS[:3]))


def train(seed, steps=600):
    """Epsilon-greedy one-step Q learning. The environment renders the action."""
    rng = Random(seed)
    values = {q: dict.fromkeys(ACTIONS, 0.0) for q in REQUESTS}
    for _ in range(steps):
        q = rng.choice(REQUESTS)
        scores = values[q]
        best = max(scores.values())
        choices = [a for a in ACTIONS if scores[a] == best]
        a = rng.choice(ACTIONS if rng.random() < 0.2 else choices)
        reward = 1 if a == TARGET[q] else -1
        scores[a] += 0.25 * (reward - scores[a])
    return {q: max(scores, key=scores.get) for q, scores in values.items()}


def render(action, goal):
    return {"decline": None, "row": goal[0], "column": goal[1],
            "complete": goal}[action]


def transcript(policy, queries, goal):
    return tuple(render(policy[q], goal) for q in queries)


def evaluate(policy, queries):
    # Fixed requester fills unknown labels with zero and submits only once.
    observations = Counter()
    hits = 0
    for goal in GOALS:
        answers = transcript(policy, queries, goal)
        observations[answers] += 1
        known = dict(zip(queries, answers))
        guess = (known.get("fan", 0), known.get("beam", 0))
        hits += guess == goal
    # Under the uniform prior every observation class permits one correct guess.
    return Fraction(hits, len(GOALS)), Fraction(len(observations), len(GOALS))


if __name__ == "__main__":
    policies = [train(seed) for seed in range(100)]
    matches = sum(p == TARGET for p in policies)
    print(f"Exact policy matches across seeds 0–99: {matches}/100")
    assert matches == len(policies)
    for q, g in product(REQUESTS, GOALS):
        assert render(policies[0][q], g) == {
            "direct": None, "fan": g[0], "beam": g[1]}[q]
    for queries in [(), ("direct",), ("fan",), ("beam",),
                    ("fan",) * 32, ("beam",) * 32, ("fan", "beam")]:
        actual, optimum = evaluate(policies[0], queries)
        expected = Fraction(4 ** len(set(queries) - {"direct"}), 16)
        assert actual == optimum == expected
        print(f"{'+'.join(dict.fromkeys(queries)) or 'alone':10} "
              f"turns={len(queries):2}  success={actual}  optimal={optimum}")
