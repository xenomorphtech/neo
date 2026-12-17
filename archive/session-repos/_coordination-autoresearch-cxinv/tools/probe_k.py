import sys, struct, hashlib, numpy as np
sys.path.insert(0, "/home/sdancer/neo/experiments"); import sha256_rounds as S
sys.path.insert(0, "/home/sdancer/.hermes/cache/scratch/astra-mirror"); import walk_check as Wc
sys.path.insert(0, "/home/sdancer/autoresearch"); import prepare as P
Ku = np.array(S.K, dtype=np.uint32)
print("K equal (prepare vs user):", np.array_equal(P._K, Ku), [i for i in range(64) if int(P._K[i]) != int(Ku[i])][:5])
print("K equal (walk vs user):", Wc.K == S.K)
print("IV equal:", tuple(int(x) for x in P._IV) == S.H0, Wc.IV == S.H0)
msg = b"abc"
blk = S.sha256_pad(msg)[:64]
w = list(struct.unpack(">16I", blk))
M = 0xFFFFFFFF
rotr = lambda x, n: ((x >> n) | (x << (32 - n))) & M
for t in range(16, 64):
    s0 = rotr(w[t-15], 7) ^ rotr(w[t-15], 18) ^ (w[t-15] >> 3)
    s1 = rotr(w[t-2], 17) ^ rotr(w[t-2], 19) ^ (w[t-2] >> 10)
    w.append((w[t-16] + s0 + w[t-7] + s1) & M)
# user's module round-by-round (subtract feed-forward)
prev = S.H0
for r in range(1, 64):
    out = S.compress(S.H0, blk, r)
    st_user = tuple((x - y) & M for x, y in zip(out, S.H0))
    break
st_walk = Wc.forward(S.H0, w, 1)[1]
print("round1 user:", [hex(x) for x in st_user])
print("round1 walk:", [hex(x) for x in st_walk])
# trace the user's compress internals for round 1 manually with their code
a, b, c, d, e, f, g, h = S.H0
t = 0
S1 = S.rotr(e, 6) ^ S.rotr(e, 11) ^ S.rotr(e, 25)
ch = (e & f) ^ (~e & g)
t1 = (h + S1 + ch + S.K[t] + w[t]) & M
print("user-style t1:", hex(t1))
t1w = (h + Wc.S1(e) + ((e & f) ^ (~e & g)) + Wc.K[0] + w[0]) & M
print("walk-style t1:", hex(t1w))
print("user rotr(e,6):", hex(S.rotr(e, 6)), "walk rotr(e,6):", hex(Wc.rotr(e, 6)))
print("user S1:", hex(S1), "walk S1:", hex(Wc.S1(e)))
print("user ch:", hex(ch), "walk ch:", hex(((e & f) ^ (~e & g)) & M))
