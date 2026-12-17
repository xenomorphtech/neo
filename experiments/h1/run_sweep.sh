#!/bin/sh
# H1 sweep (sequential on one GPU).  Output: experiments/results/h1_inversion.jsonl
PY=/home/sdancer/.hermes/cache/scratch/mlvenv/bin/python
cd "$(dirname "$0")"
OUT=../results/h1_inversion.jsonl
RUN="$PY h1_ann_inversion.py --out $OUT"
# A. msg, u=8, 3 varying words (2^24 inputs), 2^20 training rows (6 % coverage), test on unseen inputs
$RUN --task msg --u 8 --vary 3 --N 1048576 --R 1,2,3,4,5,6,7,8,9,10,12,16,24,64 --models emb --nulls 3 --transfer --epochs 20
$RUN --task msg --u 8 --vary 3 --N 1048576 --R 1,2,3,4,5,6,8,12,64 --models linear --nulls 2 --epochs 20
# C. msg, u=8, all 8 message words vary (2^64 inputs)
$RUN --task msg --u 8 --vary 8 --N 1048576 --R 1,2,3,4,5,6,7,8,10,12,16,24,64 --models emb --nulls 2 --transfer --epochs 20
# D. key recovery, u=8 (features: output + message; labels: the 64 secret-state bits)
$RUN --task key --u 8 --vary 8 --N 1048576 --R 1,2,3,4,5,6,8,12,64 --models emb --nulls 2 --epochs 20
# E. msg, u=32, one varying word (2^32 inputs, coverage 2^-12) and all eight
$RUN --task msg --u 32 --vary 1 --N 1048576 --R 1,2,3,4,5,6,7,8,10,12,16,64 --models emb --nulls 2 --transfer --epochs 20
$RUN --task msg --u 32 --vary 1 --N 1048576 --R 1,2,3,4,6,8,64 --models linear --nulls 1 --epochs 20
$RUN --task msg --u 32 --vary 8 --N 1048576 --R 1,2,3,4,5,6,8,12 --models emb --nulls 1 --epochs 20
# B. msg, u=8, 3 varying words, HALF the input space as training data (2^23 rows), interpolation on the rest
$RUN --task msg --u 8 --vary 3 --N 8388608 --R 3,4,5,6,8,12,64 --models emb --nulls 1 --epochs 8
echo SWEEP DONE
