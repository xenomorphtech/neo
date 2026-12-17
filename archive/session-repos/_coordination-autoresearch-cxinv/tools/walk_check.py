"""Backward-walk analysis of the reduced-round SHA-256 compression function.

state at time t:  (a,b,c,d,e,f,g,h)  -- registers r = 0..7
round t:  T1 = h + S1(e) + Ch(e,f,g) + K[t] + W[t];  T2 = S0(a) + Maj(a,b,c)
          (a,b,c,d,e,f,g,h) -> (T1+T2, a, b, c, d+T1, e, f, g)

Given the chaining value H = state_0 and the output state S_R, which W[0..R-1] are
determined by (H, S_R) alone?  Every register word obeys these identities:
  shifts:   a_u=b_{u+1}=c_{u+2}=d_{u+3},   e_u=f_{u+1}=g_{u+2}=h_{u+3}   (and the inverses)
  arithmetic:  a_u = T1_{u-1} + T2_{u-1},   d_u = e_{u+1} - T1_u,   e_u = d_{u-1} + T1_{u-1}
  T1_u = a_{u+1} - T2_u,   T2_u = S0(a_u) + Maj(a_u, b_u, c_u)
  W_u  = T1_u - h_u - S1(e_u) - Ch(e_u, f_u, g_u) - K_u
Starting from the known words (time 0 = H, time R = S_R) the fixpoint of these rules is
the set of words a backward walk can derive; a fact is only ever derived from known
facts, so each derived word is genuinely implied (no circular reasoning).
  R <= 8 : every W_u determined (unique direct inversion)
  R = 8+k: the first k T1's are undetermined -> W_0..W_{k-1} coupled to W_{4..}, 32k bits of freedom.
"""
M = 0xFFFFFFFF
K = [
    0x428A2F98, 0x71374491, 0xB5C0FBCF, 0xE9B5DBA5, 0x3956C25B, 0x59F111F1, 0x923F82A4, 0xAB1C5ED5,
    0xD807AA98, 0x12835B01, 0x243185BE, 0x550C7DC3, 0x72BE5D74, 0x80DEB1FE, 0x9BDC06A7, 0xC19BF174,
    0xE49B69C1, 0xEFBE4786, 0x0FC19DC6, 0x240CA1CC, 0x2DE92C6F, 0x4A7484AA, 0x5CB0A9DC, 0x76F988DA,
    0x983E5152, 0xA831C66D, 0xB00327C8, 0xBF597FC7, 0xC6E00BF3, 0xD5A79147, 0x06CA6351, 0x14292967,
    0x27B70A85, 0x2E1B2138, 0x4D2C6DFC, 0x53380D13, 0x650A7354, 0x766A0ABB, 0x81C2C92E, 0x92722C85,
    0xA2BFE8A1, 0xA81A664B, 0xC24B8B70, 0xC76C51A3, 0xD192E819, 0xD6990624, 0xF40E3585, 0x106AA070,
    0x19A4C116, 0x1E376C08, 0x2748774C, 0x34B0BCB5, 0x391C0CB3, 0x4ED8AA4A, 0x5B9CCA4F, 0x682E6FF3,
    0x748F82EE, 0x78A5636F, 0x84C87814, 0x8CC70208, 0x90BEFFFA, 0xA4506CEB, 0xBEF9A3F7, 0xC67178F2,
]
IV = (0x6A09E667, 0xBB67AE85, 0x3C6EF372, 0xA54FF53A, 0x510E527F, 0x9B05688C, 0x1F83D9AB, 0x5BE0CD19)


def rotr(x, n):
    return ((x >> n) | (x << (32 - n))) & M


def S1(e):
    return rotr(e, 6) ^ rotr(e, 11) ^ rotr(e, 25)


def S0(a):
    return rotr(a, 2) ^ rotr(a, 13) ^ rotr(a, 22)


def forward(state, w, rounds):
    a, b, c, d, e, f, g, h = state
    states = [state]
    for t in range(rounds):
        T1 = (h + S1(e) + ((e & f) ^ (~e & g)) + K[t] + w[t]) & M
        T2 = (S0(a) + ((a & b) ^ (a & c) ^ (b & c))) & M
        a, b, c, d, e, f, g, h = (T1 + T2) & M, a, b, c, (d + T1) & M, e, f, g
        states.append((a, b, c, d, e, f, g, h))
    return states


