"""Executable witnesses for REPORT.md. Run with Python 3 and assertions enabled."""

from collections import Counter
from dataclasses import dataclass
from struct import pack, unpack
from typing import Callable

import arx


BLOCK = 64
T = bytes(range(BLOCK))
T_PRIME = T[::-1]
P = pack(">8I", *arx.C)
MASK_INPUT = bytes(range(32))
IV = tuple(arx.IV)


def padding(length):
    """Suffix for a byte length with a 64-bit big-endian bit count."""
    if not 0 <= length < 1 << 61:
        raise ValueError("length outside the byte-aligned length-field domain")
    return b"\x80" + bytes((-length - 9) % BLOCK) + (8 * length).to_bytes(8, "big")


def blocks(data):
    if len(data) % BLOCK:
        raise ValueError("incomplete final block")
    return tuple(data[i:i + BLOCK] for i in range(0, len(data), BLOCK))


def step(state, block, rounds=64):
    return tuple(arx.compress(state, unpack(">16I", block), rounds))


def trace(state, sequence, transition=step):
    history = [state]
    for block in sequence:
        history.append(transition(history[-1], block))
    return history


def out_blocks(t, m, public_half=P):
    assert len(t) == len(public_half) == 32
    return (T, t + public_half, *blocks(m + padding(128 + len(m))))


def output(t, m):
    return trace(IV, out_blocks(t, m))[-1]


def extend(m, w):
    return m + padding(128 + len(m)) + w


def tail(m, w):
    return blocks(w + padding(128 + len(extend(m, w))))


def toy_step(state, block):
    """Embed a four-bit total state, compress at R=64, then project."""
    return step((state,) + (0,) * 7, block)[0] % 16


def toy_mask(value):
    return bytes([value]) + bytes(31)


def check_extension():
    assert padding(128) == pack(">16I", *arx.PAD)
    assert padding((1 << 61) - 1)[-8:] == ((1 << 64) - 8).to_bytes(8, "big")
    cases = 0
    for size in range(128):
        m = bytes(range(size))
        digest = output(MASK_INPUT, m)
        glue = padding(128 + size)
        assert (size + len(glue)) % BLOCK == 0
        assert (len(glue) % BLOCK == 0) == (size % BLOCK == 0)
        for length in (0, 1, 55, 56, 63, 64, 65):
            w = bytes(range(length))
            longer = extend(m, w)
            suffix = tail(m, w)
            assert out_blocks(MASK_INPUT, longer) == out_blocks(MASK_INPUT, m) + suffix
            assert trace(digest, suffix)[-1] == output(MASK_INPUT, longer)
            cases += 1
    return f"{cases} exact continuations"


def check_prefix():
    prefix = bytes(range(128))
    seqs = [out_blocks(MASK_INPUT, prefix + bytes([i])) for i in range(3)]
    histories = [trace(IV, seq) for seq in seqs]
    assert all(seq[:4] == seqs[0][:4] for seq in seqs)
    assert all(h[:5] == histories[0][:5] for h in histories)
    assert len({seq[4] for seq in seqs}) == 3
    # The longer input's padding can finish a block of the shorter padded path.
    m = bytes(16)
    padded = extend(m, b"")
    longer = padded[:-1]
    short_seq, long_seq = (out_blocks(MASK_INPUT, x) for x in (m, longer))
    assert padded[-1] == 0x80 and len(long_seq) == len(short_seq) + 1
    assert long_seq[:-1] == short_seq
    assert trace(output(MASK_INPUT, m), long_seq[-1:])[-1] == output(MASK_INPUT, longer)
    return "triple shares four blocks from IV; padding overlap continues by one block"


def check_related():
    t2 = bytes([MASK_INPUT[0] ^ 1]) + MASK_INPUT[1:]
    x, y = (out_blocks(t, b"") for t in (MASK_INPUT, t2))
    assert x[0] == y[0] and x[1] != y[1] and x[1][32:] == y[1][32:]
    hx, hy = trace(IV, x), trace(IV, y)
    assert hx[:2] == hy[:2] and hx[2] != hy[2]
    # Four-bit TOTAL state. At one fresh input to each distinct ideal key,
    # enumerate all possible ordered permutation responses, with feedforward.
    size, state = 16, 7
    differences = Counter(
        ((u + state) % size) ^ ((v + state) % size)
        for u in range(size) for v in range(size)
    )
    assert differences == {delta: size for delta in range(size)}
    parent = toy_step(0, T)
    children = [toy_step(parent, toy_mask(i) + P) for i in range(size)]
    pairs = sum(children[i] == children[j] for i in range(size) for j in range(i))
    assert 0 < pairs < size * (size - 1) // 2
    return (f"all 16 ideal XOR differences occur 16 times; "
            f"{pairs}/120 distinct projected mask pairs share a child")


