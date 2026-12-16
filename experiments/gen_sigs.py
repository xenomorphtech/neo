"""Signature-level dataset generator for the attacker-side statistics (phase 2, D2/D6).

Produces, per family, an .npz file with the quantities an *observer of signatures* sees:
  k   (N,4) uint64  -- the scalar k (sign normalised to even-y), little-endian limbs
  e   (N,4) uint64  -- the challenge scalar
  s   (N,4) uint64  -- s = k + e*d mod n
  Rpar (N,) uint8   -- has_even_y(R) (public)
  rlen (N,) int16   -- message length
  grp  (N,) int32   -- group id (within-signer family id / pair id), -1 for ungrouped
and a companion file `*_secret.npz` with d (N,4) and a (N,32) for *calibration runs only*
(the attacker does not get these; the consuming session must not read them).
"""
from __future__ import annotations

import hashlib
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bip340 as B  # noqa: E402

P_FIELD = B.P_FIELD
N_ORDER = B.N
GX, GY = B.G

RESULTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results", "sigs")
os.makedirs(RESULTS, exist_ok=True)


# ---- Jacobian point arithmetic (one inversion per multiplication) ----------------------------
def _jac_double(P):
    X1, Y1, Z1 = P
    if Y1 == 0:
        return (0, 1, 0)
    Ysq = Y1 * Y1 % P_FIELD
    S = 4 * X1 * Ysq % P_FIELD
    Zsq = Z1 * Z1 % P_FIELD
    M = 3 * X1 * X1 % P_FIELD                          # a = 0 for secp256k1
    X3 = (M * M - 2 * S) % P_FIELD
    Y3 = (M * (S - X3) - 8 * Ysq * Ysq) % P_FIELD
    Z3 = 2 * Y1 * Z1 % P_FIELD
    return (X3, Y3, Z3)


def _jac_add(P, Q):
    X1, Y1, Z1 = P
    X2, Y2, Z2 = Q
    if Z1 == 0:
        return Q
    if Z2 == 0:
        return P
    Z1sq, Z2sq = Z1 * Z1 % P_FIELD, Z2 * Z2 % P_FIELD
    U1, U2 = X1 * Z2sq % P_FIELD, X2 * Z1sq % P_FIELD
    S1, S2 = Y1 * Z2sq * Z2 % P_FIELD, Y2 * Z1sq * Z1 % P_FIELD
    if U1 == U2:
        if S1 != S2:
            return (0, 1, 0)
        return _jac_double(P)
    H = (U2 - U1) % P_FIELD
    Rr = (S2 - S1) % P_FIELD
    Hsq = H * H % P_FIELD
    Hcu = Hsq * H % P_FIELD
    U1Hsq = U1 * Hsq % P_FIELD
    X3 = (Rr * Rr - Hcu - 2 * U1Hsq) % P_FIELD
    Y3 = (Rr * (U1Hsq - X3) - S1 * Hcu) % P_FIELD
    Z3 = H * Z1 * Z2 % P_FIELD
    return (X3, Y3, Z3)


def point_mult(k: int):
    """Return (x, y) of k*G in affine coordinates, k in [1, n-1]."""
    if k == 0:
        raise ValueError("k = 0")
    acc = (0, 1, 0)
    base = (GX, GY, 1)
    while k:
        if k & 1:
            acc = _jac_add(acc, base)
        base = _jac_double(base)
        k >>= 1
    X, Y, Z = acc
    if Z == 0:
        raise ValueError("point at infinity")
    Zi = pow(Z, P_FIELD - 2, P_FIELD)
    Zi2 = Zi * Zi % P_FIELD
    x = X * Zi2 % P_FIELD
    y = Y * Zi2 % P_FIELD * Zi % P_FIELD
    return x, y


