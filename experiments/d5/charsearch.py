"""D5.2b — XOR-differential *characteristic* search (difference-only SAT model).

The two-copy value model (diffsearch.minweight) asks for the exact min_t wt(F(t ⊕ e_i) ⊕ F(t)); no
off-the-shelf solver certifies it beyond R = 2.  The literature's object is different: a
characteristic = the XOR difference of every intermediate word, with probability estimated as the
product of local transition probabilities (Markov / independence assumption).  This module encodes
that model directly in CNF — the standard approach for ARX (Lipmaa–Moriai conditions for modular
addition, bit-wise propagation tables for Ch and Maj, linearity of XOR/rotations) — and asks a SAT
solver for the characteristic of minimum weight W = -log2 p starting from a single-bit difference
e_i in the key block, through 2R rounds (block 1 on t ‖ P, feed-forward with the constant S1,
block 2 on the padding with the difference in the chaining state, feed-forward with S2).

  * adder x + y, differences α, β → γ:  γ_0 = α_0 ⊕ β_0;  for k ≥ 1, if α_{k-1} = β_{k-1} = γ_{k-1}
    then γ_k = α_k ⊕ β_k ⊕ α_{k-1};  weight = #{k ≤ 30 : ¬(α_k = β_k = γ_k)}  (Lipmaa–Moriai 2001);
  * Ch(e,f,g): output difference deterministic (= δf) iff δe = 0 and δf = δg, else free, weight 1;
  * Maj(a,b,c): 0 iff all three differences are 0, 1 iff all are 1, else free, weight 1;
  * multi-operand sums are chained pairwise (the usual approximation; exact joint modelling of
    the 5-operand T1 sum would only lower the weight).
A found characteristic is *verified* by sampling conforming pairs when 2^-W is within reach
(W ≤ 18) — this checks the encoding and the independence assumption on small R.

Certified statements have the form "no characteristic of weight ≤ k exists in this model"
(UNSAT); witnesses give upper bounds W_min(R, i) ≤ W.
"""
from __future__ import annotations

import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common as C  # noqa: E402
from common import STD, F_np, random_T  # noqa: E402
from diffsearch import CNF, TRUE, FALSE, _solve_with_timeout  # noqa: E402
from pysat.solvers import Solver  # noqa: E402
from pysat.card import ITotalizer  # noqa: E402

RESULTS = C.RESULTS


