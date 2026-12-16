"""CNF for the requested *local, independent XOR differential* model.

This is not a two-copy value encoding and its optimum is not -log2(P_R).
Words are little-endian lists of signed SAT literals; literal 1 is true.
"""
from itertools import product
from pysat.solvers import Solver
from lmrule import lm_weight


class CNF:
    def __init__(self):
        self.nv = 1
        self.clauses = [[1]]
        self.cache = {}

    def var(self):
        self.nv += 1
        return self.nv

    def word(self, n=32):
        return [self.var() for _ in range(n)]

    def constant(self, x, n=32):
        return [1 if x >> i & 1 else -1 for i in range(n)]

    def add(self, *lits):
        s = set(lits)
        if 1 in s or any(-v in s for v in s):
            return
        self.clauses.append(sorted(s - {-1}))

    def fix(self, word, x):
        for i, v in enumerate(word):
            self.add(v if x >> i & 1 else -v)

    def gate(self, op, a, b):
        if op == 'xor':
            if a == b: return -1
            if a == -b: return 1
            if abs(a) == 1: return b if a == -1 else -b
            if abs(b) == 1: return a if b == -1 else -a
        elif op == 'and':
            if a == b: return a
            if a == -b or -1 in (a, b): return -1
            if a == 1: return b
            if b == 1: return a
        key = (op, *sorted((a, b)))
        if key in self.cache: return self.cache[key]
        v = self.var()
        self.cache[key] = v
        if op == 'xor':
            for aa, bb, vv in product((0, 1), repeat=3):
                if vv != aa ^ bb:
                    self.add(*[(-lit if val else lit) for lit, val in zip((a,b,v), (aa,bb,vv))])
        else:
            self.add(-v, a); self.add(-v, b); self.add(v, -a, -b)
        return v

    def xor(self, *xs):
        r = -1
        for x in xs: r = self.gate('xor', r, x)
        return r

    def AND(self, a, b): return self.gate('and', a, b)
    def OR(self, a, b): return -self.AND(-a, -b)

    def equal(self, a, b):
        self.add(-a, b); self.add(a, -b)


