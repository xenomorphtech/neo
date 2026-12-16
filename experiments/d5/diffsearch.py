"""D5.2 — SAT-based differential search on the exact nonce-hash layout (replaces z3 bit-blasting).

Encoding (experiments/d5/diffsearch.py::CNF):
  * every 32-bit word is a list of 32 literals (LSB first); constants fold away at build time;
  * Ch, Maj, XOR2/XOR3 are Tseitin gates;  modular additions are ripple-carry chains with the
    carries as explicit variables (z3's bit-blaster hides them inside its own adder network);
  * two copies of the function share the 256 key variables, the second with input bit i negated;
  * the output XOR difference d_b = o_b ⊕ o'_b (256 literals) is bounded with an *incremental
    totaliser* (pysat ITotalizer): one solver instance, the bound k is an assumption, so the
    bracket search for w_min(R, i) = min_t wt(F(t ⊕ e_i) ⊕ F(t)) reuses all learnt clauses;
  * optional redundant difference variables for every internal (a, e) register pair.

Modes
  minweight    : certified lower bounds  w_min(R, i) > k  (UNSAT)  and witnesses (SAT);
  trail        : sparsest conforming XOR characteristic — minimise the total number of active
                 bits in all (a_r, e_r) registers of both compressions plus the output, then
                 estimate the probability of the found characteristic by sampling;
  census       : empirical trail census (most frequent internal XOR trail over N samples).

Solvers: CaDiCaL 1.9.5 (default), Kissat 4 (no assumptions -> one-shot queries), Glucose 4.2.
Results: experiments/results/d5_diffsearch.json
"""
from __future__ import annotations

import json
import os
import sys
import threading
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common as C  # noqa: E402
from common import MASK, STD, F_words, F_np, random_T  # noqa: E402

from pysat.solvers import Solver  # noqa: E402
from pysat.card import ITotalizer, CardEnc, EncType  # noqa: E402

RESULTS = C.RESULTS
TRUE = 1
FALSE = -1


