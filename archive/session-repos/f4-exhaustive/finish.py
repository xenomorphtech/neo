"""Coordinator finish script: the session's pipeline was OOM-killed at u=4, R=64 (three 2^32 histograms).
Runs the remaining affordable steps: u=5 sampled rows, aggregates (u=4 without R=64), reference, render.
"""
import sys, json, subprocess
sys.path.insert(0, '.')
import exhaustive as E

P = '/home/sdancer/neo/.venv/bin/python'
for R in (6, 8, 64):
    target = E.RESULT / f'u5_R{R}_sample.json'
    if not target.exists():
        E.measure(5, R, 4, sample=1 << 24)
        subprocess.run(['git', 'add', 'results'], check=True)
        subprocess.run(['git', 'commit', '-m', f'Record width 5 rounds {R} sampled measurements'], check=True)
E.aggregate(3, E.ROUNDS, False)
E.aggregate(4, (6,), False)          # R=64 at u=4 not run: memory (see REPORT.md)
E.aggregate(5, (6, 8, 64), True)
subprocess.run(['git', 'add', 'results'], check=True)
subprocess.run(['git', 'commit', '-m', 'Complete width 3/4/5 measurement tables (u4 R=64 omitted: memory)'], check=True)
if (E.RESULT / 'reference.json').exists() or '--with-reference' in sys.argv:
    if not (E.RESULT / 'reference.json').exists():
        E.reference()   # one 2^32-entry histogram (~16 GB): run only when memory allows
E.render()
subprocess.run(['git', 'add', '-A'], check=True)
subprocess.run(['git', 'commit', '-m ' if False else '-m', 'Reference check, RESULTS.md and REPORT.md (coordinator finish after OOM at u4 R64)'], check=True)
print('FINISH OK')
