import sys, struct, hashlib, numpy as np
sys.path.insert(0, "/home/sdancer/neo/experiments"); import sha256_rounds as S
sys.path.insert(0, "/home/sdancer/.hermes/cache/scratch/astra-mirror"); import walk_check as Wc
sys.path.insert(0, "/home/sdancer/autoresearch"); import prepare as P
msg = b"abc"
blk_user = S.sha256_pad(msg)[:64]
words_mine = P._pad_words(np.frombuffer(msg, np.uint8)[None, :])[0, 0]
print("pad words equal:", words_mine.tolist() == list(struct.unpack(">16I", blk_user)))
w = list(struct.unpack(">16I", blk_user))
M = 0xFFFFFFFF
rotr = lambda x, n: ((x >> n) | (x << (32 - n))) & M
for t in range(16, 64):
    s0 = rotr(w[t-15], 7) ^ rotr(w[t-15], 18) ^ (w[t-15] >> 3)
    s1 = rotr(w[t-2], 17) ^ rotr(w[t-2], 19) ^ (w[t-2] >> 10)
    w.append((w[t-16] + s0 + w[t-7] + s1) & M)
full = P.digest(np.frombuffer(msg, np.uint8)[None, :], rounds=64)[0].tobytes()
print("mine   :", full.hex())
print("hashlib:", hashlib.sha256(msg).hexdigest())
st = Wc.forward(S.H0, w, 64)[64]
ff = b"".join(struct.pack(">I", (x + y) & M) for x, y in zip(st, S.H0))
print("walk ff:", ff.hex())
print("mine == walk ff:", full == ff)
words = P._pad_words(np.frombuffer(msg, np.uint8)[None, :])
print("nblocks", words.shape)
wv = [words[:, 0, t] for t in range(16)]
for t in range(16, 64):
    s0 = P._rotr(wv[t-15], 7) ^ P._rotr(wv[t-15], 18) ^ np.right_shift(wv[t-15], 3)
    s1 = P._rotr(wv[t-2], 17) ^ P._rotr(wv[t-2], 19) ^ np.right_shift(wv[t-2], 10)
    wv.append(wv[t-16] + s0 + wv[t-7] + s1)
print("schedule equal:", all(int(wv[t][0]) == w[t] for t in range(64)))
out_v = P.compress(np.tile(P._IV[:, None], (1, 1)), wv, 64)[:, 0]
print("compress+ff:", [hex(int(x)) for x in out_v])
print("walk final :", [hex(x) for x in st])
