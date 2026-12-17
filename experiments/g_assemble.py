#!/usr/bin/env python3
"""Assemble the phase-5 REPORT section: substitute the table placeholders with g_report.py output."""
import re
import subprocess
import sys
from pathlib import Path

E = Path(__file__).resolve().parent
sec = Path("/home/sdancer/.hermes/cache/scratch/g_section.md").read_text()
P = [sys.executable, "-W", "ignore", str(E / "g_report.py")]


def rep(text, tag, content):
    if tag not in text:
        return text
    content = content.strip("\n")
    if not content.startswith("("):      # pending markers stay inline; tables go on their own line
        content = "\n" + content
    return text.replace(tag, content)


def tables(which):
    out = subprocess.check_output(P + [which], cwd=E).decode()
    parts = out.split("\n\n")
    return [p for p in parts if p.strip()]


# G1: split exact3 / exact4 / sampled
g1 = subprocess.check_output(P + ["1"], cwd=E).decode()
blocks = [b for b in g1.split("\n\n") if b.strip()]
t_e3 = next((b for b in blocks if b.startswith("Exact at u = 3")), "(exact3 pending)")
t_e3 = "\n".join(t_e3.split("\n")[1:])          # drop the block's own title line (the heading carries it)
t_e4 = next((b for b in blocks if b.startswith("Exact at u = 4")), "(exact4 pending: C backend run not finished at the time of writing)")
if not t_e4.startswith("(exact4"):
    t_e4 = "\n".join(t_e4.split("\n")[1:])
t_s = "\n\n".join(b for b in blocks if b.startswith("Sampled ")) or "(sampled pending)"
sec = rep(sec, "G1_TABLES_1", t_e3)
sec = rep(sec, "G1_TABLES_4", t_e4)
sec = rep(sec, "G1_TABLES_S", t_s)

g2 = subprocess.check_output(P + ["2"], cwd=E).decode()
blocks = [b for b in g2.split("\n\n") if b.strip()]
t_cores = next((b for b in blocks if b.startswith("Core compression")), "") + "\n\n" + next((b for b in blocks if b.startswith("Whole-k")), "")
t_ex4 = next((b for b in blocks if b.startswith("Nonce-map cross-spectrum, exact")), "(exact4 nonce-map blocks pending)")
t_psi = "\n\n".join(b for b in blocks if b.startswith("Ψ-sum"))
t_s32 = next((b for b in blocks if b.startswith("Nonce-map cross-spectrum at u = 32")), "(sampled32 pending)")
if not t_s32.startswith("(sampled32"):
    t_s32 = "\n".join(t_s32.split("\n")[1:])
sec = rep(sec, "G2_TABLES_CORES", t_cores)
sec = rep(sec, "G2_TABLES_EXACT4", t_ex4)
sec = rep(sec, "G2_TABLES_PSI", t_psi)
sec = rep(sec, "G2_TABLES_S32", t_s32)

g3 = subprocess.check_output(P + ["3"], cwd=E).decode()
blocks = [b for b in g3.split("\n\n") if b.strip()]
t_fr0 = next((b for b in blocks if b.startswith("Fold/rotation")), "")
lines_ = t_fr0.split("\n")
t_fr = f"u = 4, 5, 8, 12, 16 exhaustive and u = 32 sampled: {lines_[0].split(': ', 1)[1] if lines_ else 'pending'}" if lines_ else "pending"
t_gr = lines_[1] if len(lines_) > 1 else "pending"
t_ga = lines_[2] if len(lines_) > 2 else "pending"
t_k = "\n\n".join(b for b in blocks if b.startswith("Operator kernels"))
t_c = next((b for b in blocks if b.startswith("Σ/σ as multiplication")), "")
t_sp = "\n\n".join(b for b in blocks if b.startswith(("Two-round", "Mellin vs additive", "Sampled Mellin"))) or "(spectrum pending)"
sec = rep(sec, "G3_TEXT_FOLDROT", t_fr)
sec = rep(sec, "G3_TEXT_GROUP", t_gr)
sec = rep(sec, "G3_TEXT_GAUSS", t_ga)
t_br = next((b for b in blocks if b.startswith("Bridges at")), "")
sec = rep(sec, "G3_TEXT_BRIDGES", t_br)
sec = rep(sec, "G3_TABLES_KERNELS", t_k)
sec = rep(sec, "G3_TABLES_CARRY", t_c)
sec = rep(sec, "G3_TABLES_SPECTRUM", t_sp)
left = re.findall(r"G[123]_[A-Z0-9_]+", sec)
if left:
    print("UNFILLED:", left, file=sys.stderr)
Path("/home/sdancer/.hermes/cache/scratch/g_section_final.md").write_text(sec)
print(len(sec), "chars written")
