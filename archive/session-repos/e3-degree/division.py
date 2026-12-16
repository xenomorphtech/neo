"""Certified degree envelopes and Boolean division trails for arx.F."""

from dataclasses import dataclass
from functools import lru_cache
from itertools import combinations
from time import monotonic

import arx


def bit_positions(mask):
    while mask:
        low = mask & -mask
        yield low.bit_length() - 1
        mask ^= low


class ScalarWords:
    """Integer or NumPy word operations at the chosen width."""

    def __init__(self, width):
        self.width = width
        self.mask = (1 << width) - 1

    def constant(self, value):
        return value & self.mask

    def add(self, a, b):
        return (a + b) & self.mask

    def rotr(self, a, n):
        n %= self.width
        return ((a >> n) | (a << (self.width - n))) & self.mask

    def shr(self, a, n):
        return a >> n

    @staticmethod
    def xor(*words):
        x, y, z = words
        return x ^ y ^ z

    @staticmethod
    def ch(a, b, c):
        return c ^ (a & (b ^ c))

    @staticmethod
    def maj(a, b, c):
        return (a & b) ^ (a & c) ^ (b & c)


def arx_map(ops, inputs, rounds):
    """The two compressions of arx.F, with constants truncated to the width."""
    if not 1 <= rounds <= len(arx.K) or len(inputs) != 8:
        raise ValueError('expected eight input words and 1 through 64 rounds')

    def total(a, *rest):
        for b in rest:
            a = ops.add(a, b)
        return a

    def rotations(a, i, j, k):
        return ops.xor(ops.rotr(a, i), ops.rotr(a, j), ops.rotr(a, k))

    def compress(state, block):
        w = list(block)
        for t in range(16, rounds):
            a, b = w[t - 15], w[t - 2]
            s0 = ops.xor(ops.rotr(a, 7), ops.rotr(a, 18), ops.shr(a, 3))
            s1 = ops.xor(ops.rotr(b, 17), ops.rotr(b, 19), ops.shr(b, 10))
            w.append(total(w[t - 16], s0, w[t - 7], s1))
        a, b, c, d, e, f, g, h = state
        for t in range(rounds):
            t1 = total(h, rotations(e, 6, 11, 25), ops.ch(e, f, g),
                       ops.constant(arx.K[t]), w[t])
            t2 = total(rotations(a, 2, 13, 22), ops.maj(a, b, c))
            a, b, c, d, e, f, g, h = (total(t1, t2), a, b, c,
                                       total(d, t1), e, f, g)
        return tuple(map(ops.add, (a, b, c, d, e, f, g, h), state))

    s = tuple(map(ops.constant, arx.S1))
    first = compress(s, tuple(inputs) + tuple(map(ops.constant, arx.C)))
    return compress(first, tuple(map(ops.constant, arx.PAD)))


@dataclass(frozen=True, slots=True)
class WordDegree:
    """Degree envelope for a word's coordinates and union of input words."""

    bits: tuple
    support: int
    value: int | None = None

    @property
    def degree(self):
        return max(self.bits)


class CoarseWords:
    """Forget bit positions between operations; retain output profiles."""

    def __init__(self, width):
        self.scalar = ScalarWords(width)
        self.width = width
        self.inputs = tuple(self.make((1,) * width, 1 << i) for i in range(8))

    def make(self, bits, support):
        cap = self.width * support.bit_count()
        return WordDegree(tuple(min(cap, b) for b in bits), support)

    def constant(self, value):
        return WordDegree((0,) * self.width, 0, self.scalar.constant(value))

    def rotr(self, a, n):
        if a.value is not None:
            return self.constant(self.scalar.rotr(a.value, n))
        return self.make((a.degree,) * self.width, a.support)

    def shr(self, a, n):
        if a.value is not None:
            return self.constant(self.scalar.shr(a.value, n))
        if n >= self.width:
            return self.constant(0)
        return self.make((a.degree,) * (self.width - n) + (0,) * n, a.support)

    def xor(self, a, b, c):
        if all(x.value is not None for x in (a, b, c)):
            return self.constant(self.scalar.xor(a.value, b.value, c.value))
        return self.make((max(a.degree, b.degree, c.degree),) * self.width,
                         a.support | b.support | c.support)

    def gate(self, a, b, c, scalar, pairs):
        words = a, b, c
        if all(x.value is not None for x in words):
            return self.constant(scalar(a.value, b.value, c.value))
        degree = max(x.degree + y.degree for x, y in pairs)
        return self.make((degree,) * self.width, a.support | b.support | c.support)

    def ch(self, a, b, c):
        return self.gate(a, b, c, self.scalar.ch, ((a, b), (a, c)))

    def maj(self, a, b, c):
        return self.gate(a, b, c, self.scalar.maj, ((a, b), (a, c), (b, c)))

    def add(self, a, b):
        if a.value is not None and b.value is not None:
            return self.constant(self.scalar.add(a.value, b.value))
        if a.value == 0:
            return b
        if b.value == 0:
            return a
        carry = None  # zero carry, represented as an empty ANF
        bits = []
        for j in range(self.width):
            x = a.degree if a.value is None else (0 if a.value >> j & 1 else None)
            y = b.degree if b.value is None else (0 if b.value >> j & 1 else None)
            bits.append(max(d for d in (0, x, y, carry) if d is not None))
            carry = max((i + k for i, k in combinations((x, y, carry), 2)
                         if i is not None and k is not None), default=None)
        return self.make(bits, a.support | b.support)


