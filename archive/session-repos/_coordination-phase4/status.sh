#!/bin/bash
# One line per session: newest log, lines, filter-flag count, commits, state, files present. Read from logs, not memory.
P=/home/sdancer/.hermes/cache/scratch/phase4
L=$HOME/.hermes/cache/scratch/codex-logs
NAMES="${*:-f1-law f1-smallwidth f2-theory f2-solver f3-spectrum f3-learned f7-controls f8-litmap}"
printf '%-16s %-4s %-6s %-7s %-7s %-9s %s\n' name log lines flagged commits state files
for name in $NAMES; do
  log=$(ls -t "$L/$name".r*.log 2>/dev/null | head -1)
  tag=$(basename "$log" .log | sed "s/^$name\.//")
  lines=$(wc -l < "$log" 2>/dev/null || echo 0)
  flagged=$(grep -c 'flagged for possible' "$log" 2>/dev/null); flagged=${flagged:-0}
  commits=$(git -C "$P/repos/$name" rev-list --count HEAD 2>/dev/null || echo 0)
  state=running
  if grep -q '^exit=' "$log" 2>/dev/null; then state=$(grep '^exit=' "$log" | tail -1); fi
  files=$(ls "$P/repos/$name" 2>/dev/null | grep -v '^\.git$\|^PROMPT\.md$\|^\.gitignore$\|^__pycache__$' | tr '\n' ' ')
  printf '%-16s %-4s %-6s %-7s %-7s %-9s %s\n' "$name" "$tag" "$lines" "$flagged" "$commits" "$state" "$files"
done
