"""Deduplicate results/sweep_v2.jsonl (an un-skipped rerun appended duplicate rows): keep the first
row per (u, r, inj, seed, feature, model)."""
import json
src = 'results/sweep_v2.jsonl'
rows = [json.loads(l) for l in open(src) if l.strip()]
seen = set(); out = []
for r in rows:
    k = (r['u'], r['r'], r['inj'], r['seed'], r['feature'], r['model'])
    if k in seen:
        continue
    seen.add(k); out.append(r)
with open(src, 'w') as f:
    for r in out:
        f.write(json.dumps(r) + '\n')
print(f"dedup: {len(rows)} -> {len(out)} rows; u=8 task keys "
      f"{len({(r['r'], r['inj'], r['seed']) for r in out if r['u'] == 8})}, u=32 "
      f"{len({(r['r'], r['inj'], r['seed']) for r in out if r['u'] == 32})}")
