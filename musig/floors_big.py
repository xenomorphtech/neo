"""Large-N birthday cells for floors.py, one cell per invocation (foreground-friendly).

    python floors_big.py VARIANT R LOG2N      → appends the cell to results/floors.json
"""
import json
import math
import os
import resource
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import floors as F  # noqa: E402

if __name__ == "__main__":
    variant, R, log2n = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    N = 1 << log2n
    t0 = time.time()
    rec = F.run_variant(variant, R, N, 20261216, False, True)
    out_path = os.path.join(F.RESULTS, "floors.json")
    data = json.load(open(out_path)) if os.path.exists(out_path) else {"cells": []}
    data["cells"] = [c for c in data["cells"] if not (c["variant"] == variant and c["rounds"] == R and c["N"] == N)]
    data["cells"].append(rec)
    with open(out_path, "w") as f:
        json.dump(data, f, indent=1)
    h2 = rec["H2_bits"]
    print(f"{variant} R={R} N=2^{log2n}: distinct={rec['distinct']} pairs={rec['colliding_pairs']:.0f} "
          f"H2={h2 if h2 is None else round(h2, 2)} (upper {rec['P2_upper_95'] and round(-math.log2(rec['P2_upper_95']), 2)}) "
          f"multi-runs={rec['patterns_with_count_ge2']} top-q={dict(list(rec['top_q_mass'].items())[:5])} "
          f"{rec['seconds']}s peakRSS={resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024}MB")
