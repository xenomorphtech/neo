# neo

Open the [local research wiki](wiki/index.html) to explore the topic map, search notes and Lean declarations, and track evidence and open questions. Run `python3 wiki/build.py` after adding research.

Formal (Lean 4 + Mathlib) and empirical analysis of the BIP-340 synthetic-nonce construction.
Start with REPORT.md; artifact index in archive/ARCHIVE.md.

The [mathematical research programme](theory/README.md) covers simultaneous divergence losses, measurement design and stability.

The [finite geometry studies](information-and-geometry.md) cover nonlinear coordinate changes, information retention and the cost of prediction. Run `python3 geometry/verify.py` to check the standalone Lean library and finite examples.

[Research 1](research/research_1/README.md) measures whether a bounded classifier can tell which of two public tags produced `SHA256(tag ‖ R)` from the digest alone: a protocol designed by three astra turns (proposer → ideator → critic), frozen, run once on 100,000 held-out digests — all three classifiers inconclusive — and reviewed by a fourth.

[Follow-up results and Lean proofs](research/research_1/FOUNDATIONS.md) cover the full-digest evaluations and the separate structural analysis through round 24.

[What can an observation tell us?](research/research_1/INFORMATION.md) connects the neo2, neo3 and neo4 results on support overlap, finite maps and repeated observations.
