#!/bin/sh
# H1 follow-up (runs after run_sweep.sh): weak-correlation learners (linear, additive, regularised MLP),
# extra seeds and the transfer control at the 5–12 active-round band.
PY=/home/sdancer/.hermes/cache/scratch/mlvenv/bin/python
cd "$(dirname "$0")"
while pgrep -f run_sweep.sh > /dev/null; do sleep 30; done
OUT=../results/h1_inversion.jsonl
RUN="$PY h1_ann_inversion.py --out $OUT"
$RUN --task msg --u 8 --vary 3 --N 1048576 --R 5,6,7,8,9,10,12 --models linear,add --seeds 0,1,2 --nulls 3 --transfer --epochs 20
$RUN --task msg --u 8 --vary 3 --N 1048576 --R 5,6,7,8,9,10 --models embreg --seeds 0 --nulls 2 --transfer --epochs 20
$RUN --task msg --u 8 --vary 3 --N 1048576 --R 9,7 --models emb --seeds 1,2 --nulls 0 --transfer --epochs 20
$RUN --task msg --u 8 --vary 8 --N 1048576 --R 6,7,8,9,10,12 --models linear,add --seeds 0,1 --nulls 2 --transfer --epochs 20
$RUN --task msg --u 32 --vary 1 --N 1048576 --R 4,5,6,7,8,10,12 --models add --seeds 0 --nulls 2 --transfer --epochs 20
$RUN --task key --u 8 --vary 8 --N 1048576 --R 2,3,4,5,6,8 --models linear,add --seeds 0 --nulls 1 --epochs 20
$RUN --task msg --u 8 --vary 3 --N 8388608 --R 7 --models emb --seeds 0 --nulls 0 --epochs 8
echo FOLLOWUP DONE
