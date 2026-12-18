# Research 1 — held-out evaluation report

Source: system-csprng(/dev/urandom, single serial handle).  Held-out rows: 100,000 (97 batches of 1,024 and one of 672), generated and scored once after the manifest was sealed.

| Classifier | K | Excess | Accuracy | Advantage (pp) | Individual 95% (pp) | Simultaneous 95% (pp) | Expected excess per 100,000 | Excludes +0.5 pp or larger | Excludes −0.5 pp or smaller | Conclusion |
|---|---:|---:|---:|---:|---|---|---|---|---|---|
| A | 49,708 | -292 | 0.49708 | -0.292 | [-0.602380, +0.018397] | [-0.670997, +0.087021] | [-671.0, +87.0] | yes | no | Inconclusive for this classifier at the stated budget. |
| B | 50,238 | +238 | 0.50238 | +0.238 | [-0.072398, +0.548384] | [-0.141021, +0.617001] | [-141.0, +617.0] | no | yes | Inconclusive for this classifier at the stated budget. |
| C | 50,106 | +106 | 0.50106 | +0.106 | [-0.204397, +0.416390] | [-0.273019, +0.485010] | [-273.0, +485.0] | yes | yes | Inconclusive for this classifier at the stated budget. |

Classifiers with evidence above chance: none
Classifiers with evidence below chance: none
Inconclusive for the full slate at the stated budget.

## Frozen fits
- A: indicator #322 (distinct low values >= 16), orientation complement; training count 66,118 of 131,072; validation count 16,382 (description only)
- B: ridge, lambda = 1, 337 standardised columns; validation counts 0.01: 16,392, 0.1: 16,388, 1: 16,410, 10: 16,387 (description only)
- C: network 256-32-1, epoch 1 of 8, lr 0.05, batch 512; validation counts per epoch 16,356, 16,315, 16,296, 16,319, 16,330, 16,289, 16,281, 16,221 (description only)

## Controls (development; before the held-out stream was opened)
- planted signal, A: K = 74,953 (gate 74,000–76,000, above chance) — PASS; fit: indicator #0 (bit[0]), orientation value
- planted signal, B: K = 74,953 (gate 60,000–76,000, above chance) — PASS; fit: ridge, lambda = 0.01, 337 standardised columns
- planted signal, C: K = 74,942 (gate 60,000–76,000, above chance) — PASS; fit: network 256-32-1, epoch 6 of 8, lr 0.05, batch 512
- planted signal, A selected the first bit directly: yes
- label permutation, A above: 77 rejections in 10,000 (band 41–129) — PASS
- label permutation, A below: 72 rejections in 10,000 (band 41–129) — PASS
- label permutation, B above: 98 rejections in 10,000 (band 41–129) — PASS
- label permutation, B below: 87 rejections in 10,000 (band 41–129) — PASS
- label permutation, C above: 74 rejections in 10,000 (band 41–129) — PASS
- label permutation, C below: 89 rejections in 10,000 (band 41–129) — PASS
- label permutation, A either direction: 149 rejections in 10,000 (band 106–227) — PASS
- label permutation, B either direction: 185 rejections in 10,000 (band 106–227) — PASS
- label permutation, C either direction: 163 rejections in 10,000 (band 106–227) — PASS
- label permutation, at least one classifier, either direction: 492 rejections in 10,000 (band 106–598) — PASS
- prediction invariance: A/ordinary: 2,048 rows, reverse order, batches of 257 — exact agreement
- prediction invariance: A/planted: 2,048 rows, reverse order, batches of 257 — exact agreement
- prediction invariance: B/ordinary: 2,048 rows, reverse order, batches of 257 — exact agreement
- prediction invariance: B/planted: 2,048 rows, reverse order, batches of 257 — exact agreement
- prediction invariance: C/ordinary: 2,048 rows, reverse order, batches of 257 — exact agreement
- prediction invariance: C/planted: 2,048 rows, reverse order, batches of 257 — exact agreement

## Resource use
- wall total 131.3s of 22500s hard stop; peak resident 1.25 GB of 8 GB
- before-evaluation wall seconds: shared 1.5, A 0.5, B 2.6, C 6.4, perm 120.0 (allowances {'shared': 2400, 'A': 900, 'B': 2400, 'C': 6000, 'perm': 7200})
- during-evaluation wall seconds: shared 0.5, A 0.10, B 0.23, C 0.11 (allowances {'shared': 1500, 'A': 300, 'B': 600, 'C': 1200})
- permutation control consumed 9,000,000,000 bytes (not archived); development bytes archived: 17,413,440 (sets 1–6) + 16,908,672 (fitting)

## Decision rule
K ≥ 50,380: above chance; K ≤ 49,620: below chance; otherwise inconclusive. Equal-tailed Clopper–Pearson intervals at α = 0.05 (individual) and α = 0.05/3 (simultaneous family, Bonferroni); only the simultaneous interval determines the conclusion. Integer decisions from exact binomial tails (120·T(K) < 2^N).

These results concern the frozen classifiers, tags, suffix distribution and budget. Expected excess counts describe means over fresh draws. An inconclusive result leaves open a smaller advantage or better performance by another classifier.

