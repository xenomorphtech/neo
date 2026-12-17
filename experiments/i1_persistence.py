"""I1 — persistence -> discovery: group-checkable nonce relations on labeled input pairs.

direction4.md §3.  Real BIP-340 signing (gen_sigs.point_mult; verified against official vector 0 at
R = 64) with R rounds per compression (sha256_rounds; R = 64 == hashlib).

Observer model.  Every function named stat_* / pr_* uses ONLY public data: x(R), s, P, m and
h = hash_aux(a) (known to the attacker because a is known; a = 0^32 in the deployed deterministic
mode).  Functions named oracle_* use rand / k and exist only as the contrast that shows what the
group layer hides from the real attacker.

Sections
  selftest   hash / curve / signing checks
  null       ROM generator (uniform independent k_i), 8 seeds at N = 1000
  planted    k_j = alpha*k_i + beta (in / out of the structured table); k_j - k_i in a set of size S;
             k_j = k_i XOR delta (a perfect GF(2) relation)
  reduced    F2 / F3 / F4 at R in {1..8, 10, 12, 16, 24, 64}
  real       R = 64: F1, F2 at N = 1000 and 2^14; F3 (pad pairs), F4 (bit flips), F5 (random aux)
Output: results/i1_persistence.json

Run:  ../.venv/bin/python -W ignore i1_persistence.py [--quick] [--workers 6] [--sections a,b,c]
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import os
import random
import sys
import time
from dataclasses import dataclass, field

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bip340 as B  # noqa: E402
import sha256_rounds as SR  # noqa: E402
from gen_sigs import _jac_add, _jac_double, key_from, point_mult  # noqa: E402

P_FIELD, N = B.P_FIELD, B.N
HERE = os.path.dirname(os.path.abspath(__file__))
RESULTS = os.path.join(HERE, "results")
R_LIST = [1, 2, 3, 4, 5, 6, 7, 8, 10, 12, 16, 24, 64]
T_START = time.time()


# ----------------------------------------------------------------------------------------------
# hashes and signing at R rounds
# ----------------------------------------------------------------------------------------------
def tagged_hash_R(tag: str, data: bytes, R: int) -> bytes:
    if R == 64:
        return B.tagged_hash(tag, data)
    t = SR.sha256_rounds(tag.encode(), R)
    return SR.sha256_rounds(t + t + data, R)


@dataclass(slots=True)
class Sig:
    Rx: int            # public: x(R)
    s: int             # public
    e: int             # public (computable from R, P, m)
    P: bytes           # public
    m: bytes           # public (chosen by the attacker)
    h: bytes           # public: hash_aux(a)
    k: int = 0         # oracle only
    rand: bytes = b""  # oracle only


@dataclass
class Family:
    name: str
    sigs: list
    edges: list        # (i, j, label): labeled pairs
    R: int
    d: int             # oracle only
    P: bytes
    _pts: list = field(default_factory=list, repr=False)

    def pts(self):
        if not self._pts:
            self._pts = [(sg.Rx, y_even(sg.Rx)) for sg in self.sigs]
        return self._pts


def sign_R(d: int, P: bytes, m: bytes, a: bytes, R: int) -> Sig:
    h = tagged_hash_R("BIP0340/aux", a, R)
    t = B.xor32(d.to_bytes(32, "big"), h)
    rand = tagged_hash_R("BIP0340/nonce", t + P + m, R)
    kp = int.from_bytes(rand, "big") % N
    if kp == 0:
        raise ValueError("k' = 0")
    Rx, Ry = point_mult(kp)
    k = kp if Ry % 2 == 0 else N - kp
    Rb = Rx.to_bytes(32, "big")
    e = int.from_bytes(tagged_hash_R("BIP0340/challenge", Rb + P + m, R), "big") % N
    s = (k + e * d) % N
    return Sig(Rx, s, e, P, m, h, k, rand)


def sig_from_k(k: int, d: int, P: bytes, m: bytes, h: bytes, R: int, rand: bytes = b"") -> Sig:
    """Signature with a prescribed raw nonce scalar (planted / ROM generators), BIP-340 even-y
    normalisation applied exactly as in sign_R: the scalar that enters s is k or n - k."""
    Rx, Ry = point_mult(k)
    k = k if Ry % 2 == 0 else N - k
    Rb = Rx.to_bytes(32, "big")
    e = int.from_bytes(tagged_hash_R("BIP0340/challenge", Rb + P + m, R), "big") % N
    return Sig(Rx, (k + e * d) % N, e, P, m, h, k, rand)


# ----------------------------------------------------------------------------------------------
# curve helpers on the attacker's side (x-only public material)
# ----------------------------------------------------------------------------------------------
def y_even(x: int) -> int:
    y2 = (x * x % P_FIELD * x + 7) % P_FIELD
    y = pow(y2, (P_FIELD + 1) // 4, P_FIELD)
    if y * y % P_FIELD != y2:
        raise ValueError("x not on secp256k1")
    return y if y % 2 == 0 else P_FIELD - y


def _norm(J):
    X, Y, Z = J
    if Z == 0:
        return None
    Zi = pow(Z, -1, P_FIELD)
    Zi2 = Zi * Zi % P_FIELD
    return (X * Zi2 % P_FIELD, Y * Zi2 % P_FIELD * Zi % P_FIELD)


def pmul_point(k: int, Pt):
    """k * Pt for an affine point (None = infinity)."""
    if Pt is None:
        return None
    k %= N
    if k == 0:
        return None
    acc, base = (0, 1, 0), (Pt[0], Pt[1], 1)
    while k:
        if k & 1:
            acc = _jac_add(acc, base)
        base = _jac_double(base)
        k >>= 1
    return _norm(acc)


def padd(P1, P2):
    if P1 is None:
        return P2
    if P2 is None:
        return P1
    if P1[0] == P2[0]:
        if (P1[1] + P2[1]) % P_FIELD == 0:
            return None
        return _norm(_jac_double((P1[0], P1[1], 1)))
    return _norm(_jac_add((P1[0], P1[1], 1), (P2[0], P2[1], 1)))


def psub(P1, P2):
    return None if P2 is None else padd(P1, (P2[0], (P_FIELD - P2[1]) % P_FIELD))


def xint(P_: bytes) -> int:
    return int.from_bytes(P_, "big")


# ----------------------------------------------------------------------------------------------
# families
# ----------------------------------------------------------------------------------------------
def pad_of_nonce_input(m: bytes) -> bytes:
    """Padding of the outer-hash message tag||tag||t||P||m (128 + len(m) bytes): the D3 R1 object."""
    bitlen = 8 * (128 + len(m))
    return b"\x80" + b"\x00" * ((56 - (len(m) + 1) % 64) % 64) + bitlen.to_bytes(8, "big")


def build_family(kind: str, d: int, P: bytes, n: int, R: int, rng: random.Random, m: bytes | None = None) -> Family:
    sigs, edges = [], []
    if kind == "F1_fixed_aux_random_msgs":
        a = bytes(32)
        for _ in range(n):
            sigs.append(sign_R(d, P, rng.randbytes(32), a, R))
    elif kind == "F2_counter_aux":
        m = m or rng.randbytes(32)
        for i in range(n):
            sigs.append(sign_R(d, P, m, i.to_bytes(8, "big") + bytes(24), R))
            if i:
                edges.append((i - 1, i, "adj"))
    elif kind == "F3_pad_pairs":
        for g in range(n):
            L = rng.choice([0, 32, 55])
            mm, a = rng.randbytes(L), rng.randbytes(32)
            w = rng.choice([b"", rng.randbytes(3), rng.randbytes(64)])
            sigs.append(sign_R(d, P, mm, a, R))
            sigs.append(sign_R(d, P, mm + pad_of_nonce_input(mm) + w, a, R))
            edges.append((2 * g, 2 * g + 1, f"w{len(w)}"))
    elif kind == "F4_bitflip":
        a = bytes(32)
        for _ in range(n):                       # n bases
            base = rng.randbytes(32)
            bi = len(sigs)
            sigs.append(sign_R(d, P, base, a, R))
            for bit in range(256):
                mm = base[:bit // 8] + bytes([base[bit // 8] ^ (1 << (7 - bit % 8))]) + base[bit // 8 + 1:]
                sigs.append(sign_R(d, P, mm, a, R))
                edges.append((bi, bi + 1 + bit, f"w{bit // 32}b{31 - bit % 32}"))   # block-2 word, bit from LSB
    elif kind == "F5_random_aux":
        m = m or rng.randbytes(32)
        for i in range(n):
            sigs.append(sign_R(d, P, m, rng.randbytes(32), R))
            if i:
                edges.append((i - 1, i, "adj"))
    else:
        raise ValueError(kind)
    return Family(kind, sigs, edges, R, d, P)


def build_rom(n: int, d: int, P: bytes, rng: random.Random) -> Family:
    """Null: independent uniform k_i, real e, real s, 32-byte messages, adjacent edges."""
    sigs = [sig_from_k(rng.randrange(1, N), d, P, rng.randbytes(32), bytes(32), 64) for _ in range(n)]
    return Family("ROM", sigs, [(i, i + 1, "adj") for i in range(n - 1)], 64, d, P)


def build_planted(kind: str, n_pairs: int, d: int, P: bytes, rng: random.Random, **kw) -> Family:
    """Planted nonce relations; everything else real (e, s, messages, aux)."""
    sigs, edges = [], []
    alpha, beta, S, delta = kw.get("alpha", 1), kw.get("beta", 0), kw.get("S", 1), kw.get("delta", 0)
    # the constant pool is only materialised when it is small; for S >> n_pairs every pair draws afresh
    cs = [rng.randrange(1, N) for _ in range(S)] if S <= 4 * n_pairs else None
    for g in range(n_pairs):
        m0, m1, a = rng.randbytes(32), rng.randbytes(32), rng.randbytes(32)
        h = B.tagged_hash("BIP0340/aux", a)
        ki = rng.randrange(1, N)
        if kind == "affine":
            kj = (alpha * ki + beta) % N
        elif kind == "support":
            kj = (ki + (rng.choice(cs) if cs else rng.randrange(1, N))) % N
        elif kind == "xor":
            kj = int.from_bytes(B.xor32(ki.to_bytes(32, "big"), delta.to_bytes(32, "big")), "big") % N
        else:
            raise ValueError(kind)
        while kj == 0:
            kj = rng.randrange(1, N)
        sigs.append(sig_from_k(ki, d, P, m0, h, 64))
        sigs.append(sig_from_k(kj, d, P, m1, h, 64))
        edges.append((2 * g, 2 * g + 1, kind))
    return Family(f"planted_{kind}", sigs, edges, 64, d, P)


def pairs_of(fam: Family, mode: str, n_sample: int, seed: int, chunk: int = 0, nchunks: int = 1) -> list:
    n = len(fam.sigs)
    if mode == "edges":
        return [(i, j) for i, j, _ in fam.edges]
    if mode == "all":
        out = [(i, j) for i in range(n) for j in range(i + 1, n)]
        return out[chunk::nchunks]
    if mode == "sampled":
        rng2 = random.Random(seed)
        out, seen = [], set()
        tot = n * (n - 1) // 2
        while len(out) < min(n_sample, tot):
            i, j = rng2.randrange(n), rng2.randrange(n)
            if i == j:
                continue
            key = (i, j) if i < j else (j, i)
            if key in seen:
                continue
            seen.add(key)
            out.append(key)
        return out
    raise ValueError(mode)


# ----------------------------------------------------------------------------------------------
# public-only statistics
# ----------------------------------------------------------------------------------------------
INV2, INV3, INV16 = pow(2, -1, N), pow(3, -1, N), pow(1 << 16, -1, N)
ALPHAS = [(1, "1"), (N - 1, "-1"), (2, "2"), (N - 2, "-2"), (INV2, "1/2"), (N - INV2, "-1/2"), (3, "3"), (N - 3, "-3"),
          (INV3, "1/3"), (N - INV3, "-1/3"), (1 << 16, "2^16"), (N - (1 << 16), "-2^16"), (INV16, "2^-16"), (N - INV16, "-2^-16")]
ALPHA_BY_NAME = {name: val for val, name in ALPHAS}
PM_ALPHAS = [(1, "1"), (N - 1, "-1")]
_BETA_TABLE = None


def beta_table():
    """{point: beta} for the known-pattern constants C = {0} U {+-2^j} U {+-small}."""
    global _BETA_TABLE
    if _BETA_TABLE is None:
        C = {0}
        for j in range(256):
            C.add(1 << j)
            C.add(N - (1 << j))
        for c in (3, 5, 7, 9, 15, 17, N - 3, N - 5, N - 7, N - 9, N - 15, N - 17):
            C.add(c)
        _BETA_TABLE = {(None if b == 0 else point_mult(b)): b for b in C}
    return _BETA_TABLE


def stat_reuse(fam: Family) -> dict:
    seen, dup = set(), 0
    for sg in fam.sigs:
        if sg.Rx in seen:
            dup += 1
        seen.add(sg.Rx)
    return dict(n=len(fam.sigs), duplicate_R=dup)


def group_scan(fam: Family, pairs: list, alphas=ALPHAS, bt=None) -> dict:
    """For each alpha: D = R_j - alpha*R_i over pairs.  A repeated D is a relation
    k_j = alpha*k_i + c with the SAME c on >= 2 pairs (S-GD, c unknown);  D in the beta table is
    k_j = alpha*k_i + beta with beta a known-pattern constant (S-GR)."""
    pts = fam.pts()
    out = {}
    bt = bt or beta_table()
    need = sorted({i for i, _ in pairs})
    for alpha, name in alphas:
        Q = {i: pmul_point(alpha, pts[i]) for i in need}
        seen, coll, hits, inf, cpairs = {}, 0, [], 0, []
        for i, j in pairs:
            D = psub(pts[j], Q[i])
            if D is None:
                inf += 1
                hits.append((i, j, name, 0))
                continue
            b = bt.get(D)
            if b is not None:
                hits.append((i, j, name, b))
            if D in seen:
                coll += 1
                if len(cpairs) < 40:
                    cpairs.append((alpha, seen[D], (i, j)))
            else:
                seen[D] = (i, j)
        out[name] = dict(pairs=len(pairs), collisions=coll, infinity=inf, table_hits=len(hits),
                         hits=[[v if isinstance(v, str) else int(v) for v in h] for h in hits[:10]],
                         collision_pairs=[[int(a), [int(x) for x in p1], [int(x) for x in p2]] for a, p1, p2 in cpairs])
    return out


def verify_d(dh: int, P: bytes) -> bool:
    dh %= N
    if dh == 0:
        return False
    x, _ = point_mult(dh)
    return x == xint(P)


def pr_from_hits(fam: Family, hits) -> dict:
    """(iii): k_j = alpha*k_i + beta  =>  d = (alpha*s_i - s_j + beta)/(alpha*e_i - e_j); verified on P."""
    tried, ok = 0, []
    for i, j, alpha, beta in hits:
        den = (alpha * fam.sigs[i].e - fam.sigs[j].e) % N
        if den == 0:
            continue
        dh = ((alpha * fam.sigs[i].s - fam.sigs[j].s + beta) * pow(den, -1, N)) % N
        tried += 1
        if verify_d(dh, fam.P):
            ok.append(int(dh))
    return dict(candidates=tried, recovered=len(ok), d_recovered=ok[0] if ok else None)


def pr_from_collisions(fam: Family, cpairs) -> dict:
    """Deterministic follow-up of S-GD.  A collision `R_j - alpha*R_i` equal on two pairs means the
    *virtual* nonces `K = k_j - alpha*k_i` coincide, and the virtual signatures
    `S = s_j - alpha*s_i`, `E = e_j - alpha*e_i` satisfy `S = K + E*d`: `const_diff_recover`
    (Neo/GroupRecover.lean) applied to the virtual pairs gives d, verified on P."""
    tried, ok = 0, []
    for alpha, (i1, j1), (i2, j2) in cpairs:
        a, b_ = fam.sigs[i1], fam.sigs[j1]
        c, d_ = fam.sigs[i2], fam.sigs[j2]
        S1 = (b_.s - alpha * a.s) % N
        E1 = (b_.e - alpha * a.e) % N
        S2 = (d_.s - alpha * c.s) % N
        E2 = (d_.e - alpha * c.e) % N
        den = (E1 - E2) % N
        if den == 0:
            continue
        dh = (S1 - S2) * pow(den, -1, N) % N
        tried += 1
        if verify_d(dh, fam.P):
            ok.append(int(dh))
    return dict(candidates=tried, recovered=len(ok), d_recovered=ok[0] if ok else None)


def pr2_const_diff(fam: Family, pairs: list, n_ref: int = 8, seed: int = 0) -> dict:
    """(ii): k_j - k_i = c (unknown) on >= 2 pairs: (s_j - s_i) = c + (e_j - e_i)*d on each such pair; two
    pairs give a 2x2 system in (c, d).  Reference-pair form: n_ref references x all pairs; every d̂ is
    verified against P (one scalar multiplication each).  Pure s-side: no group relation needed."""
    if len(pairs) < 2:
        return dict(candidates=0, recovered=0)
    rng = random.Random(seed)
    S_ = [sg.s for sg in fam.sigs]
    E_ = [sg.e for sg in fam.sigs]
    refs = rng.sample(range(len(pairs)), min(n_ref, len(pairs)))
    tried, ok = 0, []
    for r in refs:
        i0, j0 = pairs[r]
        den0, num0 = (E_[j0] - E_[i0]) % N, (S_[j0] - S_[i0]) % N
        for pidx, (i, j) in enumerate(pairs):
            if pidx == r:
                continue
            den = ((E_[j] - E_[i]) - den0) % N
            if den == 0:
                continue
            num = ((S_[j] - S_[i]) - num0) % N
            dh = num * pow(den, -1, N) % N
            tried += 1
            if verify_d(dh, fam.P):
                ok.append(int(dh))
    return dict(candidates=tried, recovered=len(ok), d_recovered=ok[0] if ok else None)


def int_bits(vals, nbytes=32) -> np.ndarray:
    buf = b"".join(int(v).to_bytes(nbytes, "big") for v in vals)
    return np.unpackbits(np.frombuffer(buf, dtype=np.uint8)).reshape(len(vals), nbytes * 8).astype(np.int8)


def walsh_masks(n_rand=256, seed=7) -> np.ndarray:
    rng = np.random.default_rng(seed)
    masks = [np.eye(256, dtype=np.int8)]
    for byte in range(32):
        for a in range(8):
            for b in range(a + 1, 8):
                m = np.zeros(256, dtype=np.int8)
                m[8 * byte + a] = m[8 * byte + b] = 1
                masks.append(m[None, :])
    for _ in range(n_rand):
        w = rng.integers(2, 9)
        m = np.zeros(256, dtype=np.int8)
        m[rng.choice(256, w, replace=False)] = 1
        masks.append(m[None, :])
    return np.vstack(masks)


_WALSH = None


def stat_xr(fam: Family, pairs: list) -> dict:
    """S-XR: GF(2) statistics of x(R_j) XOR x(R_i) on labeled pairs (256 bit biases, 1408 Walsh
    coefficients, each a per-pair parity summed over pairs) and exact collisions of the modular
    difference x(R_j) - x(R_i).  Computed on all pairs and again with duplicate-R pairs (nonce reuse,
    already visible as duplicate R) removed, so the statistic measures something beyond reuse."""
    global _WALSH
    if _WALSH is None:
        _WALSH = walsh_masks()
    Mm = (2 * _WALSH - 1).astype(np.float32)
    X = int_bits([sg.Rx for sg in fam.sigs])

    def core(pr):
        if len(pr) < 16:
            return dict(pairs=len(pr), max_abs_z_bits=None, argmax_bit=None, max_abs_z_walsh=None, n_walsh=int(Mm.shape[0]),
                        argmax_walsh=None, xdiff_collisions=None)
        ii = np.array([i for i, _ in pr])
        jj = np.array([j for _, j in pr])
        Dm = (2 * (X[jj] ^ X[ii]) - 1).astype(np.float32)
        n = len(pr)
        z = Dm.sum(0) / math.sqrt(n)
        # Walsh coefficients: parity of the masked XOR-difference bits, (−1)^par, summed over pairs.
        # All masks have weight <= 8, so the integer sums are exact in float32.
        par = ((X[jj] ^ X[ii]).astype(np.float32) @ _WALSH.astype(np.float32).T) % 2
        zw = (1 - 2 * par).sum(0) / math.sqrt(n)
        xd, coll = set(), 0
        for i, j in pr:
            v = (fam.sigs[j].Rx - fam.sigs[i].Rx) % (1 << 256)
            if v in xd:
                coll += 1
            xd.add(v)
        ab, aw = int(np.argmax(np.abs(z))), int(np.argmax(np.abs(zw)))
        return dict(pairs=n, max_abs_z_bits=float(abs(z[ab])), argmax_bit=ab, max_abs_z_walsh=float(abs(zw[aw])),
                    n_walsh=int(Mm.shape[0]), argmax_walsh=aw, xdiff_collisions=coll)

    out = core(pairs)
    out_nodup = core([(i, j) for i, j in pairs if fam.sigs[i].Rx != fam.sigs[j].Rx])
    for k, v in out_nodup.items():
        out[f"nodup_{k}"] = v
    return out


def known_pattern_bits(fam: Family) -> np.ndarray:
    """The attacker's known input pattern per signature: h_i || m_i (m padded / cut to 32 bytes)."""
    Fb = [int.from_bytes(sg.h + (sg.m + bytes(32))[:32], "big") for sg in fam.sigs]
    F = (2 * int_bits(Fb, nbytes=64) - 1).astype(np.float32)
    return F[:, F.std(0) > 0]