class DifferenceModel(CNF):
    def __init__(self, R, b=0, layout='V1', control=None, n=32):
        super().__init__()
        assert n == 32 and 0 <= R <= 16
        self.R, self.b, self.layout, self.control = R, b, layout, control
        self.alpha = 0 if control == 'zero_input' else 1 << b
        self.weights, self.additions, self.nonlinear = [], [], []
        self.dw = [self.word() for _ in range(16)]
        for t in range(8, 16):
            if layout == 'V1' or t not in (8, 15): self.fix(self.dw[t], 0)
        if layout == 'V2':
            # Short payload L=32; long payload L in {33,34,35}.
            # Both have zero words 9..14. Payload bytes are existential.
            choices = [self.var() for _ in range(3)]
            self.add(*choices)
            for i in range(3):
                for j in range(i): self.add(-choices[i], -choices[j])
            for k, sel in enumerate(choices, 1):
                length_xor = ((128 + 32) * 8) ^ ((128 + 32 + k) * 8)
                for bit, lit in enumerate(self.dw[15]):
                    self.add(-sel, lit if length_xor >> bit & 1 else -lit)
                # XOR of short word 0x80000000 and long payload/pad word.
                lowmask = (1 << (32 - 8*k)) - 1
                fixed = 0x80000000 ^ (0x80 << (24 - 8*k))
                for bit, lit in enumerate(self.dw[8]):
                    if lowmask >> bit & 1:
                        self.add(-sel, lit if fixed >> bit & 1 else -lit)
        if control in ('same_block', 'last_word'):
            for t in range(16):
                if control == 'same_block' or t != 7: self.fix(self.dw[t], 0)
        # No artificial nonzero-word clause: it would invalidate the same-block control.
        a0 = self.constant(self.alpha)
        z = self.constant(0)
        self.states = [[a0, z, z, z, a0, z, z, z]]
        self.round_costs = []
        for r in range(R):
            start = len(self.weights)
            a, bb, c, d, e, f, g, h = self.states[-1]
            s1 = self.sigma(e, (6,11,25))
            ch = self.ch(e, f, g)
            t1 = self.addition(h, s1, f'{r}:h+S1')
            t1 = self.addition(t1, ch, f'{r}:+Ch')
            t1 = self.addition(t1, z, f'{r}:+K')
            t1 = self.addition(t1, self.dw[r], f'{r}:+w')
            s0 = self.sigma(a, (2,13,22))
            maj = self.maj(a, bb, c)
            t2 = self.addition(s0, maj, f'{r}:S0+Maj')
            na = self.addition(t1, t2, f'{r}:a')
            ne = self.addition(d, t1, f'{r}:e')
            self.states.append([na, a, bb, c, ne, e, f, g])
            self.round_costs.append((start, len(self.weights)))
        self.feed_start = len(self.weights)
        for j, word in enumerate(self.states[-1]):
            if j in (0, 4):
                self.addition(word, a0, f'feed:{j}', z)
            else:
                # lm_weight(x,0,0) is valid iff x==0, then weight zero.
                self.addition(word, z, f'feed:{j}', z)

    def sigma(self, w, shifts):
        return [self.xor(*(w[(i+s) % 32] for s in shifts)) for i in range(32)]

    def addition(self, a, b, name='', g=None):
        if g is None: g = self.word(len(a))
        ds = [self.xor(x,y,z) for x,y,z in zip(a,b,g)]
        self.add(-ds[0])
        costs = []
        for i in range(len(a)-1):
            x, y, d, dn = a[i], b[i], ds[i], ds[i+1]
            # When x=y=d, the next carry difference must equal x.
            self.add(x,y,d,-dn)
            self.add(-x,-y,-d,dn)
            cost = self.OR(self.xor(x,y), self.xor(x,d))
            costs.append(cost)
        self.weights.extend(costs)
        self.additions.append((name, a, b, g, costs))
        return g

    def ch(self, e, f, g):
        out = []
        for de, df, dg in zip(e,f,g):
            q, ev = self.var(), self.var()  # q=f xor g; ev=e
            df_dg = self.xor(df,dg)
            out.append(self.xor(dg, self.AND(de,q), self.AND(df_dg,ev), self.AND(de,df_dg)))
            cost = self.OR(de,df_dg)
            self.weights.append(cost)
            self.nonlinear.append(('ch', (de,df,dg), out[-1], cost))
        return out

    def maj(self, a, b, c):
        out = []
        for da, db, dc in zip(a,b,c):
            u, v = self.var(), self.var()  # u=a xor c; v=b xor c
            ac, bc = self.xor(da,dc), self.xor(db,dc)
            out.append(self.xor(self.AND(ac,v), self.AND(bc,u), self.AND(da,db), self.AND(da,dc), self.AND(db,dc)))
            cost = self.OR(ac,bc)
            self.weights.append(cost)
            self.nonlinear.append(('maj', (da,db,dc), out[-1], cost))
        return out

    def witness(self, model):
        positive = {v for v in model if v > 0}
        def bit(v): return (v in positive) if v > 0 else (-v not in positive)
        def word(w): return sum(int(bit(v)) << i for i,v in enumerate(w))
        total = sum(bit(v) for v in self.weights)
        records = []
        for name, a, b, g, costs in self.additions:
            av, bv, gv = map(word, (a,b,g))
            expected = lm_weight(av,bv,gv,len(a))
            actual = sum(bit(v) for v in costs)
            assert expected is not None and expected == actual, (name,av,bv,gv,expected,actual)
            records.append(dict(name=name, a=f'{av:08x}', b=f'{bv:08x}', g=f'{gv:08x}', weight=actual))
        for kind, args, output, cost in self.nonlinear:
            a,b,c = map(bit,args)
            active = (a or (b != c)) if kind == 'ch' else not (a == b == c)
            assert bit(cost) == active
            if not active: assert bit(output) == (c if kind == 'ch' else a)
        return dict(weight=total, delta_w=[f'{word(w):08x}' for w in self.dw],
                    active_state_bits=[sum(word(w).bit_count() for w in state) for state in self.states],
                    states=[[f'{word(w):08x}' for w in state] for state in self.states],
                    round_weights=[sum(bit(v) for v in self.weights[s:e]) for s,e in self.round_costs],
                    feed_weight=sum(bit(v) for v in self.weights[self.feed_start:]), additions=records)


