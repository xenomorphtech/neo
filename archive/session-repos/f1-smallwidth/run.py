"""Reproduce the measurements using at most eight native worker threads."""
import argparse
import json
from pathlib import Path
import time

from tables import ROOT, run_case


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--widths', nargs='+', type=int, default=list(range(3, 9)))
    parser.add_argument('--threads', type=int, default=8)
    parser.add_argument('--max-r', type=int, choices=(4,5), default=5)
    parser.add_argument('--j', type=int, default=8)
    args = parser.parse_args()
    if not 1 <= args.threads <= 8:
        parser.error('threads must be between 1 and 8')
    for u in args.widths:
        started = time.monotonic()
        rows = []
        for scale in ('floor', 'round'):
            for b in range(u):
                print(f'start u={u} scale={scale} b={b}', flush=True)
                rows.extend(run_case(u, scale, b, j=args.j, threads=args.threads, max_r=args.max_r))
                print(f'finished u={u} scale={scale} b={b}', flush=True)
        data = dict(u=u, injection_word=args.j, evaluated_rounds=f'{args.j}+r',
                    state_convention='uniform immediately after injection round; paired a,e shifted',
                    bit_convention='absolute word bit, least significant = 0',
                    batch_limit=1 << 24, threads=args.threads, max_r=args.max_r,
                    wall_seconds=time.monotonic()-started, rows=rows)
        destination = ROOT / 'results' / f'tables_u{u}.json'
        destination.parent.mkdir(exist_ok=True)
        temporary = destination.with_suffix('.tmp')
        temporary.write_text(json.dumps(data, indent=2)+'\n')
        temporary.replace(destination)


if __name__ == '__main__':
    main()
