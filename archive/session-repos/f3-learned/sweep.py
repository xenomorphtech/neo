"""Coordinator-run sweep v2 (v1 withdrew: it pinned the changed word at a fixed distance from the END,
so every cell measured 1-3 active rounds regardless of r).

Class 1: Y = rounds(S, B, r), Y' = rounds(S, B xor e(j,b), r) for uniform S, with the changed word
j FIXED and r = total evaluated rounds, so active rounds = r - j grow with r.  Class 0: independent
uniform pairs (hash-based).  Features F1-F4 (features.py).  One JSON line per (u, r, inj, seed,
feature, model); `active_rounds` is recorded in every row.
"""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_k, "1")
import argparse, hashlib, json, math, time, warnings
from multiprocessing import Pool
from pathlib import Path
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.neural_network import MLPClassifier
from sklearn.model_selection import train_test_split
import arxw
from features import transform

# name: (fixed word index j, bit selector)
INJ = {
    "top_w0": (0, "top"),    # anchors: r=1 deterministic offset; r=2 the 256-point law (active = r)
    "low1_w0": (0, "low1"),
    "idx_w4": (4, "idx"),    # the index-byte geometry: bit 3u/4 of word 4 (active rounds = r - 4)
}


def real_pairs(n, u, r, inj, scale, seed):
    A = arxw.ARX(u, scale)
    idx, which = INJ[inj]
    bit = {"top": u - 1, "low1": 1, "idx": (3 * u) // 4}[which]
    if r - 1 - idx < 0:
        raise ValueError("r too small for this injection")
    rng = np.random.default_rng(1000 * seed + r)
    S = rng.integers(0, 1 << u, size=(n, 8), dtype=np.uint32)
    B = list(A.PAD)
    Bp = list(B)
    Bp[idx] ^= 1 << bit
    return arxw.compress_batch(S, B, r, u, scale), arxw.compress_batch(S, Bp, r, u, scale)


def dataset(n, u, r, inj, scale, seed):
    y, yp = real_pairs(n // 2, u, r, inj, scale, seed)
    key = hashlib.sha256(str(seed).encode()).digest()
    rows = np.empty((n // 2, 16), dtype=np.uint32)
    for k in range(n // 2):
        raw = hashlib.shake_256(key + b"null0" + k.to_bytes(8, "little")).digest(64)
        rows[k] = np.frombuffer(raw, dtype="<u4") & np.uint32((1 << u) - 1)
    Y = np.concatenate((y, rows[:, :8]), axis=0)
    Yp = np.concatenate((yp, rows[:, 8:]), axis=0)
    labels = np.concatenate((np.ones(n // 2, dtype=np.uint8), np.zeros(n // 2, dtype=np.uint8)))
    order = np.random.default_rng(seed).permutation(n)
    return Y[order], Yp[order], labels[order]


def one(task):
    u, r, inj, scale, seed, n, n_mlp = task
    y, yp, lab = dataset(n, u, r, inj, scale, seed)
    tr, te = train_test_split(np.arange(n), test_size=0.25, stratify=lab, random_state=seed)
    out = []
    for feature in ("F1", "F2", "F3", "F4"):
        x = transform(y, yp, u, feature)
        models = [("logistic", LogisticRegression(max_iter=300, random_state=seed), n),
                  ("boosting", HistGradientBoostingClassifier(random_state=seed), n)]
        if feature in ("F3", "F4"):
            models.append(("mlp", MLPClassifier(hidden_layer_sizes=(256, 256), early_stopping=True,
                                                random_state=seed), n_mlp))
        for name, model, nn in models:
            if nn < n:
                fit_idx = np.random.default_rng(seed).choice(tr, size=int(nn * 0.75), replace=False)
            else:
                fit_idx = tr
            t0 = time.monotonic()
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                model.fit(x[fit_idx], lab[fit_idx])
            correct = int(np.count_nonzero(model.predict(x[te]) == lab[te]))
            acc = correct / len(te)
            out.append(dict(u=u, r=r, active_rounds=r - INJ[inj][0], inj=inj, scale=scale, seed=seed, n=n,
                            feature=feature, model=name, n_fit=len(fit_idx), correct=correct,
                            n_test=len(te), accuracy=acc, se=math.sqrt(acc * (1 - acc) / len(te)),
                            null_se=0.5 / math.sqrt(len(te)), seconds=time.monotonic() - t0))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--jobs", type=int, default=8)
    ap.add_argument("--n", type=int, default=1 << 18)
    ap.add_argument("--n-mlp", type=int, default=1 << 16)
    ap.add_argument("--widths", default="8,32")
    ap.add_argument("--rounds-w0", default="1,2,3,4,5,6,7,8,9,10,11,12,14,16,20")
    ap.add_argument("--rounds-w4", default="5,6,7,8,9,10,11,12,14,16,20")
    ap.add_argument("--seeds", default="0,1,2,3,4")
    ap.add_argument("--out", default="results/sweep_v2.jsonl")
    a = ap.parse_args()
    tasks = []
    for u in map(int, a.widths.split(",")):
        for inj in INJ:
            grid = a.rounds_w4 if inj == "idx_w4" else a.rounds_w0
            for r in map(int, grid.split(",")):
                for seed in map(int, a.seeds.split(",")):
                    tasks.append((u, r, inj, "floor", seed, a.n, a.n_mlp))
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    # resume: skip tasks whose (u, r, inj, seed) already have rows in the output file
    done_keys = set()
    if Path(a.out).exists():
        for l in Path(a.out).read_text().splitlines():
            if l.strip():
                d = json.loads(l)
                done_keys.add((d["u"], d["r"], d["inj"], d["seed"]))
    tasks = [t for t in tasks if (t[0], t[1], t[2], t[4]) not in done_keys]
    print(f"resuming: {len(done_keys)} task keys already done, {len(tasks)} to go", flush=True)
    done = 0
    with Pool(a.jobs) as pool, open(a.out, "a") as f:
        for rows in pool.imap_unordered(one, tasks):
            for row in rows:
                f.write(json.dumps(row) + "\n")
            f.flush()
            done += 1
            print(f"{done}/{len(tasks)} tasks", flush=True)


if __name__ == "__main__":
    main()