def check_cross():
    a = bytes(32)
    aux_block = a + padding(32)
    aux = trace(IV, (T_PRIME, aux_block))
    seq = out_blocks(a, b"", public_half=aux_block[32:])
    main = trace(IV, seq)
    assert T != T_PRIME and seq[1] == aux_block
    assert set(main) & set(aux) == {IV}
    # Distinct fresh prefix keys give independent parents. At different
    # parents a common fresh key returns two distinct raw permutation values.
    equal_parents = sum(s == t for s in range(16) for t in range(16))
    assert equal_parents == 16
    for s in range(16):
        for t in range(16):
            if s != t:
                hits = sum((s + u) % 16 == (t + v) % 16
                           for u in range(16) for v in range(16) if u != v)
                assert hits == 16
    main_paths = [trace(0, out_blocks(toy_mask(i), b"", aux_block[32:]), toy_step)
                  for i in range(16)]
    aux_paths = [trace(0, (T_PRIME, toy_mask(i) + padding(32)), toy_step)
                 for i in range(16)]
    shared = sum(bool(set(x[1:]) & set(y[1:])) for x in main_paths for y in aux_paths)
    assert 0 < shared < 256
    return (f"reference fixture shares only IV; toy ideal equal parents 16/256; "
            f"{shared}/256 projected path pairs intersect after IV")


def check_iteration():
    m = b"abc"
    state = output(MASK_INPUT, m)
    sequence = ()
    for w in (b"", b"", b"payload", bytes(64)):
        next_blocks = tail(m, w)
        sequence += next_blocks
        state = trace(state, next_blocks)[-1]
        m = extend(m, w)
        assert output(MASK_INPUT, m) == state
    assert trace(output(MASK_INPUT, b"abc"), sequence)[-1] == state
    return f"four nested continuations, {len(sequence)} suffix blocks"


def check_collision():
    # Test the suffix implication at full width starting at a common state.
    t2 = MASK_INPUT[::-1]
    parent = trace(IV, out_blocks(MASK_INPUT, b"")[:2])[-1]
    for m in (b"", b"abc", bytes(65)):
        suffix = out_blocks(t2, m)[2:]
        assert suffix == out_blocks(MASK_INPUT, m)[2:]
        assert trace(parent, suffix)[-1] == output(MASK_INPUT, m)
    # Verify the entire implication using genuine collisions of the toy map.
    top = toy_step(0, T)
    children = [toy_step(top, toy_mask(i) + P) for i in range(16)]
    witnesses = [(i, j) for i in range(16) for j in range(i) if children[i] == children[j]]
    assert witnesses
    for m in (b"", b"abc", bytes(65)):
        histories = [trace(0, out_blocks(toy_mask(i), m), toy_step) for i in range(16)]
        assert all(histories[i][2:] == histories[j][2:] for i, j in witnesses)
    return f"three reference suffixes; all {len(witnesses)} projected witness pairs propagate"


def check_algebra():
    n = 17
    for a in range(n):
        for b in range(n):
            for slope in range(n):
                for intercept in range(n):
                    roots = [x for x in range(n) if (a * x + b - slope * x - intercept) % n == 0]
                    expected = 1 if a != slope else n * (b == intercept)
                    assert len(roots) == expected
    # The identity has maximal bit correlation and a certain differential,
    # yet every field element solves f(x) = x.
    assert all(((x + 1) % n - x) % n == 1 for x in range(n))
    s = IV
    for r in (1, 3):
        y = step(s, bytes(64), r)
        if r == 1:
            assert y[1] == (s[1] + s[0]) & arx.MASK
        assert y[3] == (s[3] + s[3 - r]) & arx.MASK
        assert y[7] == (s[7] + s[7 - r]) & arx.MASK
    return "all 83521 affine/line combinations over 17 elements; round-shift fixtures"


@dataclass(frozen=True)
class Relation:
    name: str
    condition: str
    conclusion: str
    check: Callable[[], str]


CATALOGUE = (
    Relation("R1", "same t, old glue embedded", "continue from the old output", check_extension),
    Relation("R2", "common padded block prefix", "equal states through its end", check_prefix),
    Relation("R3", "distinct t at a common parent", "no forced difference at child", check_related),
    Relation("R4", "distinct initial blocks", "only IV is a forced common prefix state", check_cross),
    Relation("R5", "iterated R1", "suffix functions compose in order", check_iteration),
    Relation("E", "equal block-1 children", "every common message suffix agrees", check_collision),
    Relation("scalar", "nonzero first coefficient", "candidates are line intersections", check_algebra),
)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled.")
    for relation in CATALOGUE:
        print(f"{relation.name}: {relation.check()}")
