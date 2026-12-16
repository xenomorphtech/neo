"""Null calibration of the T3b statistic on a synthetic true null.

Runs `study.byte_affine_correlation` on (bits, bytes) drawn uniformly with numpy's RNG
(independent of any hash).  If the synthetic max z is also ~5.2, the statistic's null is
mis-calibrated (test artefact); if it is ~3.8, the real-hash data deviates from the null.
"""
import sys

import numpy as np

sys.path.insert(0, ".")
import study as S  # noqa: E402

n = 2 ** int(sys.argv[1]) if len(sys.argv) > 1 else 2 ** 20
for seed in [1, 2, 3]:
    rng = np.random.default_rng(seed)
    rand_bits = rng.integers(0, 2, size=(n, 256), dtype=np.uint8)
    t_bytes = rng.integers(0, 256, size=(n, 32), dtype=np.uint8)
    res = S.byte_affine_correlation(rand_bits, t_bytes)
    print(f"synthetic seed {seed}: max|bias|={res['max_abs_bias']:.5f} max z={res['max_z']:.2f} "
          f"argmax={res['argmax_(bit, byte, u)']}")