# ---- signing ------------------------------------------------------------------------------
def sign_raw(d: int, P: bytes, m: bytes, rand: bytes):
    k_prime = int.from_bytes(rand, "big") % N_ORDER
    Rx, Ry = point_mult(k_prime)
    k = k_prime if Ry % 2 == 0 else N_ORDER - k_prime
    R = Rx.to_bytes(32, "big")
    e = int.from_bytes(B.tagged_hash("BIP0340/challenge", R + P + m), "big") % N_ORDER
    s = (k + e * d) % N_ORDER
    return k, e, s, (Ry % 2 == 0), R


def u64_arr(values):
    out = np.empty((len(values), 4), dtype=np.uint64)
    for i, v in enumerate(values):
        out[i, 0] = v & 0xFFFFFFFFFFFFFFFF
        out[i, 1] = (v >> 64) & 0xFFFFFFFFFFFFFFFF
        out[i, 2] = (v >> 128) & 0xFFFFFFFFFFFFFFFF
        out[i, 3] = (v >> 192) & 0xFFFFFFFFFFFFFFFF
    return out


def save(name, recs, secrets):
    ks, es, ss, par, lens, grp = zip(*recs)
    np.savez_compressed(os.path.join(RESULTS, f"{name}.npz"), k=u64_arr(ks), e=u64_arr(es), s=u64_arr(ss),
                        Rpar=np.array(par, dtype=np.uint8), rlen=np.array(lens, dtype=np.int16),
                        grp=np.array(grp, dtype=np.int32))
    ds, as_ = zip(*secrets)
    np.savez_compressed(os.path.join(RESULTS, f"{name}_secret.npz"), d=u64_arr(ds), a=np.array([list(x) for x in as_], dtype=np.uint8))


def new_key(rng):
    sk = int.from_bytes(rng.randbytes(32), "big") % (N_ORDER - 1) + 1
    x, y = point_mult(sk)
    d = sk if y % 2 == 0 else N_ORDER - sk
    return d, x.to_bytes(32, "big")


def key_from(sk):
    """Structured keys: normalised secret and x-only public key for a given scalar."""
    x, y = point_mult(sk % N_ORDER)
    d = sk % N_ORDER if y % 2 == 0 else N_ORDER - sk % N_ORDER
    return d, x.to_bytes(32, "big")


