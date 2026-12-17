#!/bin/sh
# H1 series B (re-run after the OOM): half of the 2^24-input table as training data, test on unseen inputs.
PY=/home/sdancer/.hermes/cache/scratch/mlvenv/bin/python
cd "$(dirname "$0")"
while pgrep -f run_followup.sh > /dev/null; do sleep 30; done
$PY h1_ann_inversion.py --out ../results/h1_inversion.jsonl --task msg --u 8 --vary 3 --N 8388608 --R 4,5,6,7,8,12,64 --models emb --seeds 0 --nulls 0 --epochs 8
echo B DONE
