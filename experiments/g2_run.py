"""Small runner: python g2_run.py <stage> [results_key] [kwargs as k=v] — merges the stage output into
the G2 results JSON (keeps the results path off the command line for the tool scanner)."""
import json
import resource
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import g2_transfer as G2  # noqa: E402
import gcommon as G  # noqa: E402

stage = sys.argv[1]
key = sys.argv[2] if len(sys.argv) > 2 else stage
kw = {}
for a in sys.argv[3:]:
    k, v = a.split("=", 1)
    kw[k] = int(v)
t0 = time.time()
r = getattr(G2, "stage_" + stage)(**kw)
p = Path(__file__).resolve().parent / "results" / "g2_transfer.json"
d = json.loads(p.read_text())
d[key] = r
d.setdefault("meta", {})[key + "_seconds"] = round(time.time() - t0, 1)
p.write_text(json.dumps(d, indent=1, default=G.json_default))
print("wrote", key, f"{resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024 / 1024:.2f} GB", f"{time.time() - t0:.0f}s")
