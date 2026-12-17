"""
Fixed constants, one-time data preparation and runtime utilities for the
autoresearch task  cxinv-r8  --  learning to INVERT the 8-round ARX compression function with a known chaining value.  Do not modify (see program.md).

TASK
----
An instance is a 64-byte message block  W[0..15]  (words 0..ROUNDS-1 uniform, the
rest zero) compressed ROUNDS=8 times from a uniform chaining value H:

    S = H + C_R(H, W)                 (Davies-Meyer feed-forward, as in the standard 256-bit ARX function)

The model reads   [BOS] H (32 bytes) S (32 bytes)   and must predict the public
message words   W[0] .. W[ROUNDS-1]   (4*ROUNDS bytes) autoregressively.
The metric val_bpb is the cross-entropy of those bytes in bits per byte (uniform = 8.0).
The proof metrics are exact_rate (all words right) and valid_rate (greedy output is a
preimage:  H + C_R(H, W') == S  for the model's own W').

STRUCTURE (verified by self_test; see TASK.md)
  * ROUNDS <= 8 : W is a deterministic function of (H, S) -- a backward walk recovers
    every word (`walk_invert`).  Bayes floor 0 bpb; a perfect model reaches exact_rate 1.
  * ROUNDS = 8+k: the walk stalls on k unknown 32-bit words (the d-register at times
    4..4+k-1); any assignment of them yields a valid preimage, so each instance has
    2^(32k) preimages, the Bayes floor is 8*k/R bpb and valid_rate is the metric.

Usage:
    python prepare.py                 # one-time: self-test + train pool + val set
    python prepare.py --force
Data is stored in ~/.cache/autoresearch-cxinv-r<ROUNDS>/.
"""

import os
import sys
import math
import time
import struct
import hashlib
import argparse

import numpy as np
import torch

# ---------------------------------------------------------------------------
# Constants (fixed, do not modify)
# ---------------------------------------------------------------------------

ROUNDS = 8                 # rounds per compression function (the full function has 64)
WORD_BYTES = 4
NUM_WORDS = 16             # message words in a block
PREFIX_TOKENS = 1 + 64     # [BOS] H(32 bytes) S(32 bytes)
MAX_SEQ_LEN = PREFIX_TOKENS + ROUNDS * WORD_BYTES - 1   # model input length (= targets length)
TIME_BUDGET = 300           # training time budget in seconds (5 minutes)
EVAL_TOKENS = 2**23         # tokens for val eval = 65536 / (MAX_SEQ_LEN/128) samples (see below)
VAL_SAMPLES = 1 << 16       # 65536 val instances
PREIMAGE_SAMPLES = 1 << 13  # instances for the greedy-decode exact/valid rates
TRAIN_POOL_SAMPLES = 2**21  # training samples generated once (2,097,152)
VAL_SEED = 20261217
TRAIN_SEED = 340
VOCAB_SIZE = 260            # 256 byte tokens + 4 reserved
BOS_TOKEN_ID = 256
NUM_RESERVED = 4
DIGEST_LEN = 32
EVAL_TOKENS = VAL_SAMPLES * MAX_SEQ_LEN

CACHE_DIR = os.path.join(os.path.expanduser("~"), ".cache", f"autoresearch-cxinv-r{ROUNDS}")

# ---------------------------------------------------------------------------
# Reduced-round the standard 256-bit ARX function compression, vectorised over a batch (numpy uint32)
# ---------------------------------------------------------------------------

