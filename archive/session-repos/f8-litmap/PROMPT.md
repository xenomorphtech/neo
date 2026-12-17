# Literature map: where a set of mathematical techniques on the SHA-256 compression function stand

You are a mathematician doing a literature survey. This is a read-only task: write only
`LITERATURE_MAP.md` and `refs.bib` in this git repository. Web search is ON and required. Query by
technique and author names, and by the primitive's name (SHA-256, SHA-2, Keccak, Speck, SIMON,
Serpent, MD5, SHA-1) when a round frontier is needed. Keep your own writing to mathematics: say
"prescribed-offset probability", "structural distinguisher", "frontier", not application vocabulary.
Budget: 60 minutes.

## Context (one paragraph, no more)
An ongoing study examines the Davies–Meyer compression of SHA-256 as a keyed map: a uniform secret
256-bit state and a chosen 512-bit block; two evaluations from the same state with blocks that differ
in one bit (an index byte). Exact structure is known for ≤ 2 "active rounds" after the bit enters
(a signed-offset law with support 256), sampling bounds exist from 3 active rounds, and a probe of
37 structured block pairs at 64 rounds over 2^22 states is null. The survey's job is to say, for each
technique, what the published state of the art is and what this secret-state, fixed-one-bit-related-
block setting adds that the published work does not cover.

## Techniques (one table row each, 12 rows)
1. Signed-bit / signed-offset propagation in modular addition with rotation-XOR projections
   (Lipmaa–Moriai 2004; De Cannière–Rechberger "signed differences"; "xor-linear rotr-add" laws).
2. Carry-chain and T-function view of addition + rotation (Klimov–Shamir "T-functions"; "bit-conditional
   structure of ARX"); exact bit-conditional / "carry" lemmas for the SHA-2 step function.
3. Additive characters of Z/2^n (Fourier over Z/2^32) applied to ARX: modular correlation of addition
   and rotation; any published spectrum of the SHA-2 step function or of MD/SHA-2 compressions.
4. Nonlinear invariants (Todo–Leander–Sasaki 2016; Beierle–Canteaut–Leander 2017) and invariant
   subspaces (Leander et al. 2011) — applicability to ARX with round constants.
5. Rotational-XOR (Ashur–Liu 2017) and rotational analysis with constants (Khovratovich–Nikolić–
   Rechberger 2008; "rotational relaxations"): what constants do to the rotational property.
6. Learned distinguishers on ARX (Gohr 2019; Benamira et al. 2021 on Speck; "neural" follow-ups
   2022–2025), especially any work with a SECRET state / unknown input relation, and any on SHA-2.
7. Functional graph / cycle structure of iterated compressions and permutations (Flajolet–Odlyzko
   random mappings; "cycles of hash functions"; functional graphs of reduced-round primitives).
8. Meet-in-the-middle / biclique preimage work on SHA-256 (Sasaki–Aoki; Espinosa; Knellwolf–Meier;
   Li et al.; the "biclique" line), the published step counts, and the free-word budget logic.
9. Secret-prefix MAC / NMAC / HMAC PRF security of SHA-256 compressions (Bellare–Canetti–Krawczyk
   1996; Kim–Biryukov–Preneel–Vandewalle 2003; related-key results on HMAC-SHA-2); also the
   "related-key" and "known-key" distinguisher lines on SHA-2 / SHACAL-2.
10. Hidden-unknown thresholds (Boneh–Venkatesan 1996; Nguyen–Shparlinski), bounded-error
    modular systems, Wagner's k-sum (2002), and the ROS problem (Benhamouda–Lepoint–Loss–Orrù–
    Raykova 2021): exact thresholds and cost formulas, including the lattice-based ROS solver's
    regime.
11. Reduced-word-size ("toy width") analyses of ARX primitives and what is known about width
    scaling of structural properties (small-variant studies of SIMON/Speck, "toy" SHA analyses,
    scaling arguments).
12. Reduced-round SHA-256 structural results: the frontier table — prescribed-offset results
    (including free-start variants), structural linear relations, integral / zero-sum structure,
    impossible-offset structure, and the best known round counts for each, with the 2020–2026 updates.

## Deliverable
`LITERATURE_MAP.md`: one table — technique | nearest paper(s) with year | what it measures or proves |
frontier on SHA-256's compression (rounds, or "n/a") | key formula | what the secret-state,
one-bit-related-block setting adds that the paper does not cover — followed by a short list of
"techniques with no published analogue to our setting". Mark each entry **verified** (you read the
abstract or paper this session) or **memory** (not verified). `refs.bib` with the verified entries.
