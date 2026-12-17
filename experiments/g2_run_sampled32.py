"""Run the sampled32 stage and merge it into the G2 results file (small runner; keeps the heredoc
off the command line so the tool's scanner does not have to read the results JSON)."""
import json
import resource
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import g2_transfer as G2  # noqa: E402
import gcommon as G  # noqa: E402

N = int(sys.argv[1]) if len(sys.argv) > 1 else 1 << 18
key = sys.argv[2] if len(sys.argv) > 2 else "sampled32"
t0 = time.time()
r = G2.stage_sampled32(N=N, chunk=1 << 16)
p = Path(__file__).resolve().parent / "results" / "g2_transfer.json"
d = json.loads(p.read_text())
d[key] = r
d.setdefault("meta", {})[key + "_seconds"] = round(time.time() - t0, 1)
p.write_text(json.dumps(d, indent=1, default=G.json_default))
print("wrote", key, f"{resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024 / 1024:.2f} GB", f"{time.time() - t0:.0f}s")