_K = np.array([
    0x428a2f98, 0x71374491, 0xb5c0fbcf, 0xe9b5dba5, 0x3956c25b, 0x59f111f1, 0x923f82a4, 0xab1c5ed5,
    0xd807aa98, 0x12835b01, 0x243185be, 0x550c7dc3, 0x72be5d74, 0x80deb1fe, 0x9bdc06a7, 0xc19bf174,
    0xe49b69c1, 0xefbe4786, 0x0fc19dc6, 0x240ca1cc, 0x2de92c6f, 0x4a7484aa, 0x5cb0a9dc, 0x76f988da,
    0x983e5152, 0xa831c66d, 0xb00327c8, 0xbf597fc7, 0xc6e00bf3, 0xd5a79147, 0x06ca6351, 0x14292967,
    0x27b70a85, 0x2e1b2138, 0x4d2c6dfc, 0x53380d13, 0x650a7354, 0x766a0abb, 0x81c2c92e, 0x92722c85,
    0xa2bfe8a1, 0xa81a664b, 0xc24b8b70, 0xc76c51a3, 0xd192e819, 0xd6990624, 0xf40e3585, 0x106aa070,
    0x19a4c116, 0x1e376c08, 0x2748774c, 0x34b0bcb5, 0x391c0cb3, 0x4ed8aa4a, 0x5b9cca4f, 0x682e6ff3,
    0x748f82ee, 0x78a5636f, 0x84c87814, 0x8cc70208, 0x90befffa, 0xa4506ceb, 0xbef9a3f7, 0xc67178f2,
], dtype=np.uint32)
_IV = np.array([
    0x6a09e667, 0xbb67ae85, 0x3c6ef372, 0xa54ff53a, 0x510e527f, 0x9b05688c, 0x1f83d9ab, 0x5be0cd19,
], dtype=np.uint32)


def _rotr(x, n):
    return np.right_shift(x, n) | np.left_shift(x, 32 - n)


def compress(state, w, rounds):
    """One reduced-round compression with feed-forward. state: (8, N) uint32;
    w: list of (N,) uint32 message words (len >= rounds). Returns (8, N)."""
    a, b, c, d, e, f, g, h = (s.copy() for s in state)
    for t in range(rounds):
        S1 = _rotr(e, 6) ^ _rotr(e, 11) ^ _rotr(e, 25)
        ch = (e & f) ^ (~e & g)
        t1 = h + S1 + ch + _K[t] + w[t]
        S0 = _rotr(a, 2) ^ _rotr(a, 13) ^ _rotr(a, 22)
        maj = (a & b) ^ (a & c) ^ (b & c)
        t2 = S0 + maj
        h, g, f, e, d, c, b, a = g, f, e, d + t1, c, b, a, t1 + t2
    return np.stack([a, b, c, d, e, f, g, h]) + state


def _pad_words(records):
    """records: (N, L) uint8 -> padded message words (N, nblocks, 16) uint32."""
    N, L = records.shape
    bitlen = 8 * L
    pad_len = (56 - (L + 1) % 64) % 64
    tail = np.zeros((N, 1 + pad_len + 8), dtype=np.uint8)
    tail[:, 0] = 0x80
    tail[:, -8:] = np.frombuffer(struct.pack(">Q", bitlen), dtype=np.uint8)
    padded = np.concatenate([records, tail], axis=1)
    words = np.ascontiguousarray(padded).view(">u4").reshape(N, -1, 16)
    return words.astype(np.uint32)


def expand_schedule(w, rounds):
    """w: list of (N,) uint32 message words (16) -> list of `rounds` words."""
    w = list(w)
    for t in range(16, rounds):
        s0 = _rotr(w[t - 15], 7) ^ _rotr(w[t - 15], 18) ^ np.right_shift(w[t - 15], 3)
        s1 = _rotr(w[t - 2], 17) ^ _rotr(w[t - 2], 19) ^ np.right_shift(w[t - 2], 10)
        w.append(w[t - 16] + s0 + w[t - 7] + s1)
    return w


def digest(records, rounds=ROUNDS):
    """Reduced-round the standard 256-bit ARX function of a batch of byte records (N, L) -> (N, 32) uint8.
    With rounds=64 this is exactly the standard function (checked in self_test)."""
    records = np.ascontiguousarray(records, dtype=np.uint8)
    N = records.shape[0]
    words = _pad_words(records)
    state = np.tile(_IV[:, None], (1, N))
    for i in range(words.shape[1]):
        state = compress(state, expand_schedule([words[:, i, t] for t in range(16)], rounds), rounds)
    return np.ascontiguousarray(state.T).astype(">u4").view(np.uint8).reshape(N, 32)


def words_to_bytes(w):
    """(N, k) uint32 -> (N, 4k) uint8, big-endian."""
    return np.ascontiguousarray(w.astype(">u4")).view(np.uint8).reshape(w.shape[0], -1)