class CNF:
    def __init__(self):
        self.nv = 1
        self.clauses = [[TRUE]]
        self.n_gates = 0

    def new(self):
        self.nv += 1
        return self.nv

    # ---- gates with constant folding -------------------------------------------------------
    def xor2(self, a, b):
        if a == TRUE:
            return -b
        if a == FALSE:
            return b
        if b == TRUE:
            return -a
        if b == FALSE:
            return a
        if a == b:
            return FALSE
        if a == -b:
            return TRUE
        z = self.new()
        self.clauses += [[-a, -b, -z], [a, b, -z], [a, -b, z], [-a, b, z]]
        self.n_gates += 1
        return z

    def xor3(self, a, b, c):
        lits = [a, b, c]
        consts = [l for l in lits if abs(l) == TRUE]
        vs = [l for l in lits if abs(l) != TRUE]
        parity = sum(1 for l in consts if l == TRUE) % 2
        if len(vs) < 3:
            r = FALSE if parity == 0 else TRUE
            for v in vs:
                r = self.xor2(r, v)
            return r
        a, b, c = vs
        z = self.new()
        # z = a ^ b ^ c
        for sa in (1, -1):
            for sb in (1, -1):
                for sc in (1, -1):
                    # for the assignment making literals va, vb, vc true, z must equal a^b^c
                    va, vb, vc = sa * a, sb * b, sc * c
                    x = ((sa > 0) + (sb > 0) + (sc > 0)) % 2
                    self.clauses.append([-va, -vb, -vc, z if x else -z])
        self.n_gates += 1
        if parity:
            return -z
        return z

    def and2(self, a, b):
        if a == FALSE or b == FALSE:
            return FALSE
        if a == TRUE:
            return b
        if b == TRUE:
            return a
        if a == b:
            return a
        if a == -b:
            return FALSE
        z = self.new()
        self.clauses += [[-z, a], [-z, b], [z, -a, -b]]
        return z

    def or2(self, a, b):
        return -self.and2(-a, -b)

    def maj3(self, a, b, c):
        lits = [a, b, c]
        if TRUE in lits or FALSE in lits:
            # maj(1, b, c) = b | c ; maj(0, b, c) = b & c
            if TRUE in lits:
                lits.remove(TRUE)
                return self.or2(lits[0], lits[1])
            lits.remove(FALSE)
            return self.and2(lits[0], lits[1])
        if a == b or a == c:
            return a
        if b == c:
            return b
        if a == -b:
            return c
        if a == -c:
            return b
        if b == -c:
            return a
        z = self.new()
        self.clauses += [[-a, -b, z], [-a, -c, z], [-b, -c, z], [a, b, -z], [a, c, -z], [b, c, -z]]
        self.n_gates += 1
        return z

    def ite(self, s, a, b):
        """s ? a : b  (Ch(e, f, g) = e ? f : g)."""
        if s == TRUE:
            return a
        if s == FALSE:
            return b
        if a == b:
            return a
        if a == TRUE and b == FALSE:
            return s
        if a == FALSE and b == TRUE:
            return -s
        if a == TRUE:
            return self.or2(s, b)
        if a == FALSE:
            return self.and2(-s, b)
        if b == TRUE:
            return self.or2(-s, a)
        if b == FALSE:
            return self.and2(s, a)
        z = self.new()
        self.clauses += [[-s, -a, z], [-s, a, -z], [s, -b, z], [s, b, -z], [-a, -b, z], [a, b, -z]]
        self.n_gates += 1
        return z

    # ---- words -----------------------------------------------------------------------------
    def const_word(self, v: int):
        return [TRUE if (v >> k) & 1 else FALSE for k in range(32)]

    def fresh_word(self, name=None):
        return [self.new() for _ in range(32)]

    @staticmethod
    def rotr(w, n):
        return [w[(k + n) % 32] for k in range(32)]

    @staticmethod
    def shr(w, n):
        return [w[k + n] if k + n < 32 else FALSE for k in range(32)]

    def xor_words(self, *ws):
        out = []
        for k in range(32):
            acc = ws[0][k]
            for w in ws[1:]:
                acc = self.xor2(acc, w[k])
            out.append(acc)
        return out

    def add_words(self, x, y):
        """Ripple-carry adder with explicit carry literals."""
        out = []
        c = FALSE
        for k in range(32):
            out.append(self.xor3(x[k], y[k], c))
            if k < 31:
                c = self.maj3(x[k], y[k], c)
        return out

    def add_many(self, ws):
        acc = ws[0]
        for w in ws[1:]:
            acc = self.add_words(acc, w)
        return acc

    def ch(self, e, f, g):
        return [self.ite(e[k], f[k], g[k]) for k in range(32)]

    def maj(self, a, b, c):
        return [self.maj3(a[k], b[k], c[k]) for k in range(32)]

    # ---- SHA-256 compression ---------------------------------------------------------------
    def expand(self, w, V):
        w = list(w)
        for t in range(16, 64):
            if V.no_expansion:
                w.append(w[t % 16])
                continue
            x, z = w[t - 15], w[t - 2]
            s0 = self.xor_words(self.rotr(x, V.sigma0_rots[0]), self.rotr(x, V.sigma0_rots[1]), self.shr(x, 3))
            s1 = self.xor_words(self.rotr(z, V.sigma1_rots[0]), self.rotr(z, V.sigma1_rots[1]), self.shr(z, 10))
            w.append(self.add_many([w[t - 16], s0, w[t - 7], s1]))
        return w

    def compress(self, state, w16, V, trace=None):
        R = V.rounds
        w = self.expand(w16, V) if R > 16 else list(w16)
        a, b, c, d, e, f, g, h = state
        for t in range(R):
            S1 = self.xor_words(self.rotr(e, 6), self.rotr(e, 11), self.rotr(e, 25))
            S0 = self.xor_words(self.rotr(a, 2), self.rotr(a, 13), self.rotr(a, 22))
            if V.lin_chmaj:
                chw, mjw = self.xor_words(e, f, g), self.xor_words(a, b, c)
            else:
                chw, mjw = self.ch(e, f, g), self.maj(a, b, c)
            t1 = self.add_many([h, S1, chw, self.const_word(C.K[t]), w[t]])
            t2 = self.add_words(S0, mjw)
            h, g, f, e, d, c, b, a = g, f, e, self.add_words(d, t1), c, b, a, self.add_words(t1, t2)
            if trace is not None:
                trace.append((a, e))
        return [self.add_words(x, y) for x, y in zip((a, b, c, d, e, f, g, h), state)]

    def F(self, t_words, V, trace=None):
        S1 = [self.const_word(v) for v in C.S1_of(V)]
        S2 = self.compress(S1, list(t_words) + [self.const_word(v) for v in C.P_WORDS], V, trace)
        return self.compress(S2, [self.const_word(v) for v in C.PAD_WORDS], V, trace)


