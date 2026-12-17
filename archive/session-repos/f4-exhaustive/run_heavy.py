"""Coordinator heavy-memory finish (run outside the 4 GiB worker cgroup, under a 16 GB scope):
reference() (one dense 2^32 uint8 histogram, ~4 GB), then the exact u=4, R=64 row (three dense
histograms, ~10 GB, ~2^32 evaluations), then aggregates, render, commit."""
import sys, json, subprocess, time
sys.path.insert(0, '.')
import exhaustive as E

def commit(msg):
    subprocess.run(['git', 'add', '-A'], check=True)
    subprocess.run(['git', '-c', 'user.name=coordinator', '-c', 'user.email=coordinator@local', 'commit', '-q', '-m', msg], check=False)

t0 = time.time()
if not (E.RESULT / 'reference.json').exists():
    E.reference(); commit('Seeded independent-table reference at u=4 (dense 2^32 histogram, run under 16 GB scope)')
    print(json.dumps(dict(step='reference', seconds=round(time.time() - t0))), flush=True)
if not (E.RESULT / 'u4_R64.json').exists():
    t1 = time.time(); E.measure(4, 64, workers=8)
    commit('Exact u=4, R=64 row (all 2^32 secrets; three dense histograms; run under 16 GB scope)')
    print(json.dumps(dict(step='u4_R64', seconds=round(time.time() - t1))), flush=True)
E.aggregate(4, (5, 6, 64), False)
E.render()
commit('Aggregate u=4 with the exact R=64 row; re-render RESULTS.md/REPORT.md')
print('HEAVY OK', round(time.time() - t0), 's', flush=True)
