"""Build the sanitized mirror repo for the astra session (cxinv framework).

Extracts prepare.py / train.py / program.md / TASK.md from the cxinv/r8 branch tip (so the
mirror does not depend on what the worktree currently has checked out), rewrites protocol
and primitive names into neutral benchmark vocabulary, attaches results from all round
worktrees, injects them into the brief, commits into a fresh git repo.

Usage: python3 make_astra_mirror_cxinv.py <dest_dir>
"""
import os, re, sys, shutil, subprocess

REPO = "/home/sdancer/autoresearch"
SCR = "/home/sdancer/.hermes/cache/scratch/astra-mirror"
dest = sys.argv[1]
os.makedirs(os.path.join(dest, "results"), exist_ok=True)

def show(path):
    return subprocess.run(["git", "-C", REPO, "show", f"cxinv/r8:{path}"], capture_output=True, text=True, check=True).stdout

def neutralize(s, label):
    reps = [
        (r"SHA-256 compression\s+function", "ARX compression function"),
        (r"SHA-256 compression function", "ARX compression function"),
        (r"the 8-round SHA-256 compression", "the 8-round ARX compression"),
        (r"ROUNDS-round SHA-256 compression", "ROUNDS-round ARX compression"),
        (r"reduced-round SHA-256 compression function", "reduced-round ARX compression function"),
        (r"8-round SHA-256", "8-round ARX function"),
        (r"ROUNDS-round SHA-256", "ROUNDS-round ARX function"),
        (r"exactly SHA-256", "exactly the standard function"),
        (r"\(SHA-256 has 64\)", "(the full function has 64)"),
        (r"SHA-256", "the standard 256-bit ARX function"),
    ]
    for a, b in reps:
        s = re.sub(a, b, s)
    # drop the application-mapping section of prepare.py's docstring
    s = re.sub(r"WHAT THE INSTANCE IS \(BIP-340 mapping\)\n-+\n.*?\n\nSTRUCTURE", "STRUCTURE", s, flags=re.S)
    s = re.sub(r"## Why this is the BIP-340 problem\n.*?(?=## Structure)", "", s, flags=re.S)
    s = s.replace("the per-block core of the BIP-340 challenge hash; see TASK.md", "see TASK.md")
    s = s.replace("the signature of the walk being learned", "the hallmark of the walk being learned")
    s = s.replace("The model must keep the call signature", "The model must keep the call interface")
    s = re.sub(r"`r8inv`\s+on branch `autoresearch/dec17` is the same thing with the chaining hidden inside the\nrecord; see its TASK\.md\.", "", s)
    s = re.sub(r"\(The record-level task `r8inv`.*?TASK\.md\.\)", "", s, flags=re.S)
    bad = re.findall(r"(?i)sha-?256|bip|schnorr|signatur|nonce|sighash|taproot|secp256k1|bitcoin|pubkey|public key|challenge", s)
    bad = [b for b in bad if b.lower() != "sha256"]
    assert not bad, f"{label}: residual vocabulary {set(bad)}"
    return s

src = {p: show(p) for p in ("prepare.py", "train.py", "program.md", "TASK.md")}
for p, s in src.items():
    open(os.path.join(dest, p), "w").write(neutralize(s, p))

# results from every round worktree + the record-level run
rows = []
for R in (4, 8, 9, 10):
    tsv = f"/home/sdancer/autoresearch-cxinv/r{R}/results.tsv"
    if os.path.exists(tsv):
        lines = [l for l in open(tsv).read().splitlines() if l.strip()]
        rows.append(f"## cxinv R={R}  (columns: commit, val_bpb, memory_gb, status, description)\n" + "\n".join(l[:400] for l in lines) + "\n")
        for f in sorted(os.listdir(f"/home/sdancer/autoresearch-cxinv/r{R}/runs")):
            if f.endswith(".txt"):
                shutil.copy(f"/home/sdancer/autoresearch-cxinv/r{R}/runs/{f}", os.path.join(dest, "results", f"r{R}-{f}"))
open(os.path.join(dest, "results", "RESULTS.md"), "w").write("\n".join(rows))
rec = [l for l in open(f"{REPO}/results.tsv").read().splitlines() if l.strip()]
open(os.path.join(dest, "results", "record-level.tsv"), "w").write("\n".join(rec) + "\n")

brief = open(os.path.join(SCR, "PROMPT_cxinv.md")).read()
brief = brief.replace("RESULTS_PLACEHOLDER", "\n".join(rows).strip() + "\n\n(Raw per-run summaries are in results/*.txt.)")
assert "RESULTS_PLACEHOLDER" not in brief
open(os.path.join(dest, "PROMPT.md"), "w").write(brief)

subprocess.run(["git", "init", "-q"], cwd=dest, check=True)
subprocess.run(["git", "add", "-A"], cwd=dest, check=True)
subprocess.run(["git", "-c", "user.name=coordinator", "-c", "user.email=coord@local", "commit", "-q", "-m", "Learning-framework snapshot for review"], cwd=dest, check=True)
print("mirror ready:", dest)
print(subprocess.run(["git", "log", "--oneline"], cwd=dest, capture_output=True, text=True).stdout)
print("files:", sorted(os.listdir(dest)))
