"""D5.5 — honest ground truth: weakened SHA-256 variants and the FLOOR TABLE.

Variants (all applied to every compression of the tagged hash, phase-1 convention):
  R = 24, 27, 28, 31, 38 rounds  (the round counts of the public reduced-round collision /
                                  semi-free-start literature; we make no claim about which
                                  attack applies at which count), and the full 64;
  linearised Ch/Maj (XOR)        at 64 rounds and at reduced rounds;
  no message expansion           (W_t = W_{t mod 16}) at 64 and reduced rounds;
  altered σ0 rotations           (6,19) [study.py] and (8,19) [lensC] at 64 rounds;
  plus the standard function at R = 4..16 to locate every statistic's own floor.

Statistics (each returns detected: bool plus its evidence):
  battery  : phase-1 study.py tests T1 (bit bias), T2 (byte χ²), T3 (rand×t bit pairs),
             T3b (byte-affine Walsh scan), T5 (serial), T6 (stuck bits); N rows with real keys and
             random aux (study.sample); synthetic-null calibration of the same statistics.
  modular  : D5.1 whole-word / partial modular affinity, deterministic modular differences,
             inert input bits (t uniform, m = "", P fixed).
  cube     : D5.3 cube tester, dims 4/8/12/16, all families.
  neutral  : D5.4 non-trivial probabilistic neutral bits for two input differences.

Results: experiments/results/d5_floor.json (+ markdown table printed to stdout).
"""
from __future__ import annotations

import json
import math
import os
import sys
import time

import numpy as np
from scipy import stats as sps

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common as C  # noqa: E402
from common import STD, Variant  # noqa: E402
import modular_structure as MS  # noqa: E402
import cube_tester as CT  # noqa: E402
import neutral_bits as NB  # noqa: E402

sys.path.insert(0, C.EXP)
import study  # noqa: E402

RESULTS = C.RESULTS


def variant_table():
    V = {}
    for R in (4, 6, 8, 12, 16):
        V[f"sha256_R{R}"] = STD.with_rounds(R)
    for R in (24, 27, 28, 31, 38, 64):
        V[f"sha256_R{R}"] = STD.with_rounds(R)
    for R in (8, 16, 24, 64):
        V[f"linChMaj_R{R}"] = Variant(rounds=R, lin_chmaj=True, name="lin")
    for R in (16, 24, 64):
        V[f"noExpansion_R{R}"] = Variant(rounds=R, no_expansion=True, name="noexp")
    V["sigma0_6_19_R64"] = Variant(rounds=64, sigma0_rots=(6, 19), name="sigma6_19")
    V["sigma0_8_19_R64"] = Variant(rounds=64, sigma0_rots=(8, 19), name="sigma8_19")
    return V


# ----------------------------------------------------------------------------- (i) phase-1 battery
def battery(V: Variant, N: int, seed: int, keys, synthetic_null=False):
    gen = study.NonceGen(lambda b, V=V: C.sha_variant(b, V), "variant")
    t0 = time.time()
    S = study.sample(gen, N, keys, seed + 7)
    if synthetic_null:
        rng = np.random.default_rng(seed + 99)
        S["rand"] = rng.integers(0, 256, size=S["rand"].shape, dtype=np.uint8)
    rt = study.to_bits(S["rand"])
    tt = study.to_bits(S["t"])
    b1 = study.bit_bias_stats(rt)
    c2 = study.byte_chi2(S["rand"])
    c3 = study.pair_corr_summary(study.pair_correlation(rt, tt), N)
    c3b = study.byte_affine_correlation(rt, S["t"])
    s5 = study.serial_test(rt)
    s6 = study.stuck_bit_test(rt)
    det = {
        "T1": bool(b1["chi2_p"] < 1e-6),
        "T2": bool(c2["total_p"] < 1e-6),
        "T3": bool(c3["max_abs_z"] > 6),
        "T3b": bool(c3b["max_z"] > 6.5),           # synthetic null gives 4.8-5.3 (REPORT T3b note)
        "T5": bool(s5["p"] < 1e-6),
        "T6": bool(s6["min_minority"] == 0),
    }
    return {"N": N, "seconds": round(time.time() - t0, 1), "detected": det, "any": any(det.values()),
            "T1_max_abs_z": b1["max_abs_z"], "T1_chi2_p": b1["chi2_p"], "T2_p": c2["total_p"],
            "T3_max_abs_z": c3["max_abs_z"], "T3b_max_z": c3b["max_z"], "T5_p": s5["p"],
            "T6_min_minority": s6["min_minority"]}


