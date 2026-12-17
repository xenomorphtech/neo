#!/bin/bash
# Sequential experiment queue for the single GPU (v2: entries may pin a git sha).
#   ~/.hermes/cache/scratch/ar-queue/pending/<nn>-<tag>.q
#   each file: <workdir>|<git-sha or ->|<tag>|<description>
# The runner checks out <sha> in <workdir> (if not '-'), runs exp.py there, moves the file to done/.
# Idles while pending/ is empty.  Stops when a file named STOP exists.
Q=~/.hermes/cache/scratch/ar-queue
mkdir -p $Q/pending $Q/done
LOG=$Q/queue.log
echo "=== queue(v2) start $(date +%H:%M:%S) pid $$" >> $LOG
while [ ! -e $Q/STOP ]; do
  f=$(ls $Q/pending/*.q 2>/dev/null | sort | head -1)
  if [ -z "$f" ]; then sleep 15; continue; fi
  line=$(head -1 "$f")
  WD=${line%%|*}; rest=${line#*|}; SHA=${rest%%|*}; rest=${rest#*|}; TAG=${rest%%|*}; DESC=${rest#*|}
  if [ "$SHA" != "-" ]; then git -C "$WD" checkout -q "$SHA" || { echo "checkout $SHA failed in $WD" >> $LOG; mv "$f" $Q/done/; continue; }; fi
  echo "=== $(date +%H:%M:%S) START $WD @${SHA:0:7} [$TAG] $DESC" >> $LOG
  (cd "$WD" && .venv/bin/python exp.py --desc "$DESC" --tag "$TAG" >> "$LOG" 2>&1)
  echo "=== $(date +%H:%M:%S) END   $WD [$TAG] $(tail -1 $WD/results.tsv | cut -f2,4)" >> $LOG
  mv "$f" $Q/done/
done
echo "=== queue stop $(date +%H:%M:%S)" >> $LOG