def stat_xm(fam: Family) -> dict:
    """S-XM: bit-pair z between the 256 bits of x(R_i) and the known-pattern bits h_i || m_i."""
    X = (2 * int_bits([sg.Rx for sg in fam.sigs]) - 1).astype(np.float32)
    F = known_pattern_bits(fam)
    if F.shape[1] == 0:  # every signature carries the same known pattern: no input bit to pair with
        return dict(n=len(fam.sigs), n_input_bits=0, max_abs_z=None, argmax=None)
    Z = (X.T @ F) / math.sqrt(len(fam.sigs))
    idx = int(np.argmax(np.abs(Z)))
    r, c = divmod(idx, Z.shape[1])
    return dict(n=len(fam.sigs), n_input_bits=int(F.shape[1]), max_abs_z=float(abs(Z[r, c])), argmax=(int(r), int(c)))


# ----------------------------------------------------------------------------------------------
# oracle-only contrast (what the group layer hides)
# ----------------------------------------------------------------------------------------------
def oracle_stats(fam: Family, pairs: list) -> dict:
    n = len(pairs)
    ii, jj = np.array([i for i, _ in pairs]), np.array([j for _, j in pairs])
    out = {}
    if fam.sigs[0].rand:
        Rb = (2 * int_bits([int.from_bytes(sg.rand, "big") for sg in fam.sigs]) - 1).astype(np.float32)
        out["rand_xor_pair_max_abs_z"] = float(np.abs((Rb[jj] * Rb[ii]).sum(0) / math.sqrt(n)).max())
        Fk = known_pattern_bits(fam)
        out["rand_x_input_max_abs_z"] = (float(np.abs((Rb.T @ Fk) / math.sqrt(len(fam.sigs))).max())
                                         if Fk.shape[1] else None)
    kd = [(fam.sigs[j].k - fam.sigs[i].k) % N for i, j in pairs]
    out.update(dict(k_diff_support=len(set(kd)), k_diff_collisions=n - len(set(kd))))
    if fam.sigs[0].rand:
        kpd = [(int.from_bytes(fam.sigs[j].rand, "big") - int.from_bytes(fam.sigs[i].rand, "big")) % N for i, j in pairs]
        out.update(dict(kp_diff_support=len(set(kpd)), kp_diff_collisions=n - len(set(kpd))))
    return out


