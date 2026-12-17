"""A small prime-order cyclic group with the BIP-327 serialization conventions, used to run the
*same* BIP-327 algorithms (bip327.py) at demonstration size.

Group: the order-r subgroup of F_p^* with r prime (r ≈ 2^`bits`, p = k·r + 1 prime), written
multiplicatively inside this file and *additively* by bip327.py through the primitive swap below:
point_add(a, b) = a·b mod p, point_mul(a, n) = aⁿ mod p, point_negate(a) = a⁻¹, identity = None.

BIP-327 needs one more piece of structure that an abstract group does not have: a "parity" that
negation flips (the role of has_even_y). We take φ(x) = [x < x⁻¹] (as integers in [1, p−1]), which is
well defined because no element of odd prime order r > 1 satisfies x = x⁻¹, and φ(x⁻¹) = 1 − φ(x).
"has_even_y(x)" ↔ φ(x) = 0; lift_x returns the φ = 0 representative; cbytes uses prefix 0x02/0x03.

Usage:
    with toy_group(bits=56, seed=1) as T:
        ... bip327 functions now run in the group T ...
"""
from __future__ import annotations

import contextlib
import os
import sys

from sympy import isprime, nextprime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bip327 as M  # noqa: E402

_SER_BYTES = 32


class ToyGroup:
    def __init__(self, bits: int = 56, seed: int = 1):
        r = int(nextprime(2**bits))
        k = 2
        while True:
            p = k * r + 1
            if isprime(p):
                break
            k += 2
        self.r, self.p = r, p
        h = 2 + seed
        while True:
            g = pow(h, (p - 1) // r, p)
            if g != 1:
                break
            h += 1
        self.g = g
        assert pow(g, r, p) == 1 and self.g != 1

    # --- primitives (the names bip327.py looks up) -------------------------------------------
    def _inv(self, a):
        return pow(a, -1, self.p)

    def in_group(self, a: int) -> bool:
        return 1 <= a < self.p and pow(a, self.r, self.p) == 1

    def parity(self, a) -> int:
        return 0 if a < self._inv(a) else 1

    def point_add(self, A, B):
        if A is None:
            return B
        if B is None:
            return A
        C = A * B % self.p
        return None if C == 1 else C            # the identity is represented as None ("infinity")

    def point_mul(self, A, n):
        if A is None or n % self.r == 0:
            return None
        C = pow(A, n % self.r, self.p)
        return None if C == 1 else C

    def point_negate(self, A):
        return None if A is None else self._inv(A)

    def is_infinite(self, A):
        return A is None

    def x(self, A):
        return A

    def y(self, A):        # unused except through parity; keep the interface
        return self.parity(A)

    def has_even_y(self, A):
        return self.parity(A) == 0

    def lift_x(self, b: bytes):
        v = int.from_bytes(b, "big")
        if v == 1 or not self.in_group(v):
            return None
        return v if self.parity(v) == 0 else self._inv(v)

    def cpoint(self, x: bytes):
        if len(x) != 33:
            raise ValueError("x is not a 33-byte array")
        Pt = self.lift_x(x[1:33])
        if Pt is None:
            raise ValueError("x is not a valid compressed point")
        if x[0] == 2:
            return Pt
        if x[0] == 3:
            return self.point_negate(Pt)
        raise ValueError("invalid prefix")

    def cpoint_ext(self, x: bytes):
        if x == bytes(33):
            return None
        return self.cpoint(x)

    def xbytes(self, A: bytes) -> bytes:
        if A is None:
            raise ValueError("xbytes of infinity")
        return A.to_bytes(_SER_BYTES, "big")

    def cbytes(self, A) -> bytes:
        if A is None:
            raise ValueError("cbytes of infinity")
        return (b"\x02" if self.parity(A) == 0 else b"\x03") + self.xbytes(A)

    def cbytes_ext(self, A) -> bytes:
        return bytes(33) if A is None else self.cbytes(A)


_SWAPS = ("point_add", "point_mul", "point_negate", "is_infinite", "x", "y", "has_even_y",
          "lift_x", "cpoint", "cpoint_ext", "xbytes", "cbytes", "cbytes_ext")


@contextlib.contextmanager
def toy_group(bits: int = 56, seed: int = 1):
    T = ToyGroup(bits, seed)
    saved = {name: getattr(M, name) for name in _SWAPS + ("P", "N", "G")}
    for name in _SWAPS:
        setattr(M, name, getattr(T, name))
    M.N, M.P, M.G = T.r, T.p, T.g
    try:
        yield T
    finally:
        for name, val in saved.items():
            setattr(M, name, val)


if __name__ == "__main__":
    import hashlib  # noqa: F401
    with toy_group(56) as T:
        print(f"r = {T.r} ({T.r.bit_length()} bits), p = {T.p}, g = {T.g}")
        # structural self-test of the conventions
        for k in (1, 2, 3, 12345, T.r - 1):
            A = T.point_mul(T.g, k)
            assert T.point_mul(T.g, k + T.r) == A
            assert T.cpoint(T.cbytes(A)) == A
            assert T.has_even_y(A) != T.has_even_y(T.point_negate(A))
            assert T.lift_x(T.xbytes(A)) == (A if T.has_even_y(A) else T.point_negate(A))
            assert T.point_add(A, T.point_negate(A)) is None
        # a genuine 2-of-2 BIP-327 session in the toy group at SHA-256
        import random
        rng = random.Random(3)
        sk1 = rng.randrange(1, T.r).to_bytes(32, "big")
        sk2 = rng.randrange(1, T.r).to_bytes(32, "big")
        pk1, pk2 = M.individual_pubkey(sk1), M.individual_pubkey(sk2)
        pubkeys = M.key_sort([pk1, pk2])
        aggpk = M.get_xonly_pubkey(M.key_agg(pubkeys))
        m = rng.randbytes(32)
        sec1, pn1 = M.nonce_gen_internal(rng.randbytes(32), sk1, pk1, aggpk, m, None)
        sec2, pn2 = M.nonce_gen_internal(rng.randbytes(32), sk2, pk2, aggpk, m, None)
        pns = [pn1, pn2] if pubkeys[0] == pk1 else [pn2, pn1]
        aggnonce = M.nonce_agg(pns)
        s1 = M.sign_checked(bytearray(sec1), sk1, aggnonce, pubkeys, [], [], m)
        s2 = M.sign_checked(bytearray(sec2), sk2, aggnonce, pubkeys, [], [], m)
        sig = M.partial_sig_agg([s1, s2] if pubkeys[0] == pk1 else [s2, s1], aggnonce, pubkeys, [], [], m)
        assert M.schnorr_verify(m, aggpk, sig)
        print("toy-group BIP-327 2-of-2 session verifies:", True)
