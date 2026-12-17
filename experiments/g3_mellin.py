#!/usr/bin/env python3
"""G3 — the mixed basis: multiplicative characters of Z/(2^u - 1), the Gauss bridge, and the
compression of the SHA-256 word operators in the Fourier / Walsh / Mellin bases.

Exact structure (direction3 G3.1)
  * fold(x) = x mod (2^u - 1); rotr(x, r) -> 2^(-r) fold(x): rotations are *multiplication* in Z/M,
    so they are diagonal in the multiplicative characters (the discrete Mellin basis).
  * 2^u - 1 = product of the Fermat primes 3, 5, 17, 257, 65537 (u = 4, 8, 16, 32): Z/M^* is a
    2-group, every Mellin character has 2-power order, and the Fourier <-> Mellin bridge on Z/M
    is the Gauss sum G(psi, chi_k) = sum_x psi(x) e^{2 pi i k x / M}, |G| = sqrt(M) on units
    (mutually unbiased bases), factoring over the primes with |G_p| = sqrt(p).
  * The bridge that is *not* classical: sum_{x < 2^u} e^{2 pi i k x / 2^u} conj psi(fold(x)) — the
    Fourier basis of Z/2^u against the Mellin basis of Z/M.  The two moduli differ by exactly the
    carry out of the top bit; this sum is the size of that mismatch.

Stages
  structure   fold/rotation identity, group law, Gauss sums (all psi, k at u = 4, 8; CRT check at 16)
  bridges     the three pairwise bridges at u = 8 (Fourier-Mellin on Z/M, Fourier(2^u)-Mellin(M),
              Fourier-Walsh with its closed-form cosine/sine law, Walsh-Mellin), flatness profiles
  kernels     rho_r, tau_c, Sigma0, Sigma1, sigma0, sigma1 at u = 8 (full) and u = 16 (structured):
              kernel in each basis, per-input-vector compression (n99, max coefficient)
  spectrum    Mellin spectrum of the F3.2 offset law: exact two-round class law at u = 32, exact
              exhaustive marginals at u = 3/4, sampled u = 8 (2^20) and u = 32 (2^22) for low-order
              characters, with the synthetic uniform null
"""
from __future__ import annotations

import argparse
import itertools
import json
import math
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
F3 = HERE.parent / "archive" / "session-repos" / "f3-spectrum"


# ----------------------------------------------------------------------------- characters

