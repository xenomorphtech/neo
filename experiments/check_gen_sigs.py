import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bip340 as B  # noqa: E402
import gen_sigs as G  # noqa: E402

d = B.normalized_secret(3)
P = B.pubkey_bytes(3)
m = bytes(32)
rand = B.nonce_input(d, bytes(32), P, m)[1]
k, e, s, par, R = G.sign_raw(d, P, m, rand)
vec = bytes.fromhex(B._vector0()["signature"])
print("R matches vector 0:", R == vec[:32])
print("s matches vector 0:", ((k + e * d) % B.N).to_bytes(32, "big") == vec[32:])
print("parity:", par)
