"""1600-bit permutation and a 1088-bit-rate, 256-bit-output sponge.

Reduced variants use the FIRST R rounds, explicitly, rather than the last R.
Lane indexing is x + 5*y; lane bytes are little endian.
"""
MASK = (1 << 64) - 1
RC = (
    0x0000000000000001, 0x0000000000008082, 0x800000000000808A,
    0x8000000080008000, 0x000000000000808B, 0x0000000080000001,
    0x8000000080008081, 0x8000000000008009, 0x000000000000008A,
    0x0000000000000088, 0x0000000080008009, 0x000000008000000A,
    0x000000008000808B, 0x800000000000008B, 0x8000000000008089,
    0x8000000000008003, 0x8000000000008002, 0x8000000000000080,
    0x000000000000800A, 0x800000008000000A, 0x8000000080008081,
    0x8000000000008080, 0x0000000080000001, 0x8000000080008008,
)
ROT = (0, 1, 62, 28, 27, 36, 44, 6, 55, 20, 3, 10, 43,
       25, 39, 41, 45, 15, 21, 8, 18, 2, 61, 56, 14)


def rol(x, n):
    return ((x << n) | (x >> ((64 - n) % 64))) & MASK


def keccak_f(state, rounds=24):
    if not 1 <= rounds <= 24 or len(state) != 25:
        raise ValueError("expected 25 lanes and 1..24 rounds")
    a = list(state)
    for rc in RC[:rounds]:
        c = [a[x] ^ a[x+5] ^ a[x+10] ^ a[x+15] ^ a[x+20] for x in range(5)]
        d = [c[(x-1) % 5] ^ rol(c[(x+1) % 5], 1) for x in range(5)]
        b = [0] * 25
        for y in range(5):
            for x in range(5):
                j = x + 5*y
                b[y + 5*((2*x+3*y) % 5)] = rol(a[j] ^ d[x], ROT[j])
        a = [b[x+5*y] ^ ((~b[(x+1) % 5+5*y]) & b[(x+2) % 5+5*y])
             for y in range(5) for x in range(5)]
        a[0] ^= rc
    return a


def keccak_hash(data, rounds=24):
    padded = bytearray(data)
    padded.append(0x06)
    padded.extend(bytes((-len(padded)) % 136))
    padded[-1] |= 0x80
    state = [0] * 25
    for start in range(0, len(padded), 136):
        for j in range(17):
            state[j] ^= int.from_bytes(padded[start+8*j:start+8*j+8], 'little')
        state = keccak_f(state, rounds)
    return b''.join(x.to_bytes(8, 'little') for x in state)[:32]
