"""Coordinator run of the repeat law (CR2 / B3-B4), which the pr-bridge session declined to simulate.

Planted model: M independent edges, X' = X xor delta (weight w), r = X mod p, signs sigma, sigma' fair,
k = sigma r, k' = sigma' r'. Scan alpha' in {+1, -1}: D_e = k' - alpha' k. rep(alpha') = M - #distinct D.
Two membership models for the relation: 'all' (every edge carries it) and 'rho' (each edge independently with
probability rho). Compare with the formula of B3/B4 (corrected for the top-bit support halving, pr-bridge THEORY.md B1).

Run: /home/sdancer/neo/.venv/bin/python -u -W ignore repeat_law.py
"""
import random, math, json, sys

rng = random.Random(20261217)
p = (1 << 61) - 1          # prime just below 2^61
u = 61


def support_mod(w, with_top):
    """Modular support of the signed expansion for a weight-w mask: 2^w, halved if the top bit is in the mask."""
    return 1 << (w - 1) if with_top else 1 << w


def sim(M, w, rho, seeds=20, alpha=1, top_bit=False):
    # weight exactly w; with top_bit=True the top bit u-1 is one of them (pr-bridge B1: modular support halves)
    bits = rng.sample(range(1, u - 1), w - 1) + [u - 1] if top_bit else rng.sample(range(0, u - 1), w)
    bits = list(dict.fromkeys(bits))
    assert len(bits) == w
    delta = sum(1 << b for b in bits)
    tot = {1: [], -1: []}
    pairs = {1: [], -1: []}
    for _ in range(seeds):
        D = {1: [], -1: []}
        for _e in range(M):
            if rng.random() > rho:
                # background edge: no relation, independent uniform words
                X, Xp = rng.getrandbits(u), rng.getrandbits(u)
            else:
                X = rng.getrandbits(u); Xp = X ^ delta
            r, rp = X % p, Xp % p
            s, sp = rng.choice((1, -1)), rng.choice((1, -1))
            k, kp = s * r % p, sp * rp % p
            D[1].append((kp - alpha * k) % p)
            D[-1].append((kp + alpha * k) % p)
        for a in (1, -1):
            tot[a].append(M - len(set(D[a])))
            # equal-value pairs among the D's
            from collections import Counter
            c = Counter(D[a])
            pairs[a].append(sum(v * (v - 1) // 2 for v in c.values()))
    S = support_mod(w, top_bit)
    # Per scan the ~M*rho/2 edges with sigma' = sigma draw from the SAME S values: the signed-sum set is
    # closed under negation (flipping every sign bit), so sigma'*beta ranges over S values, not 2S.
    n = M * rho / 2
    exp_pairs = n * (n - 1) / (2 * S)              # C(n,2)/S
    exp_rep = n - S * (1 - math.exp(-n / S)) if S < 1e12 else 0.0
    return dict(M=M, w=w, rho=rho, top_bit=top_bit, S=S,
                rep_mean={a: sum(tot[a]) / seeds for a in (1, -1)}, rep_formula=exp_rep,
                pairs_mean={a: sum(pairs[a]) / seeds for a in (1, -1)}, pairs_formula=exp_pairs)


rows = []
for w, top in ((1, False), (4, False), (8, False), (12, False), (16, False), (12, True)):
    rows.append(sim(1000, w, 1.0))
for rho in (0.5, 0.1):
    rows.append(sim(1000, 12, rho))
for M in (2000, 4000):
    rows.append(sim(M, 16, 1.0))
out = dict(p=p, u=u, rows=rows)
json.dump(out, open('/home/sdancer/neo/experiments/results/pr_repeat_law.json', 'w'), indent=1)
for r in rows:
    print(f"M={r['M']} w={r['w']:2d} top={int(r['top_bit'])} rho={r['rho']}: "
          f"rep(1)={r['rep_mean'][1]:7.1f} rep(-1)={r['rep_mean'][-1]:7.1f} formula={r['rep_formula']:7.1f} | "
          f"pairs(1)={r['pairs_mean'][1]:6.1f} pairs(-1)={r['pairs_mean'][-1]:6.1f} formula={r['pairs_formula']:6.1f}")
print("wrote experiments/results/pr_repeat_law.json")