def derive(state0, out, rounds):
    """Fixpoint of the identities.  Returns (words, T1s, W):
    words[r][u] = value or None (u = 0..rounds), T1s[u] for u < rounds, W[u] or None."""
    R = rounds
    words = [[None] * (R + 1) for _ in range(8)]
    for r in range(8):
        words[r][0] = state0[r]
        words[r][R] = out[r]
    T1 = [None] * R
    T2 = [None] * R

    def setv(r, u, v):
        if words[r][u] is None:
            words[r][u] = v
            return True
        return False

    changed = True
    while changed:
        changed = False
        for u in range(R + 1):
            for r in (0, 1, 2, 4, 5, 6):            # shifts a->b->c->d, e->f->g->h (NOT d->e)
                if words[r][u] is not None and u < R and words[r + 1][u + 1] is None:
                    changed |= setv(r + 1, u + 1, words[r][u])
                if words[r + 1][u] is not None and words[r][u - 1] is None and u >= 1:
                    changed |= setv(r, u - 1, words[r + 1][u])
        for u in range(R):
            a, b, c = words[0][u], words[1][u], words[2][u]
            if T2[u] is None and None not in (a, b, c):
                T2[u] = (S0(a) + ((a & b) ^ (a & c) ^ (b & c))) & M
                changed = True
            if T1[u] is None and T2[u] is not None and words[0][u + 1] is not None:
                T1[u] = (words[0][u + 1] - T2[u]) & M
                changed = True
            if u >= 1 and T1[u - 1] is not None:
                # a_u = T1_{u-1} + T2_{u-1}
                if T2[u - 1] is not None and words[0][u] is None:
                    changed |= setv(0, u, (T1[u - 1] + T2[u - 1]) & M)
                # e_u = d_{u-1} + T1_{u-1}
                if words[3][u - 1] is not None and words[4][u] is None:
                    changed |= setv(4, u, (words[3][u - 1] + T1[u - 1]) & M)
            # d_u = e_{u+1} - T1_u
            if T1[u] is not None and words[4][u + 1] is not None and words[3][u] is None:
                changed |= setv(3, u, (words[4][u + 1] - T1[u]) & M)
    W = []
    for u in range(R):
        h, e, f, g = words[7][u], words[4][u], words[5][u], words[6][u]
        if None in (T1[u], h, e, f, g):
            W.append(None)
        else:
            W.append((T1[u] - h - S1(e) - ((e & f) ^ (~e & g)) - K[u]) & M)
    return words, T1, W


def walk(state0, out, rounds):
    return derive(state0, out, rounds)[2]


def determined_words(rounds):
    """Which message words a backward walk determines, as a function of R only."""
    out = [0] * 8
    W = walk(IV, out, rounds)
    return [u for u in range(rounds) if W[u] is not None]


if __name__ == "__main__":
    import random
    random.seed(1)
    for R in range(1, 17):
        recovered, undet, wrong = 0, 0, 0
        for _ in range(20):
            w = [random.getrandbits(32) for _ in range(16)]
            out = forward(IV, w, R)[R]
            W = walk(IV, out, R)
            pattern = ''.join('?' if x is None else ('.' if x == y else 'X') for x, y in zip(W, w))
            for u in range(R):
                if W[u] is None:
                    undet += 1
                elif W[u] == w[u]:
                    recovered += 1
                else:
                    wrong += 1
        print(f"R={R:2d}: determined+correct {recovered:3d}/{20*R:3d}  undetermined {undet:3d}  WRONG {wrong}   {''.join(pattern)}")
    for R in (9, 10, 12):
        w = [random.getrandbits(32) for _ in range(16)]
        out = forward(IV, w, R)[R]
        found = []
        for v in range(1, R):
            for sgn in (+1, -1):
                w2 = list(w)
                w2[0] = (w2[0] + 0x12345678) & M
                w2[v] = (w2[v] + sgn * 0x12345678) & M
                if forward(IV, w2, R)[R] == out:
                    found.append((v, sgn))
        print(f"R={R}: undetermined {determined_words(R) and [u for u in range(R) if u not in determined_words(R)]}; W0+delta compensated by (word, sign): {found}")
