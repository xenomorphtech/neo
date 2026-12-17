#!/bin/bash
# Long-run worktree: same task/data as cxinv/r<R>, but TIME_BUDGET overridden.
#   make_long.sh <source-sha> <R> <budget-seconds> [tag]
set -e
SRC=$1; R=$2; BUDGET=$3; TAG=${4:-long}
MAIN=/home/sdancer/autoresearch
WT=/home/sdancer/autoresearch-cxinv/r$R-$TAG
[ -d "$WT" ] || git -C "$MAIN" worktree add "$WT" -b cxinv/r$R-$TAG "$SRC" >/dev/null 2>&1
cd "$WT"
sed -i "s|^TIME_BUDGET = [0-9]* .*|TIME_BUDGET = $BUDGET          # long run ($TAG): $((BUDGET / 60)) minutes|" prepare.py
grep -q "^TIME_BUDGET = $BUDGET" prepare.py
ln -sfn "$MAIN/.venv" .venv
printf 'commit\tval_bpb\tmemory_gb\tstatus\tdescription\n' > results.tsv
git add -A
git -c user.name=hermes -c user.email=hermes@local commit -q -m "long run: TIME_BUDGET=$BUDGET from $SRC" || true
echo "$WT $(git rev-parse --short HEAD) $(grep -m1 '^TIME_BUDGET' prepare.py) $(grep -m1 '^ROUNDS' prepare.py | cut -c1-11)"