def eval_cnf_check(V, trials=3, seed=0):
    """Encoding check: fix t by unit clauses, solve, compare the output literals with F_words."""
    rng = np.random.default_rng(seed)
    for _ in range(trials):
        cnf = CNF()
        tw = [cnf.fresh_word() for _ in range(8)]
        out = cnf.F(tw, V)
        t = [int(x) for x in rng.integers(0, 2**32, size=8, dtype=np.uint64)]
        for j in range(8):
            for k in range(32):
                cnf.clauses.append([tw[j][k] if (t[j] >> k) & 1 else -tw[j][k]])
        with Solver(name="cadical195", bootstrap_with=cnf.clauses) as s:
            assert s.solve()
            m = set(l for l in s.get_model() if l > 0)
        got = []
        for w in out:
            v = 0
            for k in range(32):
                lit = w[k]
                bit = (lit == TRUE) if abs(lit) == TRUE else (lit in m if lit > 0 else (-lit not in m))
                v |= int(bit) << k
            got.append(v)
        if got != list(F_words(t, V)):
            return False
    return True


# ----------------------------------------------------------------------------- differential instance
def build_differential(R: int, i: int, V=STD, diffvars=False, trail=False):
    """Two copies sharing t, second with input bit i flipped.  Returns (cnf, diff_lits, extra)."""
    Vr = V.with_rounds(R)
    cnf = CNF()
    tw = [cnf.fresh_word() for _ in range(8)]
    tw2 = [list(w) for w in tw]
    j, k = i // 32, 31 - (i % 32)
    tw2[j][k] = -tw2[j][k]
    tr1, tr2 = [], []
    o1 = cnf.F(tw, Vr, tr1)
    o2 = cnf.F(tw2, Vr, tr2)
    out_diff = [cnf.xor2(o1[w][b], o2[w][b]) for w in range(8) for b in range(32)]
    internal = []
    if diffvars or trail:
        for (a1, e1), (a2, e2) in zip(tr1, tr2):
            internal.append([cnf.xor2(a1[b], a2[b]) for b in range(32)] + [cnf.xor2(e1[b], e2[b]) for b in range(32)])
    return cnf, tw, out_diff, internal


def _solve_with_timeout(s, assumptions, timeout_s):
    """True / False / None (timeout).  CaDiCaL: resumable conflict-budgeted calls; others: interrupt."""
    name = type(s.solver).__name__.lower()
    if "cadical" in name:
        t0 = time.time()
        budget = 2000
        while True:
            s.conf_budget(budget)
            r = s.solve_limited(assumptions=assumptions)
            if r is not None:
                return r
            el = time.time() - t0
            if el >= timeout_s:
                return None
            # grow the chunk so that overhead stays small but we never overshoot by > ~25 %
            budget = int(min(budget * 2, max(2000, budget * 0.25 * timeout_s / max(el, 1e-3))))
    timer = threading.Timer(timeout_s, lambda: s.interrupt())
    timer.start()
    try:
        r = s.solve_limited(assumptions=assumptions, expect_interrupt=True)
    finally:
        timer.cancel()
    s.clear_interrupt()
    return r


def model_t(s, tw):
    m = set(l for l in s.get_model() if l > 0)
    t = []
    for w in tw:
        v = 0
        for k in range(32):
            v |= int(w[k] in m) << k
        t.append(v)
    return t