# ----------------------------------------------------------------------------------------------
# parallel runners
# ----------------------------------------------------------------------------------------------
def _group_job(job):
    fam, mode, ns, seed, chunk, nchunks, alphas = job
    pairs = pairs_of(fam, mode, ns, seed, chunk, nchunks)
    t0 = time.time()
    res = group_scan(fam, pairs, alphas)
    return mode, ns, chunk, res, time.time() - t0


def _pr2_job(job):
    fam, mode, ns, seed = job
    pairs = pairs_of(fam, mode, ns, seed)
    return mode, ns, pr2_const_diff(fam, pairs, 8, seed + 11)


def full_public_stats(fam: Family, pool, workers: int, quick=False, all_pairs=False, big=False, all_alpha_edges=True):
    """The attacker's complete battery on one family (public data only)."""
    name = fam.name
    res = {"n_sigs": len(fam.sigs), "n_edges": len(fam.edges), "R": fam.R}
    res["reuse"] = stat_reuse(fam)
    seed = random.Random(name).randrange(1 << 30)
    group_jobs, pr2_jobs = [], []
    if fam.edges:
        group_jobs.append((fam, "edges", 0, seed, 0, 1, ALPHAS if all_alpha_edges else PM_ALPHAS))
        pr2_jobs.append((fam, "edges", 0, seed))
    group_jobs.append((fam, "sampled", 1000, seed, 0, 1, ALPHAS))
    pr2_jobs.append((fam, "sampled", 1000, seed))
    if big:
        group_jobs.append((fam, "sampled", 100000, seed, 0, 1, PM_ALPHAS))
    if all_pairs and len(fam.sigs) <= 1024:
        for c in range(workers):
            group_jobs.append((fam, "all", 0, seed, c, workers, PM_ALPHAS))
    gs, hits_all, cpairs_all = {}, [], []
    for mode, ns, chunk, r, dt in pool.imap_unordered(_group_job, group_jobs):
        key = mode if mode != "sampled" else f"sampled_{ns}"
        if key not in gs:
            gs[key] = {"seconds": 0.0}
        gs[key]["seconds"] = round(gs[key]["seconds"] + dt, 1)
        for an, rr in r.items():
            g = gs[key].setdefault(an, {"pairs": 0, "collisions": 0, "infinity": 0, "table_hits": 0, "hits": [], "collision_pairs": []})
            for f_ in ("pairs", "collisions", "infinity", "table_hits"):
                g[f_] += rr[f_]
            g["hits"] = (g["hits"] + rr["hits"])[:10]
            g["collision_pairs"] = (g["collision_pairs"] + rr["collision_pairs"])[:40]
            hits_all += [(h[0], h[1], ALPHA_BY_NAME[an], h[3]) for h in rr["hits"]]
            cpairs_all += rr["collision_pairs"]
    res["group_scan"] = gs
    res["pr_from_group_hits"] = pr_from_hits(fam, hits_all)
    res["pr_from_collisions"] = pr_from_collisions(fam, cpairs_all)
    res["pr2_const_diff"] = {}
    for mode, ns, r in pool.imap_unordered(_pr2_job, pr2_jobs):
        res["pr2_const_diff"][mode if mode != "sampled" else f"sampled_{ns}"] = r
    xr_mode = "edges" if fam.edges else "sampled"
    res["xr"] = stat_xr(fam, pairs_of(fam, xr_mode, 16384 if big else 1000, seed + 3))
    res["xm"] = stat_xm(fam)
    res["oracle"] = oracle_stats(fam, pairs_of(fam, xr_mode, 1000, seed + 4))
    return res