def all_mellin_chars(u, max_order=None):
    """All multiplicative characters of Z/(2^u-1) as exponent vectors k = (k_i) over the prime
    factors (psi = prod_i exp(2 pi i k_i log_{g_i}(x) / (p_i - 1))), optionally restricted to
    order dividing 2^max_order."""
    tabs = G.mellin_tables(u)
    ranges = []
    for tb in tabs["tabs"]:
        n = tb["order"]
        step = 1
        if max_order is not None:
            two = n & (-n)
            step = max(1, n // min(n, 1 << max_order))
        ranges.append(range(0, n, step))
    ks = [tuple(int(v) for v in k) for k in itertools.product(*ranges)]
    return tabs, ks


def structured_mellin_chars(u, n_random=32, max_order=8, seed=G.SEED):
    """A structured subset for large u: quadratic-type characters, order-2^j characters pure on one
    prime, and random characters of order dividing 2^max_order."""
    tabs = G.mellin_tables(u)
    n = len(tabs["tabs"])
    ks = set()
    for bits in itertools.product((0, 1), repeat=n):
        ks.add(tuple(int(tb["order"] // 2) * b for tb, b in zip(tabs["tabs"], bits)))
    for i, tb in enumerate(tabs["tabs"]):
        for j in range(1, min(max_order, int(math.log2(tb["order"]))) + 1):
            k = [0] * n; k[i] = tb["order"] // (1 << j); ks.add(tuple(int(v) for v in k))
    rng = np.random.default_rng(seed + u)
    while len(ks) < 2 ** n + sum(min(max_order, int(math.log2(tb["order"]))) for tb in tabs["tabs"]) + n_random:
        k = []
        for tb in tabs["tabs"]:
            step = max(1, tb["order"] // min(tb["order"], 1 << max_order))
            k.append(int(rng.integers(0, tb["order"] // step)) * step)
        ks.add(tuple(k))
    return tabs, sorted(ks)


def mellin_eval(x, u, tabs, ks):
    """(len(ks), len(x)) complex128 of psi_k(fold(x)); 0 on non-units and on the double fibre."""
    f = G.fold(np.asarray(x, dtype=np.int64), u)
    return np.stack([G.mellin_char(f, u, tabs, k) for k in ks])


def mellin_means(x, u, tabs, ks):
    """|E psi_k(fold(x))| for each k, O(N) memory (one character at a time)."""
    f = G.fold(np.asarray(x, dtype=np.int64), u)
    return np.array([abs(G.mellin_char(f, u, tabs, k).mean()) for k in ks])


def character_orders(tabs, ks):
    out = []
    for k in ks:
        o = 1
        for tb, ki in zip(tabs["tabs"], k):
            if ki:
                o = max(o, tb["order"] // math.gcd(tb["order"], ki))
        out.append(o)
    return out


# ----------------------------------------------------------------------------- structure

def stage_structure():
    res = {}
    # fold / rotation identity at every width 4..32, both directions, all r (exhaustive over x at u<=16, random at 32)
    rng = np.random.default_rng(G.SEED)
    foldrot = {}
    for u in (4, 5, 8, 12, 16, 32):
        M = (1 << u) - 1
        x = np.arange(M + 1, dtype=np.int64) if u <= 16 else np.concatenate([np.array([0, M, 1, M - 1]), rng.integers(0, M, 20000, dtype=np.int64)])
        bad = 0
        for r in range(1, u):
            rotr = ((x >> r) | ((x << (u - r)) & M)) & M
            f = G.fold(rotr, u); g = (G.fold(x, u) * pow(2, u - r, M)) % M
            bad += int((f != g).sum())
        foldrot[u] = dict(values_checked=int(len(x)), mismatches=bad)
    res["fold_rotation_identity"] = foldrot
    # group structure
    groups = {}
    for u in (4, 8, 16, 32):
        tabs = G.mellin_tables(u)
        M = tabs["M"]
        groups[u] = dict(M=M, primes=tabs["ps"], phi=int(np.prod([tb["order"] for tb in tabs["tabs"]])),
                         cyclic_factors=[int(tb["order"]) for tb in tabs["tabs"]],
                         exponent=int(max(tb["order"] for tb in tabs["tabs"])),
                         order_of_2=int(tabs["tabs"][0]["order"] if u == 4 else 0) or None,
                         generators=[int(tb["g"]) for tb in tabs["tabs"]],
                         unit_fraction=float(np.prod([1 - 1 / p for p in tabs["ps"]])))
        # order of 2 mod M is u (2^u = 1): check
        o = 1; v = 2 % M
        while v != 1:
            v = v * 2 % M; o += 1
        groups[u]["order_of_2"] = o
    res["group"] = groups
    # Gauss sums over Z/M: all psi, all k at u = 4, 8; CRT check at u = 16 on a subset
    gauss = {}
    for u in (4, 8):
        tabs, ks = all_mellin_chars(u)
        M = tabs["M"]
        x = np.arange(M, dtype=np.int64)
        P = mellin_eval(x, u, tabs, ks)                         # (npsi, M), 0 on non-units
        Gm = np.fft.fft(P, axis=1)                               # G(psi, chi_k) with e^{-2 pi i kx/M} convention
        mag = np.abs(Gm)
        sq = math.sqrt(M)
        nontriv = np.array([any(k) for k in ks])
        unit_k = np.array([math.gcd(k, M) == 1 for k in range(M)])
        sub = mag[nontriv][:, unit_k]
        gauss[u] = dict(M=M, n_chars=len(ks), n_nontrivial=int(nontriv.sum()),
                        primitive_chars=int(sum(all(ki for ki in k) for k in ks)),
                        min_abs_nontriv_unit_k=float(sub.min()), max_abs_nontriv_unit_k=float(sub.max()), sqrtM=sq,
                        fraction_within_tol_of_sqrtM=float((np.abs(sub - sq) < 1e-6).mean()),
                        trivial_psi_row_nonzero_k=mag[~nontriv][:, 1:].max().item() if (~nontriv).any() else None,
                        nontriv_psi_k0_max=float(mag[nontriv][:, 0].max()),
                        imprimitive_min=float(mag[np.array([any(k) and not all(k) for k in ks])][:, unit_k].min()) if any(any(k) and not all(k) for k in ks) else None)
    # CRT factorisation check at u = 16: G_M(psi, chi_k) = prod_i G_{p_i}(psi_i, chi_{k mod p_i})
    tabs, ks = structured_mellin_chars(16, n_random=8, max_order=16)
    M = tabs["M"]
    rng = np.random.default_rng(5)
    maxerr = 0.0; checked = 0
    xM = np.arange(M, dtype=np.int64)
    for k in ks[:40]:
        psi = G.mellin_char(xM, 16, tabs, k)
        Gk = np.fft.fft(psi)                                  # sum_x psi(x) e^{-2 pi i k x / M}
        for kk in rng.integers(1, M, 20):
            prod = 1.0 + 0j
            for ti, tb in enumerate(tabs["tabs"]):
                p = tb["p"]; xi = np.arange(p, dtype=np.int64)
                lg = np.where(xi % p != 0, tb["log"][xi % p], -1)
                psii = np.where(lg >= 0, np.exp(2j * np.pi * ((lg * k[ti]) % (p - 1)) / (p - 1)), 0.0)
                ki = (int(kk) * pow(M // p, -1, p)) % p        # e(k x / M) = prod_i e(k_i x_i / p_i), k_i = k (M/p_i)^-1 mod p_i
                prod *= np.sum(psii * np.exp(-2j * np.pi * ki * xi / p))
            maxerr = max(maxerr, abs(Gk[int(kk)] - prod) / M); checked += 1
    gauss[16] = dict(M=M, crt_factorisation_max_rel_error=float(maxerr), checked=checked)
    res["gauss"] = gauss
    print("structure: " + json.dumps(res, default=G.json_default)[:1500], flush=True)
    return res


# ----------------------------------------------------------------------------- bridges

def bridge_profile(B):
    """B: (n_out, n_in) complex matrix of <b_i, c_j> (unnormalised sums over x<2^u, i.e. divide by 2^u
    for the coefficient).  Returns flatness statistics of the coefficient magnitudes."""
    mag = np.abs(B)
    return dict(rows=int(B.shape[0]), cols=int(B.shape[1]), max_abs=float(mag.max()), min_abs_nonzero=float(mag[mag > 1e-9].min()) if (mag > 1e-9).any() else 0.0,
                mean_abs=float(mag.mean()), frac_exactly_zero=float((mag <= 1e-9).mean()))


def stage_bridges(u=8):
    q = 1 << u; M = (1 << u) - 1
    x = np.arange(q, dtype=np.int64)
    res = {}
    # Fourier (Z/2^u) basis rows: chi_k(x) = e^{2 pi i k x / 2^u}
    F = np.exp(2j * np.pi * (((x[None, :] * np.arange(q)[:, None]) % q) / q))      # (q, q) [k][x]
    # Walsh rows
    bits = ((x[:, None] >> np.arange(u)) & 1)
    Walsh = np.stack([np.exp(1j * np.pi * (bits @ np.array([(alpha >> i) & 1 for i in range(u)]))) for alpha in range(q)])  # (q, q)
    tabs, ks = all_mellin_chars(u)
    Mell = mellin_eval(x, u, tabs, ks)                                         # (npsi, q)
    # 1. Fourier(Z/M) <-> Mellin on Z/M: the Gauss sums (classical)
    # 2. Fourier(2^u) <-> Mellin(M): mixed moduli
    B_FM = F @ Mell.conj().T / q                                              # [k][psi]
    # 3. Fourier(2^u) <-> Walsh: closed form
    B_FW = F @ Walsh.conj().T / q
    # closed form: |<chi_k, W_alpha>| = prod_{i: alpha_i=0} |cos(pi k 2^{i-u})| * prod_{i: alpha_i=1} |sin(pi k 2^{i-u})|
    ang = np.pi * (np.arange(q)[:, None] * (1.0 / (1 << u)) * (1 << np.arange(u))[None, :])   # (k, i)
    cosv = np.abs(np.cos(ang)); sinv = np.abs(np.sin(ang))
    abits = ((np.arange(q)[:, None] >> np.arange(u)[None, :]) & 1)             # (alpha, i)
    closed = np.where(abits[:, None, :] == 0, cosv[None, :, :], sinv[None, :, :]).prod(axis=2)  # (alpha, k)
    err_fw = float(np.abs(np.abs(B_FW.T) - closed).max())
    # 4. Walsh <-> Mellin
    B_WM = Walsh @ Mell.conj().T / q                                          # [alpha][psi]
    res["fourier_mellin_on_ZM"] = None  # the classical Gauss sum; see structure
    res["fourier2u_mellinM"] = bridge_profile(B_FM)
    res["fourier_walsh"] = dict(**bridge_profile(B_FW), closed_form_max_error=err_fw)
    res["walsh_mellin"] = bridge_profile(B_WM)
    # classical Gauss on Z/M for comparison: Fourier(Z/M) rows e^{2 pi i k x / M} over x in Z/M (units only)
    xM = np.arange(M, dtype=np.int64)
    FM = np.exp(2j * np.pi * (((xM[None, :] * np.arange(M)[:, None]) % M) / M))
    MellM = mellin_eval(xM, u, tabs, ks)
    B_G = FM @ MellM.conj().T / M
    res["gauss_ZM"] = bridge_profile(B_G)
    # normalised comparison: max coefficient magnitudes per bridge (coefficient = sum / size)
    res["summary"] = dict(
        note="coefficient magnitude |<b, c>|; flat = mutually unbiased; sqrt(1/size) is the MUB value",
        fourier2u_mellinM_max=res["fourier2u_mellinM"]["max_abs"], fourier2u_mellinM_min_nonzero=res["fourier2u_mellinM"]["min_abs_nonzero"],
        gauss_ZM_max=res["gauss_ZM"]["max_abs"], gauss_ZM_min_nonzero=res["gauss_ZM"]["min_abs_nonzero"],
        mub_value_ZM=1 / math.sqrt(M), fourier_walsh_max=res["fourier_walsh"]["max_abs"], fourier_walsh_min_nonzero=res["fourier_walsh"]["min_abs_nonzero"],
        walsh_mellin_max=res["walsh_mellin"]["max_abs"], walsh_mellin_min_nonzero=res["walsh_mellin"]["min_abs_nonzero"])
    # distribution of the mixed bridge for nontrivial psi and k != 0 (the mismatch of the moduli)
    nontriv = np.array([any(kk) for kk in ks])
    mixed = np.abs(B_FM[1:, :][:, nontriv])
    res["mixed_bridge_nontrivial"] = dict(median=float(np.median(mixed)), p10=float(np.percentile(mixed, 10)), p90=float(np.percentile(mixed, 90)),
                                          max=float(mixed.max()), min=float(mixed.min()), mub=1 / math.sqrt(M))
    print("bridges: " + json.dumps(res["summary"]), flush=True)
    print("mixed (nontrivial): " + json.dumps(res["mixed_bridge_nontrivial"]), flush=True)
    return res


# ----------------------------------------------------------------------------- operator kernels

def word_operators(u):
    A = ARX(u, "floor")
    m = A.mask
    x = np.arange(1 << u, dtype=np.int64)
    ops = {}
    for r in sorted(set(A.s1r) | set(A.s0r)):
        if r:
            ops[f"rotr{r}"] = ((x >> r) | ((x << (u - r)) & m)) & m
    ops["Sigma0"] = np.zeros_like(x); ops["Sigma1"] = np.zeros_like(x)
    for r in A.s0r:
        ops["Sigma0"] ^= ((x >> r) | ((x << (u - r)) & m)) & m
    for r in A.s1r:
        ops["Sigma1"] ^= ((x >> r) | ((x << (u - r)) & m)) & m
    a, b, c = A.g0; d, e, f = A.g1
    ops["sigma0"] = (((x >> a) | ((x << (u - a)) & m)) & m) ^ (((x >> b) | ((x << (u - b)) & m)) & m) ^ (x >> c)
    ops["sigma1"] = (((x >> d) | ((x << (u - d)) & m)) & m) ^ (((x >> e) | ((x << (u - e)) & m)) & m) ^ (x >> f)
    ops["add_K0"] = (x + A.K[0]) & m
    ops["add_1"] = (x + 1) & m
    return ops, A


def basis_matrices(u, x, tabs, ks):
    q = 1 << u
    F = np.exp(2j * np.pi * ((x[None, :] * np.arange(q)[:, None]) & (q - 1)) / q)     # (q, q) [k][x]
    bits = ((x[:, None] >> np.arange(u)) & 1).astype(np.int64)
    abits = ((np.arange(q)[:, None] >> np.arange(u)[None, :]) & 1).astype(np.int64)
    W = np.where((bits @ abits.T) % 2 == 0, 1.0, -1.0).T                          # (alpha, x)
    Mell = mellin_eval(x, u, tabs, ks)
    return dict(F=F, W=W, M=Mell)


def kernel(Bout, Bin, Ox):
    """M[i, j] = (1/N) sum_x conj Bout[i](O(x)) Bin[j](x)."""
    return (np.conj(Bout[:, Ox]) @ Bin.T) / Bin.shape[1]


def column_profile(Mcol):
    p = np.abs(Mcol) ** 2
    tot = p.sum(axis=0)
    s = np.sort(p, axis=0)[::-1]
    cum = np.cumsum(s, axis=0)
    n99 = (cum < 0.99 * tot).sum(axis=0) + 1
    return dict(mean_energy=float(tot.mean()), mean_n99=float(n99.mean()), max_n99=int(n99.max()),
                mean_max_coef=float(np.sqrt(s[0]).mean()), overall_max_coef=float(np.sqrt(s[0]).max()))


def stage_kernels(u=8, structured_u16=True):
    res = {}
    for uu in ([u] + ([16] if structured_u16 else [])):
        ops, A = word_operators(uu)
        if uu <= 8:
            tabs, ks = all_mellin_chars(uu)
            x = np.arange(1 << uu, dtype=np.int64)
            B = basis_matrices(uu, x, tabs, ks)
        else:
            tabs, ks = structured_mellin_chars(uu, n_random=16, max_order=16)
            x = np.arange(1 << uu, dtype=np.int64)
            # Fourier/Walsh at u = 16 would be 65536 x 65536: structured rows only
            ms, _ = G.multipliers(uu)
            F = np.exp(2j * np.pi * ((x[None, :] * np.array(ms)[:, None]) & ((1 << uu) - 1)) / (1 << uu))
            alpha_masks = [1 << i for i in range(uu)] + [(1 << i) | (1 << j) for i in range(uu) for j in range(i + 1, min(uu, i + 4))] + [0]
            bits = ((x[:, None] >> np.arange(uu)) & 1).astype(np.int64)
            am = ((np.array(alpha_masks)[:, None] >> np.arange(uu)[None, :]) & 1).astype(np.int64)
            W = np.where((bits @ am.T) % 2 == 0, 1.0, -1.0).T
            B = dict(F=F, W=W, M=mellin_eval(x, uu, tabs, ks))
        tab = {}
        for name, Ox in ops.items():
            row = {}
            for oname, Bout in B.items():
                for iname, Bin in B.items():
                    K = kernel(Bout, Bin, Ox)
                    row[f"{oname}<-{iname}"] = column_profile(K)
            tab[name] = row
            best = {k: round(v["mean_n99"], 1) for k, v in row.items() if v["mean_n99"] <= 1.01}
            res[f"u{uu}"] = res.get(f"u{uu}", {})
            res[f"u{uu}"][name] = dict(diagonal_in=best, n_basis={k: int(v.shape[0]) for k, v in B.items()},
                                       profile={k: dict(mean_n99=v["mean_n99"], mean_max_coef=v["mean_max_coef"]) for k, v in row.items()})
            print(f"kernels u={uu} {name}: diagonal in {best}; Fourier<-Fourier mean_n99={row['F<-F']['mean_n99']:.1f}, "
                  f"Mell<-Mell mean_n99={row['M<-M']['mean_n99']:.1f}, F<-M={row['F<-M']['mean_n99']:.1f}, M<-F={row['M<-F']['mean_n99']:.1f}", flush=True)
    return res


# ----------------------------------------------------------------------------- offset spectrum

def two_round_classes(u=32, scale="floor"):
    """Exact two-active-round top-bit class law (F1 §22): offsets (x+y+T(C+M), T,0,0, x+T C, T,0,0)."""
    sys.path.insert(0, str(F3))
    import spectrum as S3
    classes, info = S3.top_two_round_classes(u, scale)
    return classes, info


def stage_spectrum(N8=1 << 20, N32=1 << 22, r_list=(2, 3, 4, 5, 6, 8, 10, 12, 16), seed=G.SEED):
    res = {}
    nontrivial = lambda ks: [k for k in ks if any(k)]
    # (a) exact two-round class law at u = 32 and u = 8, 4
    for u in (32, 8, 4):
        classes, info = two_round_classes(u)
        tabs, ks = structured_mellin_chars(u, n_random=8) if u == 32 else all_mellin_chars(u)
        ks = nontrivial(ks)
        tot = sum(classes.values())
        rows = {}
        for w in (0, 4, 1):
            vals = np.array([d[w] for d in classes], dtype=np.int64)
            cnt = np.array([classes[d] for d in classes], dtype=np.float64)
            P = mellin_eval(vals, u, tabs, ks)               # (npsi, nclass)
            means = (P @ cnt) / tot
            mag = np.abs(means)
            orders = character_orders(tabs, ks)
            k = int(np.argmax(mag))
            # additive comparison on the same classes: |E chi_m| for the probed m
            ms, _ = G.multipliers(u)
            add = np.abs(np.array([np.sum(cnt * np.exp(2j * np.pi * ((m * vals) % (1 << u)) / (1 << u))) / tot for m in ms]))
            rows[w] = dict(mellin_max=float(mag.max()), mellin_argmax=dict(k=list(ks[k]), order=orders[k]),
                           mellin_top=[[list(ks[i]), float(mag[i])] for i in np.argsort(-mag)[:5]],
                           additive_max=float(add.max()), additive_argmax=ms[int(np.argmax(add))],
                           support=int(len(classes)), total=int(tot), classes=info)
        res[f"two_round_u{u}"] = rows
        print(f"two-round u={u}: " + "; ".join(f"word {w}: Mellin max {rows[w]['mellin_max']:.4f} (order {rows[w]['mellin_argmax']['order']}) vs additive max {rows[w]['additive_max']:.4f}" for w in rows), flush=True)
    # (b) exact exhaustive marginals at u = 3 (all 2^24 states) and u = 4 (2^32 via the G1 C backend joints)
    tabs3, ks3 = all_mellin_chars(3); ks3 = nontrivial(ks3)
    tabs4, ks4 = all_mellin_chars(4); ks4 = nontrivial(ks4)
    ex = {}
    X = G.all_states_u3(); Y = X.copy(); Y[:, [0, 4]] = (Y[:, [0, 4]] + np.uint32(4)) & np.uint32(7)
    ms3, _ = G.multipliers(3); ms4, _ = G.multipliers(4)
    for bit in (2, 1):
        X = G.all_states_u3(); Y = X.copy(); Y[:, [0, 4]] = (Y[:, [0, 4]] + np.uint32(1 << bit)) & np.uint32(7)
        for r in range(1, 17):
            if r > 1:
                bw = G.block_word_at(r - 1, 3, "floor"); X = G.continue_states(X, 3, "floor", r - 1, bw); Y = G.continue_states(Y, 3, "floor", r - 1, bw)
            if r in r_list:
                D = ((X.astype(np.int64) - Y.astype(np.int64)) & 7)
                best = {}
                for w in range(8):
                    if np.all(D[:, w] == D[0, w]):
                        continue
                    h = np.bincount(D[:, w], minlength=8).astype(np.float64) / len(D)
                    mm = np.abs(mellin_eval(np.arange(8), 3, tabs3, ks3) @ h)
                    am = np.abs(np.array([np.sum(h * np.exp(2j * np.pi * ((m * np.arange(8)) % 8) / 8)) for m in ms3]))
                    best[w] = (float(mm.max()), float(am.max()))
                ex[f"bit{bit}_r{r}"] = dict(mellin_max=max(v[0] for v in best.values()), additive_max=max(v[1] for v in best.values()),
                                           mellin_by_word=[round(v[0], 4) for v in best.values()])
    res["exact_u3"] = ex
    # (c) sampled u = 8 and u = 32 with the synthetic null
    samp = {}
    for u, N in ((8, N8), (32, N32)):
        tabs, ks = structured_mellin_chars(u, n_random=24, max_order=8)
        ks = nontrivial(ks)
        ms, _ = G.multipliers(u)
        rng = np.random.default_rng(seed + 31)
        nullx = rng.integers(0, 1 << u, (N // 4, 8), dtype=np.uint32)
        nullbest = 0.0
        for w in range(8):
            nullbest = max(nullbest, float(mellin_means(nullx[:, w], u, tabs, ks).max()))
        for bit in (u - 1, 1):
            per = {}
            for r, D in G.sampled_offsets(u, "floor", bit, r_list, N, seed + u * 7 + bit):
                mm = 0.0; am = 0.0; wbest = None; variable = []
                for w in range(8):
                    x = D[:, w]
                    if np.all(x == x[0]):          # deterministic register copy: |mean| = 1 trivially
                        continue
                    variable.append(w)
                    v = float(mellin_means(x, u, tabs, ks).max())
                    if v > mm:
                        mm = v; wbest = w
                    am = max(am, float(np.abs(G.char_means(x, ms, u)).max()))
                per[r] = dict(mellin_max=mm, mellin_word=wbest, additive_max=am, mellin_ratio=mm * math.sqrt(N), additive_ratio=am * math.sqrt(N),
                              variable_words=variable)
                print(f"spectrum u={u} bit={bit} r={r}: Mellin max {mm:.4g} ({mm*math.sqrt(N):.1f} sd) word {wbest}; additive max {am:.4g} ({am*math.sqrt(N):.1f} sd)", flush=True)
            samp[f"u{u}_bit{bit}"] = dict(N=N, n_chars=len(ks), null_max_mellin=nullbest, null_ratio=nullbest * math.sqrt(N // 4), per_r={str(k): v for k, v in per.items()})
    res["sampled"] = samp
    return res


# ----------------------------------------------------------------------------- Sigma as multiplication

def stage_carry(widths=(8, 12, 16, 32), N32=1 << 22, seed=G.SEED):
    """Sigma(x) = XOR_i rotr(x, r_i) vs c * fold(x) mod M with c = sum_i 2^(u - r_i): the Mellin basis
    diagonalises the multiplication exactly; the XOR carries are the whole mismatch.  Exact over all
    x for u <= 16, sampled at u = 32."""
    res = {}
    for u in widths:
        A = ARX(u, "floor"); M = (1 << u) - 1; m = A.mask
        rng = np.random.default_rng(seed + u)
        x = np.arange(1 << u, dtype=np.int64) if u <= 16 else rng.integers(0, 1 << u, N32, dtype=np.int64)
        fx = G.fold(x, u)
        rows = {}
        for name, rots, shift in (("Sigma0", A.s0r, 0), ("Sigma1", A.s1r, 0), ("sigma0", A.g0[:2], A.g0[2]), ("sigma1", A.g1[:2], A.g1[2])):
            S = np.zeros_like(x)
            for r in rots:
                S ^= ((x >> r) | ((x << (u - r)) & m)) & m
            if shift:
                S ^= x >> shift
            c = sum(pow(2, u - r, M) for r in rots) % M
            fS = G.fold(S, u)
            corr = (fS - c * fx) % M
            unit = (fx != 0) & (np.gcd(fx, M) == 1) if u <= 16 else (fx != 0)
            vals, cnt = np.unique(corr, return_counts=True)
            top = np.argsort(-cnt)[:5]
            # the correction restricted to units (where the Mellin diagonal applies)
            cu = corr[unit]; valsu, cntu = np.unique(cu, return_counts=True); topu = np.argsort(-cntu)[:5]
            rows[name] = dict(c=int(c), rots=[int(r) for r in rots], shift=int(shift),
                              frac_identity=float((corr == 0).mean()), n_distinct_corrections=int(len(vals)),
                              top_corrections=[[int(vals[i]), float(cnt[i] / len(x))] for i in top],
                              frac_identity_on_units=float((cu == 0).mean()), n_distinct_on_units=int(len(valsu)),
                              top_on_units=[[int(valsu[i]), float(cntu[i] / len(cu))] for i in topu],
                              mean_abs_corr=float(np.abs(corr).mean()))
            print(f"carry u={u} {name}: c={c}, identity holds on {rows[name]['frac_identity']:.4f} of words "
                  f"({rows[name]['frac_identity_on_units']:.4f} of units), {len(vals)} distinct corrections, top {rows[name]['top_corrections'][:3]}", flush=True)
        res[f"u{u}"] = dict(N=int(len(x)), exact=u <= 16, ops=rows)
    return res

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", required=True)
    ap.add_argument("--out", default=str(RESULTS / "g3_mellin.json"))
    a = ap.parse_args()
    RESULTS.mkdir(exist_ok=True)
    path = Path(a.out)
    data = json.loads(path.read_text()) if path.exists() else {}
    t0 = time.time()
    stages = dict(structure=stage_structure, bridges=stage_bridges, kernels=stage_kernels, spectrum=stage_spectrum, carry=stage_carry)
    data[a.stage] = stages[a.stage]()
    data.setdefault("meta", {})[a.stage + "_seconds"] = round(time.time() - t0, 1)
    path.write_text(json.dumps(data, indent=1, default=G.json_default))
    print(f"wrote {path} in {time.time()-t0:.0f}s")


if __name__ == "__main__":
    main()
