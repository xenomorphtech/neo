#!/usr/bin/env python3
"""E5 — direct probe of the NMAC PRF assumption on SHA-256 at full 64 rounds.

Assumption (e1-theory Lemma 15): for uniform secret 256-bit S and attacker-chosen
blocks B != B', the pair (C(S,B), C(S,B')) is distributed as two independent uniform
256-bit values.  Any structure = a statistic whose value departs from the null.

Pairs: top-bit flips (1 active round deterministic, 2 active rounds p=2^-8 exactly),
low-bit flips, HMAC ipad/opad masks, all-top-bit mask, random control; plus two-block
variants through the SHA-256 padding block (the NMAC inner-hash geometry).
"""
import argparse, json, os, sys, time
import numpy as np
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "d4"))
from reduced_nonce import compress_vec  # (N,8) uint32 state, (N,16) words, R -> (N,8)

SEC = np.array([0x6a09e667, 0xbb67ae85, 0x3c6ef372, 0xa54ff53a,
                0x510e527f, 0x9b05688c, 0x1f83d9ab, 0x5be0cd19], dtype=np.uint32)


def block_words(B):
    """64-byte block -> 16 big-endian words."""
    return np.frombuffer(B, dtype=">u4").astype(np.uint32)


def pad_block(msg_len_bytes):
    """SHA-256 padding block for a 64-byte-aligned message (0x80 then zeros, length in bits)."""
    b = bytearray(64)
    b[0] = 0x80
    L = msg_len_bytes * 8
    b[56:64] = L.to_bytes(8, "big")
    return bytes(b)


def pairs():
    base = bytes(range(64))  # arbitrary fixed public block
    W = block_words(base)
    out = []
    for j in range(16):
        Wt = W.copy(); Wt[j] ^= np.uint32(0x80000000)
        out.append((f"top-bit w{j}", W, Wt))
    for j in range(16):
        Wt = W.copy(); Wt[j] ^= np.uint32(1)
        out.append((f"low-bit w{j}", W, Wt))
    out.append(("ipad-xor 0x36363636", W, W ^ np.uint32(0x36363636)))
    out.append(("opad-xor 0x5c5c5c5c", W, W ^ np.uint32(0x5c5c5c5c)))
    out.append(("ipad^opad 0x6a6a6a6a", W, W ^ np.uint32(0x6a6a6a6a)))
    out.append(("all top bits", W, W ^ np.uint32(0x80000000)))
    rng = np.random.default_rng(12345)
    for i in range(2):
        out.append((f"random pair {i}", W, rng.integers(0, 2**32, 16, dtype=np.uint32)))
    return out


PAR = np.array([[bin(m & x).count("1") & 1 for x in range(256)] for m in range(256)], dtype=np.int64)  # 256 masks x 256 values


def bit_ones(Y):
    """per-bit popcount of an (N,8) uint32 array -> (256,) int64 (bit i*32+k)."""
    out = np.empty(256, dtype=np.int64)
    for i in range(8):
        for k in range(32):
            out[i * 32 + k] = np.count_nonzero((Y[:, i] >> np.uint32(k)) & np.uint32(1))
    return out


def bit_and_ones(Y, Yp):
    """per-bit count of Y_i = 1 and Y'_i = 1 -> (256,) int64."""
    out = np.empty(256, dtype=np.int64)
    for i in range(8):
        for k in range(32):
            out[i * 32 + k] = np.count_nonzero(((Y[:, i] >> np.uint32(k)) & (Yp[:, i] >> np.uint32(k))) & np.uint32(1))
    return out


def stats(Y, Yp, N):
    se = np.sqrt(N / 4)
    D = Y ^ Yp
    z_bit = (bit_ones(D) - N / 2) / se
    nz = np.count_nonzero(D.any(axis=1)); coll = N - nz
    Dv = np.ascontiguousarray(D).view(np.dtype((np.void, 32)))
    uniq, first, cnt = np.unique(Dv, return_index=True, return_counts=True)
    # byte Walsh over each byte position of the difference, from the 256-bin histogram
    max_walsh = 0.0; where = None
    for i in range(8):
        for byte in range(4):
            v = ((D[:, i] >> np.uint32(8 * byte)) & np.uint32(0xFF)).astype(np.int64)
            hist = np.bincount(v, minlength=256)
            par = PAR @ hist                        # parity count for each mask m (row 0 = mask 0)
            z = (N - 2 * par[1:]) / np.sqrt(N)
            j = int(np.abs(z).argmax())
            if abs(z[j]) > abs(max_walsh):
                max_walsh, where = float(z[j]), (i, byte, j + 1)
    M = (Y - Yp).astype(np.uint32)
    z_mod = (bit_ones(M) - N / 2) / se
    Mv = np.ascontiguousarray(M).view(np.dtype((np.void, 32)))
    uM, fM, cM = np.unique(Mv, return_index=True, return_counts=True)
    signed_modal = int(cM.max()); signed_modal_hex = "".join(f"{int(v):08x}" for v in M[fM[int(cM.argmax())]])
    z_y = (bit_ones(Y) - N / 2) / se; z_yp = (bit_ones(Yp) - N / 2) / se
    z_cross = (bit_and_ones(Y, Yp) - N / 4) / np.sqrt(N * 3 / 16)
    idx = int(cnt.argmax())
    modal_hex = "".join(f"{int(v):08x}" for v in D[first[idx]])
    return {
        "max_abs_z_bit": float(np.abs(z_bit).max()), "argmax_bit": int(np.abs(z_bit).argmax()),
        "max_abs_z_mod": float(np.abs(z_mod).max()),
        "max_abs_z_y": float(np.abs(z_y).max()), "max_abs_z_yp": float(np.abs(z_yp).max()),
        "max_abs_z_cross": float(np.abs(z_cross).max()),
        "max_abs_z_byte_walsh": abs(max_walsh), "where_byte_walsh": where,
        "collisions": int(coll), "modal_count": int(cnt.max()), "modal_value_hex": modal_hex,
        "distinct_differences": int(uniq.shape[0]),
        "signed_modal_count": signed_modal, "signed_modal_value_hex": signed_modal_hex, "signed_distinct": int(uM.shape[0]),
    }


