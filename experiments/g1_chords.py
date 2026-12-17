#!/usr/bin/env python3
"""G1 — chords: multi-word additive characters of the modular output offset.

F3.2 measured E[chi_m(D_w)] one word at a time.  The characters of (Z/2^u)^8 are indexed by
eight-word masks a, and chi_a(D) = exp(2 pi i (sum_w a_w D_w)/2^u) with several nonzero a_w is a
different measurement: structure can live in a correlation between words that each word's own
spectrum does not show.  The statistic that isolates it is the *connected* chord

    conn(a) = E[chi_a(D)] - prod_w E[chi_{a_w}(D_w)],        (0 for independent words)

with the shift-register aliases (coordinator note: word w has r - delta(w) effective active
rounds, delta = 0,1,2,3 for w in {0,4},{1,5},{2,6},{3,7}) reported alongside.

Stages
  exact3    u = 3, all 2^24 chords and all 2^24 Walsh masks, exhaustive over all 2^24 states
  exact4    u = 4, every 2-word (28 pairs) and 3-word (56 triples) joint law, exhaustive over 2^32
            states (C backend); Walsh connected parts for the same supports
  sampled   u = 5, 6, 8 (N = 2^20) and u = 32 (N = 2^22): all single-word pairs for the probed
            multipliers, sum chords (m, m') and difference chords (m, -m'), against a per-word
            permutation null (3 seeds) that destroys inter-word dependence and keeps marginals
  report    summary tables
"""
from __future__ import annotations

import argparse
import itertools
import json
import os
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import gcommon as G  # noqa: E402
from arxw import ARX, compress_batch  # noqa: E402

RESULTS = HERE / "results"
DELTA = {0: 0, 4: 0, 1: 1, 5: 1, 2: 2, 6: 2, 3: 3, 7: 3}


def pair_type(i, j):
    if abs(i - j) == 4:
        return "ae"          # (a_r, e_r) type: same fresh round
    if i // 4 == j // 4 and abs(i - j) == 1:
        return "temporal"    # consecutive register positions (A_r, A_{r-1}) or (E_r, E_{r-1})
    if i // 4 == j // 4:
        return "register"    # same register, distance 2-3
    return "cross"           # a-register vs e-register, different rounds


def support(a):
    return int(np.count_nonzero(a))


# ----------------------------------------------------------------------------- exact spectra

def analyse_exact(spec_add, spec_walsh, u, r):
    """Connected maxima by support size for the full additive spectrum (complex, index a) and
    the Walsh spectrum (real, index alpha).  Both arrays are (2^u)^8."""
    shape = (1 << u,) * 8
    A = spec_add
    W = spec_walsh
    out = dict(r=r, additive={}, walsh={})
    for name, S in (("additive", A), ("walsh", W)):
        prod = outer_marginals(S)
        conn = S - prod
        # support sizes
        q = 1 << u
        nz = (np.arange(q) != 0)
        sup = np.zeros(shape, dtype=np.int8)
        for ax in range(8):
            sh = [1] * 8; sh[ax] = q
            sup += nz.reshape(sh)
        mag = np.abs(S)
        cmag = np.abs(conn)
        res = {}
        for s in range(1, 9):
            sel = sup == s
            if not sel.any():
                continue
            m = mag[sel].max()
            cm = cmag[sel].max()
            ia = np.argmax(np.where(sel, mag, -1))
            ic = np.argmax(np.where(sel, cmag, -1))
            res[s] = dict(max_abs=float(m), argmax=list(np.unravel_index(ia, shape)),
                          max_conn=float(cm), argmax_conn=list(np.unravel_index(ic, shape)))
        out[name] = res
        out[name + "_max_abs_nontrivial"] = float(mag[sup > 0].max())
        out[name + "_max_conn"] = float(cmag[sup >= 2].max())
    return out


