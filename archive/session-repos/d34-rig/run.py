#!/usr/bin/env python3
"""Reproduce every measurement: /home/sdancer/neo/.venv/bin/python run.py"""
import os
from pathlib import Path

os.chdir(Path(__file__).resolve().parent)

# Set these before importing numpy; all work is vectorised on one CPU thread.
for name in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'NUMEXPR_NUM_THREADS'):
    os.environ[name] = '1'

import arxref
import measure

if __name__ == '__main__':
    arxref.self_test()
    measure.execute()
