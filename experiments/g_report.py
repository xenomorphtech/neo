#!/usr/bin/env python3
"""Render the phase-5 report tables from results/g{1,2,3}_*.json (plain text / markdown)."""
import json
import math
import sys
from pathlib import Path

import numpy as np

R = Path(__file__).resolve().parent / "results"


def load(name):
    p = R / name
    return json.loads(p.read_text()) if p.exists() else {}


def load_g1():
    d = load("g1_chords.json")
    s = load("g1_sampled.json")
    if "sampled" in s and "sampled" not in d:
        d["sampled"] = s["sampled"]
    return d


def f(x, sig=3):
    if x is None:
        return "—"
    if isinstance(x, str):
        return x
    if x == 0:
        return "0"
    return f"{x:.{sig}g}"


def g1_tables():
    d = load_g1()
    out = []
    e3 = d.get("exact3", {})
    if e3:
        out.append("Exact at u = 3 (all 2^24 chords and 2^24 Walsh masks, exhaustive):")
        out.append("| flip | r | add marginal max | add conn max (s=2) | add conn max (s>=3) | Walsh marginal max | Walsh conn max | top pair |")
        out.append("|---|---:|---:|---:|---:|---:|---:|---|")
        for bit, label in (("bit2", "top (bit 2)"), ("bit1", "bit 1")):
            for r, c in e3[bit].items():
                A, W = c["additive"], c["walsh"]
                s2 = A.get("2", {}).get("max_conn", 0)
                s3 = max([v["max_conn"] for s, v in A.items() if int(s) >= 3] + [0])
                w2 = W.get("2", {}).get("max_conn", 0)
                w3 = max([v["max_conn"] for s, v in W.items() if int(s) >= 3] + [0])
                top = max(((v["max_conn"], k, v["type"], v["a"]) for k, v in c["pairs"].items()))
                out.append(f"| {label} | {r} | {f(c['additive_max_abs_nontrivial'])} | {f(s2)} | {f(s3)} | {f(c['walsh_max_abs_nontrivial'])} | {f(max(w2, w3))} | {top[1]} ({top[2]}) a={top[3]} conn={f(top[0])} |")
        out.append("")
    e4 = d.get("exact4", {})
    if e4:
        out.append("Exact at u = 4 (every 2-word and 3-word joint law over all 2^32 states; C backend `gexact`):")
        out.append("| flip | r | add pair conn max | add triple conn max | Walsh pair conn max | add marginal max | Walsh marginal max |")
        out.append("|---|---:|---:|---:|---:|---:|---:|")
        for bit, res in e4.items():
            for r, c in res["per_r"].items():
                out.append(f"| {bit} | {r} | {f(c['add_pair_max_conn'])} | {f(c['add_triples_max'])} | {f(c['walsh_pair_max_conn'])} | {f(c['add_marg_max'])} | {f(c['walsh_marg_max'])} |")
        out.append("")
    sm = d.get("sampled", {})
    if sm:
        for key, cell in sm.items():
            u, bit = key.split("_")
            out.append(f"Sampled {key}, N = {cell['N']} (|conn|·sqrt N; null = per-word permutation, max over 2 seeds):")
            out.append("| r | sum all | diff all | a–e | temporal | register | cross | marginal | null sum | null diff | argmax (diff) |")
            out.append("|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|")
            for r, c in cell["per_r"].items():
                dc = c["diff_chords"]
                w = c["diff_where"].get("ae") or next(iter(c["diff_where"].values()), None)
                out.append(f"| {r} | {f(c['ratio']['sum_all'], 4)} | {f(c['ratio']['diff_all'], 4)} | {f(dc['ae'], 4)} | {f(dc['temporal'], 4)} | {f(dc['register'], 4)} | {f(dc['cross'], 4)} | {f(c['ratio']['marg'], 4)} | {f(c['ratio']['null_sum_max'], 3)} | {f(c['ratio']['null_diff_max'], 3)} | {w} |")
            out.append("")
    return "\n".join(out)