class BitCircuit:
    """A hash-consed circuit with each nonlinear gate stored as a local ANF."""

    def __init__(self, input_count, group_size):
        self.input_count = input_count
        self.first_gate = input_count + 2
        self.groups = (input_count + group_size - 1) // group_size
        self.terms = [(), ((),)] + [None] * input_count
        self.support = [0, 0] + [1 << i for i in range(input_count)]
        self.bounds = [0, 0] + [1] * input_count
        zero = (0,) * self.groups
        self.profiles = [zero, zero] + [
            tuple(int(i // group_size == j) for j in range(self.groups))
            for i in range(input_count)
        ]
        self.group_masks = [((1 << group_size) - 1) << (j * group_size)
                            for j in range(self.groups)]
        self.interned = {}

    def gate(self, *terms):
        normalized = set()
        for term in terms:
            if 0 in term:
                continue
            term = tuple(sorted(set(term) - {1}))
            normalized.symmetric_difference_update((term,))
        if not normalized:
            return 0
        if len(normalized) == 1:
            term, = normalized
            if len(term) < 2:
                return term[0] if term else 1
        terms = tuple(sorted(normalized))
        if terms in self.interned:
            return self.interned[terms]
        mask = 0
        bound = 0
        profile = [0] * self.groups
        for term in terms:
            term_mask = 0
            for wire in term:
                term_mask |= self.support[wire]
            mask |= term_mask
            bound = max(bound, min(term_mask.bit_count(), sum(self.bounds[w] for w in term)))
            for j, group in enumerate(self.group_masks):
                bound_j = min((term_mask & group).bit_count(),
                              sum(self.profiles[w][j] for w in term))
                profile[j] = max(profile[j], bound_j)
        wire = len(self.terms)
        self.terms.append(terms)
        self.support.append(mask)
        self.bounds.append(min(bound, sum(profile)))
        self.profiles.append(tuple(profile))
        self.interned[terms] = wire
        return wire

    def xor(self, *wires):
        return self.gate(*((wire,) for wire in wires))

    def ch(self, a, b, c):
        return self.gate((c,), (a, b), (a, c))

    def maj(self, a, b, c):
        return self.gate((a, b), (a, c), (b, c))

    def evaluate(self, inputs, outputs):
        values = [0, 1] + list(inputs)
        for terms in self.terms[self.first_gate:]:
            value = 0
            for term in terms:
                product = 1
                for wire in term:
                    product &= values[wire]
                value ^= product
            values.append(value)
        return tuple(values[w] for w in outputs)

    def predict(self, outputs):
        """Enumerate trail input masks. For small circuit validation only."""

        @lru_cache(maxsize=None)
        def expand(selected):
            if not selected:
                return frozenset((0,))
            wire = selected.bit_length() - 1
            if wire == 0:
                return frozenset()
            if wire < self.first_gate:
                return frozenset((selected >> 2,)) if not selected & 1 else frozenset()
            rest = selected ^ (1 << wire)
            masks = set()
            for term in self.terms[wire]:
                choice = rest
                for child in term:
                    choice |= 1 << child
                masks.update(expand(choice))
            return frozenset(masks)

        return expand(sum(1 << w for w in set(outputs)))


class BitWords:
    def __init__(self, width):
        self.width = width
        self.circuit = BitCircuit(8 * width, width)
        self.inputs = tuple(tuple(range(2 + i * width, 2 + (i + 1) * width)) for i in range(8))

    def constant(self, value):
        return tuple(value >> j & 1 for j in range(self.width))

    def rotr(self, a, n):
        n %= self.width
        return a[n:] + a[:n]

    def shr(self, a, n):
        n = min(n, self.width)
        return a[n:] + (0,) * n

    def xor(self, *words):
        return tuple(map(self.circuit.xor, *words))

    def ch(self, a, b, c):
        return tuple(map(self.circuit.ch, a, b, c))

    def maj(self, a, b, c):
        return tuple(map(self.circuit.maj, a, b, c))

    def add(self, a, b):
        return self.add_with_carries(a, b)[0]

    def add_with_carries(self, a, b):
        carry = 0
        out = []
        carries = []
        for x, y in zip(a, b):
            out.append(self.circuit.xor(x, y, carry))
            carry = self.circuit.maj(x, y, carry)
            carries.append(carry)
        return tuple(out), tuple(carries)


def flatten(words):
    return tuple(bit for word in words for bit in word)


class TrailSAT:
    """SAT over one output product at a time and the exact trail leaf mask."""

    def __init__(self, circuit, outputs, count=True):
        from pysat.card import CardEnc, EncType, ITotalizer

        self.outputs = outputs
        self.circuit = circuit
        self.clauses = []
        self.incoming = {}
        live = set(outputs) - {0, 1}
        agenda = list(live)
        while agenda:
            wire = agenda.pop()
            if wire < circuit.first_gate:
                continue
            for term in circuit.terms[wire]:
                for child in term:
                    if child not in live:
                        agenda.append(child)
                        live.add(child)

        top = len(circuit.terms) - 1
        self.roots = tuple(range(top + 1, top + 1 + len(outputs)))
        top += len(outputs)
        for selector, wire in zip(self.roots, outputs):
            if wire == 0:
                self.clauses.append([-selector])
            elif wire != 1:
                self.connect(selector, wire)
        self.clauses.append(list(self.roots))
        if len(self.roots) > 1:
            amo = CardEnc.atmost(self.roots, 1, top_id=top, encoding=EncType.seqcounter)
            self.clauses.extend(amo.clauses)
            top = amo.nv

        for wire in sorted(live, reverse=True):
            self.clauses.append([-wire, *self.incoming[wire]])
            if wire < circuit.first_gate:
                continue
            terms = circuit.terms[wire]
            if len(terms) == 1:
                choices = [wire]
            else:
                choices = list(range(top + 1, top + 1 + len(terms)))
                top += len(terms)
                self.clauses.append([-wire, *choices])
                self.clauses.extend([-choice, wire] for choice in choices)
                self.clauses.extend([-a, -b] for a, b in combinations(choices, 2))
            for choice, term in zip(choices, terms):
                for child in term:
                    self.connect(choice, child)

        self.leaves = sorted(wire for wire in live if wire < circuit.first_gate)
        if count and self.leaves:
            with ITotalizer(lits=[-w for w in self.leaves], top_id=top,
                            ubound=len(self.leaves) - 1) as totalizer:
                self.clauses.extend(totalizer.cnf.clauses)
                self.cardinality = tuple(-var for var in totalizer.rhs)
        else:
            self.cardinality = ()

    def connect(self, parent, child):
        self.clauses.append([-parent, child])
        self.incoming.setdefault(child, []).append(parent)

    def degree_assumptions(self, coordinate, minimum):
        if not 0 <= minimum <= len(self.leaves):
            raise ValueError('threshold outside the live input range')
        assumptions = [self.roots[coordinate]]
        if minimum:
            assumptions.append(self.cardinality[len(self.leaves) - minimum])
        return assumptions


def trail_bounds(circuit, outputs, conflicts=4_000, seconds=None):
    """Bound trail maxima, keeping the prior upper bound on any timeout.

    A positive lower endpoint records a trail size only. No ANF coefficient
    is inferred from SAT, because distinct trails may cancel over GF(2).
    """
    from pysat.solvers import Solver

    deadline = monotonic() + seconds if seconds else float('inf')
    model = TrailSAT(circuit, outputs)
    records = []
    with Solver(name='cadical195', bootstrap_with=model.clauses) as solver:
        for coordinate, wire in enumerate(outputs):
            initial = upper = circuit.bounds[wire]
            lower = 0
            unsat = 0
            unknown = False
            target = upper
            while upper > lower and monotonic() < deadline:
                solver.conf_budget(conflicts)
                result = solver.solve_limited(assumptions=model.degree_assumptions(coordinate, target))
                if result is None:
                    unknown = True
                    break
                if result:
                    selected = {lit for lit in solver.get_model() if lit > 0}
                    lower = sum(leaf in selected for leaf in model.leaves)
                    if not target <= lower <= upper:
                        raise AssertionError('SAT witness violates the trail envelope')
                else:
                    upper = target - 1
                    unsat += 1
                target = (lower + upper + 1) // 2
            records.append(dict(envelope=initial, bound=upper, trail=lower,
                                unsat=unsat, unknown=unknown or upper > lower))
    return records


def parity_cap(width, rounds, bit):
    """For 8..16 rounds, two permutation coordinate LSBs are XORed."""
    return 8 * width - int(8 <= rounds <= 16 and bit == 0)