def minweight(R: int, i: int, budget_s: float, solver="cadical195", diffvars=False, V=STD, log=print,
              k_max=256, start_k=None):
    """Bracket w_min(R, i) within a time budget using one incremental solver instance."""
    t0 = time.time()
    cnf, tw, dl, _ = build_differential(R, i, V, diffvars=diffvars)
    lits = [l for l in dl if abs(l) != TRUE]
    n_const_one = sum(1 for l in dl if l == TRUE)
    if not lits:
        return {"R": R, "bit": i, "w_min": n_const_one, "certified": True, "note": "output difference constant",
                "seconds": round(time.time() - t0, 2)}
    ub = min(k_max, len(lits))
    tot = ITotalizer(lits=lits, ubound=ub, top_id=cnf.nv)
    clauses = cnf.clauses + tot.cnf.clauses
    stats = {"R": R, "bit": i, "vars": tot.top_id, "clauses": len(clauses), "queries": []}
    lo = -1 + n_const_one          # proved w_min > lo
    hi_w = None                    # witness weight
    witness = None
    with Solver(name=solver, bootstrap_with=clauses) as s:
        # exponential-then-binary bracket on the number of variable diff bits allowed
        k = 0 if start_k is None else start_k
        lo_v = -1                  # proved: #variable diff bits > lo_v
        hi_v = None
        while True:
            remaining = budget_s - (time.time() - t0)
            if remaining <= 1:
                break
            if hi_v is not None and k > hi_v:
                break
            if hi_v is not None and k <= lo_v:
                break
            tq = time.time()
            r = _solve_with_timeout(s, [-tot.rhs[k]] if k < ub else [], remaining)
            dt = time.time() - tq
            stats["queries"].append({"k_var": k, "k": k + n_const_one, "result": {True: "sat", False: "unsat", None: "timeout"}[r],
                                     "seconds": round(dt, 2)})
            log(f"  R={R} bit {i}: weight <= {k + n_const_one}: {stats['queries'][-1]['result']} ({dt:.1f}s)")
            if r is True:
                t = model_t(s, tw)
                t2 = list(t)
                t2[i // 32] ^= 1 << (31 - i % 32)
                o1, o2 = F_words(t, STD.with_rounds(R)), F_words(t2, STD.with_rounds(R))
                w = sum(bin(x ^ y).count("1") for x, y in zip(o1, o2))
                assert w <= k + n_const_one, (w, k)
                hi_v = w - n_const_one
                hi_w, witness = w, t
                if hi_v <= lo_v + 1:
                    break
                k = (lo_v + hi_v) // 2
            elif r is False:
                lo_v = k
                if hi_v is not None and hi_v <= lo_v + 1:
                    break
                k = (k + 1 if k < 4 else (2 * k if hi_v is None else (lo_v + hi_v) // 2))
                if k > ub:
                    k = ub
            else:
                break
    tot.delete()
    res = {**stats, "proved_greater_than": lo_v + n_const_one, "witness_weight": hi_w,
           "witness_t": [f"{x:08x}" for x in witness] if witness else None,
           "w_min": hi_w if (hi_w is not None and hi_w == lo_v + n_const_one + 1) else None,
           "seconds": round(time.time() - t0, 1), "solver": solver, "diffvars": diffvars}
    return res


def trail_search(R: int, i: int, budget_s: float, solver="cadical195", V=STD, log=print, n_prob=1 << 16):
    """Sparsest conforming characteristic: minimise #active bits over all (a_r, e_r) of both
    compressions + output.  Then estimate its probability by sampling."""
    t0 = time.time()
    cnf, tw, dl, internal = build_differential(R, i, V, trail=True)
    all_lits = [l for row in internal for l in row] + list(dl)
    lits = [l for l in all_lits if abs(l) != TRUE]
    n1 = sum(1 for l in all_lits if l == TRUE)
    ub = min(len(lits), 1024)
    tot = ITotalizer(lits=lits, ubound=ub, top_id=cnf.nv)
    res = {"R": R, "bit": i, "queries": [], "n_trail_positions": len(all_lits)}
    best = None
    with Solver(name=solver, bootstrap_with=cnf.clauses + tot.cnf.clauses) as s:
        lo, hi = -1, None
        k = 1
        while time.time() - t0 < budget_s:
            if hi is not None and hi <= lo + 1:
                break
            tq = time.time()
            r = _solve_with_timeout(s, [-tot.rhs[k]] if k < ub else [], budget_s - (time.time() - t0))
            res["queries"].append({"k": k + n1, "result": {True: "sat", False: "unsat", None: "timeout"}[r],
                                   "seconds": round(time.time() - tq, 2)})
            log(f"  trail R={R} bit {i}: active <= {k + n1}: {res['queries'][-1]['result']} ({time.time()-tq:.1f}s)")
            if r is True:
                t = model_t(s, tw)
                hi = k
                best = t
                k = (lo + hi) // 2
            elif r is False:
                lo = k
                k = 2 * k if hi is None else (lo + hi) // 2
                if k > ub:
                    k = ub
            else:
                break
    tot.delete()
    res.update({"proved_active_greater_than": lo + n1, "witness_active": (hi + n1) if hi is not None else None,
                "seconds": round(time.time() - t0, 1)})
    if best is not None:
        # the characteristic = the internal XOR trail of the witness pair; estimate its probability
        Vr = V.with_rounds(R)
        tr1, tr2 = [], []
        t2 = list(best)
        t2[i // 32] ^= 1 << (31 - i % 32)
        F_words(best, Vr, tr1)
        F_words(t2, Vr, tr2)
        trail = [(a1 ^ a2, e1 ^ e2) for (a1, e1), (a2, e2) in zip(tr1, tr2)]
        rng = np.random.default_rng(11)
        T = random_T(rng, n_prob)
        T2 = T.copy()
        T2[:, i // 32] ^= np.uint32(1 << (31 - i % 32))
        tr1, tr2 = [], []
        F_np(T, Vr, tr1)
        F_np(T2, Vr, tr2)
        conform = np.ones(n_prob, dtype=bool)
        for (a1, e1), (a2, e2), (da, de) in zip(tr1, tr2, trail):
            conform &= ((a1 ^ a2) == np.uint32(da)) & ((e1 ^ e2) == np.uint32(de))
        p = conform.mean()
        res.update({"witness_t": [f"{x:08x}" for x in best],
                    "trail_hex": [(f"{a:08x}", f"{e:08x}") for a, e in trail],
                    "trail_active_bits_per_round": [bin(a).count("1") + bin(e).count("1") for a, e in trail],
                    "prob_estimate": float(p), "prob_samples": n_prob,
                    "log2_prob": float(np.log2(p)) if p > 0 else None})
    return res


def trail_census(R: int, i: int, N: int = 1 << 16, V=STD, seed=5):
    """Most frequent internal XOR trail (all a_r, e_r of both compressions) over N random t."""
    Vr = V.with_rounds(R)
    rng = np.random.default_rng(seed)
    T = random_T(rng, N)
    T2 = T.copy()
    T2[:, i // 32] ^= np.uint32(1 << (31 - i % 32))
    tr1, tr2 = [], []
    F_np(T, Vr, tr1)
    F_np(T2, Vr, tr2)
    D = np.stack([x for (a1, e1), (a2, e2) in zip(tr1, tr2) for x in (a1 ^ a2, e1 ^ e2)], axis=1)  # (N, 4R)
    rows = np.ascontiguousarray(D).view(np.dtype((np.void, D.dtype.itemsize * D.shape[1]))).ravel()
    u, idx, cnt = np.unique(rows, return_index=True, return_counts=True)
    top = int(cnt.argmax())
    trail = D[idx[top]]
    return {"R": R, "bit": i, "N": N, "distinct_trails": int(len(cnt)), "top_count": int(cnt.max()),
            "top_prob": float(cnt.max() / N),
            "log2_top_prob": float(np.log2(cnt.max() / N)),
            "top_trail_active_bits": int(sum(bin(int(x)).count("1") for x in trail)),
            "top_trail_hex": [f"{int(x):08x}" for x in trail],
            "mean_active_bits": float(np.unpackbits(D.astype(">u4").view(np.uint8), axis=1).sum(axis=1).mean())}


def log(s):
    print(s, flush=True)


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", default="all", choices=["all", "minweight", "trail", "census", "bench"])
    ap.add_argument("--rounds", default="1,2,3,4,5,6,7,8")
    ap.add_argument("--bits", default="0,31,32,64,96,128,255")
    ap.add_argument("--budget", type=float, default=600.0, help="seconds per (R, bit) bracket")
    ap.add_argument("--solver", default="cadical195")
    ap.add_argument("--diffvars", type=int, default=0)
    ap.add_argument("--stop-after-timeouts", type=int, default=2)
    ap.add_argument("--out", default=os.path.join(RESULTS, "d5_diffsearch.json"))
    args = ap.parse_args()
    rounds = [int(x) for x in args.rounds.split(",")]
    bits = [int(x) for x in args.bits.split(",")]
    out = {}
    if os.path.exists(args.out):
        with open(args.out) as f:
            out = json.load(f)
    out.setdefault("encoding_check", {})
    out.setdefault("minweight", {})
    out.setdefault("trail", {})
    out.setdefault("census", {})
    out.setdefault("resources", {"solver": args.solver, "budget_s_per_query": args.budget,
                                 "host": os.uname().nodename, "cpus": os.cpu_count()})
    for R in rounds:
        ok = eval_cnf_check(STD.with_rounds(R))
        out["encoding_check"][str(R)] = ok
        log(f"R={R}: CNF encoding matches Python model: {ok}")
        assert ok
    if args.mode == "bench":
        for dv in (0, 1):
            for sol in ("cadical195", "glucose42", "cadical153"):
                r = minweight(rounds[0], bits[0], args.budget, solver=sol, diffvars=bool(dv), log=log)
                log(f"bench {sol} diffvars={dv}: {r['proved_greater_than']} / {r['witness_weight']} in {r['seconds']}s "
                    f"vars={r.get('vars')} clauses={r.get('clauses')}")
        return
    t_all = time.time()
    if args.mode in ("all", "minweight"):
        timeouts_in_row = 0
        for R in rounds:
            for i in bits:
                r = minweight(R, i, args.budget, solver=args.solver, diffvars=bool(args.diffvars), log=log)
                out["minweight"].setdefault(str(R), {})[str(i)] = r
                log(f"R={R} bit {i}: w_min > {r['proved_greater_than']}, witness {r['witness_weight']}, "
                    f"exact {r['w_min']}  ({r['seconds']}s, {r.get('vars')} vars, {r.get('clauses')} clauses)")
                with open(args.out, "w") as f:
                    json.dump(out, f, indent=1)
                timed_out = any(q["result"] == "timeout" for q in r.get("queries", []))
                timeouts_in_row = timeouts_in_row + 1 if timed_out else 0
            if timeouts_in_row >= args.stop_after_timeouts and R >= 3:
                log(f"stopping minweight frontier at R={R} after repeated timeouts")
                break
    if args.mode in ("all", "trail"):
        for R in rounds:
            for i in bits[:3]:
                r = trail_search(R, i, args.budget, solver=args.solver, log=log)
                out["trail"].setdefault(str(R), {})[str(i)] = r
                log(f"trail R={R} bit {i}: active > {r['proved_active_greater_than']}, witness active {r['witness_active']}, "
                    f"log2 p = {r.get('log2_prob')} ({r['seconds']}s)")
                with open(args.out, "w") as f:
                    json.dump(out, f, indent=1)
            if all(any(q["result"] == "timeout" for q in out["trail"][str(R)][str(i)]["queries"]) for i in bits[:3]):
                log(f"stopping trail frontier at R={R}")
                break
    if args.mode in ("all", "census"):
        for R in list(range(1, 13)) + [16, 24]:
            for i in bits[:3]:
                r = trail_census(R, i)
                out["census"].setdefault(str(R), {})[str(i)] = r
                log(f"census R={R} bit {i}: distinct trails {r['distinct_trails']}/{r['N']}, top prob 2^{r['log2_top_prob']:.1f}, "
                    f"top active bits {r['top_trail_active_bits']}, mean active {r['mean_active_bits']:.1f}")
        with open(args.out, "w") as f:
            json.dump(out, f, indent=1)
    out["resources"]["total_seconds"] = round(time.time() - t_all, 1)
    with open(args.out, "w") as f:
        json.dump(out, f, indent=1)
    log(f"wrote {args.out}")


if __name__ == "__main__":
    main()