def bytes_to_words(b):
    """(N, 4k) uint8 -> (N, k) uint32, big-endian."""
    return np.ascontiguousarray(b).view(">u4").reshape(b.shape[0], -1).astype(np.uint32)


# ---------------------------------------------------------------------------
# The symbolic reference: backward walk (analysis only; never used by the data path)
# ---------------------------------------------------------------------------

def derive(state0, out, rounds, seeds=None):
    """Fixpoint of the compression identities starting from state_0 and state_R
    (plus optional extra known words {(reg, time): value}).  Returns (words, T1, W):
    words[r][u] for u = 0..rounds, T1[u] for u < rounds, W[u] or None."""
    R = rounds
    words = [[None] * (R + 1) for _ in range(8)]
    for r in range(8):
        words[r][0] = state0[r]
        words[r][R] = out[r]
    for (r, u), v in (seeds or {}).items():
        words[r][u] = v
    T1 = [None] * R
    T2 = [None] * R
    M = 0xFFFFFFFF
    rotr = lambda x, n: ((x >> n) | (x << (32 - n))) & M
    S0 = lambda a: rotr(a, 2) ^ rotr(a, 13) ^ rotr(a, 22)
    S1 = lambda e: rotr(e, 6) ^ rotr(e, 11) ^ rotr(e, 25)

    def setv(r, u, v):
        if words[r][u] is None:
            words[r][u] = v
            return True
        return False

    changed = True
    while changed:
        changed = False
        for u in range(R + 1):
            for r in (0, 1, 2, 4, 5, 6):            # shifts a->b->c->d, e->f->g->h (NOT d->e)
                if words[r][u] is not None and u < R and words[r + 1][u + 1] is None:
                    changed |= setv(r + 1, u + 1, words[r][u])
                if words[r + 1][u] is not None and u >= 1 and words[r][u - 1] is None:
                    changed |= setv(r, u - 1, words[r + 1][u])
        for u in range(R):
            a, b, c = words[0][u], words[1][u], words[2][u]
            if T2[u] is None and None not in (a, b, c):
                T2[u] = (S0(a) + ((a & b) ^ (a & c) ^ (b & c))) & M
                changed = True
            if T1[u] is None and T2[u] is not None and words[0][u + 1] is not None:
                T1[u] = (words[0][u + 1] - T2[u]) & M
                changed = True
            if u >= 1 and T1[u - 1] is not None:
                if T2[u - 1] is not None and words[0][u] is None:
                    changed |= setv(0, u, (T1[u - 1] + T2[u - 1]) & M)
                if words[3][u - 1] is not None and words[4][u] is None:
                    changed |= setv(4, u, (words[3][u - 1] + T1[u - 1]) & M)
            if T1[u] is not None and words[4][u + 1] is not None and words[3][u] is None:
                changed |= setv(3, u, (words[4][u + 1] - T1[u]) & M)
    W = []
    for u in range(R):
        h, e, f, g = words[7][u], words[4][u], words[5][u], words[6][u]
        if None in (T1[u], h, e, f, g):
            W.append(None)
        else:
            W.append((T1[u] - h - S1(e) - ((e & f) ^ (~e & g)) - K_LIST[u]) & M)
    return words, T1, W


K_LIST = [int(k) for k in _K]


def walk_invert(state0, out, rounds):
    """Returns the message words implied by (state_0, S) where S = state_0 + C(state_0, W)
    is the chaining output (feed-forward included).  rounds <= 8: all `rounds` words.
    rounds > 8: None (the walk stalls on `rounds - 8` words, see free_core)."""
    M = 0xFFFFFFFF
    reg_out = [(o - h) & M for o, h in zip(out, state0)]   # register state after the rounds
    W = derive(state0, reg_out, rounds)[2]
    return None if any(x is None for x in W) else W


def free_core(rounds):
    """The words the walk cannot determine at `rounds` > 8: d-register at times 4..4+k-1."""
    k = max(0, rounds - 8)
    return [(3, 4 + i) for i in range(k)]


