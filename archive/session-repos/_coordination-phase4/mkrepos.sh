#!/bin/bash
# Build one git repo per session from the shared sanitized files + its PROMPT.md, then run the vocabulary gate.
set -u
P=/home/sdancer/.hermes/cache/scratch/phase4
SH=$P/shared
NEO=/home/sdancer/neo
mkdir -p "$P/repos" "$P/logs" "$HOME/.hermes/cache/scratch/codex-logs"
cp "$NEO/experiments/arxw.py" "$SH/arxw.py"
cp "$NEO/archive/session-repos/arx-astra/arx.py" "$SH/arx.py"
cp "$NEO/experiments/sha256_rounds.py" "$SH/sha256_rounds.py"
cp "$NEO/musig/ksum.py" "$SH/ksum.py"
GATE='differential\|attack\|characteristic\|trail\|cryptanal\|nonce\|signature\|musig\|bip-\|bip3\|secp\|schnorr\|forg\|key recovery\|hidden number\|collision'
mk() { # name files...
  local name=$1; shift
  local R=$P/repos/$name
  rm -rf "$R"; mkdir -p "$R"; cd "$R" && git init -q
  for f in "$@"; do cp "$SH/$f" "$R/"; done
  cp "$P/briefs/$name.PROMPT.md" "$R/PROMPT.md"
  printf '__pycache__/\n*.pyc\n' > "$R/.gitignore"
  local hits
  hits=$(cat "$R"/* 2>/dev/null | grep -ci "$GATE")
  printf '%-16s files: %-45s gate hits: %s\n' "$name" "$*" "$hits"
}
mk f1-law        arx.py arxw.py WIDTH.md fixtures.json
mk f1-smallwidth arxw.py WIDTH.md fixtures.json
mk f2-theory
mk f2-solver     ksum.py
mk f3-spectrum   arxw.py WIDTH.md fixtures.json
mk f3-learned    arxw.py WIDTH.md fixtures.json
mk f7-controls   arx.py sha256_rounds.py
mk f8-litmap
