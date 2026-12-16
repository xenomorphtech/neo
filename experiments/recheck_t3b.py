"""Re-check of the single marginal statistic from the main run.

In `results/main.json` the byte-level Walsh-Hadamard scan (T3b) reported max z = 5.12
(expected maximum of 8192 standard normals is about 4.25).  A genuine structural bias
reproduces at the same (output bit, input byte, mask) across seeds; a multiple-comparison
fluctuation does not.  This script reruns T3b on fresh seeds and prints the argmax.
"""
import hashlib
import json
import math
import sys

import numpy as np

sys.path.insert(0, ".")
import study as S  # noqa: E402

n = 2 ** int(sys.argv[1]) if len(sys.argv) > 1 else 2 ** 20
seeds = [int(x) for x in sys.argv[2:]] or [7, 8, 9]
keys = S.key_pool(256, 999)
out = []
for seed in seeds:
    data = S.sample(S.REAL, n, keys, seed)
    rt = S.to_bits(data["rand"])
    res = S.byte_affine_correlation(rt, data["t"])
    out.append({"seed": seed, **res})
    print(f"seed {seed}: max|bias|={res['max_abs_bias']:.5f} max z={res['max_z']:.2f} "
          f"argmax (bit, byte, u)={res['argmax_(bit, byte, u)']}")
with open("results/t3b_seeds.json", "w") as f:
    json.dump(out, f, indent=1)
