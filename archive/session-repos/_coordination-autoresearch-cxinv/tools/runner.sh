#!/bin/bash
# Sequential experiment queue for the single GPU.
#   ~/.hermes/cache/scratch/ar-queue/pending/<nn>-<tag>.q   each file: <workdir>|<tag>|<description>
# The runner takes the lowest-numbered pending file, runs exp.py in that workdir, moves the
# file to done/.  Idles while pending/ is empty.  Stops when a file named STOP exists.
Q=~/.hermes/cache/scratch/ar-queue
mkdir -p $Q/pending $Q/done
LOG=$Q/queue.log
echo "=== queue start $(date +%H:%M:%S) pid $$" >> $LOG
while [ ! -e $Q/STOP ]; do
  f=$(ls $Q/pending/*.q 2>/dev/null | sort | head -1)
  if [ -z "$f" ]; then sleep 15; continue; fi
  line=$(head -1 "$f")
  WD=${line%%|*}; rest=${line#*|}; TAG=${rest%%|*}; DESC=${rest#*|}
  echo "=== $(date +%H:%M:%S) START $WD [$TAG] $DESC" >> $LOG
  (cd "$WD" && .venv/bin/python exp.py --desc "$DESC" --tag "$TAG" >> "$LOG" 2>&1)
  echo "=== $(date +%H:%M:%S) END   $WD [$TAG]" >> $LOG
  mv "$f" $Q/done/
done
echo "=== queue stop $(date +%H:%M:%S)" >> $LOG