# ---------------------------------------------------------------------------
# Instance generation
# ---------------------------------------------------------------------------

def build_sequences(n, seed, chunk=1 << 16):
    """Returns (n, MAX_SEQ_LEN + 1) uint16 sequences:
    [BOS] H(32) S(32) W[0..ROUNDS-1](4*ROUNDS).  H and W uniform."""
    rng = np.random.default_rng(seed)
    out = np.empty((n, MAX_SEQ_LEN + 1), dtype=np.uint16)
    for start in range(0, n, chunk):
        end = min(n, start + chunk)
        m = end - start
        H = rng.integers(0, 2**32, size=(m, 8), dtype=np.uint64).astype(np.uint32)
        W = np.zeros((m, NUM_WORDS), dtype=np.uint32)
        W[:, :ROUNDS] = rng.integers(0, 2**32, size=(m, ROUNDS), dtype=np.uint64).astype(np.uint32)
        S = compress(H.T.copy(), [W[:, t].copy() for t in range(NUM_WORDS)], ROUNDS).T
        out[start:end, 0] = BOS_TOKEN_ID
        out[start:end, 1:33] = words_to_bytes(H)
        out[start:end, 33:65] = words_to_bytes(S)
        out[start:end, 65:] = words_to_bytes(W[:, :ROUNDS])
    return out


def pool_path(split):
    return os.path.join(CACHE_DIR, f"{split}_{ROUNDS}r.npy")


def self_test():
    """(1) rounds=64 reproduces hashlib; (2) the torch compression matches numpy;
    (3) the backward walk inverts rounds <= 8 exactly and stalls at rounds-8 words past 8;
    (4) past 8, any assignment of the free core yields valid preimages."""
    rng = np.random.default_rng(1)
    lengths = list(range(0, 130)) + [160, 1000]
    for L in lengths:
        r = rng.integers(0, 256, size=L, dtype=np.uint8)
        got = digest(r[None, :], rounds=64)[0]
        want = np.frombuffer(hashlib.sha256(r.tobytes()).digest(), dtype=np.uint8)
        assert np.array_equal(got, want), f"round-64 mismatch for length {L}"
    print(f"self_test: rounds=64 matches hashlib on {len(lengths)} lengths")
    M = 0xFFFFFFFF
    # (2) torch vs numpy on random instances, full 64 rounds and ROUNDS
    for rounds in (ROUNDS, 64):
        H = rng.integers(0, 2**32, size=(64, 8), dtype=np.uint64).astype(np.uint32)
        W = rng.integers(0, 2**32, size=(64, 16), dtype=np.uint64).astype(np.uint32)
        wl = expand_schedule([W[:, t].copy() for t in range(16)], rounds)
        S_np = compress(H.T.copy(), wl, rounds).T
        S_t = compress_torch(torch.from_numpy(H.astype(np.int64)).T.contiguous(),
                             torch.from_numpy(np.stack(wl).astype(np.int64)), rounds).T.numpy()
        assert np.array_equal(S_np.astype(np.int64), S_t), "torch compression mismatch"
    print("self_test: torch compression matches numpy (rounds 8 and 64)")
    # (3)/(4) walk structure
    for rounds in range(1, 13):
        H = [int(x) for x in rng.integers(0, 2**32, size=8, dtype=np.uint64)]
        W = [int(x) for x in rng.integers(0, 2**32, size=16, dtype=np.uint64)]
        Wfull = W[:rounds] + [0] * (16 - rounds)
        out = [int(x) for x in compress(np.array([H], dtype=np.uint32).T,
                                        [np.array([w], dtype=np.uint32) for w in Wfull], rounds).T[0]]
        got = walk_invert(H, out, rounds)
        core = free_core(rounds)
        if rounds <= 8:
            assert got == W[:rounds], f"walk failed at rounds={rounds}"
        else:
            assert got is None and len(core) == rounds - 8, f"unexpected structure at rounds={rounds}"
            reg_out = [(o - h) & 0xFFFFFFFF for o, h in zip(out, H)]
            for _ in range(5):   # any core assignment -> valid preimage
                seeds = {(r, u): int(rng.integers(0, 2**32, dtype=np.uint64)) for (r, u) in core}
                Wx = derive(H, reg_out, rounds, seeds)[2]
                assert None not in Wx
                full = Wx + [0] * (16 - rounds)
                chk = [int(x) for x in compress(np.array([H], dtype=np.uint32).T,
                                                [np.array([w], dtype=np.uint32) for w in full], rounds).T[0]]
                assert chk == out, "seeded walk did not give a valid preimage"
    print("self_test: walk inverts rounds<=8 exactly; rounds 9..12 have rounds-8 free core words "
          "and every core assignment is a valid preimage")


