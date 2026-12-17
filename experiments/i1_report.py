"""Render the REPORT §38 tables of direction 4 from the JSON results (markdown to stdout).

Run:  ../.venv/bin/python -W ignore i1_report.py
"""
from __future__ import annotations

import json
import os

import i1_persistence as I

R = I.RESULTS


def load(name):
    p = os.path.join(R, name)
    return json.load(open(p)) if os.path.exists(p) else None


def fmt(x, nd=2):
    if x is None:
        return "–"
    if isinstance(x, float):
        return f"{x:.{nd}f}"
    return str(x)


def coll_dict(gs, key="collisions"):
    out = {}
    for mode, v in gs.items():
        if mode == "seconds":
            continue
        for a, g in v.items():
            if isinstance(g, dict) and g.get(key):
                out[f"{mode}/{a}"] = g[key]
    return out


def pr2_sum(pr2):
    rec = sum(v["recovered"] for v in pr2.values())
    cand = sum(v["candidates"] for v in pr2.values())
    return f"{rec}/{cand}"


def main():
    P = load("i1_persistence.json")
    C = load("i1_collisions.json")
    L = load("i1_lastword.json")
    if P is None:
        print("no i1_persistence.json yet")
        return
    print("### Null (ROM, N = 1000, 8 seeds)\n")
    print("| seed | dup R | S-GD collisions (any α, edges + 1000 sampled) | S-GR hits | PR / PR2 | XR max z bits | XR max z Walsh (1408) | XM max z |")
    print("|---|---|---|---|---|---|---|---|")
    for s in P["null"]["seeds"]:
        gs = s["group_scan"]
        print(f"| {s['seed']} | {s['reuse']['duplicate_R']} | {sum(coll_dict(gs).values())} | "
              f"{sum(g['table_hits'] for v in gs.values() for g in v.values())} | {s['pr_from_group_hits']['recovered']} / {pr2_sum(s['pr2'])} | "
              f"{fmt(s['xr_max_abs_z_bits'])} | {fmt(s['xr_max_abs_z_walsh'])} | {fmt(s['xm_max_abs_z'])} |")
    print()
    print("### Planted (N = 1000 pairs; real e, s; even-y normalisation applied)\n")
    print("| class | S-GD collisions (edges) | S-GR hits (edges) | PR from hits | PR-c from collisions | PR2 (random refs) | XR z / XM z |")
    print("|---|---|---|---|---|---|---|")
    for tag, f in P["planted"]["families"].items():
        e = f["group_scan"].get("edges", {})
        a = f["group_scan"].get("all", {})
        prc = f.get("pr_from_collisions") or {}
        print(f"| {tag} | edges {sum(g['collisions'] for g in e.values() if isinstance(g, dict))}, all-pairs {sum(g['collisions'] for g in a.values() if isinstance(g, dict))} | "
              f"{sum(g['table_hits'] for g in e.values() if isinstance(g, dict))} | {f['pr_from_group_hits']['recovered']}/{f['pr_from_group_hits']['candidates']} | "
              f"{prc.get('recovered', '–')}/{prc.get('candidates', '–')} | {pr2_sum(f['pr2_const_diff'])} | {fmt(f['xr']['max_abs_z_bits'])} / {fmt(f['xm']['max_abs_z'])} |")
    if "reduced" in P:
        print("\n### Reduced-round ladder (attacker-observable statistics)\n")
        print("| family | R | dup R | S-GD collisions on edges | PR-c recovered | XR nodup max z (bits / Walsh) | XM max z | oracle: support of k_j−k_i on edges | oracle: rand XOR-pair max z |")
        print("|---|---|---|---|---|---|---|---|---|")
        for Rs, fams in P["reduced"]["rows"].items():
            for tag, f in fams.items():
                gs = f["group_scan"]
                prc = f.get("pr_from_collisions") or {}
                xr = f["xr"]
                o = f.get("oracle", {})
                print(f"| {tag} | {Rs} | {f['reuse']['duplicate_R']} | {sum(g['collisions'] for g in gs.get('edges', {}).values() if isinstance(g, dict))} | "
                      f"{prc.get('recovered', '–')} | {fmt(xr.get('nodup_max_abs_z_bits'))} / {fmt(xr.get('nodup_max_abs_z_walsh'))} | {fmt(f['xm']['max_abs_z'])} | "
                      f"{o.get('k_diff_support', '–')} | {fmt(o.get('rand_xor_pair_max_abs_z'))} |")
    if "real" in P:
        print("\n### Real construction (R = 64)\n")
        print("| family | sigs | dup R | S-GD collisions (all pairs ±1 / edges 14α / sampled) | S-GR hits | PR / PR-c / PR2 | XR nodup z (bits / Walsh) | XM z | oracle: support k_j−k_i |")
        print("|---|---|---|---|---|---|---|---|---|")
        for tag, f in P["real"]["families"].items():
            gs = f["group_scan"]
            parts = []
            for mode in ("all", "edges", "sampled_1000", "sampled_100000"):
                if mode in gs:
                    parts.append(f"{mode} {sum(g['collisions'] for g in gs[mode].values() if isinstance(g, dict))}")
            prc = f.get("pr_from_collisions") or {}
            xr, o = f["xr"], f.get("oracle", {})
            print(f"| {tag} | {f['n_sigs']} | {f['reuse']['duplicate_R']} | {'; '.join(parts)} | "
                  f"{sum(g['table_hits'] for v in gs.values() for g in v.values() if isinstance(g, dict))} | "
                  f"{f['pr_from_group_hits']['recovered']} / {prc.get('recovered', '–')} / {pr2_sum(f['pr2_const_diff'])} | "
                  f"{fmt(xr.get('nodup_max_abs_z_bits'))} / {fmt(xr.get('nodup_max_abs_z_walsh'))} | {fmt(f['xm']['max_abs_z'])} | {o.get('k_diff_support', '–')} |")
    if C:
        print("\n### Supplementary pass: all-pairs S-GD (α = ±1) and PR-c on the real families\n")
        print("| family | pairs scanned (per α) | collisions | table hits | PR-c recovered |")
        print("|---|---|---|---|---|")
        for tag, f in C["real"].items():
            ap = f.get("group_scan_all_pairs", {})
            pr = f.get("pr_from_collisions_all_pairs", {})
            print(f"| {tag} | {sum(g['pairs'] for g in ap.values())//max(1, len(ap))} | {sum(g['collisions'] for g in ap.values())} | "
                  f"{sum(g['table_hits'] for g in ap.values())} | {pr.get('recovered', '–')} |")
    if L:
        print("\n### Structural floor: last-read-word flips, 55-byte messages (`i1_lastword.py`)\n")
        print("| R | A: word min(R−1,13) — reuse / exact ±Δ matches / S-GR hits (α=+1,−1) / PR-c | B: word 13 — reuse / exact / S-GR hits / PR-c |")
        print("|---|---|---|")
        for Rs in L["A_last_read_word"]:
            a = L["A_last_read_word"][Rs]
            b = L["B_word13"][Rs]
            print(f"| {Rs} | {a['reuse']} / {a['exact_const_matches']}/{a['n_edges']} / {a['SGR_table_hits']['1']},{a['SGR_table_hits']['-1']} / {a['PR_from_collisions']['recovered']} | "
                  f"{b['reuse']} / {b['exact_const_matches']}/{b['n_edges']} / {b['SGR_table_hits']['1']},{b['SGR_table_hits']['-1']} / {b['PR_from_collisions']['recovered']} |")


if __name__ == "__main__":
    main()
