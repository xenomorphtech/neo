"""Print the D5 result tables (markdown) from experiments/results/d5_*.json for REPORT.md."""
from __future__ import annotations

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(os.path.dirname(HERE), "results")


def load(name):
    p = os.path.join(RES, name)
    if not os.path.exists(p):
        return None
    with open(p) as f:
        return json.load(f)


def modular():
    d = load("d5_modular.json")
    if not d:
        return
    print("### Modular classification (whole words, 32 bits each)\n")
    print("| R | constant words | modular-affine non-constant words (word: coefficient) | partial: word affine in t_j (others arbitrary) | pair differences independent of a word both depend on | z3 |")
    print("|---|---|---|---|---|---|")
    for R in sorted(d["A_whole_word_affine"], key=int):
        A = d["A_whole_word_affine"][R]
        aff = [f"{w}: t{[j for j, a in enumerate(h[0]['a']) if a][0]}" for w, h in A["words"].items() if h and any(h[0]["a"])]
        Cp = d["C_partial"][R]
        part = [f"{w}:t{e['j']}" for w, lst in Cp["sampled"]["affine_in_word"].items() for e in lst]
        pairs = [k.split(":")[0] + ":t" + k.split(":t")[1] for k in Cp["z3"] if "-" in k]
        z3s = set(v["result"] for v in list(A["z3"].values()) + list(Cp["z3"].values()))
        print(f"| {R} | {A['n_constant_words']} | {A['n_affine_nonconstant_words']} ({', '.join(aff) or '—'}) | {', '.join(part) or '—'} | {', '.join(sorted(set(pairs))) or '—'} | {'all proved' if z3s <= {'proved'} else z3s} |")
    print("\n### Single-bit flip census (N = %d per input bit, all 256 input bits)\n" % d["D_census"]["1"]["summary"]["N"])
    print("| R | active input bits | min XOR wt | mean XOR wt | min #changed words | mean | min signed-digit wt | mean | active bits with a deterministic non-zero word difference | bits with deterministic full modular diff | bits with deterministic signed-bit diff | max P[top modular pattern] | max P[top signed pattern] |")
    print("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for R in sorted(d["D_census"], key=int):
        s = d["D_census"][R]["summary"]
        print(f"| {R} | {s['active_bits']} | {s['xor_min_over_bits']} | {s['xor_mean']:.1f} | {s['modwords_min_over_bits']} | {s['modwords_mean']:.2f} | "
              f"{s['sdw_min_over_bits']} | {s['sdw_mean']:.1f} | {s.get('active_bits_with_some_deterministic_nonzero_word_difference', '?')} | {s['bits_with_deterministic_modular_difference']} | {s['bits_with_deterministic_signed_difference']} | "
              f"{s['max_mod_top_prob']:.3f} | {s['max_signed_top_prob']:.3f} |")
    print("\n### z3 certificates on modular differences\n")
    for R in sorted(d["D_certificates"], key=int):
        c = d["D_certificates"][R]
        det = {k: (v["value"], v["result"], v["seconds"]) for k, v in c["deterministic_word_diffs"].items()}
        mm = {k: (v.get("witness_words_changed_le"), v["proved_greater_than"], v["status"]) for k, v in c["min_modwords"].items()}
        print(f"- R={R}: deterministic word differences {det}; min #changed words (bit: witness ≤, proved >, status) {mm}")


def diffsearch():
    d = load("d5_diffsearch.json")
    ch = load("d5_charsearch_tmp.json") or d
    ce = load("d5_census_tmp.json") or d
    if d and d.get("minweight"):
        print("\n### Two-copy exact min XOR weight (SAT, CaDiCaL 1.9.5, explicit carries, incremental totaliser)\n")
        print("| R | bit | proved w_min > | witness weight | exact | seconds | vars | clauses | queries |")
        print("|---|---|---|---|---|---|---|---|---|")
        for R in sorted(d["minweight"], key=int):
            for i, r in d["minweight"][R].items():
                q = " ".join(f"{x['k']}:{x['result'][0]}" for x in r.get("queries", []))
                print(f"| {R} | {i} | {r.get('proved_greater_than')} | {r.get('witness_weight')} | {r.get('w_min')} | {r['seconds']} | {r.get('vars')} | {r.get('clauses')} | {q} |")
    if ch and ch.get("characteristic"):
        print("\n### Characteristic model (difference-only, Lipmaa–Moriai + Ch/Maj tables): min weight W = −log2 p\n")
        print("| R | bit | proved W > | witness W | exact | output diff weight | active bits per round | empirical | seconds | weight lits |")
        print("|---|---|---|---|---|---|---|---|---|---|")
        for R in sorted(ch["characteristic"], key=int):
            for i, r in ch["characteristic"][R].items():
                if r.get("n_weight_literals", 0) == 0:
                    print(f"| {R} | {i} | — | 0 (input word unread) | 0 | 0 | — | — | 0 | 0 |")
                    continue
                w = r.get("witness") or {}
                emp = w.get("empirical")
                print(f"| {R} | {i} | {r.get('proved_W_greater_than')} | {r.get('witness_W')} | {r.get('W_min_exact')} | {w.get('out_diff_weight')} | "
                      f"{w.get('active_bits_per_round')} | {emp if emp else '—'} | {r['seconds']} | {r['n_weight_literals']} |")
    if d and d.get("oneshot"):
        print("\n### One-shot Kissat 4 queries (two-copy, k-modulo totaliser, hard timeout)\n")
        print("| R | bit | weight <= k | result | seconds |")
        print("|---|---|---|---|---|")
        for e in d["oneshot"]:
            print(f"| {e['R']} | {e['bit']} | {e['k']} | {e['result']} | {e.get('seconds')} |")
    if ce and ce.get("census"):
        print("\n### Empirical trail census (N = 2^16 random t; trail = XOR differences of all (a, e) registers of both compressions)\n")
        print("| R | bit | distinct trails | top-trail probability | top-trail active bits | mean active bits |")
        print("|---|---|---|---|---|---|")
        for R in sorted(ce["census"], key=int):
            for i, r in ce["census"][R].items():
                print(f"| {R} | {i} | {r['distinct_trails']}/{r['N']} | 2^{r['log2_top_prob']:.1f}{' (≤ sampling floor)' if r['distinct_trails'] == r['N'] else ''} | {r['top_trail_active_bits']} | {r['mean_active_bits']:.1f} |")


def cube():
    d = load("d5_cube.json")
    if not d:
        return
    print("\n### Cube tester (counts of (cube, output bit) pairs flagged constant / linear / degree ≤ 2; null expectation in parentheses)\n")
    real = d["real"]
    dims = sorted({int(k) for R in real["rounds"].values() for k in R["dims"]})
    print("| R | " + " | ".join(f"d={dd}" for dd in dims) + " | any flagged | F evals | s |")
    print("|---|" + "---|" * (len(dims) + 3))
    for R in sorted(real["rounds"], key=int):
        row = real["rounds"][R]
        cells = []
        for dd in dims:
            v = row["dims"].get(str(dd))
            if v is None:
                cells.append("—")
            else:
                c = v["counts"]
                cells.append(f"{c['constant']}/{c['linear']}/{c['deg_le_2']} ({sum(v['null_expected'].values()):.2f}){'*' if v['any_flagged'] else ''}")
        print(f"| {R} | " + " | ".join(cells) + f" | {'YES' if row['any_structure'] else 'no'} | {row['F_evaluations']:.2e} | {row['seconds']} |")
    print(f"\nFirst R at which every cube test passes and keeps passing: **{real.get('first_R_all_pass')}**")
    cal = d["calibration_random_function"]
    for R, row in cal["rounds"].items():
        print(f"- random-function calibration (seed R={R}): " + ", ".join(
            f"d={dd}: {v['counts']['constant']}/{v['counts']['linear']}/{v['counts']['deg_le_2']}" for dd, v in row["dims"].items()) +
              f" -> any flagged {row['any_structure']}")


def neutral():
    d = load("d5_neutral.json")
    if not d:
        return
    print("\n### Probabilistic neutral bits (N = %d random t per (R, difference bit))\n" % d["calibration_random_function"]["N"])
    print("| R | diff bit | inert input bits | full-neutral bits (all) | non-trivial full-neutral bits | (j, b) pairs with neutrality measure ≥ 0.5 | max measure |")
    print("|---|---|---|---|---|---|---|")
    for R in sorted(d["rounds"], key=int):
        for i, r in d["rounds"][R].items():
            if i == "summary":
                continue
            print(f"| {R} | {i} | {r['n_inert_input_bits']}{' (diff bit itself inert)' if r.get('difference_bit_inert') else ''} | {r['n_full_neutral_bits']} | "
                  f"{r['n_nontrivial_full_neutral_bits']} | {r['n_pairs_measure_ge_thresh']} | {r['max_measure']:.3f} |")
    print(f"\nRandom-function calibration: {d['calibration_random_function']}")


def floor():
    d = load("d5_floor.json")
    if not d:
        return
    print("\n### FLOOR TABLE (Y = detected; N_battery = %d)\n" % d["N_battery"])
    print(d.get("floor_table_markdown", "(incomplete run)"))
    cal = d["calibration"]["battery_synthetic_null"]
    print(f"\nBattery synthetic-null calibration: T1 max|z| {cal['T1_max_abs_z']:.2f}, T3 max|z| {cal['T3_max_abs_z']:.2f}, T3b max z {cal['T3b_max_z']:.2f}, any detected: {cal['any']}")
    print("\nEvidence per variant:\n")
    for name, row in d["variants"].items():
        b, m, c, n = row["battery"], row["modular"], row["cube"], row["neutral"]
        print(f"- {name}: battery T1 z={b['T1_max_abs_z']:.1f}, T3 z={b['T3_max_abs_z']:.1f}, T3b z={b['T3b_max_z']:.1f}, T6 min={b['T6_min_minority']}; "
              f"modular: affine/const words {m['whole_word_affine_or_constant']}, partial {m['partial_affine_pairs']}, inert bits {m['inert_input_bits_sampled']}, "
              f"det. nonzero diffs {m['active_bits_with_deterministic_nonzero_word_difference']}, max top-prob {m['max_mod_top_prob_active']:.3f}, min mod words {m['min_modwords_active']}; "
              f"cube flagged {[dd for dd, v in c['per_dim'].items() if any(v['flagged'].values())]}; neutral non-trivial {n['n_nontrivial_full_neutral_bits_max']}, pairs {n['n_pairs_measure_ge_half']}")


if __name__ == "__main__":
    which = sys.argv[1:] or ["modular", "diffsearch", "cube", "neutral", "floor"]
    for w in which:
        globals()[w]()