# ---------------------------------------------------------------------------
# Torch compression (used only for the valid-rate metric)
# ---------------------------------------------------------------------------

MASK32 = 0xFFFFFFFF


def _trotr(x, n):
    return ((x >> n) | (x << (32 - n))) & MASK32


def compress_torch(state, w, rounds):
    """state: (8, B) int64 (values < 2^32); w: (>=rounds, B) int64. Returns (8, B) int64
    = state + C_rounds(state, w).  Matches compress()."""
    a, b, c, d, e, f, g, h = state.clone().unbind(0)
    for t in range(rounds):
        T1 = (h + (_trotr(e, 6) ^ _trotr(e, 11) ^ _trotr(e, 25)) + ((e & f) ^ ((~e) & g))
              + int(_K[t]) + w[t]) & MASK32
        T2 = (_trotr(a, 2) ^ _trotr(a, 13) ^ _trotr(a, 22)) + ((a & b) ^ (a & c) ^ (b & c))
        h, g, f, e, d, c, b, a = g, f, e, (d + T1) & MASK32, c, b, a, (T1 + T2) & MASK32
    return (torch.stack([a, b, c, d, e, f, g, h]) + state) & MASK32


def pack_words_torch(b):
    """(B, 4k) int64 bytes -> (k, B) int64 words, big-endian."""
    B = b.shape[0]
    k = b.shape[1] // 4
    out = torch.zeros((k, B), dtype=torch.int64, device=b.device)
    for j in range(4):
        out |= b[:, j::4].T << (8 * (3 - j))
    return out


# ---------------------------------------------------------------------------
# Runtime utilities (imported by train.py)
# ---------------------------------------------------------------------------

class Tokenizer:
    """Identity byte tokenizer: token id = byte value (0..255); 256.. reserved."""
    bos_token_id = BOS_TOKEN_ID

    @classmethod
    def from_directory(cls, tokenizer_dir=None):
        return cls()

    def get_vocab_size(self):
        return VOCAB_SIZE

    def get_bos_token_id(self):
        return self.bos_token_id

    def encode(self, data):
        if isinstance(data, bytes):
            return list(data)
        return [list(d) for d in data]


def get_token_bytes(device="cpu"):
    tb = torch.ones(VOCAB_SIZE, dtype=torch.int32)
    tb[BOS_TOKEN_ID:] = 0
    return tb.to(device)


def load_pool(split):
    path = pool_path(split)
    assert os.path.exists(path), f"Missing {path}. Run `python prepare.py` first."
    return np.load(path)


def make_dataloader(tokenizer, B, T, split, buffer_size=1000):
    """Infinite iterator over (inputs, targets, epoch) for one split.
    inputs  = seq[:, :-1] (B, MAX_SEQ_LEN); targets = seq[:, 1:] with -1 on the
    64 [H S] positions, so the loss covers exactly the 4*ROUNDS word bytes."""
    assert split in ["train", "val"]
    assert T == MAX_SEQ_LEN, f"sequences have a fixed length of {MAX_SEQ_LEN} tokens"
    pool = load_pool(split)
    N = pool.shape[0]
    assert pool.shape[1] == T + 1
    cpu_buffer = torch.empty(2 * B * T, dtype=torch.long, pin_memory=True)
    gpu_buffer = torch.empty(2 * B * T, dtype=torch.long, device="cuda")
    cpu_inputs = cpu_buffer[:B * T].view(B, T)
    cpu_targets = cpu_buffer[B * T:].view(B, T)
    inputs = gpu_buffer[:B * T].view(B, T)
    targets = gpu_buffer[B * T:].view(B, T)
    rng = np.random.default_rng(0)
    order = np.arange(N)
    pos, epoch = 0, 1
    while True:
        if pos + B > N:
            if split == "train":
                rng.shuffle(order)
                epoch += 1
            pos = 0
        idx = order[pos:pos + B]
        pos += B
        seq = pool[idx]  # (B, T+1) uint16
        torch.cuda.current_stream().synchronize()  # previous H2D copy has landed
        cpu_inputs.copy_(torch.from_numpy(seq[:, :-1].astype(np.int64)))
        tgt = torch.from_numpy(seq[:, 1:].astype(np.int64))
        tgt[:, :PREFIX_TOKENS - 1] = -1
        cpu_targets.copy_(tgt)
        gpu_buffer.copy_(cpu_buffer, non_blocking=True)
        yield inputs, targets, epoch


