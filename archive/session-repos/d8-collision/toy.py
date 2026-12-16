"""Reduced-width reference for the fixed-layout compression experiment."""

from dataclasses import dataclass, field

import arx


@dataclass(frozen=True)
class Toy:
    """Fixed-width words and the public constants reduced to that width."""

    width: int
    mask: int = field(init=False)
    S1: tuple[int, ...] = field(init=False)
    C: tuple[int, ...] = field(init=False)
    K: tuple[int, ...] = field(init=False)

    def __post_init__(self):
        if self.width not in (4, 6, 8):
            raise ValueError("width must be 4, 6, or 8")
        mask = (1 << self.width) - 1
        object.__setattr__(self, "mask", mask)
        for name in ("S1", "C", "K"):
            object.__setattr__(self, name, tuple(v & mask for v in getattr(arx, name)))

    def rotr(self, word, distance):
        """Reduce the rotation modulo the width, replacing zero by half the width."""
        distance = distance % self.width or self.width // 2
        return ((word >> distance) | (word << (self.width - distance))) & self.mask

    def schedule(self, block, R=64):
        w = list(block)
        for t in range(16, R):
            v, z = w[t - 15], w[t - 2]
            low0 = self.rotr(v, 7) ^ self.rotr(v, 18) ^ (v >> 3)
            low1 = self.rotr(z, 17) ^ self.rotr(z, 19) ^ (z >> 10)
            w.append((w[t - 16] + low0 + w[t - 7] + low1) & self.mask)
        return w

    def high0_and_majority(self, a, b, c):
        high0 = self.rotr(a, 2) ^ self.rotr(a, 13) ^ self.rotr(a, 22)
        majority = (a & b) ^ (a & c) ^ (b & c)
        return high0 + majority

    def high1_and_choice(self, e, f, g):
        high1 = self.rotr(e, 6) ^ self.rotr(e, 11) ^ self.rotr(e, 25)
        choice = (e & f) ^ (~e & g)
        return high1 + choice

    def rounds(self, state, block, R):
        if len(state) != 8 or len(block) != 16 or not 0 <= R <= 64:
            raise ValueError("expected 8 state words, 16 block words and 0 to 64 rounds")
        a, b, c, d, e, f, g, h = state
        for t, word in enumerate(self.schedule(block, R)[:R]):
            t1 = h + self.high1_and_choice(e, f, g) + self.K[t] + word
            t2 = self.high0_and_majority(a, b, c)
            a, b, c, d, e, f, g, h = (t1 + t2) & self.mask, a, b, c, (d + t1) & self.mask, e, f, g
        return a, b, c, d, e, f, g, h

    def compress(self, state, block, R=64):
        return tuple((v + s) & self.mask for v, s in zip(self.rounds(state, block, R), state))

    def unpack(self, value):
        """Read word zero from the least significant bits."""
        return tuple((value >> (i * self.width)) & self.mask for i in range(8))

    def pack(self, words):
        return sum(word << (i * self.width) for i, word in enumerate(words))

    def fixed(self, value, R):
        """Evaluate the first compression on the free words and fixed suffix."""
        return self.pack(self.compress(self.S1, self.unpack(value) + self.C, R))

    def inverse_fixed(self, value, R):
        """Recover the eight free words when the schedule uses only block words."""
        if not 8 <= R <= 16:
            raise ValueError("fixed-layout inverse applies for 8 to 16 rounds")
        state = tuple((v - s) & self.mask for v, s in zip(self.unpack(value), self.S1))
        for t in reversed(range(8, R)):
            new_a, a, b, c, new_e, e, f, g = state
            t1 = new_a - self.high0_and_majority(a, b, c)
            d = (new_e - t1) & self.mask
            h = (t1 - self.high1_and_choice(e, f, g) - self.K[t] - self.C[t - 8]) & self.mask
            state = a, b, c, d, e, f, g, h

        a, b, c, d, e, f, g, h = state
        a_history = [d, c, b, a]
        # After round eight, e through h expose the four relations
        # E_t - A_t = A_(t-4) - high0_and_majority(A_(t-1), A_(t-2), A_(t-3)).
        for new_e in (e, f, g, h):
            third, second, first, new_a = a_history[:4]
            older_a = (new_e - new_a + self.high0_and_majority(first, second, third)) & self.mask
            a_history.insert(0, older_a)

        a, b, c, d, e, f, g, h = self.S1
        words = []
        for t, new_a in enumerate(a_history):
            t1 = new_a - self.high0_and_majority(a, b, c)
            word = (t1 - h - self.high1_and_choice(e, f, g) - self.K[t]) & self.mask
            words.append(word)
            a, b, c, d, e, f, g, h = new_a, a, b, c, (d + t1) & self.mask, e, f, g
        return self.pack(words)