# ----------------------------------------------------------------------------- (ii) modular
def modular_stats(V: Variant, seed=3, N_census=1024):
    R = V.rounds
    t0 = time.time()
    fits = MS.fit_affine(R, V, N_verify=500, seed=seed)
    whole = {w: [h for h in hs if h["mask"] == "id"] for w, hs in fits.items() if hs}
    mask_only = {w: [h["mask"] for h in hs] for w, hs in fits.items() if hs and not any(h["mask"] == "id" for h in hs)}
    ps = MS.partial_structure(R, V, N=256, seed=seed)
    rng = np.random.default_rng(seed)
    bits = sorted(set([0, 31, 32, 95, 128, 224, 255] + rng.choice(256, size=25, replace=False).tolist()))
    rows = MS.flip_census(R, V, N=N_census, seed=seed, bits=bits)
    active = [r for r in rows if r["xor_mean"] > 0]
    inert = [r["bit"] for r in rows if r["xor_mean"] == 0]
    det_nonzero = [r["bit"] for r in active if r["mod_deterministic_nonzero_words"]]
    top = max((r["mod_top_prob"] for r in active), default=0.0)
    ev = {
        "whole_word_affine_or_constant": sorted(whole.keys()),
        "mask_only_affine": mask_only,
        "partial_affine_pairs": sum(len(v) for v in ps["affine_in_word"].values()),
        "independent_pairs": sum(len(v) for v in ps["independent_of_word"].values()),
        "inert_input_bits_sampled": len(inert),
        "active_bits_with_deterministic_nonzero_word_difference": len(det_nonzero),
        "max_mod_top_prob_active": top,
        "min_xor_weight_active": min((r["xor_min"] for r in active), default=None),
        "min_modwords_active": min((r["modwords_min"] for r in active), default=None),
        "census_N": N_census, "bits_tested": len(bits), "seconds": round(time.time() - t0, 1),
    }
    # null: for a random function none of these events has probability above 2^-32 per test
    detected = bool(whole or mask_only or ev["partial_affine_pairs"] or ev["independent_pairs"] or inert
                    or det_nonzero or top >= 0.25 or (ev["min_modwords_active"] is not None and ev["min_modwords_active"] < 8
                                                       and N_census >= 256 and ev["min_modwords_active"] <= 6))
    return {"detected": detected, **ev}


# ----------------------------------------------------------------------------- (iii) cube, (iv) neutral
def cube_stats(V: Variant, seed=1, dims=(4, 8, 12, 16)):
    r = CT.run(V.name, V, [V.rounds], list(dims), seed=seed, dim20_rounds=[], log=lambda s: None)
    rr = r["rounds"][V.rounds]
    return {"detected": rr["any_structure"], "seconds": rr["seconds"], "F_evaluations": rr["F_evaluations"],
            "per_dim": {d: {"counts": v["counts"], "null_expected": v["null_expected"], "flagged": v["flagged"]}
                        for d, v in rr["dims"].items()}}


def neutral_stats(V: Variant, N=1024, bits=(0, 255)):
    t0 = time.time()
    res = {i: NB.neutral_scan(V.rounds, i, V, N=N) for i in bits}
    n_nontriv = max(r["n_nontrivial_full_neutral_bits"] for r in res.values())
    n_pairs = sum(r["n_pairs_measure_ge_thresh"] for r in res.values())
    return {"detected": bool(n_nontriv > 0 or n_pairs > 0), "n_nontrivial_full_neutral_bits_max": n_nontriv,
            "n_pairs_measure_ge_half": n_pairs, "N": N, "seconds": round(time.time() - t0, 1)}


# ----------------------------------------------------------------------------- main
def main():
    N = 1 << int(os.environ.get("LOG2N", "16"))
    only = os.environ.get("VARIANTS")
    V = variant_table()
    if only:
        V = {k: V[k] for k in only.split(",")}
    keys = study.key_pool(64, 2026)
    out = {"N_battery": N, "variants": {}, "calibration": {}}
    t0 = time.time()
    # synthetic-null calibration of the battery (same sample structure, rand replaced by numpy random)
    cal = battery(STD, N, 1, keys, synthetic_null=True)
    out["calibration"]["battery_synthetic_null"] = cal
    print(f"battery synthetic null: T1 z {cal['T1_max_abs_z']:.2f} T3 z {cal['T3_max_abs_z']:.2f} T3b z {cal['T3b_max_z']:.2f} "
          f"detected {cal['any']}", flush=True)
    for name, Vv in V.items():
        t1 = time.time()
        row = {"rounds": Vv.rounds}
        row["battery"] = battery(Vv, N, 1, keys)
        row["modular"] = modular_stats(Vv)
        row["cube"] = cube_stats(Vv)
        row["neutral"] = neutral_stats(Vv)
        row["seconds"] = round(time.time() - t1, 1)
        out["variants"][name] = row
        b = row["battery"]
        print(f"{name:20s} R={Vv.rounds:2d} | battery {''.join(k + ('+' if v else '-') + ' ' for k, v in b['detected'].items())}"
              f"(T1z {b['T1_max_abs_z']:.1f} T3z {b['T3_max_abs_z']:.1f} T3bz {b['T3b_max_z']:.1f}) | "
              f"modular {'DET' if row['modular']['detected'] else 'no '} | cube {'DET' if row['cube']['detected'] else 'no '} | "
              f"neutral {'DET' if row['neutral']['detected'] else 'no '}  ({row['seconds']}s)", flush=True)
        with open(os.path.join(RESULTS, "d5_floor.json"), "w") as f:
            json.dump(out, f, indent=1, default=lambda o: int(o) if isinstance(o, np.integer) else str(o))
    # floor table (markdown)
    stats_cols = ["T1", "T2", "T3", "T3b", "T5", "T6", "modular", "cube", "neutral"]
    lines = ["| variant | R | " + " | ".join(stats_cols) + " |", "|---|---|" + "---|" * len(stats_cols)]
    for name, row in out["variants"].items():
        cells = ["Y" if row["battery"]["detected"][k] else "." for k in stats_cols[:6]]
        cells += ["Y" if row[k]["detected"] else "." for k in ("modular", "cube", "neutral")]
        lines.append(f"| {name} | {row['rounds']} | " + " | ".join(cells) + " |")
    table = "\n".join(lines)
    out["floor_table_markdown"] = table
    out["seconds"] = round(time.time() - t0, 1)
    with open(os.path.join(RESULTS, "d5_floor.json"), "w") as f:
        json.dump(out, f, indent=1, default=lambda o: int(o) if isinstance(o, np.integer) else str(o))
    print(table)
    print(f"wrote d5_floor.json ({out['seconds']}s)")


if __name__ == "__main__":
    main()
