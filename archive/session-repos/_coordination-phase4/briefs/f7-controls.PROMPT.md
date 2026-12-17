# Development + measurement task: four round-parameterised derivation constructions and a transfer test

You are a numerical-software engineer. Work only inside this git repository; read only files in it:
`arx.py` (32-bit Davies–Meyer ARX reference), `sha256_rounds.py` (a round-parameterised SHA-256
chain: `sha256_rounds(data, rounds)` equals `hashlib.sha256` at 64 rounds; `compress(state, block,
rounds)` is the R-round compression; code authoritative). Web search is allowed; phrase queries as pure
mathematics or as standard-document names ("RFC 5869 test vectors", "RFC 6979 HMAC", "Keccak-f
1600 round constants"), never with application or product names. Interpreter:
`/home/sdancer/neo/.venv/bin/python` (hashlib has `sha3_256`, `shake_256`, `hmac`). Commit as you go.
Deliverables: `constructions.py`, `keccakf.py`, `stats.py`, `run.py`, `results/*.json`, `RESULTS.md`,
`REPORT.md`. Budget: 120 minutes, up to 8 CPUs.

## Four constructions (all: 32-byte secret `sec`, 32-byte public `aux`, 112-byte public `P`, index
## byte `i ∈ {0,1}`; output 32 bytes). `H_R` = SHA-256 with R rounds per compression; `MD_R` = its
## Merkle–Damgård iteration with SHA-256 padding.
A. **Iterated Davies–Meyer (the reference layout).** `X = sec ⊕ MD_R(tag_a ‖ tag_a ‖ aux)` with
   `tag_a = H_R(b"aux")`;   `out(i) = MD_R(tag_n ‖ tag_n ‖ X ‖ P ‖ byte(i))` with `tag_n = H_R(b"tag2")`.
   The input is 145 bytes = 2 blocks + 17 bytes, so the hash is 3 blocks and the index byte sits at
   offset 144 = block 3, byte 16 → schedule word 4, bit 24 of the last block.
B. **Two-layer prefix/suffix (HMAC form).** `out(i) = HMAC-R(K = sec ⊕ aux, M = P ‖ byte(i))`, HMAC
   built from `H_R`.
C. **Single-block expand step.** `PRK = H_R(sec ⊕ aux)`; `out(i) = H_R(PRK ‖ P ‖ byte(i))` (one
   block: 32 + 112 + 1 + padding fits in 2 blocks; record where the index byte lands).
D. **Sponge (Keccak-f[1600] with a round-count parameter, rate 1088, SHA3-256 padding 0x06…0x80).**
   `out(i) = Keccak-R(sec ⊕ aux ‖ P ‖ byte(i))`. Full = 24 rounds. For tables, map to the SHA-256
   scale as `R_256 = round(R·64/24)`.

## Tasks
1. **Self-tests (fixtures computed in code, never hand-typed).** A at R = 64 equals the same formula
   evaluated with `hashlib.sha256`; B at R = 64 equals Python's `hmac` with sha256; C at R = 64 equals
   `hmac.new(PRK, P + bytes([i]) + b"\x01", sha256)` (the RFC 5869 single-block expand step); D at
   R = 24 equals `hashlib.sha3_256` on three inputs each. Print PASS/FAIL per test and exit non-zero
   on failure.
2. **Statistics** at `R ∈ {2,3,4,5,6,7,8,10,12,16,24,32,48,64}` (D: the mapped values), `N = 2^18`
   secrets, fixed `aux`, `P`; null: a random table `T(sec, i) = shake_256(sec ‖ byte(i), 32)` with 8
   "seeds" (8 different domain-separation prefixes), same code path.
   - S1 per-output-bit bias: max |z| over 256 bits (both outputs).
   - S2 byte χ² (32 bytes, 255 df) per output.
   - S3 the pair `(out(0), out(1))`: per-bit bias of the XOR; per-bit bias of the signed 256-bit
     offset `int(out(0)) − int(out(1)) mod 2^256`; modal XOR value count vs null; cross-bit balance
     `Y_k ∧ Y'_k` for matching bits.
   - S4 within-construction: fixed secret, `P` varying by a counter in its first 8 bytes, 2^14
     consecutive pairs: the same S3 statistics on consecutive outputs.
   Floor per statistic = the largest R with real max above the null's q99.9 (over the 8 seeds).
3. **Reduced-round calibration anchors** (must reproduce or the statistics are wrong): A at R ≤ 5
   gives `out(0) = out(1)` identically (the index word is not read within 5 rounds of the last
   block); A at R = 6 gives a signed offset with support 256 (count it); D at R = 1, 2 gives bit-level
   structure far above the null. Report the anchors.
4. **Transfer table**: statistic × construction → floor, with the floor in each construction's own
   R and in the common scale. Classify each statistic that fires anywhere as *transfers* (fires on A,
   B and C at the same R) or *layout-specific* (give the construction and R).

RESULTS.md: the tables; REPORT.md: five sentences on which phase-1-to-3 style statements are facts
about the compression and which are facts about the layout.
No external product or protocol names anywhere in the repository.