def main():
    import random
    rng = random.Random(20261216)
    t0 = time.time()
    # sanity: Jacobian mult equals the reference affine mult on 50 random scalars and vector 0
    for _ in range(50):
        kk = rng.randrange(1, N_ORDER)
        assert point_mult(kk) == B.secp256k1_point(kk)
    for _ in range(3):
        sk = rng.randrange(1, N_ORDER)
        assert key_from(sk) == (B.normalized_secret(sk), B.pubkey_bytes(sk))
    assert sign_raw(B.normalized_secret(3), B.pubkey_bytes(3), bytes(32), B.nonce_input(B.normalized_secret(3), bytes(32), B.pubkey_bytes(3), bytes(32))[1])[4] == \
        bytes.fromhex(B._vector0()["signature"])[:32]
    print(f"sanity ok ({time.time()-t0:.1f}s); per-signature cost:", end=" ", flush=True)
    t1 = time.time()
    for _ in range(50):
        sign_raw(12345, B.pubkey_bytes(12345), b"x", os.urandom(32))
    print(f"{(time.time()-t1)/50*1000:.2f} ms", flush=True)

    # F1 random
    recs, sec = [], []
    for i in range(2 ** 16):
        d, P = new_key(rng)
        a = rng.randbytes(32)
        m = rng.randbytes(rng.choice([0, 1, 31, 32, 33, 55, 56, 57, 64, 65, 200, 1000]))
        k, e, s, par, _ = sign_raw(d, P, m, B.nonce_input(d, a, P, m)[1])
        recs.append((k, e, s, par, len(m), -1)); sec.append((d, a))
    save("F1_random", recs, sec); print(f"F1 done {time.time()-t0:.0f}s", flush=True)

    # F2 fixed (d,a), single-bit-flip messages from a 32-byte base (+ length variants)
    recs, sec = [], []
    for g in range(64):
        d, P = new_key(rng); a = rng.randbytes(32); base = rng.randbytes(32)
        msgs = [base] + [base[:i // 8] + bytes([base[i // 8] ^ (1 << (7 - i % 8))]) + base[i // 8 + 1:] for i in range(256)]
        msgs += [base[:L] for L in (55, 56, 57, 63, 64, 65)] + [base + bytes(L) for L in (23, 24, 31, 32, 33)]
        for m in msgs:
            k, e, s, par, _ = sign_raw(d, P, m, B.nonce_input(d, a, P, m)[1])
            recs.append((k, e, s, par, len(m), g)); sec.append((d, a))
    save("F2_fixed_da_bitflips", recs, sec); print(f"F2 done {time.time()-t0:.0f}s", flush=True)

    # F3 fixed (d,m), counter aux
    recs, sec = [], []
    for g in range(4):
        d, P = new_key(rng); m = rng.randbytes(rng.choice([0, 32, 100]))
        for i in range(2 ** 14):
            a = i.to_bytes(8, "big") + bytes(24)
            k, e, s, par, _ = sign_raw(d, P, m, B.nonce_input(d, a, P, m)[1])
            recs.append((k, e, s, par, len(m), g)); sec.append((d, a))
    save("F3_fixed_dm_counter_aux", recs, sec); print(f"F3 done {time.time()-t0:.0f}s", flush=True)

    # F4 fixed (d,m), aux = 16 random + 16 zero bytes
    recs, sec = [], []
    for g in range(4):
        d, P = new_key(rng); m = rng.randbytes(32)
        for i in range(2 ** 14):
            a = rng.randbytes(16) + bytes(16)
            k, e, s, par, _ = sign_raw(d, P, m, B.nonce_input(d, a, P, m)[1])
            recs.append((k, e, s, par, len(m), g)); sec.append((d, a))
    save("F4_fixed_dm_halfzero_aux", recs, sec); print(f"F4 done {time.time()-t0:.0f}s", flush=True)

    # F5 deterministic mode (a = 0), structured keys, bit-flip messages
    recs, sec = [], []
    structured = []
    structured.append(1)                       # d = 1
    structured.append(sum(1 << (8 * i) for i in range(0, 256, 8)))   # weight 32, one bit per byte
    structured.append((1 << 128) - 1)          # d < 2^128 all ones low half
    structured.append(N_ORDER - 1)
    structured.append(N_ORDER - 2 ** 64)
    structured.append(int.from_bytes(bytes([1]) + bytes(31), "big"))
    structured.append(int.from_bytes(bytes(16) + b"\x01" + bytes(15), "big"))
    for g, sk in enumerate(structured):
        d, P = key_from(sk)
        base = bytes(32)
        msgs = [base] + [base[:i // 8] + bytes([1 << (7 - i % 8)]) + base[i // 8 + 1:] for i in range(256)]
        for m in msgs:
            k, e, s, par, _ = sign_raw(d, P, m, B.nonce_input(d, bytes(32), P, m)[1])
            recs.append((k, e, s, par, len(m), g)); sec.append((d, bytes(32)))
    save("F5_deterministic_structured_keys", recs, sec); print(f"F5 done {time.time()-t0:.0f}s", flush=True)

    # F6 pad-extension pairs: same (d,a), m and m' = m || pad(m) || w  (D3 relation), reduced set
    recs, sec = [], []
    for g in range(256):
        d, P = new_key(rng); a = rng.randbytes(32)
        for L in (0, 55, 56, 64):
            m = rng.randbytes(L)
            bitlen = 8 * (64 + 64 + len(m))            # tag block + t||P block + message
            pm = m + b"\x80" + b"\x00" * ((56 - (len(m) + 1) % 64) % 64) + bitlen.to_bytes(8, "big")
            for w in (b"", rng.randbytes(3), rng.randbytes(64)):
                for mm, tag in ((m, 0), (pm + w, 1)):
                    k, e, s, par, _ = sign_raw(d, P, mm, B.nonce_input(d, a, P, mm)[1])
                    recs.append((k, e, s, par, tag, g)); sec.append((d, a))
    save("F6_pad_extension_pairs", recs, sec); print(f"F6 done {time.time()-t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
