# Measurement task: exhaustive enumeration of a four-block iterated ARX map at word width 3–5

You are a numerical-software engineer. Work only inside this git repository; read only files in it:
`arxw.py` (width-parameterised ARX map; `--selftest`; code authoritative), `WIDTH.md`. Web search is
allowed for implementation questions only (numpy batching, exact histogram counting), never with
application or product names. Interpreter: `/home/sdancer/neo/.venv/bin/python` (numpy, scipy).
Commit as you go. Deliverables: `layout.py`, `exhaustive.py`, `results/*.json`, `RESULTS.md`,
`REPORT.md`. Budget: 120 minutes, up to 8 CPUs. Never run anything longer than ~5 s in the
foreground; use `nohup … > log 2>&1 &` and poll.

## The map (word-oriented, width u)
`compress(s, B, R)` from `arxw.py` with the full R = 64 rounds at every width. A four-block iterated
map `A(sec, idx)` on a secret `sec ∈ (Z/2^u)^8`, a public `aux ∈ (Z/2^u)^8`, a public `P ∈ (Z/2^u)^28`
and a one-word index `idx`:
- `tag_a = compress(IV, [1,0,0,0,0,0,0,0] + [0]*8, 64)`, `tag_n = compress(IV, [2,0,…,0] + [0]*8, 64)`
  (public states).
- `X = sec ⊕ MD(tag_a ‖ tag_a ‖ aux)` where `MD` is the iterated map with the padding below.
- `A(sec, idx) = MD(tag_n ‖ tag_n ‖ X ‖ P ‖ [idx])`.
Padding for a message of `L` words: append `[top]`, then zeros, then one length word (`L mod 2^u`),
to the next multiple of 16. So the second message has `L = 8+8+8+28+1 = 53` words → four blocks, and
`idx` is word 4 of block 3 (the same geometry as a byte-index at byte 16 of the last block).
`idx ∈ {0, 2^(3u div 4)}` (bit `3u/4` of the word; at u = 32 this is bit 24).
Fix `aux`, `P` once (seeded) and record them.

## Tasks
1. Self-check: `arxw.py --selftest` prints `OK`; `layout.py` reproduces at `u = 32` (sample 8 secrets)
   the byte-oriented formula: `X = sec ⊕ MD_R(tag_a‖tag_a‖aux)` and `MD_R(tag_n‖tag_n‖X‖P‖byte(i))`
   with bytes (tags = SHA-256(b"aux"), SHA-256(b"tag2"), `aux` 32 bytes, `P` 112 bytes) using
   `hashlib`-free pure-Python evaluation of the same formula is NOT required — instead verify the
   word-count arithmetic (53 words, idx at block 3 word 4) and print it.
2. **Exact at u = 3 (2^24 secrets) and u = 4 (2^32 secrets, batched; report wall time)**, full 64
   rounds: (a) the distribution of `A(sec, 0)` over all secrets: support, top-1, `P₂`, per-word
   marginal counts — it should be exactly uniform (the iterated map is a bijection of `sec` through
   rounds 0–7 of block 1 and a bijection of the state afterwards); confirm and state the exact
   counts; (b) the pair `(A(sec,0), A(sec,1))`: the exact word-wise offset distribution
   `A(sec,0) − A(sec,1) mod 2^u`: support, top-1 mass and value, `P₂`, entropy; the exact number of
   secrets with `A(sec,0) = A(sec,1)`; (c) the scalar `k = int(A(sec,0)) mod p_u` with `p_u` the
   largest prime below `2^(8u−1)`: exact distribution over all secrets, total variation from uniform.
3. **u = 5**: 2^24 sampled secrets (secrets uniform; everything else exact), same summaries with
   standard errors; note that exhaustive 2^40 is out of budget.
4. **Reduced rounds** at u = 3, 4: repeat (b) for R ∈ {4, 5, 6, 7, 8, 10, 12, 16, 24, 32, 48, 64}
   rounds per block: support, top-1, `P₂` of the offset; the first R at which the support exceeds
   `2^(8u−1)`; the first R at which `P₂` is within a factor 2 of the uniform reference `2^(−8u)`.
5. **Reference**: for one seeded random table `T: {0,1}^{8u} → (Z/2^u)^8` at u = 4, the offset of
   `T(sec)` and `T(sec)` over a random secret is 0; between two tables uniform — verify with the
   same summary code.

RESULTS.md: tables (u, R) → (support, top-1, −log₂ P₂, equal-output count, TV of k); REPORT.md: five
sentences on what the full-round pair distribution looks like at the widths where it is exact.
No application, product or protocol names anywhere in the repository.


## Hard constraints
- Never run a command longer than ~5 s in the foreground exec; every long computation runs under `nohup <cmd> > <name>.log 2>&1 < /dev/null &` and is polled with short execs. Use at most 4 worker processes (another job is using the machine). Commit after each completed item.
