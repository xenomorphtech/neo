import numpy as np
exec(open('/home/sdancer/.hermes/cache/scratch/d34/sanity.py').read().split("rng = np.random")[0])
rng = np.random.default_rng(12345); N = 1 << 16; b = 0; A = np.uint32(1)
S = rng.integers(0, 2**32, size=(N, 8), dtype=np.uint64).astype(np.uint32)
W = rng.integers(0, 2**32, size=(N, 16), dtype=np.uint64).astype(np.uint32)
W2 = W.copy(); W2[:, 7] = W[:, 7] + A
print("F1: block-1 output modular difference per word: fraction diff==0 / ==+A / other")
for R in range(8, 13):
    dS = (compress(S, W2, R).astype(np.int64) - compress(S, W, R).astype(np.int64)) % 2**32
    z = (dS == 0).mean(0); pA = (dS == 1).mean(0)
    print(f"  R={R:2d} all-zero={np.all(dS==0,axis=1).mean():.5f} | " + " ".join(f"w{i}:{z[i]:.3f}/{pA[i]:.3f}" for i in range(8)))
print("F2: same-message agreement C_R(S+dS,B)==C_R(S,B), N=2^16")
for R in range(8, 17):
    dS = ((compress(S, W2, R).astype(np.int64) - compress(S, W, R).astype(np.int64)) % 2**32).astype(np.uint32)
    eq = np.all(compress(S + dS, W, R) == compress(S, W, R), axis=1).sum()
    print(f"  R={R:2d} agreements={eq}")
