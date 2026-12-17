#!/bin/bash
# Create per-round cxinv worktrees/branches from cxinv/r8 and prepare their data.
set -e
MAIN=/home/sdancer/autoresearch
for R in "$@"; do
  WT=/home/sdancer/autoresearch-cxinv/r$R
  if [ ! -d "$WT" ]; then
    git -C "$MAIN" worktree add "$WT" -b cxinv/r$R cxinv/r8 >/dev/null 2>&1
  fi
  cd "$WT"
  sed -i "s/^ROUNDS = [0-9]*  /ROUNDS = $R  /" prepare.py
  grep -q "^ROUNDS = $R " prepare.py
  sed -i "s/autoresearch-cxinv-r<ROUNDS>/autoresearch-cxinv-r$R/g; s/(\`cxinv\/r4\`, \`cxinv\/r8\`,/\(\`cxinv\/r$R\`, /g" program.md TASK.md
  ln -sfn "$MAIN/.venv" .venv
  .venv/bin/python prepare.py > ~/.hermes/cache/scratch/codex-logs/cxinv-r$R-prepare.log 2>&1
  tail -3 ~/.hermes/cache/scratch/codex-logs/cxinv-r$R-prepare.log | head -1
  git add -A
  git -c user.name=hermes -c user.email=hermes@local commit -q -m "cxinv r$R: ROUNDS=$R" || true
  git log --oneline | head -1
done
