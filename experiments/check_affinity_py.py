"""Definitive three-point affinity test on all 256 output bits at R = 1, 2 (pure Python, both models)."""
import random
import sys

sys.path.insert(0, "/home/sdancer/.hermes/cache/scratch/bip340-research/arx-sol")
import arx  # noqa: E402  (sol's reference module, identical to astra's)
import z3_structure as Z  # noqa: E402  (my model)

random.seed(3)


def words_to_t(ws):
    return b"".join(int(w).to_bytes(4, "big") for w in ws)


for R in (1, 2):
    same = all(arx.F([random.getrandbits(32) for _ in range(8)], R) == Z.py_hash(R, words_to_t(
        [random.getrandbits(32) for _ in range(8)])) for _ in range(20))
    surv = [True] * 256
    f0 = Z.state_bits(Z.py_hash(R, bytes(32)))
    const = [b for b in range(256) if all(
        Z.state_bits(Z.py_hash(R, random.randbytes(32)))[b] == f0[b] for _ in range(50))]
    for _ in range(3000):
        x, y, z = (random.randbytes(32) for _ in range(3))
        xyz = bytes(a ^ b ^ c for a, b, c in zip(x, y, z))
        fx, fy, fz, fxyz = (Z.state_bits(Z.py_hash(R, t)) for t in (x, y, z, xyz))
        for b in range(256):
            if fx[b] ^ fy[b] ^ fz[b] ^ fxyz[b]:
                surv[b] = False
    affine = [b for b in range(256) if surv[b]]
    nonconst_affine = [b for b in affine if b not in const]
    print(f"R={R}: models agree on 20 random inputs: {same}; constant bits {len(const)}; "
          f"affine incl. const {len(affine)}; non-constant affine {len(nonconst_affine)} at "
          f"{[('abcdefgh'[b // 32], 31 - (b % 32)) for b in nonconst_affine]}")