def stage_exact3(flips=(2, 1), rounds=(2, 3, 4, 5, 6, 8, 10, 12, 16), scale="floor"):
    u = 3
    A = ARX(u, scale)
    allS = G.all_states_u3()
    res = {}
    for bit in flips:
        X = allS.copy()
        Y = X.copy()
        Y[:, [0, 4]] = (Y[:, [0, 4]] + np.uint32(1 << bit)) & np.uint32(7)
        rl = list(rounds)
        per_r = {}
        for r in range(1, max(rl) + 1):
            if r > 1:
                bw = G.block_word_at(r - 1, u, scale)
                X = G.continue_states(X, u, scale, r - 1, bw)
                Y = G.continue_states(Y, u, scale, r - 1, bw)
            if r in rl:
                D = ((X.astype(np.int64) - Y.astype(np.int64)) & 7).astype(np.uint32)
                specs = G.joint_spectrum_u3([D], [r])[r]
                del D
                per_r[r] = analyse_exact(specs["additive"], specs["walsh"], u, r)
                A8 = specs["additive"]
                cm = np.abs(A8 - outer_marginals(A8))
                best = {}
                for i, j in itertools.combinations(range(8), 2):
                    idx = [0] * 8; idx[i] = slice(None); idx[j] = slice(None)
                    sub = cm[tuple(idx)]
                    sub[0, :] = 0; sub[:, 0] = 0
                    k = int(np.argmax(sub))
                    best[f"{i}{j}"] = dict(type=pair_type(i, j), max_conn=float(sub.flat[k]), a=[int(k // 8), int(k % 8)])
                per_r[r]["pairs"] = best
                del cm, A8, specs
                W8 = None
                print(f"exact3 bit {bit} r={r}: add max_conn={per_r[r]['additive_max_conn']:.4g} walsh max_conn={per_r[r]['walsh_max_conn']:.4g} "
                      f"add marg={per_r[r]['additive_max_abs_nontrivial']:.4g} walsh marg={per_r[r]['walsh_max_abs_nontrivial']:.4g}", flush=True)
        res[f"bit{bit}"] = per_r
    return res


def outer_marginals(S):
    mus = []
    for ax in range(8):
        idx = [0] * 8; idx[ax] = slice(None)
        mus.append(S[tuple(idx)])
    prod = mus[0]
    for ax in range(1, 8):
        prod = np.multiply.outer(prod, mus[ax])
    return prod


# ----------------------------------------------------------------------------- exact4 via C backend

def stage_exact4(flips=(3, 1), R=17, workers=None):
    binary = G.build_backend()
    out = {}
    for bit in flips:
        t0 = time.time()
        raw = json.loads(subprocess.check_output([str(binary), "0", "4", "0", str(bit), str(R), "0",
                                                  str(workers or max(1, (os.cpu_count() or 2) - 1))]))
        q = 16
        pairs = raw["pairs"]; triples = raw["triples"]
        res = dict(N=raw["N"], bit=bit, pairs=pairs, per_r={})
        for k in range(R - 1):
            r = k + 2
            h2 = np.asarray(raw["h2"][k], dtype=np.float64).reshape(len(pairs), q, q) / raw["N"]
            h3 = np.asarray(raw["h3"][k], dtype=np.float64).reshape(len(triples), q, q, q) / raw["N"]
            # 2-D DFT along both axes: F[m_i, m_j] = E[chi_{m_i}(D_i) chi_{m_j}(D_j)]
            S2 = np.fft.ifft2(h2, axes=(1, 2)) * q * q
            marg = np.zeros((8, q), dtype=np.complex128)
            # marginals from a pair containing the word
            for w in range(8):
                pi = next(n for n, (i, j) in enumerate(pairs) if i == w or j == w)
                marg[w] = S2[pi][:, 0] if pairs[pi][0] == w else S2[pi][0, :]
            best2 = {}
            for pi, (i, j) in enumerate(pairs):
                conn = S2[pi] - np.outer(marg[i], marg[j])
                conn[0, :] = 0; conn[:, 0] = 0
                kz = int(np.argmax(np.abs(conn)))
                best2[f"{i}{j}"] = dict(type=pair_type(i, j), max_conn=float(abs(conn.flat[kz])),
                                        a=[int(kz // q), int(kz % q)], max_abs=float(abs(S2[pi][1:, 1:]).max()))
            S3 = np.fft.ifftn(h3, axes=(1, 2, 3)) * q ** 3
            best3 = {}
            for ti, (i, j, k) in enumerate(triples):
                conn = S3[ti] - np.einsum("a,b,c->abc", marg[i], marg[j], marg[k])
                conn[0] = 0; conn[:, 0] = 0; conn[:, :, 0] = 0
                kz = int(np.argmax(np.abs(conn)))
                best3[f"{i}{j}{k}"] = float(abs(conn.flat[kz]))
            # Walsh connected for the same supports (FWHT along both axes)
            W2 = h2.copy()
            for ax in (1, 2):
                h = W2.shape[ax] // 2
                a_, b_ = np.split(W2, [h], axis=ax)
                W2 = np.concatenate([a_ + b_, a_ - b_], axis=ax)
            wmarg = np.zeros((8, q))
            for w in range(8):
                pi = next(n for n, (i, j) in enumerate(pairs) if i == w or j == w)
                wmarg[w] = W2[pi][:, 0] if pairs[pi][0] == w else W2[pi][0, :]
            bestw = {}
            for pi, (i, j) in enumerate(pairs):
                conn = W2[pi] - np.outer(wmarg[i], wmarg[j])
                conn[0, :] = 0; conn[:, 0] = 0
                bestw[f"{i}{j}"] = dict(max_conn=float(abs(conn).max()),
                                        max_abs=float(abs(W2[pi][1:, 1:]).max()))
            res["per_r"][r] = dict(
                add_pairs=best2, add_triples_max=max(best3.values()), add_triples_argmax=max(best3, key=best3.get),
                walsh_pairs=bestw,
                add_marg_max=float(max(abs(marg[w][1:]).max() for w in range(8))),
                walsh_marg_max=float(max(abs(wmarg[w][1:]).max() for w in range(8))),
                add_pair_max_conn=max(v["max_conn"] for v in best2.values()),
                walsh_pair_max_conn=max(v["max_conn"] for v in bestw.values()))
            print(f"exact4 bit {bit} r={r}: add pair conn {res['per_r'][r]['add_pair_max_conn']:.4g} "
                  f"triple {res['per_r'][r]['add_triples_max']:.4g} | walsh pair conn {res['per_r'][r]['walsh_pair_max_conn']:.4g} "
                  f"| marg add {res['per_r'][r]['add_marg_max']:.4g} walsh {res['per_r'][r]['walsh_marg_max']:.4g}", flush=True)
        res["seconds"] = round(time.time() - t0, 1)
        out[f"bit{bit}"] = res
    return out


# ----------------------------------------------------------------------------- sampled

def build_Z(D, ms, u, batch):
    """(8*len(ms), N) complex64 in column batches is memory heavy; here N is small (<= 2^22) and we
    build per word on the fly in the accumulation instead.  This helper builds one word's block."""
    return G.char_matrix(D, ms, u)


def sampled_chords(D, ms, u, null_seeds=3, batch=1 << 16):
    """Sum chords E[chi_m(D_i) chi_m'(D_j)] and difference chords E[chi_m(D_i) conj chi_m'(D_j)],
    connected parts, maxima by pair type; permutation null per word within each batch."""
    N = len(D); K = len(ms); W = 8
    ST = np.zeros((W * K, W * K), dtype=np.complex128)
    SH = np.zeros((W * K, W * K), dtype=np.complex128)
    mu = np.zeros(W * K, dtype=np.complex128)
    rng = np.random.default_rng(G.SEED + 7)
    nullST = np.zeros((null_seeds, W * K, W * K), dtype=np.complex128)
    nullSH = np.zeros((null_seeds, W * K, W * K), dtype=np.complex128)
    nullmu = np.zeros((null_seeds, W * K), dtype=np.complex128)
    for b0 in range(0, N, batch):
        Db = D[b0:b0 + batch]
        Z = np.empty((W * K, len(Db)), dtype=np.complex64)
        for w in range(W):
            Z[w * K:(w + 1) * K] = G.char_matrix(Db[:, w], ms, u)
        # complex64 gemm per batch, complex128 accumulation across batches (error ~2e-5 relative at N = 2^20)
        ST += (Z @ Z.T).astype(np.complex128); SH += (Z @ Z.conj().T).astype(np.complex128); mu += Z.sum(axis=1, dtype=np.complex128)
        for s in range(null_seeds):
            Zp = Z.copy()
            for w in range(W):
                Zp[w * K:(w + 1) * K] = Zp[w * K:(w + 1) * K][:, rng.permutation(Zp.shape[1])]
            nullST[s] += (Zp @ Zp.T).astype(np.complex128); nullSH[s] += (Zp @ Zp.conj().T).astype(np.complex128); nullmu[s] += Zp.sum(axis=1, dtype=np.complex128)
        del Z
    ST /= N; SH /= N; mu /= N
    nullST /= N; nullSH /= N; nullmu /= N

    def maxima(conn):
        out = {"ae": 0.0, "temporal": 0.0, "register": 0.0, "cross": 0.0}
        where = {}
        for i in range(W):
            for j in range(W):
                if i == j:
                    continue
                blk = np.abs(conn[i * K:(i + 1) * K, j * K:(j + 1) * K])
                k = int(np.argmax(blk)); v = float(blk.flat[k])
                t = pair_type(i, j)
                if v > out[t]:
                    out[t] = v; where[t] = dict(i=i, j=j, m=ms[k // K], m2=ms[k % K])
        out["all"] = max(out.values())
        return out, where

    connT = ST - np.outer(mu, mu); connH = SH - np.outer(mu, mu.conj())
    for w in range(W):
        connT[w * K:(w + 1) * K, w * K:(w + 1) * K] = 0
        connH[w * K:(w + 1) * K, w * K:(w + 1) * K] = 0
    mT, wT = maxima(connT); mH, wH = maxima(connH)
    nullmax = {"sum": [], "diff": []}
    for s in range(null_seeds):
        cT = nullST[s] - np.outer(nullmu[s], nullmu[s]); cH = nullSH[s] - np.outer(nullmu[s], nullmu[s].conj())
        for w in range(W):
            cT[w * K:(w + 1) * K, w * K:(w + 1) * K] = 0
            cH[w * K:(w + 1) * K, w * K:(w + 1) * K] = 0
        nullmax["sum"].append(maxima(cT)[0]["all"]); nullmax["diff"].append(maxima(cH)[0]["all"])
    marg = np.abs(mu.reshape(W, K))
    wm = int(np.argmax(marg)); 
    return dict(N=N, K=K,
                sum_chords=mT, sum_where=wT, diff_chords=mH, diff_where=wH,
                null_max_sum=nullmax["sum"], null_max_diff=nullmax["diff"],
                marg_max=float(marg.max()), marg_argmax=dict(word=wm // K, m=ms[wm % K]),
                marg_by_word=[float(marg[w].max()) for w in range(W)],
                ratio=dict(sum_all=mT["all"] * np.sqrt(N), diff_all=mH["all"] * np.sqrt(N),
                           marg=float(marg.max() * np.sqrt(N)),
                           null_sum_max=float(max(nullmax["sum"]) * np.sqrt(N)) if nullmax["sum"] else 0.0,
                           null_diff_max=float(max(nullmax["diff"]) * np.sqrt(N)) if nullmax["diff"] else 0.0))


def stage_sampled(widths=(5, 6, 8, 32), N_u32=1 << 20, N_small=1 << 18, null_seeds=2,
                  rounds_u32=(2, 3, 4, 5, 6, 7, 8, 10, 12, 16), rounds_small=(2, 3, 4, 5, 6, 8, 10, 12, 16),
                  null_rounds=(6, 8, 12), scale="floor", batch=1 << 16):
    out = {}
    for u in widths:
        ms, _ = G.multipliers(u)
        N = N_u32 if u == 32 else N_small
        for bit in (u - 1, 1):
            t0 = time.time()
            per = {}
            for r, D in G.sampled_offsets(u, scale, bit, rounds_u32 if u == 32 else rounds_small, N, G.SEED + u * 100 + bit):
                ns = null_seeds if r in null_rounds else 0
                st = sampled_chords(D, ms, u, null_seeds=ns, batch=batch)
                per[r] = st
                print(f"sampled u={u} bit={bit} r={r}: |conn| sum {st['ratio']['sum_all']:.2f} diff {st['ratio']['diff_all']:.2f} "
                      f"marg {st['ratio']['marg']:.2f} (x sqrt N); null sum {st['ratio']['null_sum_max']:.2f} diff {st['ratio']['null_diff_max']:.2f}  "
                      f"[{time.time()-t0:.0f}s]", flush=True)
            out[f"u{u}_bit{bit}"] = dict(u=u, bit=bit, N=N, multipliers=ms, per_r={str(k): v for k, v in per.items()})
    return out


# ----------------------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", default="exact3")
    ap.add_argument("--out", default=str(RESULTS / "g1_chords.json"))
    a = ap.parse_args()
    RESULTS.mkdir(exist_ok=True)
    path = Path(a.out)
    data = json.loads(path.read_text()) if path.exists() else {}
    t0 = time.time()
    if a.stage == "exact3":
        data["exact3"] = stage_exact3()
    elif a.stage == "exact4":
        data["exact4"] = stage_exact4()
    elif a.stage == "sampled":
        data["sampled"] = stage_sampled()
    elif a.stage == "parity":
        # C backend vs numpy exhaustive at u = 3 (2-D joints)
        binary = G.build_backend()
        R = 6
        raw = json.loads(subprocess.check_output([str(binary), "0", "3", "0", "2", str(R), "0", "4"]))
        A = ARX(3); allS = G.all_states_u3(); X = allS.copy(); Y = X.copy()
        Y[:, [0, 4]] = (Y[:, [0, 4]] + np.uint32(4)) & np.uint32(7)
        err = 0
        for k in range(R - 1):
            r = k + 2
            # kernel index k = k+1 further rounds after the injection round (r = k+2 active rounds)
            bw = G.block_word_at(r - 1, 3, "floor"); X = G.continue_states(X, 3, "floor", r - 1, bw); Y = G.continue_states(Y, 3, "floor", r - 1, bw)
            D = ((X.astype(np.int64) - Y.astype(np.int64)) & 7).astype(np.uint32)
            for pi, (i, j) in enumerate(raw["pairs"]):
                h = np.bincount(D[:, i] * 8 + D[:, j], minlength=64).astype(np.int64)
                err = max(err, int(np.abs(h - np.asarray(raw["h2"][k][pi])).max()))
            for ti, (i, j, kk) in enumerate(raw["triples"]):
                h = np.bincount(D[:, i] * 64 + D[:, j] * 8 + D[:, kk], minlength=512).astype(np.int64)
                err = max(err, int(np.abs(h - np.asarray(raw["h3"][k][ti])).max()))
        print(json.dumps(dict(backend_parity_max_count_error=err, N=raw["N"])))
        return
    data.setdefault("meta", {})["seconds_" + a.stage] = round(time.time() - t0, 1)
    path.write_text(json.dumps(data, indent=1, default=G.json_default))
    print(f"wrote {path} ({path.stat().st_size/1e6:.1f} MB) in {time.time()-t0:.0f}s")


if __name__ == "__main__":
    main()