# ----------------------------------------------------------------------------------------------
# sections
# ----------------------------------------------------------------------------------------------
def selftest() -> dict:
    out: dict = {}
    for v in [b"", b"abc", bytes(range(65)), b"x" * 200]:
        assert SR.sha256_rounds(v, 64) == hashlib.sha256(v).digest()
    out["sha256_rounds_64_eq_hashlib"] = True
    d, P = key_from(3)
    sg = sign_R(d, P, bytes(32), bytes(32), 64)
    with open(os.path.join(HERE, "bip-0340-test-vectors.csv"), newline="") as f:
        vec = next(csv.DictReader(f))
    sig = sg.Rx.to_bytes(32, "big") + sg.s.to_bytes(32, "big")
    out["official_vector0_R64"] = (sig.hex() == vec["signature"].lower())
    assert out["official_vector0_R64"], sig.hex()
    out["R63_differs"] = sign_R(d, P, bytes(32), bytes(32), 63).Rx != sg.Rx
    rng = random.Random(1)
    for _ in range(5):
        k, al = rng.randrange(1, N), rng.randrange(1, N)
        Pt = point_mult(k)
        assert pmul_point(al, Pt) == point_mult(al * k % N)
        assert padd(Pt, psub(point_mult(2), Pt)) == point_mult(2)
        assert psub(Pt, Pt) is None
        assert padd(Pt, (Pt[0], P_FIELD - Pt[1])) is None
        assert y_even(Pt[0]) in (Pt[1], P_FIELD - Pt[1]) and y_even(Pt[0]) % 2 == 0
    out["group_ops"] = True
    out["beta_table_size"] = len(beta_table())
    # planted affine pair (alpha = 7, beta = 5: both in the attacker's structured sets).  After the
    # even-y normalisation the normalised scalars satisfy exactly one of the four sign variants
    # (+-alpha, +-beta); the attacker's group check finds it and (iii) recovers d from it.
    ki, alpha, beta = rng.randrange(1, N), 7, 5
    si = sig_from_k(ki, d, P, bytes(32), bytes(32), 64)
    sj = sig_from_k((alpha * ki + beta) % N, d, P, bytes(32), bytes(32), 64)
    fam = Family("t", [si, sj], [(0, 1, "x")], 64, d, P)
    Pi, Pj = fam.pts()
    variants = [(sa * alpha % N, sb * beta % N) for sa in (1, -1) for sb in (1, -1)
                if padd(pmul_point(sa * alpha % N, Pi), point_mult(sb * beta % N)) == Pj]
    out["affine_sign_variants_holding"] = len(variants)
    assert len(variants) == 1, variants
    a_, b_ = variants[0]
    gs = group_scan(fam, [(0, 1)], [(a_, "a"), ((N - a_) % N, "-a")])
    out["planted_affine_pair_group_scan_table_hits"] = {k: v["table_hits"] for k, v in gs.items()}
    out["planted_affine_pair_pr"] = pr_from_hits(fam, [(0, 1, a_, b_)])
    assert out["planted_affine_pair_pr"]["recovered"] == 1
    def even_k(k):
        return k if point_mult(k)[1] % 2 == 0 else N - k
    c = 1 << 100
    while True:
        k0 = even_k(rng.randrange(1, N))
        if point_mult((k0 + c) % N)[1] % 2 == 0:
            break
    k2 = even_k(rng.randrange(1, N))
    while point_mult((k2 + c) % N)[1] % 2 != 0:
        k2 = even_k(rng.randrange(1, N))
    out["pr2_const_diff_on_constant_difference"] = pr2_const_diff(
        Family("t3", [sig_from_k(k0, d, P, bytes(32), bytes(32), 64),
                      sig_from_k((k0 + c) % N, d, P, bytes(32), bytes(32), 64),
                      sig_from_k(k2, d, P, bytes(32), bytes(32), 64),
                      sig_from_k((k2 + c) % N, d, P, bytes(32), bytes(32), 64)],
                [(0, 1, "x"), (2, 3, "x")], 64, d, P), [(0, 1), (2, 3)], 8, 1)
    assert out["pr2_const_diff_on_constant_difference"]["recovered"] >= 1
    assert verify_d(d, P) and not verify_d(d + 1, P)
    Pt = point_mult(12345)
    t0 = time.time()
    Q = point_mult(777)
    for _ in range(200):
        padd(Pt, psub(Q, Pt))
    out["affine_sub_us"] = round((time.time() - t0) / 200 * 1e6, 1)
    return out


