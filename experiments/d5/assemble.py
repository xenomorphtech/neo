"""Merge the partial solver outputs (characteristic search, trail census, one-shot queries) into
experiments/results/d5_diffsearch.json and delete the temporaries."""
from __future__ import annotations

import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(os.path.dirname(HERE), "results")
MAIN = os.path.join(RES, "d5_diffsearch.json")


def main():
    d = {}
    if os.path.exists(MAIN):
        with open(MAIN) as f:
            d = json.load(f)
    for tmp, key in (("d5_charsearch_tmp.json", "characteristic"), ("d5_census_tmp.json", "census"),
                     ("d5_oneshot_tmp.json", "oneshot")):
        p = os.path.join(RES, tmp)
        if os.path.exists(p):
            with open(p) as f:
                t = json.load(f)
            if key in t:
                d[key] = t[key]
            os.remove(p)
    with open(MAIN, "w") as f:
        json.dump(d, f, indent=1)
    print("merged into", MAIN, "keys:", sorted(d.keys()))


if __name__ == "__main__":
    main()
