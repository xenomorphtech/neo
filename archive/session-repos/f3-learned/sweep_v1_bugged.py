"""Coordinator-run sweep (the part the delegated session declined): classifier accuracy on output
pairs (Y, Y') of the width-parameterised ARX map versus independent uniform pairs, as a function of
the number of evaluated rounds from the changed block word to the end.

Class 1: Y = rounds(S, B, r), Y' = rounds(S, B xor e(j,b), r) for uniform S (start at the changed
word's round: the earlier rounds are a bijection of S).  Class 0: independent uniform pairs
(gen.null_pairs).  Features F1-F4 (features.py).  One JSON line per (u, r, inj, seed, feature, model).
"""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_k, "1")
import argparse, json, math, sys, time, warnings
from multiprocessing import Pool
from pathlib import Path
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.neural_network import MLPClassifier
from sklearn.model_selection import train_test_split
import arxw
from features import transform
from gen import null_pairs

INJ = {
    # name: (word index offset from the end, bit)   word index = r - 1 - offset
    "top_last": (0, None),      # top bit of the last evaluated word (deterministic offset, anchor)
    "top_penult": (1, None),    # top bit of the penultimate word (the 256-point law)
    "low_m3": (2, 1),           # bit 1 of the word two positions before the end
}


def real_pairs(n, u, r, inj, scale, seed):
    A = arxw.ARX(u, scale)
    off, bit = INJ[inj]
    bit = (u - 1) if bit is None else bit
    idx = r - 1 - off
    if idx < 0:
        raise ValueError("r too small for this injection")
    rng = np.random.default_rng(1000 * seed + r)
    S = rng.integers(0, 1 << u, size=(n, 8), dtype=np.uint32)
    B = list(A.PAD)
    Bp = list(B)
    Bp[idx] ^= 1 << bit
    return arxw.compress_batch(S, B, r, u, scale), arxw.compress_batch(S, Bp, r, u, scale)


def dataset(n, u, r, inj, scale, seed):
    y, yp = real_pairs(n // 2, u, r, inj, scale, seed)
    # class 0: independent uniform pairs from an extendable hash, one row per counter (seed-keyed)
    import hashlib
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
                sub = np.random.default_rng(seed).choice(tr, size=int(nn * 0.75), replace=False)
                fit_idx = sub
            else:
                fit_idx = tr
            t0 = time.monotonic()
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                model.fit(x[fit_idx], lab[fit_idx])
            correct = int(np.count_nonzero(model.predict(x[te]) == lab[te]))
            acc = correct / len(te)
            out.append(dict(u=u, r=r, inj=inj, scale=scale, seed=seed, n=n, feature=feature, model=name,
                            n_fit=len(fit_idx), correct=correct, n_test=len(te), accuracy=acc,
                            se=math.sqrt(acc * (1 - acc) / len(te)), null_se=0.5 / math.sqrt(len(te)),
                            seconds=time.monotonic() - t0))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--jobs", type=int, default=8)
    ap.add_argument("--n", type=int, default=1 << 18)
    ap.add_argument("--n-mlp", type=int, default=1 << 16)
    ap.add_argument("--widths", default="8,32")
    ap.add_argument("--rounds", default="1,2,3,4,5,6,8,10,12,14,16,20")
    ap.add_argument("--inj", default="top_last,top_penult,low_m3")
    ap.add_argument("--seeds", default="0,1,2,3,4")
    ap.add_argument("--out", default="results/sweep.jsonl")
    a = ap.parse_args()
    tasks = []
    for u in map(int, a.widths.split(",")):
        for r in map(int, a.rounds.split(",")):
            for inj in a.inj.split(","):
                off = INJ[inj][0]
                if r - 1 - off < 0:
                    continue
                for seed in map(int, a.seeds.split(",")):
                    tasks.append((u, r, inj, "floor", seed, a.n, a.n_mlp))
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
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
