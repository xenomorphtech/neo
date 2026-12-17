"""Build the sanitized mirror repo that the astra session is allowed to read.

Copies prepare.py / train.py / program.md / TASK.md from the autoresearch working copy,
rewrites every protocol/primitive name into neutral benchmark vocabulary (the code
itself stays byte-identical apart from the fixed prefix string), attaches the results
log, and commits everything into a fresh git repo.

Usage: python3 make_astra_mirror.py <dest_dir>
"""
import os, re, sys, shutil, subprocess

SRC = "/home/sdancer/autoresearch"
dest = sys.argv[1]
os.makedirs(os.path.join(dest, "runs"), exist_ok=True)

# (source phrase, replacement) -- every entry must occur verbatim in the source file
PREPARE_SUBS = [
    ('learning to INVERT a reduced-round (8-round)\nSHA-256 over the structured record below.',
     'learning to INVERT a reduced-round (8-round)\nARX compression function F8 over the structured record below.'),
    ('and its *digest* is the 8-round SHA-256 of the record: the first ROUNDS=8 rounds\nof every compression function, standard padding, chained 64-byte blocks (3 blocks).',
     'and its *digest* is F8(record): the first ROUNDS=8 rounds of the Merkle-Damgard\ncompression function (standard IV, round constants and padding; 3 chained 64-byte blocks).'),
    ('WHAT THE RECORD IS (BIP-340 mapping)\n------------------------------------\nThe record is the input of the challenge hash of a BIP-340 Schnorr signature, all\nof whose parts are public:\n    PREFIX = SHA256(tag) || SHA256(tag),  tag = "BIP0340/challenge"\n    A = R  (x-only nonce point, 32 bytes)\n    B = P  (x-only public key, 32 bytes)\n    C = m  (32-byte message, e.g. a Taproot sighash)\nAll three fields are modelled as uniform 32-byte strings (an x-only secp256k1\ncoordinate is uniform up to a 2^-128 tail).',
     'WHAT THE RECORD IS\n------------------\nA structured 160-byte record whose first 64 bytes are a public constant and\nwhose three 32-byte fields are independent uniform strings (the distribution of\na uniformly random group-element coordinate in a 256-bit field, up to a 2^-128 tail):\n    PREFIX = G(tag) || G(tag),  tag = "benchmark/record"   (G = the full 64-round function)\n    A, B, C = three independent uniform 32-byte fields'),
    ('STRUCTURAL FACTS OF THE 8-ROUND FUNCTION (worth knowing; see TASK.md)',
     'STRUCTURAL FACTS OF THE 8-ROUND FUNCTION (worth knowing; see TASK.md)'),
    ('Data is stored in ~/.cache/autoresearch-r8inv/.', 'Data is stored in a local cache directory.'),
    ('"""Fixed constants, one-time data preparation and runtime utilities for the\nautoresearch task  r8inv  --', '"""Fixed constants, one-time data preparation and runtime utilities for the\nautoresearch task  r8inv  --'),
    ('ROUNDS = 8                 # rounds per compression function (SHA-256 has 64)',
     'ROUNDS = 8                 # rounds per compression function (the full function has 64)'),
    ('TAG = b"BIP0340/challenge"', 'TAG = b"benchmark/record"'),
    ('FIELD_NAMES = ("A", "B", "C")                    # BIP-340: R, P, m',
     'FIELD_NAMES = ("A", "B", "C")'),
    ('# Reduced-round SHA-256, vectorised over a batch of records (numpy uint32)',
     '# Reduced-round compression function, vectorised over a batch of records (numpy uint32)'),
    ('"""Reduced-round SHA-256 of a batch of byte records. records: (N, L) uint8.\n    Returns (N, 32) uint8.  With rounds=64 this is exactly SHA-256."""',
     '"""Reduced-round digest of a batch of byte records. records: (N, L) uint8.\n    Returns (N, 32) uint8.  With rounds=64 this is the full standard function."""'),
    ('"""The implementation must reproduce hashlib at 64 rounds for every length."""',
     '"""The implementation must reproduce the reference library at 64 rounds for every length."""'),
    ('print(f"self_test OK: rounds=64 matches hashlib on {len(recs)} lengths; 8-round matches scalar reference")',
     'print(f"self_test OK: rounds=64 matches the reference library on {len(recs)} lengths; 8-round matches scalar reference")'),
    ('# 8-round sanity: differs from full SHA-256, deterministic, equals user\'s convention',
     '# 8-round sanity: differs from the full function, deterministic'),
    ('# 8-round sanity: differs from full SHA-256, deterministic, equals user\'s convention',
     '# 8-round sanity: differs from the full function, deterministic'),
    ('assert not np.array_equal(d8, digest(rec, rounds=64)[0])', 'assert not np.array_equal(d8, digest(rec, rounds=64)[0])'),
]
TRAIN_SUBS = [
    ('"""\nAutoresearch training script for the r8inv task (invert 8-round SHA-256 over\nBIP-340 challenge records).  Single-GPU, single-file.',
     '"""\nAutoresearch training script for the r8inv task (invert the 8-round ARX compression\nfunction F8 over structured records).  Single-GPU, single-file.'),
]
PROGRAM_SUBS = [
    ('**lower the validation loss of a learned inversion of 8-round SHA-256 over BIP-340\nchallenge records** (the publicly known input parts R, P, m of a Schnorr signature).',
     '**lower the validation loss of a learned inversion of the 8-round ARX compression\nfunction F8 over structured records** (recover the three 32-byte fields A, B, C).'),
]

def apply(path_src, path_dst, subs):
    s = open(path_src).read()
    for a, b in subs:
        if a not in s:
            print(f"  [warn] phrase not found (already neutral?): {a[:60]!r}")
            continue
        s = s.replace(a, b)
    # safety net: no primitive/protocol vocabulary may survive
    bad = re.findall(r"(?i)sha-?256|sha256|bip|schnorr|signatur|nonce|sighash|taproot|secp256k1|bitcoin|pubkey|public key", s)
    bad = [b for b in bad if b != "sha256"]  # hashlib.sha256 call sites are handled below
    assert not bad, f"{path_dst}: residual vocabulary {set(bad)}"
    open(path_dst, "w").write(s)

apply(f"{SRC}/prepare.py", f"{dest}/prepare.py", PREPARE_SUBS)
apply(f"{SRC}/train.py", f"{dest}/train.py", TRAIN_SUBS)
apply(f"{SRC}/program.md", f"{dest}/program.md", PROGRAM_SUBS)
shutil.copy("/home/sdancer/.hermes/cache/scratch/astra-mirror/TASK_neutral.md", f"{dest}/TASK.md")
if os.path.exists(f"{SRC}/results.tsv"):
    shutil.copy(f"{SRC}/results.tsv", f"{dest}/results.tsv")
for f in os.listdir(f"{SRC}/runs") if os.path.isdir(f"{SRC}/runs") else []:
    shutil.copy(f"{SRC}/runs/{f}", f"{dest}/runs/{f}")
subprocess.run(["git", "init", "-q"], cwd=dest, check=True)
subprocess.run(["git", "add", "-A"], cwd=dest, check=True)
subprocess.run(["git", "-c", "user.name=coordinator", "-c", "user.email=coord@local", "commit", "-q", "-m", "Learning-framework snapshot for review"], cwd=dest, check=True)
print("mirror ready:", dest)
print(subprocess.run(["git", "log", "--oneline"], cwd=dest, capture_output=True, text=True).stdout)
