"""Exact translation constants of output words b, f at R = 1, 2 (checks astra Thm 3 / Lemma 2)."""
import random

import z3_structure as Z


def v2(k):
    return (k ^ (k - 1)).bit_length() if k else 32  # for k != 0: number of trailing zeros + 1


random.seed(1)
for R in (1, 2):
    f0 = Z.py_hash(R, bytes(32))
    words = {1: "b", 5: "f"} if R == 1 else {3: "d", 7: "h"}
    for i, name in words.items():
        k = f0[i]
        tz = (k ^ (k - 1)).bit_length() - 1 if k else 32
        ok = True
        for _ in range(300):
            x = random.getrandbits(32)
            o = Z.py_hash(R, x.to_bytes(4, "big") + bytes(28))
            ok &= o[i] == ((x + k) & 0xFFFFFFFF)
        print(f"R={R} word {name}: constant {k:08x}, trailing zeros {tz}, "
              f"affine bits by Lemma 2: 0..{tz + 1}, is exact translation of x0: {ok}")
