"""Check experiments/bip340.py against the official BIP-340 test vectors (signing side).

The nonce derivation is exercised end-to-end: we reproduce the full signature
    R = bytes(k'*G),  k = k' or n-k' (even-y),  e = int(hash_challenge(R||P||m)) mod n,
    s = (k + e*d) mod n,  sig = R || bytes(s)
and require an exact match with the published vectors.
"""
from __future__ import annotations

import csv
import os

from bip340 import N, tagged_hash, nonce_input, normalized_secret, pubkey_bytes, secp256k1_point

HERE = os.path.dirname(os.path.abspath(__file__))


def sign(sk: bytes, aux: bytes, m: bytes) -> bytes:
    d_prime = int.from_bytes(sk, "big")
    assert 0 < d_prime < N
    P = pubkey_bytes(d_prime)
    d = normalized_secret(d_prime)
    _, rand = nonce_input(d, aux, P, m)
    k_prime = int.from_bytes(rand, "big") % N
    assert k_prime != 0
    Rx, Ry = secp256k1_point(k_prime)
    k = k_prime if Ry % 2 == 0 else N - k_prime
    R = Rx.to_bytes(32, "big")
    e = int.from_bytes(tagged_hash("BIP0340/challenge", R + P + m), "big") % N
    return R + ((k + e * d) % N).to_bytes(32, "big")


def main() -> None:
    with open(os.path.join(HERE, "bip-0340-test-vectors.csv"), newline="") as f:
        rows = list(csv.DictReader(f))
    ok = 0
    tested = 0
    for row in rows:
        if not row["secret key"]:  # verification-only vectors
            continue
        sk = bytes.fromhex(row["secret key"])
        aux = bytes.fromhex(row["aux_rand"])
        m = bytes.fromhex(row["message"])
        sig = sign(sk, aux, m)
        tested += 1
        assert sig == bytes.fromhex(row["signature"]), (row["index"], sig.hex().upper())
        assert pubkey_bytes(int.from_bytes(sk, "big")) == bytes.fromhex(row["public key"])
        ok += 1
    print(f"OK: {ok}/{tested} official signing vectors reproduced exactly "
          f"(nonce derivation + full signature).")


if __name__ == "__main__":
    main()
