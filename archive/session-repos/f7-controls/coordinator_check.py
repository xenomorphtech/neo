"""Coordinator fixture: construction A evaluated with the pure-Python round-parameterised reference
(sha256_rounds), independent of the session's native engine.  Word-wise output offsets of
A(sec, 0, R) - A(sec, 1, R).  Expected (all secrets, read from this file at run time):

  R = 4 : (0,0,0,0,0,0,0,0)                         -- word 4 is never read
  R = 5 : (0xff000000,0,0,0,0xff000000,0,0,0)      -- one active round, deterministic
  R = 6 : a and e vary, b = f = 0xff000000, c = d = g = h = 0   -- two active rounds, carry chain from bit 24
"""
import collections
import hashlib
import sys
sys.path.insert(0, '.')
from sha256_rounds import sha256_rounds

tag_a = sha256_rounds(b"aux", 64)
tag_n = sha256_rounds(b"tag2", 64)
aux = bytes(range(32))
P = bytes((i * 7 + 3) & 0xff for i in range(112))


def A(sec, i, R):
    X = bytes(a ^ b for a, b in zip(sec, sha256_rounds(tag_a + tag_a + aux, R)))
    return sha256_rounds(tag_n + tag_n + X + P + bytes([i]), R)


def words(b):
    return [int.from_bytes(b[k:k + 4], 'big') for k in range(0, 32, 4)]


def offsets(R, n=64):
    cnt = collections.Counter()
    for t in range(n):
        sec = hashlib.sha256(b"sec%d" % t).digest()
        d = tuple((x - y) % (1 << 32) for x, y in zip(words(A(sec, 0, R)), words(A(sec, 1, R))))
        cnt[d] += 1
    return cnt


if __name__ == '__main__':
    ok = True
    for R in (4, 5):
        c = offsets(R)
        good = (len(c) == 1)
        ok &= good
        print(f"R={R}: support {len(c)}, value {[hex(v) for v in next(iter(c))] if len(c)==1 else 'n/a'}", "OK" if good else "FAIL")
    c = offsets(6)
    fixed_bf = all(k[1] == 0xff000000 and k[5] == 0xff000000 and k[2] == k[3] == k[6] == k[7] == 0 for k in c)
    ok &= fixed_bf and len(c) > 1
    print(f"R=6: support {len(c)} (varies), b=f=0xff000000 and c,d,g,h=0 in every sample:", "OK" if fixed_bf else "FAIL")
    print("OK" if ok else "FAILED")
    sys.exit(0 if ok else 1)