class DiffCNF(CNF):
    """Difference-only model; every word is a list of 32 difference literals."""

    def __init__(self):
        super().__init__()
        self.weight = []        # literals, each true iff one bit-condition costs a factor 1/2

    def zero_word(self):
        return [FALSE] * 32

    def is_zero(self, w):
        return all(l == FALSE for l in w)

    def implies(self, conds, concl):
        """Clause  (¬c_1 ∨ ... ∨ ¬c_n ∨ concl)  with constant folding."""
        if concl == TRUE or any(c == FALSE for c in conds):
            return
        lits = [-c for c in conds if c != TRUE]
        if concl != FALSE:
            lits.append(concl)
        if not lits:
            lits = [FALSE]          # contradiction (should not happen in our models)
        self.clauses.append(lits)

    def cost(self, lit):
        if lit != FALSE:
            self.weight.append(lit)

    def add_diff(self, A, B):
        """Lipmaa–Moriai: differences A, B of the operands -> difference G of the sum."""
        if self.is_zero(A) and self.is_zero(B):
            return self.zero_word()
        G = [None] * 32
        G[0] = self.xor2(A[0], B[0])
        for k in range(1, 32):
            a, b, g = A[k - 1], B[k - 1], G[k - 1]
            s = self.xor3(A[k], B[k], a)
            if abs(a) == TRUE and abs(b) == TRUE and abs(g) == TRUE:
                if a == b == g:
                    G[k] = s                  # carry difference certainly 0 (or certainly 1): deterministic
                else:
                    G[k] = self.new()         # free carry difference, cost 1
                    self.weight.append(TRUE)
                continue
            gk = self.new()
            G[k] = gk
            # (a = b = g = 0) -> gk = s ;  (a = b = g = 1) -> gk = s
            for sgn in (1, -1):
                conds = [sgn * a, sgn * b, sgn * g]
                self.implies(conds + [s], gk)
                self.implies(conds + [-s], -gk)
            self.cost(self.or2(self.xor2(a, b), self.xor2(a, g)))   # not(a = b = g) costs 1
        return G

    def ch_diff(self, E, Fw, G):
        out = []
        for k in range(32):
            de, df, dg = E[k], Fw[k], G[k]
            if de == FALSE and df == dg:
                out.append(df)                # deterministic (covers the all-zero case), free
                continue
            z = self.new()
            out.append(z)
            self.implies([-de, df, dg], z)    # de = 0, df = dg = 1 -> z = 1
            self.implies([-de, -df, -dg], -z) # de = 0, df = dg = 0 -> z = 0
            self.cost(self.or2(de, self.xor2(df, dg)))
        return out

    def maj_diff(self, A, B, Cw):
        out = []
        for k in range(32):
            da, db, dc = A[k], B[k], Cw[k]
            if da == db == dc and abs(da) == TRUE:
                out.append(da)
                continue
            z = self.new()
            out.append(z)
            self.implies([-da, -db, -dc], -z)
            self.implies([da, db, dc], z)
            self.cost(self.or2(self.xor2(da, db), self.xor2(da, dc)))
        return out

    def compress_diff(self, state, w16, V, trace=None):
        R = V.rounds
        assert R <= 16 or V.no_expansion, "schedule differences not modelled beyond 16 rounds"
        w = list(w16) if R <= 16 else [w16[t % 16] for t in range(64)]
        a, b, c, d, e, f, g, h = state
        for t in range(R):
            S1 = self.xor_words(self.rotr(e, 6), self.rotr(e, 11), self.rotr(e, 25))
            S0 = self.xor_words(self.rotr(a, 2), self.rotr(a, 13), self.rotr(a, 22))
            if V.lin_chmaj:
                chw, mjw = self.xor_words(e, f, g), self.xor_words(a, b, c)
            else:
                chw, mjw = self.ch_diff(e, f, g), self.maj_diff(a, b, c)
            t1 = self.add_diff(self.add_diff(self.add_diff(self.add_diff(h, S1), chw), self.zero_word()), w[t])
            t2 = self.add_diff(S0, mjw)
            h, g, f, e, d, c, b, a = g, f, e, self.add_diff(d, t1), c, b, a, self.add_diff(t1, t2)
            if trace is not None:
                trace.append((a, e))
        return [self.add_diff(x, y) for x, y in zip((a, b, c, d, e, f, g, h), state)]

    def F_diff(self, i, V, trace=None):
        zero = self.zero_word()
        tdiff = [list(zero) for _ in range(8)]
        tdiff[i // 32][31 - i % 32] = TRUE
        S1 = [zero] * 8                                     # constant chaining value: no difference
        S2 = self.compress_diff(S1, tdiff + [zero] * 8, V, trace)
        return self.compress_diff(S2, [zero] * 16, V, trace), S2


def lit_val(model_set, l):
    if l == TRUE:
        return 1
    if l == FALSE:
        return 0
    return int((l in model_set) if l > 0 else (-l not in model_set))


def word_val(model_set, w):
    return sum(lit_val(model_set, w[k]) << k for k in range(32))


def min_char_weight(R: int, i: int, budget_s: float, V=STD, solver="cadical195", log=print, k0=1):
    t0 = time.time()
    cnf = DiffCNF()
    trace = []
    out, S2 = cnf.F_diff(i, V.with_rounds(R), trace)
    wl = [l for l in cnf.weight if l != TRUE]
    w_const = sum(1 for l in cnf.weight if l == TRUE)
    ub = len(wl)
    res = {"R": R, "bit": i, "n_weight_literals": len(cnf.weight), "vars": cnf.nv, "clauses": len(cnf.clauses),
           "queries": [], "solver": solver}
    if ub == 0:
        res.update({"W_min": w_const, "certified": True, "seconds": round(time.time() - t0, 2)})
        return res
    tot = ITotalizer(lits=wl, ubound=ub, top_id=cnf.nv)
    best = None
    lo, hi = -1, None
    k = max(k0 - w_const, 1)
    with Solver(name=solver, bootstrap_with=cnf.clauses + tot.cnf.clauses) as s:
        while time.time() - t0 < budget_s:
            if hi is not None and hi <= lo + 1:
                break
            k = min(max(k, 0), ub)
            tq = time.time()
            r = _solve_with_timeout(s, [-tot.rhs[k]] if k < ub else [], budget_s - (time.time() - t0))
            dt = time.time() - tq
            res["queries"].append({"W": k + w_const, "result": {True: "sat", False: "unsat", None: "timeout"}[r], "seconds": round(dt, 2)})
            log(f"  char R={R} bit {i}: W <= {k + w_const}: {res['queries'][-1]['result']} ({dt:.1f}s)")
            if r is True:
                m = set(l for l in s.get_model() if l > 0)
                W = sum(lit_val(m, l) for l in cnf.weight)
                hi = W - w_const
                best = {"W": W, "trail": [(word_val(m, a), word_val(m, e)) for a, e in trace],
                        "S2_diff": [word_val(m, w) for w in S2], "out_diff": [word_val(m, w) for w in out]}
                k = (lo + hi) // 2
            elif r is False:
                lo = k
                k = 2 * k if hi is None else (lo + hi) // 2
            else:
                break
    tot.delete()
    res.update({"proved_W_greater_than": lo + w_const if lo >= 0 else None, "witness_W": best["W"] if best else None,
                "W_min_exact": best["W"] if (best and hi is not None and hi == lo + 1) else None,
                "seconds": round(time.time() - t0, 1)})
    if best:
        res["witness"] = {"trail_hex": [(f"{a:08x}", f"{e:08x}") for a, e in best["trail"]],
                          "out_diff_hex": [f"{x:08x}" for x in best["out_diff"]],
                          "out_diff_weight": sum(bin(x).count("1") for x in best["out_diff"]),
                          "active_bits_per_round": [bin(a).count("1") + bin(e).count("1") for a, e in best["trail"]]}
        if best["W"] <= 18:
            res["witness"]["empirical"] = verify_characteristic(R, i, best, V)
    return res


def verify_characteristic(R, i, best, V=STD, N=1 << 20, seed=3):
    """Fraction of random t whose pair (t, t ⊕ e_i) follows the characteristic's internal trail."""
    Vr = V.with_rounds(R)
    rng = np.random.default_rng(seed)
    T = random_T(rng, N)
    T2 = T.copy()
    T2[:, i // 32] ^= np.uint32(1 << (31 - i % 32))
    tr1, tr2 = [], []
    o1 = F_np(T, Vr, tr1)
    o2 = F_np(T2, Vr, tr2)
    conform = np.ones(N, dtype=bool)
    for (a1, e1), (a2, e2), (da, de) in zip(tr1, tr2, best["trail"]):
        conform &= ((a1 ^ a2) == np.uint32(da)) & ((e1 ^ e2) == np.uint32(de))
    full = conform.copy()
    for w in range(8):
        full &= (o1[:, w] ^ o2[:, w]) == np.uint32(best["out_diff"][w])
    p = full.mean()
    return {"N": N, "conforming_pairs": int(full.sum()), "log2_p_empirical": float(np.log2(p)) if p > 0 else None,
            "log2_p_model": -best["W"], "internal_trail_only_log2": float(np.log2(conform.mean())) if conform.any() else None}


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--rounds", default="1,2,3,4,5,6,7,8")
    ap.add_argument("--bits", default="0,31,255")
    ap.add_argument("--budget", type=float, default=600.0)
    ap.add_argument("--solver", default="cadical195")
    ap.add_argument("--out", default=os.path.join(RESULTS, "d5_diffsearch.json"))
    args = ap.parse_args()
    out = {}
    if os.path.exists(args.out):
        with open(args.out) as f:
            out = json.load(f)
    out.setdefault("characteristic", {})
    rounds = [int(x) for x in args.rounds.split(",")]
    bits = [int(x) for x in args.bits.split(",")]
    for R in rounds:
        n_timeout = 0
        for i in bits:
            r = min_char_weight(R, i, args.budget, solver=args.solver)
            out["characteristic"].setdefault(str(R), {})[str(i)] = r
            emp = r.get("witness", {}).get("empirical")
            print(f"char R={R} bit {i}: W > {r.get('proved_W_greater_than')}, witness W = {r.get('witness_W')}, exact {r.get('W_min_exact')}"
                  f"{'  empirical log2 p = %.2f (model %d)' % (emp['log2_p_empirical'], emp['log2_p_model']) if emp and emp['log2_p_empirical'] is not None else ''}"
                  f"  ({r['seconds']}s, {r['vars']} vars, {r['clauses']} clauses, {r['n_weight_literals']} weight lits)", flush=True)
            with open(args.out, "w") as f:
                json.dump(out, f, indent=1)
            if any(q["result"] == "timeout" for q in r["queries"]) and r.get("witness_W") is None:
                n_timeout += 1
        if n_timeout == len(bits):
            print(f"characteristic frontier: no witness within budget at R={R}", flush=True)
            break


if __name__ == "__main__":
    main()
