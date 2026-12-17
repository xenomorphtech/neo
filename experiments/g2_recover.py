"""Recover the pass-A numbers of sampled32 from the stage log (the process was killed in pass B
before the JSON write) and store them; then run pass B alone at a small N."""
import ast
import json
import re
import sys
from pathlib import Path

E = Path(__file__).resolve().parent
sys.path.insert(0, str(E))
import gcommon as G  # noqa: E402

log = (E / "results" / "g2_sampled32.log").read_text().splitlines()
pat = re.compile(r"sampled32 r=(\d+): single max ([0-9.e+-]+) \(([0-9.]+) sd\) at (\{.*?\}); anchor max ([0-9.e+-]+); uni max ([0-9.e+-]+) \(([0-9.]+) sd\); null (\S+) sd")
per_r = {}
for line in log:
    m = pat.search(line)
    if not m:
        continue
    r = int(m.group(1))
    null = None if m.group(8) in ("n/a", "None") else float(m.group(8))
    per_r[r] = dict(max_single=float(m.group(2)), max_single_ratio=float(m.group(3)), argmax_single=ast.literal_eval(m.group(4)),
                    anchor_chord_max=float(m.group(5)), uniform_chord_max=float(m.group(6)), uniform_chord_ratio=float(m.group(7)),
                    null_ratio=null)
p = E / "results" / "g2_transfer.json"
d = json.loads(p.read_text())
d["sampled32_passA"] = dict(N=1 << 18, recovered_from_log=True, per_r={str(k): v for k, v in sorted(per_r.items())})
p.write_text(json.dumps(d, indent=1, default=G.json_default))
print("recovered", len(per_r), "rounds:", sorted(per_r))