def run_pair(args):
    name, W, Wp, N, R, seed, two_block = args
    rng = np.random.default_rng(seed)
    S = rng.integers(0, 2**32, (N, 8), dtype=np.uint32)
    Wb = np.broadcast_to(W, (N, 16)); Wpb = np.broadcast_to(Wp, (N, 16))
    t0 = time.time()
    Y = compress_vec(S, Wb, R); Yp = compress_vec(S, Wpb, R)
    if two_block:
        P = np.broadcast_to(block_words(pad_block(64)), (N, 16))
        Y = compress_vec(Y, P, R); Yp = compress_vec(Yp, P, R)
    st = stats(Y, Yp, N)
    st.update(name=name, N=N, R=R, two_block=two_block, seconds=round(time.time() - t0, 1))
    return st


def null_run(args):
    N, seed = args
    rng = np.random.default_rng(seed)
    Y = rng.integers(0, 2**32, (N, 8), dtype=np.uint32); Yp = rng.integers(0, 2**32, (N, 8), dtype=np.uint32)
    st = stats(Y, Yp, N); st.update(name="null", N=N)
    return st


def dispatch(job):
    return null_run((job[3], job[5])) if job[0] == "null" else run_pair(job)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--N", type=int, default=2**23)
    ap.add_argument("--R", type=int, default=64)
    ap.add_argument("--nulls", type=int, default=16)
    ap.add_argument("--only", default=None, help="comma-separated name substrings")
    ap.add_argument("--two-block", default="top-bit w0,ipad^opad 0x6a6a6a6a,random pair 0")
    ap.add_argument("--out", default="results/e5_nmac.json")
    ap.add_argument("--workers", type=int, default=max(1, min(8, (os.cpu_count() or 2) - 1)))
    a = ap.parse_args()
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    P = pairs()
    if a.only:
        keys = a.only.split(",")
        P = [p for p in P if p[0] in keys]
    jobs = [(n, W, Wp, a.N, a.R, 1000 + i, False) for i, (n, W, Wp) in enumerate(P)]
    jobs += [(n, W, Wp, a.N, a.R, 5000 + i, True) for i, (n, W, Wp) in enumerate(P)
             if any(k in n for k in a.two_block.split(","))]
    jobs += [("null", None, None, a.N, a.R, 9000 + i, False) for i in range(a.nulls)]
    res = []
    t0 = time.time()
    with ProcessPoolExecutor(a.workers) as ex:
        for r in ex.map(dispatch, jobs):
            r["elapsed"] = round(time.time() - t0, 1)
            res.append(r); print(json.dumps(r), flush=True)
    nulls = [r for r in res if r["name"] == "null"]
    real = [r for r in res if r["name"] != "null"]
    def q(key):
        v = np.array([r[key] for r in nulls]); return {"median": float(np.median(v)), "max": float(v.max())}
    summary = {"N": a.N, "R": a.R, "null_runs": len(nulls),
               "null": {k: q(k) for k in ["max_abs_z_bit", "max_abs_z_mod", "max_abs_z_y", "max_abs_z_yp", "max_abs_z_cross", "max_abs_z_byte_walsh", "modal_count", "distinct_differences", "signed_modal_count", "signed_distinct"]},
               "real_max": {k: max(r[k] for r in real) for k in ["max_abs_z_bit", "max_abs_z_mod", "max_abs_z_y", "max_abs_z_yp", "max_abs_z_cross", "max_abs_z_byte_walsh", "modal_count", "signed_modal_count"]},
               "real_min_distinct": min(r["distinct_differences"] for r in real),
               "total_collisions": sum(r["collisions"] for r in real),
               "seconds": round(time.time() - t0, 1)}
    print("SUMMARY " + json.dumps(summary), flush=True)
    json.dump({"summary": summary, "runs": res}, open(a.out, "w"), indent=1)


if __name__ == "__main__":
    main()