def g2_tables():
    d = load("g2_transfer.json")
    out = []
    th = d.get("theorem")
    if th:
        out.append(f"Theorem check (u = 3, exhaustive): {th['pairs']} pairs, max |direct − theorem| = {f(th['max_abs_error'])}, {th['nonzero_entries']} nonzero (all on the support).\n")
    co = d.get("cores", {})
    if co:
        out.append("Core compression (energy 1 per k; n99 = entries needed for 99 %):")
        out.append("| u | class | k | MajCore max | n90 | n99 | ChCore max | n90 | n99 |")
        out.append("|---:|---|---:|---:|---:|---:|---:|---:|---:|")
        for u in ("u4", "u6", "u8"):
            if u not in co:
                continue
            for cname, rows in co[u]["maj"].items():
                for i, e in enumerate(rows):
                    c = co[u]["ch"][cname][i]
                    out.append(f"| {u[1:]} | {cname} | {e['k']} | {f(e['max_abs'])} | {e['n90']} | {e['n99']} | {f(c['max_abs'])} | {c['n90']} | {c['n99']} |")
        out.append("")
        if "per_k_max_maj" in co.get("u6", {}):
            pk = sorted(co["u6"]["per_k_max_maj"], key=int)
            out.append("Whole-k survey at u = 6 (max over k of the core maximum, by v2(k)):")
            out.append("| v2(k) | MajCore max | ChCore max | max n99 Maj | max n99 Ch |")
            out.append("|---:|---:|---:|---:|---:|")
            for v in range(6):
                ks = [k for k in pk if (int(k) & -int(k)).bit_length() - 1 == v]
                if ks:
                    M, C = co["u6"]["per_k_max_maj"], co["u6"]["per_k_max_ch"]
                    NM, NC = co["u6"]["per_k_n99_maj"], co["u6"]["per_k_n99_ch"]
                    out.append(f"| {v} | {f(max(M[k] for k in ks))} | {f(max(C[k] for k in ks))} | {max(NM[k] for k in ks)} | {max(NC[k] for k in ks)} |")
            out.append("")
    otp = d.get("otp")
    if otp:
        out.append("One-time-pad theorem, sampled at u = 4 (max |T|·sqrt N over 8·|M|^2 entries, N = 2^20): " + ", ".join(f"{k}: {v['ratio']:.2f}" for k, v in otp["cells"].items()) + "\n")
    for key in ("psi8", "psi12", "psi16", "psi32"):
        p = d.get(key)
        if not p:
            continue
        S = p["S"]
        out.append(f"Ψ-sum S(b, m) ({'exact, all m' if p['exact'] else 'sampled N = 2^24, probed m'}), u = {p['u']}:")
        out.append("| b | max |S| | argmax m | S(m=b) |")
        out.append("|---:|---:|---:|---:|")
        for b, v in S.items():
            if p["exact"] and int(b) not in (1, 3, 5, 15, 31, 33, 63, 128, 255, p["N"] // 2, p["N"] // 2 + 1, p["N"] - 1):
                continue
            out.append(f"| {b} | {f(v['max'], 4)} | {v['argmax_m']} | {f(v['at_m_eq_b'], 4)} |")
        out.append("")
    ex = d.get("exact4")
    if ex:
        out.append("Nonce-map cross-spectrum, exact at u = 4 (all 2^32 secrets, all m, b in Z/16):")
        out.append("| r | diag max (j,i) | off-diagonal max | uniform chord max | copies with |C|>0.99 |")
        out.append("|---:|---|---:|---:|---|")
        for r, c in ex["per_r"].items():
            cp = [(s["j"], s["i"]) for s in c["skeleton"] if s["abs"] > 0.99 and s["copy"]]
            out.append(f"| {r} | {f(c['diag_max'])} {tuple(c['diag_argmax'])} | {f(c['offdiag_max'])} | {f(c['uniform_chord_max'])} | {cp} |")
        out.append("")
    s32 = d.get("sampled32") or d.get("sampled32_passA")
    if s32:
        pb = d.get("sampled32_passB", {}).get("per_r", {})
        N = s32["N"]
        out.append(f"Nonce-map cross-spectrum at u = 32, N = {N} (pass A; |C|·sqrt N in sd; null = random output, 3.8 sd at r = 3, 16, 64; the pass-B value 1 at r ≤ 4 is the degenerate m₂ = 0 row = the single-word skeleton):")
        out.append("| r | single max (sd) | at (word, b ← j, m) | uniform chord max | anchor chord max | adjacent chord max (pass B, N = 2^17) |")
        out.append("|---:|---:|---|---:|---:|---:|")
        for r, c in s32["per_r"].items():
            a = c["argmax_single"]
            adj = pb.get(str(r)) or pb.get(r) or {}
            aa = adj.get("adj_chord_argmax", {})
            out.append(f"| {r} | {f(c['max_single'], 4)} ({c['max_single_ratio']:.0f}) | ({a['word']}, {a['b']} ← {a['j']}, {a['m']}) | {f(c['uniform_chord_max'], 4)} | {f(c['anchor_chord_max'], 4)} | {f(adj.get('adj_chord_max'), 4)} ({(adj.get('adj_chord_ratio') or 0):.0f} sd; {aa.get('chord', '')} → word {aa.get('out_word', '')}) |")
        out.append("")
    return "\n".join(out)


def g3_tables():
    d = load("g3_mellin.json")
    out = []
    st = d.get("structure", {})
    if st:
        out.append("Fold/rotation identity (mismatches / values checked): " + ", ".join(f"u={u}: {v['mismatches']}/{v['values_checked']}" for u, v in st["fold_rotation_identity"].items()))
        out.append("Group Z/(2^u−1)*: " + "; ".join(f"u={u}: M={v['M']}={':'.join(map(str, v['primes']))}, phi=2^{int(math.log2(v['phi']))}, exponent=2^{int(math.log2(v['exponent']))}, ord(2)={v['order_of_2']}, units {v['unit_fraction']:.4f}" for u, v in st["group"].items()))
        g = st["gauss"]
        out.append(f"Gauss sums: u=8: {g['8']['primitive_chars']} primitive of {g['8']['n_chars']} characters, |G| = sqrt(M) = {f(g['8']['sqrtM'])} on them (fraction within 1e-6: {g['8']['fraction_within_tol_of_sqrtM']:.3f}); imprimitive min {f(g['8']['imprimitive_min'])}; CRT factorisation at u=16: max rel. error {f(g['16']['crt_factorisation_max_rel_error'])} over {g['16']['checked']} (psi, k) pairs.\n")
    br = d.get("bridges", {})
    if br:
        s = br["summary"]; m = br["mixed_bridge_nontrivial"]
        out.append(f"Bridges at u = 8 (coefficient magnitude |<b, c>|): Fourier(2^8)↔Mellin(255) non-trivial part: median {f(m['median'])}, p10 {f(m['p10'])}, p90 {f(m['p90'])}, max {f(m['max'])}, MUB value 1/sqrt(255) = {f(m['mub'])}; Fourier↔Walsh: closed form max error {f(br['fourier_walsh']['closed_form_max_error'])}, {br['fourier_walsh']['frac_exactly_zero']:.3f} exactly zero, max {br['fourier_walsh']['max_abs']}; Walsh↔Mellin: {br['walsh_mellin']['frac_exactly_zero']:.3f} exactly zero; classical Gauss on Z/M: {br['gauss_ZM']['frac_exactly_zero']:.3f} degenerate.\n")
    ke = d.get("kernels", {})
    if ke:
        for u in ("u8", "u16"):
            if u not in ke:
                continue
            out.append(f"Operator kernels at {u[1:]} (n99 = basis elements carrying 99 % of a column; max = mean max coefficient):")
            out.append("| operator | exact-diagonal in | F←F | F←W | F←M | W←F | W←W | W←M | M←F | M←W | M←M |")
            out.append("|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
            for op, row in ke[u].items():
                p = row["profile"]
                cells = [f"{p[k]['mean_n99']:.0f} ({p[k]['mean_max_coef']:.3f})" for k in ("F<-F", "F<-W", "F<-M", "W<-F", "W<-W", "W<-M", "M<-F", "M<-W", "M<-M")]
                out.append(f"| {op} | {', '.join(row['diagonal_in'])} | " + " | ".join(cells) + " |")
            out.append(f"(basis sizes: {ke[u][next(iter(ke[u]))]['n_basis']})\n")
    ca = d.get("carry", {})
    if ca:
        out.append("Σ/σ as multiplication by c = Σ 2^(u−r) mod (2^u−1): fraction of words on which the identity holds")
        out.append("| u | N | exact | Sigma0 | Sigma1 | sigma0 | sigma1 |")
        out.append("|---:|---:|---|---:|---:|---:|---:|")
        for u, v in ca.items():
            o = v["ops"]
            out.append(f"| {u[1:]} | {v['N']} | {v['exact']} | " + " | ".join(f"{o[k]['frac_identity']:.3g} ({o[k]['n_distinct_corrections']} corr.)" for k in ("Sigma0", "Sigma1", "sigma0", "sigma1")) + " |")
        out.append("")
    sp = d.get("spectrum", {})
    if sp:
        for u in ("32", "8", "4"):
            t = sp.get(f"two_round_u{u}")
            if t:
                out.append(f"Two-round class law, u = {u}: " + "; ".join(f"word {w}: Mellin max {f(t[w]['mellin_max'], 4)} (order {t[w]['mellin_argmax']['order']}) vs additive {f(t[w]['additive_max'], 4)}" for w in t))
        out.append("")
        ex = sp.get("exact_u3", {})
        if ex:
            out.append("Mellin vs additive marginal maxima, exact at u = 3 (all 2^24 states):")
            out.append("| cell | Mellin max | additive max |")
            out.append("|---|---:|---:|")
            for k, v in ex.items():
                out.append(f"| {k} | {f(v['mellin_max'], 4)} | {f(v['additive_max'], 4)} |")
            out.append("")
        for key, cell in sp.get("sampled", {}).items():
            out.append(f"Sampled Mellin spectrum {key}, N = {cell['N']} ({cell['n_chars']} non-trivial characters; maxima over variable words; null max {f(cell['null_max_mellin'], 4)} = {f(cell.get('null_ratio'), 2)} sd):")
            out.append("| r | Mellin max | word | additive max | Mellin sd | additive sd |")
            out.append("|---:|---:|---:|---:|---:|---:|")
            for r, v in cell["per_r"].items():
                out.append(f"| {r} | {f(v['mellin_max'], 4)} | {v['mellin_word']} | {f(v['additive_max'], 4)} | {f(v['mellin_ratio'], 2)} | {f(v['additive_ratio'], 2)} |")
            out.append("")
    return "\n".join(out)


if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    if which in ("all", "1"):
        print(g1_tables())
    if which in ("all", "2"):
        print(g2_tables())
    if which in ("all", "3"):
        print(g3_tables())