def seed_key():
    return key_from(int.from_bytes(hashlib.sha256(b"I1-persistence-seed").digest(), "big") % N)


def slim(r, keep_oracle=False):
    out = {"n_sigs": r["n_sigs"], "n_edges": r["n_edges"], "reuse": r["reuse"],
           "group_scan": {k: {a: {f: g[f] for f in ("pairs", "collisions", "infinity", "table_hits")} for a, g in v.items() if a != "seconds"} for k, v in r["group_scan"].items()},
           "group_seconds": {k: v.get("seconds") for k, v in r["group_scan"].items()},
           "pr_from_group_hits": r["pr_from_group_hits"], "pr_from_collisions": r.get("pr_from_collisions"),
           "pr2_const_diff": r["pr2_const_diff"],
           "xr": r["xr"], "xm": r["xm"]}
    if keep_oracle:
        out["oracle"] = r["oracle"]
    return out


def summarize(tag, r):
    gs = r["group_scan"]
    coll = {k: sum(g["collisions"] for g in v.values() if isinstance(g, dict) and "collisions" in g) for k, v in gs.items()}
    th = {k: sum(g["table_hits"] for g in v.values() if isinstance(g, dict) and "table_hits" in g) for k, v in gs.items()}
    pr = r["pr_from_group_hits"]
    pr2 = r["pr2_const_diff"]
    xr = r["xr"]
    print(f"[{tag}] R={r['R']} n={r['n_sigs']} dupR={r['reuse']['duplicate_R']} "
          f"SGDcoll={coll} SGRhits={th} PR(rec={pr['recovered']}/{pr['candidates']}) "
          f"PRc={r.get('pr_from_collisions')} "
          f"PR2={ {k: (v['recovered'], v['candidates']) for k, v in pr2.items()} } "
          f"XR z={xr['max_abs_z_bits']:.2f} W={xr['max_abs_z_walsh']:.2f} xd={xr['xdiff_collisions']} | nodup n={xr['nodup_pairs']} "
          f"z={xr['nodup_max_abs_z_bits'] if xr['nodup_max_abs_z_bits'] is None else round(xr['nodup_max_abs_z_bits'], 2)} "
          f"W={xr['nodup_max_abs_z_walsh'] if xr['nodup_max_abs_z_walsh'] is None else round(xr['nodup_max_abs_z_walsh'], 2)} | "
          f"XM z={r['xm']['max_abs_z'] if r['xm']['max_abs_z'] is None else round(r['xm']['max_abs_z'], 2)}", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--sections", default="selftest,null,planted,reduced,real")
    ap.add_argument("--out", default=os.path.join(RESULTS, "i1_persistence.json"))
    args = ap.parse_args()
    sections = args.sections.split(",")
    import multiprocessing as mp
    pool = mp.get_context("fork").Pool(args.workers)
    W = args.workers
    out_path = args.out if not args.quick else args.out.replace(".json", "_quick.json")
    out = {"meta": {"date": time.strftime("%Y-%m-%d %H:%M"), "quick": args.quick, "workers": W}}

    def flush():
        """Merge the sections computed so far into the output file (survives OOM kills)."""
        merged = {}
        if os.path.exists(out_path):
            with open(out_path) as f:
                try:
                    merged = json.load(f)
                except Exception:
                    merged = {}
        merged.update(out)
        tmp = out_path + ".tmp"
        with open(tmp, "w") as f:
            json.dump(merged, f, indent=1, default=lambda o: int(o) if isinstance(o, np.integer) else str(o))
        os.replace(tmp, out_path)
        print("flushed sections:", sorted(k for k in merged if k != "meta"), flush=True)

    if "selftest" in sections:
        out["selftest"] = selftest()
        print("selftest", json.dumps(out["selftest"]), flush=True)

    if "null" in sections:
        t0 = time.time()
        d, P = seed_key()
        nulls = []
        for sd in range(2 if args.quick else 8):
            fam = build_rom(1000, d, P, random.Random(1000 + sd))
            r = full_public_stats(fam, pool, W, quick=args.quick)
            nulls.append(slim(r))
            summarize(f"null{sd}", r)
        out["null"] = {"seeds": nulls, "seconds": round(time.time() - t0, 1)}
        print("null done", round(time.time() - t0, 1), "s", flush=True)
        flush()

    if "planted" in sections:
        t0 = time.time()
        d, P = seed_key()
        rng = random.Random(7)
        plants = {}
        specs = [("affine_1_2^100", "affine", dict(alpha=1, beta=1 << 100)), ("affine_2_5", "affine", dict(alpha=2, beta=5)),
                 ("affine_half_0", "affine", dict(alpha=INV2, beta=0)),
                 ("affine_7_random", "affine", dict(alpha=7, beta=rng.randrange(1, N))),
                 ("affine_1_random", "affine", dict(alpha=1, beta=rng.randrange(1, N))),
                 ("xor_w32", "xor", dict(delta=int.from_bytes(bytes(rng.randrange(256) for _ in range(4)) + bytes(28), "big")))]
        for tag, kind, kw in specs:
            fam = build_planted(kind, 1000, d, P, rng, **kw)
            fam.name = f"planted_{tag}"
            r = full_public_stats(fam, pool, W, quick=args.quick, all_pairs=True)
            plants[tag] = slim(r, keep_oracle=True)
            summarize(tag, r)
        for S in ([1, 16, 4096, 1 << 16, 1 << 20, 1 << 32] if not args.quick else [1, 4096, 1 << 20]):
            tag = f"support_{S}"
            fam = build_planted("support", 1000, d, P, rng, S=S)
            fam.name = f"planted_{tag}"
            r = full_public_stats(fam, pool, W, quick=args.quick, all_pairs=True)
            plants[tag] = slim(r, keep_oracle=True)
            summarize(tag, r)
        out["planted"] = {"families": plants, "seconds": round(time.time() - t0, 1)}
        print("planted done", round(time.time() - t0, 1), "s", flush=True)
        flush()

    if "reduced" in sections:
        t0 = time.time()
        d, P = seed_key()
        rng = random.Random(11)
        spec = {"F4": ("F4_bitflip", 4), "F3": ("F3_pad_pairs", 500), "F2": ("F2_counter_aux", 1000)}
        if args.quick:
            spec = {"F4": ("F4_bitflip", 2)}
        rows = {}
        red_out: dict = {"rows": rows, "seconds": None}
        out["reduced"] = red_out
        for R in ([1, 2, 3, 4, 8, 64] if args.quick else R_LIST):
            rows[R] = {}
            for tag, (kind, n) in spec.items():
                fam = build_family(kind, d, P, n, R, rng)
                fam.name = f"red_{tag}_R{R}"
                r = full_public_stats(fam, pool, W, quick=args.quick, all_pairs=(R <= 4 and not args.quick))
                rows[R][tag] = slim(r, keep_oracle=True)
                summarize(f"reduced {tag}", r)
                flush()
        red_out["seconds"] = round(time.time() - t0, 1)
        flush()

    if "real" in sections:
        t0 = time.time()
        d, P = seed_key()
        rng = random.Random(2026)
        spec = [("F1_1000", "F1_fixed_aux_random_msgs", 1000, False), ("F2_1000", "F2_counter_aux", 1000, False),
                ("F3_500pairs", "F3_pad_pairs", 500, False), ("F4_4bases", "F4_bitflip", 4, False),
                ("F5_1000", "F5_random_aux", 1000, False)]
        if not args.quick:
            spec += [("F1_16384", "F1_fixed_aux_random_msgs", 1 << 14, True), ("F2_16384", "F2_counter_aux", 1 << 14, True),
                     ("F4_48bases", "F4_bitflip", 48, True)]
        real = {}
        real_out: dict = {"families": real, "seconds": None}
        out["real"] = real_out
        for name, kind, n, big in spec:
            fam = build_family(kind, d, P, n, 64, rng)
            fam.name = name
            r = full_public_stats(fam, pool, W, quick=args.quick, all_pairs=not big, big=big)
            real[name] = slim(r, keep_oracle=True)
            summarize(name, r)
            flush()
        real_out["seconds"] = round(time.time() - t0, 1)
    pool.close()
    pool.join()
    flush()
    print("wrote", out_path, f"total {time.time()-T_START:.0f}s")


if __name__ == "__main__":
    main()