def check_local():
    """Exhaustive CNF/oracle agreement at widths 1..4; truth-table checks for Ch/Maj."""
    for n in range(1,5):
        m = DifferenceModel.__new__(DifferenceModel)
        CNF.__init__(m)
        m.weights, m.additions = [], []
        a,b,g = m.word(n),m.word(n),m.word(n)
        m.addition(a,b,'test',g)
        with Solver(name='cadical195', bootstrap_with=m.clauses) as s:
            for av,bv,gv in product(range(1<<n),repeat=3):
                assumptions = [v if x >> i & 1 else -v for w,x in ((a,av),(b,bv),(g,gv)) for i,v in enumerate(w)]
                sat = s.solve(assumptions=assumptions)
                weight = lm_weight(av,bv,gv,n)
                assert sat == (weight is not None), (n,av,bv,gv)
                if sat:
                    vals = set(s.get_model())
                    assert sum(v in vals for v in m.weights) == weight
    for kind in ('ch','maj'):
        m = DifferenceModel.__new__(DifferenceModel)
        CNF.__init__(m)
        m.weights, m.nonlinear = [], []
        args = [m.var() for _ in range(3)]
        fresh = m.nv+1
        output = getattr(m,kind)(*[[v] for v in args])[0]
        solver = Solver(name='cadical195', bootstrap_with=m.clauses)
        for diffs in product((0,1),repeat=3):
            def f(a,b,c): return ((a & b) ^ ((1^a) & c)) if kind == 'ch' else ((a&b)^(a&c)^(b&c))
            counts = [0,0]
            for vals in product((0,1),repeat=3):
                diff = f(*vals) ^ f(*(x^d for x,d in zip(vals,diffs)))
                counts[diff] += 1
                if kind=='ch': value_bits=(vals[1]^vals[2], vals[0])
                else: value_bits=(vals[0]^vals[2], vals[1]^vals[2])
                assumptions=[lit if val else -lit for lit,val in zip(args,diffs)]
                assumptions += [fresh+i if val else -(fresh+i) for i,val in enumerate(value_bits)]
                assumptions.append(output if diff else -output)
                assert solver.solve(assumptions=assumptions)
                assert not solver.solve(assumptions=assumptions[:-1]+[-assumptions[-1]])
            active = (diffs[0] or (diffs[1] != diffs[2])) if kind == 'ch' else len(set(diffs)) > 1
            assert sorted(counts) == ([4,4] if active else [0,8])
        solver.delete()
    return 'CNF local checks passed'


def audit_record(rec):
    """Reconstruct and check a stored difference witness against the whole CNF."""
    w=rec.get('witness')
    if not w: return None
    m=DifferenceModel(rec['R'],rec['b'],rec['layout'],rec.get('control'))
    for word,value in zip(m.dw,w['delta_w']): m.fix(word,int(value,16))
    for state,values in zip(m.states,w['states']):
        for word,value in zip(state,values): m.fix(word,int(value,16))
    assert len(m.additions)==len(w['additions'])
    for (name,a,b,g,costs),record in zip(m.additions,w['additions']):
        assert name==record['name']
        for word,field in ((a,'a'),(b,'b'),(g,'g')): m.fix(word,int(record[field],16))
    with Solver(name='cadical195',bootstrap_with=m.clauses) as solver:
        assert solver.solve(), (rec['R'],rec['b'],rec['layout'],rec.get('control'))
        checked=m.witness(solver.get_model())
    assert checked==w
    return w['weight']


if __name__ == '__main__':
    print(check_local())
