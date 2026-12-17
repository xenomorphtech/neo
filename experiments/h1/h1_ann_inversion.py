#!/usr/bin/env python3
"""H1 — learned inversion of the keyed compression: can a network read the *input* off the *output*
at more active rounds than every canonical lens (floors 6–8 active rounds, REPORT §30) allows?

Object (arxw conventions, word width u, R rounds, Davies–Meyer feedforward included):

    Y = compress(S, B, R),   B = [m_0 .. m_7, top, 0 x 6, len]       (message block of the layout)

Two inference tasks, both read by a network from the raw bits of Y:

  msg   fixed secret chaining state S (one key per dataset, unknown to the model), the eight public
        message words m uniform per sample.  Labels: the 8u bits of m.  Word j enters at round j and
        again through the schedule from round 16, so at R <= 16 word j has r = R - j active rounds and
        words j >= R are *inactive*: they do not touch Y and are an in-run chance control.
        (With a fresh uniform S per sample the task is impossible by the one-time-pad theorem of
        g2_transfer `otp`; the fixed key is what makes the question non-trivial — and it is the
        signer's situation: one key, many public messages.)
  key   S uniform per sample, m uniform per sample and *given to the model* with Y.  Labels: the 8u
        bits of S.  Every bit of S has R active rounds.

Null: the same pipeline with Y replaced by independent uniform words (a random table on (S, m)).
Control (transfer): the msg model trained under key 1 is scored on data from key 2.

Statistics: held-out per-label-bit accuracy with N_test = 2^17 (sigma = 1/(2 sqrt N) = 0.00138).
A run's statistic is max over label bits; the null runs give the reference distribution of that
maximum (sqrt(2 ln 64) sigma ~ 2.9 sigma for 64 bits, ~3.3 sigma for 256).  A bit is *read* when
its accuracy exceeds 0.5 + 5 sigma (0.5069) and the inactive-word control of the same run is at chance.

Models: `mlp` — residual MLP, 3 blocks x 1024, BatchNorm, ReLU, multi-label BCE (Gohr-style
dense head without the convolutional front end; the input has no translation structure to exploit);
`emb` — the same body behind a
learned byte-embedding front end (every function of one output byte is linear in the features);
`add` — additive model over output bytes (a learned 256-table per byte position, summed: every function of
one byte, no cross-byte interaction); `embreg` — a small weight-decayed embedding MLP (256 x 2);
`linear` — one logistic layer per label bit on the output bits, i.e. the best GF(2)-affine-in-the-
features predictor: the classical linear-correlation lens, reported alongside (rule 7).
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from arxw import ARX, compress_batch  # noqa: E402

RESULTS = HERE.parent / "results"
SEED = 20261216
N_TEST = 1 << 17


# ----------------------------------------------------------------------------- compression over (S, B) batches

def compress_batch2(S, Bw, R, u=32, scale="floor"):
    """Davies–Meyer compress with BOTH the state S (N,8) and the block Bw (N,16) varying per row.
    uint32 in, uint32 out; identical to arxw.compress_batch + feedforward when Bw is constant."""
    A = ARX(u, scale)
    m = np.uint32(A.mask)

    def rotr(v, n):
        n %= u
        return v if n == 0 else ((v >> np.uint32(n)) | (v << np.uint32(u - n))) & m

    w = [Bw[:, i].copy() for i in range(16)]
    ga, gb, gc = A.g0
    gd, ge, gf = A.g1
    for t in range(16, max(16, R)):
        s0 = rotr(w[t - 15], ga) ^ rotr(w[t - 15], gb) ^ (w[t - 15] >> np.uint32(gc))
        s1 = rotr(w[t - 2], gd) ^ rotr(w[t - 2], ge) ^ (w[t - 2] >> np.uint32(gf))
        w.append((w[t - 16] + s0 + w[t - 7] + s1) & m)
    a, b, c, d, e, f, g, h = (S[:, i].copy() for i in range(8))
    r1, r2, r3 = A.s1r
    q1, q2, q3 = A.s0r
    for t in range(R):
        S1_ = rotr(e, r1) ^ rotr(e, r2) ^ rotr(e, r3)
        ch = (e & f) ^ ((~e) & g)
        t1 = (h + S1_ + ch + np.uint32(A.K[t]) + w[t]) & m
        S0 = rotr(a, q1) ^ rotr(a, q2) ^ rotr(a, q3)
        maj = (a & b) ^ (a & c) ^ (b & c)
        t2 = (S0 + maj) & m
        a, b, c, d, e, f, g, h = (t1 + t2) & m, a, b, c, (d + t1) & m, e, f, g
    out = np.stack([a, b, c, d, e, f, g, h], 1)
    return (out + S) & m


def message_block(M, u):
    """M (N,8) message words -> (N,16) block: m || top || 0 x 6 || len (len = 32u bits, as arxw.PAD)."""
    A = ARX(u)
    N = M.shape[0]
    B = np.zeros((N, 16), dtype=np.uint32)
    B[:, :8] = M
    B[:, 8] = A.top
    B[:, 15] = np.uint32(32 * u & A.mask)
    return B


def to_bits(W, u):
    """(N, k) words of u bits -> (N, k*u) uint8 bits, word-major, LSB first."""
    N, k = W.shape
    shifts = np.arange(u, dtype=np.uint32)
    return ((W[:, :, None] >> shifts[None, None, :]) & 1).astype(np.uint8).reshape(N, k * u)


# ----------------------------------------------------------------------------- datasets

FIXED_PUBLIC = [0x6A09E667, 0xBB67AE85, 0x3C6EF372, 0xA54FF53A, 0x510E527F, 0x9B05688C, 0x1F83D9AB, 0x5BE0CD19]


def draw_messages(rng, u, N, vary, u_mask):
    """(N, 8) message words: words 0..vary-1 uniform, the rest fixed public constants (IV words)."""
    M = np.broadcast_to(np.array([v & u_mask for v in FIXED_PUBLIC], dtype=np.uint32), (N, 8)).copy()
    M[:, :vary] = rng.integers(0, 1 << u, size=(N, vary), dtype=np.uint32)
    return M


def pack_ids(M, u, vary):
    ids = np.zeros(M.shape[0], dtype=np.uint64)
    for j in range(vary):
        ids = (ids << np.uint64(u)) | M[:, j].astype(np.uint64)
    return ids


def make_dataset(task, u, R, N, seed, key_seed=0, null=False, scale="floor", vary=8, n_test=None):
    """Returns X words (N, kx) uint32, L bits (N, dl) uint8, meta dict.
    msg task: words 0..vary-1 of the message vary; the last n_test rows are TEST rows whose varying
    words never occur among the first N - n_test (training) rows — accuracy on them is interpolation,
    never recall.  (With vary*u <= 40 this matters: at u = 8, vary = 3, 2^20 draws cover 6 % of 2^24.)"""
    rng = np.random.default_rng([SEED, seed, u, R, hash(task) & 0xFFFF, int(null), vary])
    q = 1 << u
    u_mask = q - 1
    if task == "msg":
        n_test = n_test or 0
        n_train = N - n_test
        M = draw_messages(rng, u, n_train, vary, u_mask)
        if n_test:
            train_ids = np.unique(pack_ids(M, u, vary))
            tests = []
            got = 0
            while got < n_test:
                C = draw_messages(rng, u, n_test, vary, u_mask)
                keep = ~np.isin(pack_ids(C, u, vary), train_ids)
                C = C[keep]
                tests.append(C); got += C.shape[0]
            M = np.concatenate([M] + tests, 0)[:N]
        krng = np.random.default_rng([SEED, 777, key_seed, u])
        key = krng.integers(0, q, size=8, dtype=np.uint32)
        S = np.broadcast_to(key, (N, 8)).copy()
        labels_words, feat_words = M, None
        meta = dict(key=[int(v) for v in key], vary=vary, unique_train_inputs=int(len(np.unique(pack_ids(M[:n_train], u, vary)))))
    elif task == "key":
        M = draw_messages(rng, u, N, vary, u_mask)
        S = rng.integers(0, q, size=(N, 8), dtype=np.uint32)
        labels_words, feat_words = S, M
        meta = dict(vary=vary)
    else:
        raise ValueError(task)
    B = message_block(M, u)
    if null:
        Y = rng.integers(0, q, size=(N, 8), dtype=np.uint32)
    else:
        Y = compress_batch2(S, B, R, u, scale)
    Xw = Y if feat_words is None else np.concatenate([Y, feat_words], 1)
    L = to_bits(labels_words, u)
    return Xw, L, meta


# ----------------------------------------------------------------------------- models

def _torch():
    import torch
    return torch


class ResMLP:  # thin wrapper so the module has no torch import at load time
    def __new__(cls, d_in, d_out, width=1024, depth=3):
        torch = _torch()
        nn = torch.nn

        class Block(nn.Module):
            def __init__(self, w):
                super().__init__()
                self.l1 = nn.Linear(w, w); self.b1 = nn.BatchNorm1d(w)
                self.l2 = nn.Linear(w, w); self.b2 = nn.BatchNorm1d(w)

            def forward(self, x):
                y = torch.relu(self.b1(self.l1(x)))
                y = self.b2(self.l2(y))
                return torch.relu(x + y)

        class Net(nn.Module):
            def __init__(self):
                super().__init__()
                self.inp = nn.Sequential(nn.Linear(d_in, width), nn.BatchNorm1d(width), nn.ReLU())
                self.blocks = nn.Sequential(*[Block(width) for _ in range(depth)])
                self.out = nn.Linear(width, d_out)

            def forward(self, x):
                return self.out(self.blocks(self.inp(x)))

        return Net()


def to_bytes(W, u):
    """(N, k) words of u bits -> (N, k*ceil(u/8)) byte indices, word-major, low byte first."""
    nb = (u + 7) // 8
    shifts = (8 * np.arange(nb)).astype(np.uint32)
    return ((W[:, :, None] >> shifts[None, None, :]) & 0xFF).astype(np.int64).reshape(W.shape[0], -1)


class EmbMLP:
    """Byte-embedding front end (one learned 64-vector per (position, byte value)) + ResMLP.
    Any function of a single byte is linear in these features; the bit encoding is a special case."""
    def __new__(cls, n_pos, d_out, d_emb=64, width=1024, depth=3):
        torch = _torch()
        nn = torch.nn

        class Net(nn.Module):
            def __init__(self):
                super().__init__()
                self.emb = nn.Embedding(256 * n_pos, d_emb)
                self.register_buffer("offs", torch.arange(n_pos) * 256)
                self.body = ResMLP(n_pos * d_emb, d_out, width, depth)

            def forward(self, idx):
                return self.body(self.emb(idx + self.offs).flatten(1))

        return Net()


class AddModel:
    """Additive model over bytes: logit(bit) = sum_j f_j(byte_j) with f_j a learned 256-entry table per
    (position, label bit) — every function of ONE output byte, summed over bytes.  Strictly contains
    `linear` on bits; no interactions between bytes."""
    def __new__(cls, n_pos, d_out):
        torch = _torch()
        nn = torch.nn

        class Net(nn.Module):
            def __init__(self):
                super().__init__()
                self.emb = nn.EmbeddingBag(256 * n_pos, d_out, mode="sum")
                self.bias = nn.Parameter(torch.zeros(d_out))
                self.register_buffer("offs", torch.arange(n_pos) * 256)
                nn.init.zeros_(self.emb.weight)

            def forward(self, idx):
                return self.emb(idx + self.offs) + self.bias

        return Net()


def featurize(Xw, u, model):
    if model in ("mlp", "linear"):
        return to_bits(Xw.astype(np.uint32), u)
    if model in ("emb", "add", "embreg"):
        return to_bytes(Xw.astype(np.uint32), u)
    raise ValueError(model)


def train_eval(Xw, L, u, model="mlp", epochs=20, batch=4096, lr=1e-3, device=None, seed=0, n_test=N_TEST,
               X_extra=None, L_extra=None, verbose=False, amp=True):
    """Train on the first rows, evaluate per-bit accuracy on the last n_test rows. Returns dict."""
    torch = _torch()
    torch.manual_seed(seed)
    device = device or ("cuda" if torch.cuda.is_available() else "cpu")

    def to_dev(Xw_):
        X = featurize(Xw_, u, model)
        t = torch.from_numpy(X).to(device)
        return t if model in ("emb", "add", "embreg") else t.float().mul_(2).sub_(1)  # bits -> ±1

    Xt = to_dev(Xw)
    Lt = torch.from_numpy(L).to(device)  # uint8 on device; cast per batch (2^23 x 256 floats would not fit)
    n = Xw.shape[0] - n_test
    Xtr, Ltr, Xte, Lte = Xt[:n], Lt[:n], Xt[n:], Lt[n:]
    d_in, d_out = Xt.shape[1], L.shape[1]
    if model == "mlp":
        net = ResMLP(d_in, d_out).to(device)
    elif model == "emb":
        net = EmbMLP(d_in, d_out).to(device)
    elif model == "embreg":  # small, regularised variant: width 256, depth 2, weight decay set below
        net = EmbMLP(d_in, d_out, d_emb=32, width=256, depth=2).to(device)
    elif model == "add":
        net = AddModel(d_in, d_out).to(device)
    elif model == "linear":
        net = torch.nn.Linear(d_in, d_out).to(device)
    else:
        raise ValueError(model)
    wd = {"embreg": 1e-4, "add": 1e-5}.get(model, 0.0)
    opt = torch.optim.AdamW(net.parameters(), lr=lr, weight_decay=wd) if wd else torch.optim.Adam(net.parameters(), lr=lr)
    steps = epochs * ((n + batch - 1) // batch)
    sched = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=lr, total_steps=steps, pct_start=0.1)
    lossf = torch.nn.BCEWithLogitsLoss()
    t0 = time.time()
    for ep in range(epochs):
        net.train()
        perm = torch.randperm(n, device=device)
        tot = torch.zeros((), device=device)
        for i in range(0, n, batch):
            idx = perm[i:i + batch]
            if idx.numel() < 2:
                continue
            opt.zero_grad(set_to_none=True)
            with torch.autocast(device_type="cuda", dtype=torch.bfloat16, enabled=(device == "cuda" and amp)):
                logits = net(Xtr[idx])
            loss = lossf(logits.float(), Ltr[idx].float())
            loss.backward()
            opt.step(); sched.step()
            tot += loss.detach() * idx.numel()
        if verbose:
            print(f"    ep {ep + 1}/{epochs} loss {tot.item() / n:.4f}", flush=True)

    def evaluate(Xe, Le):
        net.eval()
        correct = torch.zeros(d_out, device=device)
        with torch.no_grad():
            for i in range(0, Xe.shape[0], 1 << 15):
                with torch.autocast(device_type="cuda", dtype=torch.bfloat16, enabled=(device == "cuda" and amp)):
                    lg = net(Xe[i:i + (1 << 15)])
                p = (lg.float() > 0)
                correct += (p == Le[i:i + (1 << 15)].bool()).float().sum(0)
        return (correct / Xe.shape[0]).cpu().numpy()

    acc = evaluate(Xte, Lte)
    out = dict(acc_bits=[float(a) for a in acc], n_train=int(n), n_test=int(n_test), seconds=time.time() - t0,
               model=model, epochs=epochs)
    if X_extra is not None:
        Xx = to_dev(X_extra)
        Lx = torch.from_numpy(L_extra).to(device)
        out["acc_bits_transfer"] = [float(a) for a in evaluate(Xx, Lx)]
    return out


# ----------------------------------------------------------------------------- analysis helpers

def per_word(acc_bits, u):
    a = np.asarray(acc_bits).reshape(8, u)
    return dict(max_per_word=[float(v) for v in a.max(1)], mean_per_word=[float(v) for v in a.mean(1)])


def summarize(acc_bits, u, R, task, n_test, vary=8):
    sig = 0.5 / math.sqrt(n_test)
    a = np.asarray(acc_bits).reshape(8, u)
    words = []
    for j in range(8):
        active = (R - j) if task == "msg" else R
        if task == "msg" and R <= 16 and j >= R:
            active = 0
        if task == "msg" and j >= vary:
            active = -1  # constant word: label is a constant, accuracy 1 trivially; excluded
        words.append(dict(word=j, active_rounds=int(active), max_acc=float(a[j].max()),
                          mean_acc=float(a[j].mean()), z_max=float((a[j].max() - 0.5) / sig),
                          bits_read=int((a[j] > 0.5 + 5 * sig).sum())))
    live = [w for w in words if w["active_rounds"] >= 0]
    mx = max(w["max_acc"] for w in live)
    return dict(sigma=sig, words=words, max_acc=float(mx), z_max=float((mx - 0.5) / sig))


# ----------------------------------------------------------------------------- driver

def run_cell(task, u, R, N, model, seed, null, epochs, out_path, transfer=False, verbose=False, scale="floor",
             vary=8, n_test=N_TEST):
    t0 = time.time()
    X, L, meta = make_dataset(task, u, R, N + n_test, seed, key_seed=0, null=null, scale=scale, vary=vary, n_test=n_test)
    Xx = Lx = None
    if transfer and task == "msg" and not null:
        Xx, Lx, _ = make_dataset(task, u, R, n_test, seed + 1, key_seed=1, null=False, scale=scale, vary=vary)
    gen_s = time.time() - t0
    res = train_eval(X, L, u, model=model, epochs=epochs, seed=seed, n_test=n_test, X_extra=Xx, L_extra=Lx, verbose=verbose)
    row = dict(task=task, u=u, R=R, seed=seed, null=null, scale=scale, gen_seconds=gen_s, n_requested=N, vary=vary,
               unique_train_inputs=meta.get("unique_train_inputs"),
               **res, summary=summarize(res["acc_bits"], u, R, task, n_test, vary))
    if "acc_bits_transfer" in res:
        row["summary_transfer"] = summarize(res["acc_bits_transfer"], u, R, task, n_test, vary)
    with open(out_path, "a") as fh:
        fh.write(json.dumps(row) + "\n")
    s = row["summary"]
    tag = "NULL" if null else "real"
    wl = " ".join(f"w{w['word']}(r{w['active_rounds']}):{w['max_acc']:.3f}" for w in s["words"] if w["active_rounds"] >= 0)
    print(f"[{tag}] {task} u={u} R={R:2d} {model:7s} seed={seed} N={N} max={s['max_acc']:.4f} z={s['z_max']:5.1f} "
          f"| {wl} | gen {gen_s:.0f}s train {res['seconds']:.0f}s", flush=True)
    return row


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--task", default="msg", choices=["msg", "key"])
    ap.add_argument("--u", type=int, default=8)
    ap.add_argument("--R", default="1,2,3,4,5,6,7,8,9,10,11,12,14,16,20,24,32,64")
    ap.add_argument("--N", type=int, default=1 << 20)
    ap.add_argument("--models", default="mlp,linear")
    ap.add_argument("--seeds", default="0")
    ap.add_argument("--epochs", type=int, default=20)
    ap.add_argument("--nulls", type=int, default=1, help="null runs per (u, model) at R = first R listed")
    ap.add_argument("--transfer", action="store_true")
    ap.add_argument("--out", default=str(RESULTS / "h1_inversion.jsonl"))
    ap.add_argument("--vary", type=int, default=8, help="msg task: number of varying message words (0..vary-1)")
    ap.add_argument("--ntest", type=int, default=N_TEST)
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--verbose", action="store_true")
    args = ap.parse_args()
    if args.selftest:
        selftest(); return
    Rs = [int(r) for r in args.R.split(",")]
    models = args.models.split(",")
    seeds = [int(s) for s in args.seeds.split(",")]
    for model in models:
        for k in range(args.nulls):
            run_cell(args.task, args.u, Rs[0], args.N, model, 1000 + k, True, args.epochs, args.out, verbose=args.verbose,
                     vary=args.vary, n_test=args.ntest)
        for R in Rs:
            for seed in seeds:
                run_cell(args.task, args.u, R, args.N, model, seed, False, args.epochs, args.out,
                         transfer=args.transfer, verbose=args.verbose, vary=args.vary, n_test=args.ntest)


def selftest():
    rng = np.random.default_rng(0)
    ok = True
    for u in (4, 8, 32):
        A = ARX(u)
        S = rng.integers(0, 1 << u, size=(50, 8), dtype=np.uint32)
        Bw = rng.integers(0, 1 << u, size=(50, 16), dtype=np.uint32)
        for R in (1, 5, 17, 64):
            got = compress_batch2(S, Bw, R, u)
            want = np.array([A.compress([int(x) for x in S[i]], [int(x) for x in Bw[i]], R) for i in range(50)], dtype=np.uint32)
            if not (got == want).all():
                ok = False; print(f"FAIL compress_batch2 vs scalar u={u} R={R}")
        # constant block: agrees with arxw.compress_batch + feedforward
        x = [int(v) for v in Bw[0]]
        got = compress_batch2(S, np.broadcast_to(Bw[0], (50, 16)).copy(), 9, u)
        want = (compress_batch(S, x, 9, u) + S) & np.uint32(A.mask)
        if not (got == want).all():
            ok = False; print(f"FAIL vs compress_batch u={u}")
    # inactive words: at R = 3 words 3..7 do not touch Y (msg task) — check by flipping them
    u = 8
    X, L, meta = make_dataset("msg", u, 3, 256, 0, vary=3, n_test=64)
    tr, te = pack_ids(L[:192].reshape(192, 8, 8).dot(1 << np.arange(8)).astype(np.uint32), 8, 3), pack_ids(L[192:].reshape(64, 8, 8).dot(1 << np.arange(8)).astype(np.uint32), 8, 3)
    if np.isin(te, tr).any():
        ok = False; print("FAIL test inputs overlap training inputs")
    if not (L[:, 3 * 8:] == L[0, 3 * 8:]).all():
        ok = False; print("FAIL non-varying words not constant")
    M = rng.integers(0, 256, size=(256, 8), dtype=np.uint32)
    S = np.broadcast_to(np.array(meta["key"], dtype=np.uint32), (256, 8)).copy()
    Y1 = compress_batch2(S, message_block(M, u), 3, u)
    M2 = M.copy(); M2[:, 3:] = rng.integers(0, 256, size=(256, 5), dtype=np.uint32)
    Y2 = compress_batch2(S, message_block(M2, u), 3, u)
    if not (Y1 == Y2).all():
        ok = False; print("FAIL inactive words touch Y")
    M3 = M.copy(); M3[:, 2] ^= 1
    if (compress_batch2(S, message_block(M3, u), 3, u) == Y1).all(axis=1).any():
        ok = False; print("FAIL active word 2 does not touch Y")
    # bits round-trip
    W = rng.integers(0, 1 << 8, size=(10, 8), dtype=np.uint32)
    b = to_bits(W, 8)
    back = (b.reshape(10, 8, 8) << np.arange(8)).sum(2)
    if not (back == W).all():
        ok = False; print("FAIL to_bits")
    print("OK" if ok else "FAILED")


if __name__ == "__main__":
    main()
