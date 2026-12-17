"""Coordinator check of the 'a–e chord' claim at u = 8 (g1_chords convention):
post-injection uniform state X, Y = X + 2^bit in words 0 and 4; r further rounds with the gcommon block
words (0x80 at t=8, length at t=15).  Chord = E[(-1)^(Da_0 - De_0)] (m = 2^7 on words 0 and 4),
marginals E[(-1)^(Da_0)], E[(-1)^(De_0)].  Exact derivation per round alongside."""
import sys, numpy as np
sys.path.insert(0, '/home/sdancer/neo/experiments')
import gcommon as G

def run(u, bit, rounds, N, seed=1):
    rng = np.random.default_rng(seed)
    X = rng.integers(0, 1 << u, (N, 8), dtype=np.uint32)
    Y = X.copy(); Y[:, [0, 4]] = (Y[:, [0, 4]] + np.uint32(1 << bit)) & np.uint32((1 << u) - 1)
    out = {}
    for r in range(1, max(rounds) + 1):
        if r > 1:
            bw = G.block_word_at(r - 1, u, 'floor')
            X = G.continue_states(X, u, 'floor', r - 1, bw); Y = G.continue_states(Y, u, 'floor', r - 1, bw)
        if r in rounds:
            D = ((X.astype(np.int64) - Y.astype(np.int64)) & ((1 << u) - 1)).astype(np.uint32)
            pa, pe = (D[:, 0] & 1).astype(np.int64), (D[:, 4] & 1).astype(np.int64)
            chord = np.mean(1 - 2 * (pa ^ pe)); ma = np.mean(1 - 2 * pa); me = np.mean(1 - 2 * pe)
            # full connected statistic as in g1: conn = E[chi_a chi_e] - E[chi_a] E[chi_e]  (sum chord)
            S = np.mean((1 - 2 * pa) * (1 - 2 * pe)); conn = S - ma * me
            out[r] = dict(chord_diff=chord, marg_a=ma, marg_e=me, conn_sum=conn,
                          P_a1=pa.mean(), P_e1=pe.mean(), P_equal=(pa == pe).mean(),
                          Da_mod4=np.bincount(D[:, 0] & 3, minlength=4).tolist(), De_mod4=np.bincount(D[:, 4] & 3, minlength=4).tolist())
    return out

for bit in (7, 1):
    print(f"=== u=8, bit {bit}, N=2^22 ===")
    for r, v in run(8, bit, (1, 2, 3, 4, 5, 6), 1 << 22).items():
        print(f" r={r} ({r+1} active rounds): chord(-1)^(Da0^De0)={v['chord_diff']:+.5f}  marg_a={v['marg_a']:+.5f} marg_e={v['marg_e']:+.5f}  conn_sum={v['conn_sum']:+.5f}  P(Da0=De0)={v['P_equal']:.5f}  Da mod4={v['Da_mod4']}  De mod4={v['De_mod4']}")