# ---------------------------------------------------------------------------
# Evaluation (DO NOT CHANGE -- val_bpb is the fixed metric; the rest are diagnostics)
# ---------------------------------------------------------------------------

@torch.no_grad()
def evaluate_bpb(model, tokenizer, batch_size):
    """Bits per byte of the 4*ROUNDS word bytes given (H, S), on the fixed val set.
    Uniform guessing = 8.0.  The (H, S) target positions carry -1 and are skipped."""
    val_loader = make_dataloader(tokenizer, batch_size, MAX_SEQ_LEN, "val")
    steps = EVAL_TOKENS // (batch_size * MAX_SEQ_LEN)
    total_nats = 0.0
    total_bytes = 0
    for _ in range(steps):
        x, y, _ = next(val_loader)
        loss_flat = model(x, y, reduction='none').view(-1).float()
        mask = (y.view(-1) >= 0)
        total_nats += (loss_flat * mask).sum().item()
        total_bytes += mask.sum().item()
    return total_nats / (math.log(2) * total_bytes)


@torch.no_grad()
def evaluate_breakdown(model, tokenizer, batch_size):
    """Teacher-forced diagnostics: per-word bpb and exact-word rate, byte accuracy."""
    val_loader = make_dataloader(tokenizer, batch_size, MAX_SEQ_LEN, "val")
    steps = EVAL_TOKENS // (batch_size * MAX_SEQ_LEN)
    R = ROUNDS
    nats = np.zeros(R); cnt = np.zeros(R); word_ok = np.zeros(R); byte_ok = 0.0; n_bytes = 0
    for _ in range(steps):
        x, y, _ = next(val_loader)
        logits = model(x)
        pred = logits[:, PREFIX_TOKENS - 1:, :].argmax(-1)     # logits[i] predicts targets[i]
        tgt = y[:, PREFIX_TOKENS - 1:]                         # (B, 4R) true bytes
        loss = torch.nn.functional.cross_entropy(
            logits[:, PREFIX_TOKENS - 1:, :].float().reshape(-1, logits.size(-1)),
            tgt.reshape(-1), reduction='none').view_as(tgt).float()
        for wi in range(R):
            sl = slice(wi * 4, (wi + 1) * 4)
            nats[wi] += loss[:, sl].sum().item()
            cnt[wi] += 4 * tgt.shape[0]
            word_ok[wi] += (pred[:, sl] == tgt[:, sl]).all(-1).sum().item()
        byte_ok += (pred == tgt).sum().item()
        n_bytes += tgt.numel()
    out = {"byte_acc": float(byte_ok / n_bytes)}
    for wi in range(R):
        out[f"bpb_w{wi}"] = float(nats[wi] / (math.log(2) * cnt[wi]))
        out[f"wordexact_w{wi}"] = float(word_ok[wi] / (cnt[wi] / 4))
    out["word_exact_rate"] = float(word_ok.sum() / (cnt.sum() / 4))
    return out


