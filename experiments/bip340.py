"""Faithful BIP-340 "Default Signing" nonce derivation (bip-0340.mediawiki lines 120, 145-153).

    hash_name(x)   = SHA256(SHA256(tag) || SHA256(tag) || x)
    t              = bytes(d) XOR hash_BIP0340/aux(a)
    rand           = hash_BIP0340/nonce(t || bytes(P) || m)
    k'             = int(rand) mod n          (signer fails if k' == 0)

Only the nonce part is implemented here; no signature algebra is needed for the study.
"""
from __future__ import annotations

import hashlib

# secp256k1 group order n (BIP-340, "Definitions")
N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
R = 2**256 - N  # 2^256 - n, the "excess" that makes int(rand) mod n slightly biased
P_FIELD = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEFFFFFC2F
G = (
    0x79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798,
    0x483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8,
)

# --- curve helper (affine double-and-add; only used to produce realistic P values) ---
def _inv(x: int) -> int:
    return pow(x, P_FIELD - 2, P_FIELD)


def secp256k1_point(k: int) -> tuple[int, int]:
    """Return the affine point k*G on secp256k1 (k must be in [1, n-1])."""
    px, py = G
    rx = ry = None
    while k:
        if k & 1:
            if rx is None:
                rx, ry = px, py
            else:
                if px == rx:
                    lam = (3 * px * px) * _inv(2 * py) % P_FIELD
                else:
                    lam = (py - ry) * _inv(px - rx) % P_FIELD
                nx = (lam * lam - px - rx) % P_FIELD
                ry = (lam * (px - nx) - py) % P_FIELD
                rx = nx
        # double
        lam = (3 * px * px) * _inv(2 * py) % P_FIELD
        nx = (lam * lam - 2 * px) % P_FIELD
        py = (lam * (px - nx) - py) % P_FIELD
        px = nx
        k >>= 1
    if rx is None or ry is None:
        raise ValueError("k*G is the point at infinity")
    return int(rx), int(ry)


def pubkey_bytes(d_prime: int) -> bytes:
    """x-only public key bytes(P) for P = d'*G."""
    x, y = secp256k1_point(d_prime)
    return x.to_bytes(32, "big")


def normalized_secret(d_prime: int) -> int:
    """BIP-340: d = d' if has_even_y(P) else n - d'."""
    _, y = secp256k1_point(d_prime)
    return d_prime if y % 2 == 0 else N - d_prime


# --- the construction under study ---
def tagged_hash(tag: str, data: bytes) -> bytes:
    t = hashlib.sha256(tag.encode()).digest()
    return hashlib.sha256(t + t + data).digest()


def xor32(a: bytes, b: bytes) -> bytes:
    return bytes(x ^ y for x, y in zip(a, b))


def nonce_input(d: int, a: bytes, P: bytes, m: bytes) -> tuple[bytes, bytes]:
    """Return (t, rand)."""
    if len(a) != 32 or len(P) != 32:
        raise ValueError("a and P must be 32 bytes")
    t = xor32(d.to_bytes(32, "big"), tagged_hash("BIP0340/aux", a))
    rand = tagged_hash("BIP0340/nonce", t + P + m)
    return t, rand


def nonce_k(d: int, a: bytes, P: bytes, m: bytes) -> int:
    _, rand = nonce_input(d, a, P, m)
    return int.from_bytes(rand, "big") % N


def _vector0() -> dict:
    """Official BIP-340 test vector 0 (from the CSV shipped next to this file)."""
    import csv
    import os
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                           "bip-0340-test-vectors.csv"), newline="") as f:
        return next(csv.DictReader(f))


if __name__ == "__main__":
    # Self-check against official test vector 0 (sk = 3, aux = 0^32, m = 0^32): the x-coordinate of
    # k'*G must equal the signature's first 32 bytes (R has the same x for k' and n - k').
    sk = int("0000000000000000000000000000000000000000000000000000000000000003", 16)
    aux = bytes(32)
    m = bytes(32)
    P = pubkey_bytes(sk)
    d = normalized_secret(sk)
    t, rand = nonce_input(d, aux, P, m)
    k = int.from_bytes(rand, "big") % N
    sig_R = bytes.fromhex(_vector0()["signature"])[:32]
    x, _ = secp256k1_point(k)
    print("P      ", P.hex().upper())
    print("t      ", t.hex().upper())
    print("rand   ", rand.hex().upper())
    print("x(k'*G) == sig[0:32] of official vector 0:", x.to_bytes(32, "big") == sig_R)
