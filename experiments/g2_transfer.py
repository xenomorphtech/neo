#!/usr/bin/env python3
"""G2 — the transfer function: input-to-output cross-spectrum of the SHA-256 step and nonce map.

    C(a, b) = E_x[ chi_b(F(x)) conj chi_a(x) ]

the modular analogue of the linear-approximation table (the Walsh version is §5d M4).  Three objects:

  cores     the one-round cross-spectrum from a uniform state, exactly: C(a,b) factorises into two
            delta conditions (h -> new a, d -> new e), six copy conditions and two 4-D *cores*
            MajCore_k(al,be,ga) = E exp(2 pi i (k (S0(a)+Maj(a,b,c)) + al a + be b + ga c)/2^u) and the
            Ch/S1 twin; exact at u = 4, 6, 8 by 3-D DFT, compression profile per class of k.
  otp       the one-time-pad theorem: with a uniform state every message-word character has zero
            cross-spectrum with every non-trivial output character at every round count (the step is
            a bijection of the state for each fixed word).  Checked numerically at u = 4.
  psi       the first non-affine entry of the *nonce map* (public state S1 fixed, secret words t
            uniform): at r = 3 the chord (t_0: m, t_1: b) -> output word 1 has C = S(b,m) chi_b(c1)
            with S(b,m) = sum_t exp(2 pi i b Psi(t)/2^u) conj chi_m(t), Psi = S1(E0)+Ch(E0,e,f)+
            S0(A0)+Maj(A0,a,b), E0 = c0' + t, A0 = c0 + t.  Exact at u = 32 for structured b and all
            probed m; exact for all (b, m) at u = 8, 12, 16.
  exact4    the nonce map at u = 4: every single-word block C(m e_j, b e_i) and the uniform-chord
            block C(m 1, b e_i) exactly over all 2^32 secrets, r = 1..16 (C backend).
  sampled   u = 32, N = 2^22: single-word blocks, the adjacent chords (t_j, t_{j+1}) and the uniform
            chord, r in {1..8,10,12,16,24,32,48,64}, against a random-output null and the exact
            anchors (affine skeleton, the r = 3 Psi entry).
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
from arxw import ARX  # noqa: E402

RESULTS = HERE / "results"


# ----------------------------------------------------------------------------- cores

def core_k(u, k, which, scale="floor", fMaj=None, fCh=None):
    """One k-slice of MajCore or ChCore: (q,q,q) complex128 = E exp(2 pi i (k f(a,b,c) + al a + be b + ga c)/q)."""
    f = fMaj if which == "maj" else fCh
    q = 1 << u
    ang = ((f * np.uint64(k)) & np.uint64(q - 1)).astype(np.float64) * (2 * np.pi / q)
    return np.fft.ifftn(np.exp(1j * ang))


def cores(u, scale="floor"):
    """Full 4-D cores (only for small u: q^4 complex)."""
    if u > 5:
        raise ValueError("use core_k / stage_cores for u > 5")
    A = ARX(u, scale); q = 1 << u
    x = np.arange(q, dtype=np.uint64)
    def sig(v, rots):
        out = np.zeros_like(v)
        for r in rots:
            out ^= ((v >> np.uint64(r)) | (v << np.uint64(u - r))) & np.uint64(q - 1)
        return out
    a_, b_, c_ = np.meshgrid(x, x, x, indexing="ij")
    fMaj = (sig(a_, A.s0r) + (((a_ & b_) ^ (a_ & c_) ^ (b_ & c_)))) & np.uint64(q - 1)
    e_, f_, g_ = np.meshgrid(x, x, x, indexing="ij")
    fCh = (sig(e_, A.s1r) + (((e_ & f_) ^ ((~e_ & np.uint64(q - 1)) & g_)))) & np.uint64(q - 1)
    MajCore = np.empty((q, q, q, q), dtype=np.complex128)
    ChCore = np.empty((q, q, q, q), dtype=np.complex128)
    for k in range(q):
        MajCore[k] = core_k(u, k, "maj", scale, fMaj, fCh)
        ChCore[k] = core_k(u, k, "ch", scale, fMaj, fCh)
    return MajCore, ChCore


def profile_slice(S):
    """Compression profile of one (q,q,q) core slice (energy 1 by Parseval)."""
    p = np.sort(np.abs(S).ravel() ** 2)[::-1]
    cum = np.cumsum(p)
    return dict(max_abs=float(np.sqrt(p[0])), n90=int(np.searchsorted(cum, 0.9) + 1),
                n99=int(np.searchsorted(cum, 0.99) + 1), top1=float(p[0]), top4=float(p[:4].sum()),
                top16=float(p[:16].sum()))


def one_round_cross(a, b, u, MajCore, ChCore, K_w):
    """The theorem (uniform state, one round, message word w):
    C(a,b) = [a7 = b0+b4][a3 = b4] e^{2 pi i (b0+b4)(K+w)/2^u} MajCore_{b0}(b1-a0, b2-a1, b3-a2)
             ChCore_{b0+b4}(b5-a4, b6-a5, b7-a6).
    h enters t1 which feeds both the new a (coefficient b0) and the new e (b4), hence a7 = b0 + b4."""
    q = 1 << u
    if (a[7] - b[0] - b[4]) % q or a[3] != b[4]:
        return 0j
    al, be, ga = (b[1] - a[0]) % q, (b[2] - a[1]) % q, (b[3] - a[2]) % q
    al2, be2, ga2 = (b[5] - a[4]) % q, (b[6] - a[5]) % q, (b[7] - a[6]) % q
    return (np.exp(2j * np.pi * (((b[0] + b[4]) * K_w) % q) / q) * MajCore[b[0], al, be, ga]
            * ChCore[(b[0] + b[4]) % q, al2, be2, ga2])


def stage_cores(widths=(4, 6, 8), scale="floor"):
    out = {}
    for u in widths:
        t0 = time.time()
        A = ARX(u, scale); q = 1 << u
        x = np.arange(q, dtype=np.uint64)
        def sig(v, rots):
            o = np.zeros_like(v)
            for r in rots:
                o ^= ((v >> np.uint64(r)) | (v << np.uint64(u - r))) & np.uint64(q - 1)
            return o
        a_, b_, c_ = np.meshgrid(x, x, x, indexing="ij")
        fMaj = (sig(a_, A.s0r) + (((a_ & b_) ^ (a_ & c_) ^ (b_ & c_)))) & np.uint64(q - 1)
        e_, f_, g_ = np.meshgrid(x, x, x, indexing="ij")
        fCh = (sig(e_, A.s1r) + (((e_ & f_) ^ ((~e_ & np.uint64(q - 1)) & g_)))) & np.uint64(q - 1)
        del a_, b_, c_, e_, f_, g_
        # classes of k: 0, odd, even non-top with v2 = 1, top bit, top bit +- 1
        classes = {"k=0": [0], "odd": [1, 3, 5, q - 1], "v2=1": [2, 6, q // 2 - 2] if q >= 16 else [2],
                   "top": [q // 2], "top+-1": [q // 2 - 1, q // 2 + 1] if q > 4 else [], "v2=u-2": [q // 4, q // 4 + 1]}
        res = dict(u=u, seconds=None, maj={}, ch={}, per_k_max_maj={}, per_k_n99_maj={}, per_k_max_ch={}, per_k_n99_ch={})
        keep_full = u <= 4
        if keep_full:
            MajCore, ChCore = cores(u, scale)
            # JSON has no complex: keep magnitude and phase tables of the full cores
            res["maj_table_abs"] = np.abs(MajCore).tolist(); res["maj_table_phase"] = np.angle(MajCore).tolist()
            res["ch_table_abs"] = np.abs(ChCore).tolist(); res["ch_table_phase"] = np.angle(ChCore).tolist()
        else:
            for cname, ks in classes.items():
                for k in ks:
                    if k <= 0 or k >= q:
                        continue
                    pm = profile_slice(core_k(u, k, "maj", scale, fMaj, fCh))
                    pc = profile_slice(core_k(u, k, "ch", scale, fMaj, fCh))
                    res["maj"].setdefault(cname, []).append(dict(k=k, **pm))
                    res["ch"].setdefault(cname, []).append(dict(k=k, **pc))
                    print(f"cores u={u} {cname} k={k}: maj max {pm['max_abs']:.3f} n90 {pm['n90']} n99 {pm['n99']} | ch max {pc['max_abs']:.3f} n90 {pc['n90']} n99 {pc['n99']}", flush=True)
            # the whole-k survey at u = 6 (fast): per-k max and n99 to see the dependence on v2(k)
            if u == 6:
                for k in range(1, q):
                    pm = profile_slice(core_k(u, k, "maj", scale, fMaj, fCh))
                    pc = profile_slice(core_k(u, k, "ch", scale, fMaj, fCh))
                    res["per_k_max_maj"][k] = pm["max_abs"]; res["per_k_n99_maj"][k] = pm["n99"]
                    res["per_k_max_ch"][k] = pc["max_abs"]; res["per_k_n99_ch"][k] = pc["n99"]
        if keep_full:
            for cname, ks in classes.items():
                for k in ks:
                    if k <= 0 or k >= q:
                        continue
                    res["maj"].setdefault(cname, []).append(dict(k=k, **profile_slice(MajCore[k])))
                    res["ch"].setdefault(cname, []).append(dict(k=k, **profile_slice(ChCore[k])))
        res["seconds"] = round(time.time() - t0, 1)
        out[f"u{u}"] = res
    return out


def stage_theorem_check(u=3, scale="floor", n_pairs=160, seed=G.SEED):
    """C(a,b) from the theorem vs direct enumeration over all 2^(8u) states at u = 3."""
    MajCore, ChCore = cores(u, scale)
    A = ARX(u, scale); q = 1 << u
    rng = np.random.default_rng(seed)
    allS = G.all_states_u3() if u == 3 else rng.integers(0, q, (1 << 20, 8), dtype=np.uint32)
    w = int(rng.integers(0, q))
    out = G.continue_states(allS, u, scale, 0, w)
    # character matrix of inputs and outputs for the test pairs: do it per pair (cheap at u=3)
    pairs = [tuple(int(v) for v in rng.integers(0, q, 8)) + tuple(int(v) for v in rng.integers(0, q, 8)) for _ in range(n_pairs)]
    # add pairs satisfying the delta conditions
    for _ in range(n_pairs // 3):
        a = [int(v) for v in rng.integers(0, q, 8)]
        b = [int(v) for v in rng.integers(0, q, 8)]
        b[4] = a[3]; b[0] = (a[7] - b[4]) % q
        pairs.append(tuple(a + b))
    Pa = np.array([pr[:8] for pr in pairs]); Pb = np.array([pr[8:] for pr in pairs])
    acc = np.zeros(len(pairs), dtype=np.complex128)
    for c0 in range(0, len(allS), 1 << 18):
        Ofc = out[c0:c0 + (1 << 18)].astype(np.int64); Xfc = allS[c0:c0 + (1 << 18)].astype(np.int64)
        ang = (Ofc @ Pb.T - Xfc @ Pa.T) % q
        acc += np.exp(2j * np.pi * ang / q).sum(axis=0)
        del Ofc, Xfc, ang
    direct_all = acc / len(allS)
    err = 0.0; maxabs = 0.0; nonzero = 0
    for pi, pr in enumerate(pairs):
        a, b = pr[:8], pr[8:]
        direct = direct_all[pi]
        thm = one_round_cross(a, b, u, MajCore, ChCore, (A.K[0] + w) % q)
        err = max(err, abs(direct - thm)); maxabs = max(maxabs, abs(thm)); nonzero += int(abs(thm) > 1e-9)
    return dict(u=u, pairs=len(pairs), max_abs_error=float(err), max_abs_entry=float(maxabs), nonzero_entries=nonzero)


# ----------------------------------------------------------------------------- otp

def stage_otp(u=4, N=1 << 20, r_list=(1, 2, 3, 8, 16), seed=G.SEED):
    """One-time-pad theorem, numerically: message-word (counter) characters vs output characters
    over a uniform state are exactly 0 for every m != 0 (the step is a bijection of the state for
    each fixed word).  Sampled report: max |T| sqrt(N) per (counter word, r)."""
    rng = np.random.default_rng(seed)
    ms, _ = G.multipliers(u)
    q = 1 << u
    S = rng.integers(0, q, (N, 8), dtype=np.uint32)
    words = rng.integers(0, q, 16, dtype=np.uint32)
    res = {}
    for wcol in (0, 5):
        cw = rng.integers(0, q, N, dtype=np.uint32)
        w = [np.full(N, int(v), dtype=np.uint32) for v in words]
        w[wcol] = cw
        x = S.copy()
        Zc = G.char_matrix(cw, ms, u)
        for r in range(1, max(r_list) + 1):
            x = G.continue_states_w(x, u, "floor", r - 1, w[r - 1])
            if r in r_list:
                best = 0.0; where = None
                for i in range(8):
                    Zo = G.char_matrix(x[:, i], ms, u)
                    Tm = np.abs((Zo @ Zc.conj().T) / N)
                    k = int(np.argmax(Tm))
                    if Tm.flat[k] > best:
                        best = float(Tm.flat[k]); where = dict(word=i, b=ms[k // len(ms)], m=ms[k % len(ms)])
                res[f"w{wcol}_r{r}"] = dict(max_abs_T=best, ratio=float(best * np.sqrt(N)), where=where)
    print("otp: " + "; ".join(f"{k}: {v['ratio']:.2f} sd" for k, v in res.items()), flush=True)
    return dict(u=u, N=N, cells=res, note="max over 8 x |M|^2 entries; null ~ sqrt(2 ln K)")


# ----------------------------------------------------------------------------- psi sum

def psi_constants(u=32, scale="floor"):
    """c0, c0' with A0 = c0 + t, E0 = c0' + t (mod 2^u) for the nonce map on the real layout."""
    A = ARX(u, scale)
    T = np.zeros((1, 8), dtype=np.uint32)
    gen = G.nonce_states(A.S1, T, A.C, [1], u, scale)
    _, st1 = next(gen)
    # state after round 0: word 0 = A0 = c0 + 0, word 4 = E0 = c0' + 0
    return int(st1[0, 0]), int(st1[0, 4]), A


def psi_value(t, u, c0, c0p, S1, scale="floor"):
    """Psi(t) = S1(E0) + Ch(E0,e,f) + S0(A0) + Maj(A0,a,b) for arrays t (uint32), with E0 = c0'+t,
    A0 = c0 + t and (a,b,e,f) the words of the public state S1."""
    A = ARX(u, scale); m = np.uint32(A.mask)
    E0 = (np.uint32(c0p) + t.astype(np.uint32)) & m
    A0 = (np.uint32(c0) + t.astype(np.uint32)) & m
    a, b, f, g = (np.uint32(S1[i]) for i in (0, 1, 4, 5))
    def sig(v, rots):
        out = np.zeros_like(v)
        for r in rots:
            out ^= ((v >> np.uint32(r)) | (v << np.uint32(u - r))) & m
        return out
    S1E = sig(E0, A.s1r); S0A = sig(A0, A.s0r)
    Ch = (E0 & f) ^ ((~E0) & g)                 # Ch(E0, f_S1, g_S1) with register words 4, 5 after the shift
    Maj = (A0 & b) ^ (A0 & a) ^ (b & a)          # Maj(A0, a_S1, b_S1): register words 0, 1 after the shift
    return (S1E + Ch + S0A + Maj) & m


def stage_psi(u=32, bs=None, chunk=1 << 20, N32=1 << 24, scale="floor", seed=G.SEED):
    """S(b, m) = E_t[exp(2 pi i b Psi(t)/2^u) conj chi_m(t)] with Psi the first non-affine entry of the
    nonce map (r = 3: chord (t_0: m, t_1: b) -> output word 1).  Exact over all t by FFT for u <= 16
    (all m); sampled N = 2^24 at u = 32 for the probed m."""
    A = ARX(u, scale); q = 1 << u
    c0, c0p, _ = psi_constants(u, scale)
    # self-check: word 1 after 3 rounds equals c1 + Psi(t0) for t_1..t_7 = 0 (c1 = g_S1 + K_1)
    rngchk = np.random.default_rng(11)
    Tc = np.zeros((64, 8), dtype=np.uint32); Tc[:, 0] = rngchk.integers(0, q, 64, dtype=np.uint32)
    w1 = dict(G.nonce_states(A.S1, Tc, A.C, [3], u, scale))[3][:, 1].astype(np.int64)
    psi_c = psi_value(Tc[:, 0].astype(np.uint64), u, c0, c0p, A.S1, scale).astype(np.int64)
    w1_0 = int(dict(G.nonce_states(A.S1, np.zeros((1, 8), dtype=np.uint32), A.C, [3], u, scale))[3][0, 1])
    psi_0 = int(psi_value(np.array([0], dtype=np.uint64), u, c0, c0p, A.S1, scale)[0])
    assert np.all(((w1 - w1_0) - (psi_c - psi_0)) % q == 0), "Psi does not match the nonce map"
    ms, _ = G.multipliers(u)
    exact = u <= 16
    if exact:
        ms = list(range(q))
    structured_b = [1, 3, 5, 7, 15, 31, 33, 63, (q >> 1) - 1, q >> 1, (q >> 1) + 1, q >> 2, (q >> 2) + 1, 3 * (q >> 3), q - 1, q - 3]
    if exact:
        if u >= 16:
            bs = structured_b
        else:
            bs = list(range(q))
    else:
        bs = bs or structured_b
    out = dict(u=u, c0=c0, c0p=c0p, multipliers=ms, bs=bs, exact=exact, N=(q if exact else N32), S={},
               keep_rows=(u <= 8))
    if not exact:
        rng = np.random.default_rng(seed + 3)
        t_all = rng.integers(0, q, N32, dtype=np.uint64)
    for b in bs:
        acc = np.zeros(len(ms), dtype=np.complex128)
        if exact:
            t = np.arange(q, dtype=np.uint64)
            psi = psi_value(t, u, c0, c0p, A.S1, scale).astype(np.uint64)
            ang = ((psi * np.uint64(b)) & np.uint64(q - 1)).astype(np.float64) * (2 * np.pi / q)
            acc = np.fft.ifft(np.exp(1j * ang))          # ifft[m] = (1/q) sum_t f(t) e^{-2 pi i m t / q}
        else:
            for t0 in range(0, N32, chunk):
                t = t_all[t0:t0 + chunk]
                psi = psi_value(t, u, c0, c0p, A.S1, scale).astype(np.uint64)
                ang = ((psi * np.uint64(b)) & np.uint64(q - 1)).astype(np.float64) * (2 * np.pi / q)
                f = np.exp(1j * ang).astype(np.complex64)
                acc += (G.char_matrix(t, ms, u).conj() @ f).astype(np.complex128) / N32
        aabs = np.abs(acc)
        k = int(np.argmax(aabs))
        mb = float(aabs[ms.index(b % q)]) if (b % q) in ms else float("nan")
        row = dict(max=float(aabs[k]), argmax_m=int(ms[k]), at_m_eq_b=mb)
        if out["keep_rows"] or (u > 8 and b in structured_b) or not exact:
            row["abs"] = aabs.tolist(); row["phase_at_max"] = float(np.angle(acc[k]))
        out["S"][str(b)] = row
        print(f"psi u={u} b={b}: max |S| = {aabs[k]:.6g} at m={ms[k]}; |S(m=b)|={mb:.6g}", flush=True)
    return out


# ----------------------------------------------------------------------------- exact4 nonce map

def stage_exact4(R=16, workers=None):
    binary = G.build_backend()
    S1, C = G.pack_constants(4)
    raw = json.loads(subprocess.check_output([str(binary), "1", "4", "0", str(R), str(S1), str(C),
                                              str(workers or max(1, (os.cpu_count() or 2) - 1))]))
    q = raw["q"]; N = raw["N"]
    res = dict(N=N, u=4, R=R, per_r={})
    for r in range(1, R + 1):
        h = np.asarray(raw["h"][(r - 1) * 72: r * 72], dtype=np.float64).reshape(72, q, q) / N
        # C(m e_j, b e_i) = sum_{t,v} P(t_j=t, out_i=v) e^{2 pi i b v/q} e^{-2 pi i m t/q} = q * FFT_t(IFFT_v)  (ifft carries 1/q)
        Sb = np.fft.fft(np.fft.ifft(h, axis=2), axis=1) * q
        single = Sb[:64].reshape(8, 8, q, q)   # [j][i][m][b]
        uni = Sb[64:]                           # [i][m][b]
        diag = np.zeros((8, 8)); offdiag = np.zeros((8, 8)); offwhere = None
        for j in range(8):
            for i in range(8):
                blk = np.abs(single[j, i])
                diag[j, i] = blk.diagonal()[1:].max()
                o = blk.copy(); np.fill_diagonal(o, 0); o[0, :] = 0; o[:, 0] = 0
                if o.max() > offdiag.max():
                    offdiag[j, i] = o.max(); k = int(np.argmax(o)); offwhere = dict(j=j, i=i, m=k // q, b=k % q)
                else:
                    offdiag[j, i] = o.max()
        # skeleton: pure copies A_j / E_j in words 1..3 / 5..7 (r = j+2 .. j+4), with |C| = 1 iff j = 0
        skel = []
        for j in range(8):
            for i in range(8):
                if diag[j, i] > 1e-9:
                    skel.append(dict(j=j, i=i, abs=float(diag[j, i]), copy=(i in (1, 2, 3, 5, 6, 7) and j + 2 <= r <= j + 4)))
        res["per_r"][r] = dict(
            diag_max=float(diag.max()), diag_argmax=[int(v) for v in np.unravel_index(int(np.argmax(diag)), diag.shape)],
            offdiag_max=float(offdiag.max()), offdiag_argmax=offwhere,
            n_diag_nonzero=int((diag > 1e-9).sum()), diag=diag.round(6).tolist(),
            uniform_chord_max=float(np.abs(uni[:, 1:, 1:]).max()),
            uniform_chord_argmax=[int(v) for v in np.unravel_index(int(np.argmax(np.abs(uni[:, 1:, 1:]))), uni[:, 1:, 1:].shape)],
            skeleton=skel)
        print(f"exact4 r={r}: diag max {diag.max():.4f} at (j,i)={res['per_r'][r]['diag_argmax']}; off-diag max {offdiag.max():.2e} at {offwhere}; "
              f"uniform chord max {res['per_r'][r]['uniform_chord_max']:.4f}; copies with |C|>0.99: "
              f"{[(s['j'], s['i']) for s in skel if s['abs'] > 0.99]}", flush=True)
    return res


# ----------------------------------------------------------------------------- sampled nonce map

def stage_sampled32(N=1 << 20, r_list=(1, 2, 3, 4, 5, 6, 7, 8, 10, 12, 16, 24, 32, 48, 64), seed=G.SEED,
                    null_r=(3, 16, 64), chunk=1 << 18):
    """Cross-spectrum of the real-layout nonce map at u = 32, N secrets (resolution 2^-10 per entry).

    Pass A input rows: single words t_j (8K), the uniform chord m.1 (K), the anchor chords (t_0: m, t_1: b)
    for the exact Psi entry at r = 3.  Pass B input rows: adjacent chords (t_j: m, t_{j+1}: +-m) and the
    top-bit harmonic (t_j: m, t_{j+1}: 2^31 m).  Output rows: single words (8K).  C = Zout Zin^H / N,
    one output word at a time, accumulated in complex128 over column chunks."""
    A = ARX(32); u = 32
    ms, _ = G.multipliers(32); K = len(ms)
    rng = np.random.default_rng(seed)
    T = rng.integers(0, 2**32, (N, 8), dtype=np.uint32)
    small_ms = [m for m in ms if m <= 62]
    states = {r: st for r, st in G.nonce_states(A.S1, T, A.C, r_list, 32)}

    def cross(Zin, st, Znull=None):
        Rin = Zin.shape[0]
        C = np.zeros((8 * K, Rin), dtype=np.complex128)
        for i in range(8):
            Zo = G.char_matrix((Znull if Znull is not None else st)[:, i], ms, u)
            for c0 in range(0, N, chunk):
                C[i * K:(i + 1) * K] += (Zo[:, c0:c0 + chunk] @ Zin[:, c0:c0 + chunk].conj().T) / N
        return C

    # ---------------- pass A
    anchor_bs = [1, 3, 1 << 31, (1 << 31) + 1]
    nA = 8 * K + K + len(anchor_bs) * len(small_ms)
    ZinA = np.empty((nA, N), dtype=np.complex64)
    namesA = [f"t{j}:m={m}" for j in range(8) for m in ms]
    for j in range(8):
        ZinA[j * K:(j + 1) * K] = G.char_matrix(T[:, j], ms, u)
    U = np.ones((K, N), dtype=np.complex64)
    for j in range(8):
        U *= ZinA[j * K:(j + 1) * K]
    ZinA[8 * K:9 * K] = U; namesA += [f"uni:m={m}" for m in ms]
    del U
    base_anc = 9 * K
    for bi, b in enumerate(anchor_bs):
        Zb = G.char_matrix(T[:, 1], [b], u)[0]
        for mi, m in enumerate(small_ms):
            ZinA[base_anc + bi * len(small_ms) + mi] = ZinA[0 * K + ms.index(m)] * Zb
            namesA.append(f"anchor01:m={m},b={b}")
    res = dict(N=N, r_list=list(r_list), K=K, n_rows_A=int(nA), per_r={})
    rng_null = np.random.default_rng(seed + 99)
    Znull = rng_null.integers(0, 2**32, (N, 8), dtype=np.uint32)
    for r in r_list:
        t0 = time.time()
        C = cross(ZinA, states[r])
        ab = np.abs(C)
        single = ab[:, :8 * K].reshape(8, K, 8, K)[:, 1:, :, 1:]      # [out word i][b][in word j][m]
        ii, bb, jj, mm = np.unravel_index(int(np.argmax(single)), single.shape); bb += 1; mm += 1
        anc = ab[:, base_anc:]
        oc, ic = np.unravel_index(int(np.argmax(anc)), anc.shape)
        cell = dict(max_single=float(single.max()), argmax_single=dict(word=int(ii), b=ms[bb], j=int(jj), m=ms[mm]),
                    max_single_ratio=float(single.max() * np.sqrt(N)),
                    uniform_chord_max=float(ab[:, 8 * K:9 * K].max()), uniform_chord_ratio=float(ab[:, 8 * K:9 * K].max() * np.sqrt(N)),
                    anchor_chord_max=float(anc.max()), anchor_chord_argmax=dict(out_word=int(oc // K), out_b=ms[oc % K], chord=namesA[base_anc + int(ic)]),
                    seconds=round(time.time() - t0, 1))
        if r in null_r:
            Cn = np.abs(cross(ZinA, None, Znull))
            cell.update(null_max=float(Cn.max()), null_ratio=float(Cn.max() * np.sqrt(N)),
                        null_single_ratio=float(Cn[:, :8 * K].reshape(8, K, 8, K)[:, 1:, :, 1:].max() * np.sqrt(N)))
        if r == 3:
            blk = {}
            for bi, b in enumerate(anchor_bs):
                blk[str(b)] = [[m, float(abs(C[1 * K + ms.index(b), base_anc + bi * len(small_ms) + mi])), float(np.angle(C[1 * K + ms.index(b), base_anc + bi * len(small_ms) + mi]))]
                               for mi, m in enumerate(small_ms)]
            res["r3_anchor_block_word1"] = blk
        res["per_r"][r] = cell
        print(f"sampled32 r={r}: single max {single.max():.4g} ({single.max()*np.sqrt(N):.1f} sd) at {cell['argmax_single']}; "
              f"anchor max {anc.max():.4g}; uni max {cell['uniform_chord_max']:.4g} ({cell['uniform_chord_ratio']:.1f} sd); "
              f"null {cell.get('null_ratio', 'n/a')} sd [{time.time()-t0:.0f}s]", flush=True)
    # ---------------- pass B: adjacent chords (built in place after freeing ZinA)
    nB = 8 * K + 7 * len(small_ms) * 3
    ZinB = np.empty((nB, N), dtype=np.complex64)
    namesB = [f"t{j}:m={m}" for j in range(8) for m in ms]
    ZinB[:8 * K] = ZinA[:8 * K]
    del ZinA
    row = 8 * K
    for j in range(7):
        for m in small_ms:
            Zm = ZinB[j * K + ms.index(m)]
            for m2 in (m, (-m) % 2**32, (1 << 31) * m % 2**32):
                ZinB[row] = Zm * G.char_matrix(T[:, j + 1], [m2], u)[0]; namesB.append(f"adj{j}{j+1}:m={m},m2={m2}"); row += 1
    for r in r_list:
        t0 = time.time()
        C = cross(ZinB, states[r])
        ab = np.abs(C)
        adj = ab[:, 8 * K:]
        oa, ia = np.unravel_index(int(np.argmax(adj)), adj.shape)
        res["per_r"][r].update(adj_chord_max=float(adj.max()), adj_chord_ratio=float(adj.max() * np.sqrt(N)),
                               adj_chord_argmax=dict(out_word=int(oa // K), out_b=ms[oa % K], chord=namesB[8 * K + int(ia)]),
                               b_seconds=round(time.time() - t0, 1))
        print(f"sampled32 pass B r={r}: adjacent-chord max {adj.max():.4g} ({adj.max()*np.sqrt(N):.1f} sd) at {res['per_r'][r]['adj_chord_argmax']} [{time.time()-t0:.0f}s]", flush=True)
    return res


def stage_sampled32_passB(N=1 << 17, r_list=(1, 2, 3, 4, 5, 6, 7, 8, 10, 12, 16, 24, 32, 48, 64), seed=G.SEED, chunk=1 << 16):
    """Pass B of the nonce-map cross-spectrum at u = 32 as a separate low-memory stage: input rows are
    the single words t_j and the adjacent chords (t_j: m, t_{j+1}: m' ) for m <= 62 and m' in
    {m, -m, 2^31 m}; outputs single words.  Same seed as pass A, so the secrets are identical."""
    A = ARX(32); u = 32
    ms, _ = G.multipliers(32); K = len(ms)
    rng = np.random.default_rng(seed)
    T = rng.integers(0, 2**32, (N, 8), dtype=np.uint32)
    small_ms = [m for m in ms if m <= 62]
    states = {r: st for r, st in G.nonce_states(A.S1, T, A.C, r_list, 32)}
    nB = 8 * K + 7 * len(small_ms) * 3
    ZinB = np.empty((nB, N), dtype=np.complex64)
    namesB = [f"t{j}:m={m}" for j in range(8) for m in ms]
    for j in range(8):
        ZinB[j * K:(j + 1) * K] = G.char_matrix(T[:, j], ms, u)
    row = 8 * K
    for j in range(7):
        for m in small_ms:
            Zm = ZinB[j * K + ms.index(m)]
            for m2 in (m, (-m) % 2**32, (1 << 31) * m % 2**32):
                ZinB[row] = Zm * G.char_matrix(T[:, j + 1], [m2], u)[0]; namesB.append(f"adj{j}{j+1}:m={m},m2={m2}"); row += 1
    res = dict(N=N, r_list=list(r_list), K=K, n_rows=int(nB), per_r={})
    for r in r_list:
        t0 = time.time()
        C = np.zeros((8 * K, nB), dtype=np.complex128)
        for i in range(8):
            Zo = G.char_matrix(states[r][:, i], ms, u)
            for c0 in range(0, N, chunk):
                C[i * K:(i + 1) * K] += (Zo[:, c0:c0 + chunk] @ ZinB[:, c0:c0 + chunk].conj().T) / N
        ab = np.abs(C)
        adj = ab[:, 8 * K:]
        oa, ia = np.unravel_index(int(np.argmax(adj)), adj.shape)
        res["per_r"][r] = dict(adj_chord_max=float(adj.max()), adj_chord_ratio=float(adj.max() * np.sqrt(N)),
                               adj_chord_argmax=dict(out_word=int(oa // K), out_b=ms[oa % K], chord=namesB[8 * K + int(ia)]),
                               single_max=float(ab[:, :8 * K].max()),
                               seconds=round(time.time() - t0, 1))
        print(f"passB r={r}: adjacent-chord max {adj.max():.4g} ({adj.max()*np.sqrt(N):.1f} sd) at {res['per_r'][r]['adj_chord_argmax']} [{time.time()-t0:.0f}s]", flush=True)
    return res


# ----------------------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", required=True)
    ap.add_argument("--out", default=str(RESULTS / "g2_transfer.json"))
    a = ap.parse_args()
    RESULTS.mkdir(exist_ok=True)
    path = Path(a.out)
    data = json.loads(path.read_text()) if path.exists() else {}
    t0 = time.time()
    stages = dict(cores=lambda: stage_cores(), theorem=lambda: stage_theorem_check(), otp=lambda: stage_otp(),
                  psi32=lambda: stage_psi(32), psi8=lambda: stage_psi(8), psi12=lambda: stage_psi(12), psi16=lambda: stage_psi(16),
                  exact4=lambda: stage_exact4(), sampled32=lambda: stage_sampled32())
    data[a.stage] = stages[a.stage]()
    data.setdefault("meta", {})[a.stage + "_seconds"] = round(time.time() - t0, 1)
    path.write_text(json.dumps(data, indent=1, default=G.json_default))
    print(f"wrote {path} in {time.time()-t0:.0f}s")


if __name__ == "__main__":
    main()