@torch.no_grad()
def evaluate_preimages(model, tokenizer, batch_size, n_samples=None):
    """The proof metrics.  Greedy autoregressive decoding from [BOS] H S; the model's own
    output W' is checked against the function:  valid  iff  H + C_R(H, W') == S,
    exact iff W' == W.  Decoding runs at the fixed MAX_SEQ_LEN (right padding is causal-
    masked) so the compiled model never recompiles."""
    n = (n_samples or PREIMAGE_SAMPLES)
    B = batch_size
    n = (n // B) * B
    pool = load_pool("val")
    assert n <= pool.shape[0]
    n_valid = n_exact = n_words = n_words_true = 0
    for start in range(0, n, B):
        seq = pool[start:start + B]
        x = torch.zeros((B, MAX_SEQ_LEN), dtype=torch.long, device="cuda")
        x[:, :PREFIX_TOKENS] = torch.from_numpy(seq[:, :PREFIX_TOKENS].astype(np.int64)).cuda()
        Hb = torch.from_numpy(seq[:, 1:33].astype(np.int64)).cuda()
        Sb = torch.from_numpy(seq[:, 33:65].astype(np.int64)).cuda()
        Wb = torch.from_numpy(seq[:, PREFIX_TOKENS:].astype(np.int64)).cuda()
        preds = []
        for i in range(ROUNDS * 4):
            logits = model(x)
            nxt = logits[:, PREFIX_TOKENS - 1 + i].argmax(-1)
            preds.append(nxt)
            if PREFIX_TOKENS + i < MAX_SEQ_LEN:
                x[:, PREFIX_TOKENS + i] = nxt
        Wpb = torch.stack(preds, 1)                      # (B, 4R) the model's own output
        Hw, Sw, Wpw, Wtw = (pack_words_torch(t) for t in (Hb, Sb, Wpb, Wb))
        check = compress_torch(Hw, Wpw, ROUNDS)
        valid = (check == Sw).all(0)
        word_true = (Wpw == Wtw).all(0)
        n_valid += valid.sum().item()
        n_exact += (valid & word_true).sum().item()
        n_words += word_true.numel()
        n_words_true += word_true.sum().item()
    return {"valid_rate": n_valid / n, "exact_rate": n_exact / n, "word_true_rate": n_words_true / n_words}


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Prepare data for the cxinv autoresearch task")
    parser.add_argument("--force", action="store_true", help="Regenerate pools even if present")
    parser.add_argument("--train-samples", type=int, default=TRAIN_POOL_SAMPLES)
    args = parser.parse_args()

    print(f"Cache directory: {CACHE_DIR}")
    print(f"ROUNDS={ROUNDS}: seq={MAX_SEQ_LEN + 1} tokens ([BOS] H S W[0..{ROUNDS - 1}]); "
          f"Bayes floor {0.0 if ROUNDS <= 8 else 8.0 * (ROUNDS - 8) / ROUNDS:.3f} bpb")
    self_test()
    os.makedirs(CACHE_DIR, exist_ok=True)
    for split, n, seed in [("val", VAL_SAMPLES, VAL_SEED), ("train", args.train_samples, TRAIN_SEED)]:
        path = pool_path(split)
        if os.path.exists(path) and not args.force:
            print(f"{split}: already generated at {path}")
            continue
        t0 = time.time()
        seq = build_sequences(n, seed)
        np.save(path, seq)
        print(f"{split}: {n} samples in {time.time() - t0:.1f}s -> {path}")
    # spot-check the stored data against the symbolic walk (rounds <= 8) or the function
    va = np.load(pool_path("val"))[:64]
    Hw = bytes_to_words(va[:, 1:33].astype(np.uint8)); Sw = bytes_to_words(va[:, 33:65].astype(np.uint8))
    Ww = bytes_to_words(va[:, PREFIX_TOKENS:].astype(np.uint8))
    wl = [Ww[:, t] for t in range(ROUNDS)] + [np.zeros(64, np.uint32)] * (16 - ROUNDS)
    chk = compress(Hw.T.copy(), wl, ROUNDS).T
    assert np.array_equal(chk, Sw), "stored (H, S, W) inconsistent with the compression function"
    if ROUNDS <= 8:
        assert all(walk_invert(list(map(int, Hw[i])), list(map(int, Sw[i])), ROUNDS) == list(map(int, Ww[i]))
                   for i in range(64)), "symbolic walk does not reproduce stored W"
    print("Done! Ready to train.")
