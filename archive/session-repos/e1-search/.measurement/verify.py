"""Validate generated measurement tables before delivery."""
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path.cwd()))

import arx
from paths import base_block, signed_weight


def fields(line):
    return [field.strip() for field in line.split("|")[1:-1]]


def body(table):
    return [fields(line) for line in table.splitlines() if re.match(r"\| [0-9]+ \|", line)]


result = Path(sys.argv[1]).read_text()
layouts = ("A", "B", "C", "C₀")
rounds = list(range(1, 25))
path_part, rest = result.split("## First strict threshold crossing", 1)
threshold_part, rest = rest.split("## Realizability at width 32", 1)
sat_part, rest = rest.split("## Exhaustive width-five counts", 1)
small_part, rest = rest.split("## Uniform-state samples at width 32", 1)
sample_part, rest = rest.split("## Exact modes for selected pairs with two active rounds", 1)
exact_part, rest = rest.split("## Controls", 1)
control_part, positions_part = rest.split("## All byte positions", 1)

ref_costs, inputs = {}, {}
for layout, section in zip(layouts, path_part.split("### Layout ")[1:]):
    rows = body(section)
    assert [int(row[0]) for row in rows] == rounds
    ref_costs[layout] = []
    inputs[layout] = []
    for r, cost, xor_cost, block, output, profile, history in rows:
        r = int(r)
        ref_costs[layout].append(float(cost.lstrip("~")))
        assert float(cost.lstrip("~")) >= int(xor_cost.lstrip("~"))
        delta = tuple(int(x, 16) for x in output.strip("`").split())
        mask = [0] * 16
        for index, word in re.findall(r"w(\d+)=([0-9a-f]{8})", block):
            mask[int(index)] = int(word, 16)
        inputs[layout].append((mask, delta))
        assert any(mask[:r])
        assert layout != "A" or not any(mask[8:])
        assert layout != "C₀" or "b=0" in block
        assert layout not in ("C", "C₀") or sum(x.bit_count() for x in mask) == 1
        weights = [int(x) for x in profile.strip("`").split(",")]
        assert weights == [signed_weight(x) for x in delta]
        cumulative = [int(x) for x in history.strip("`").split(",")]
        assert len(cumulative) == r and cumulative[-1] == sum(weights)

table_thresholds = [fields(line) for line in threshold_part.splitlines()
                    if line.startswith(("| A ", "| B ", "| C ", "| C₀ "))]
for layout, *expected in table_thresholds:
    actual = [next((str(r) for r, cost in enumerate(ref_costs[layout], 1) if cost > value), "none")
              for value in (18.4, 32, 64, 128, 256)]
    assert actual == expected

base = base_block()
assert len(body(sat_part)) == 24
for r, layout, status, witness in body(sat_part):
    r = int(r)
    mask, delta = inputs[layout][r-1]
    assert status == "SAT"
    witness = tuple(int(x, 16) for x in witness.strip("`").split())
    x = arx.compress(witness, base, r)
    y = arx.compress(witness, tuple(x ^ dx for x, dx in zip(base, mask)), r)
    assert tuple((u-v) & arx.MASK for u,v in zip(x,y)) == delta

assert len(body(small_part)) == 8
assert len(body(sample_part)) == 15
assert len(body(exact_part)) == 3
for _, _, _, support, _, probability, exact_cost, modeled_cost, hits, _, _, interval in body(exact_part):
    assert (support, probability, exact_cost, modeled_cost) == ("256", "1/256", "8", "35")
    lo, hi = (float(x.replace(",","")) for x in interval.strip("[]").split(", "))
    assert lo < 4096 < hi

for layout, section in zip(layouts, control_part.split("### Layout ")[1:]):
    rows = body(section)
    assert [int(row[0]) for row in rows] == rounds
    assert [float(row[1].lstrip("~")) for row in rows] == ref_costs[layout]

for segment, subsection in enumerate(positions_part.split("### Rounds ")[1:]):
    rows = body(subsection)
    assert [int(row[0]) for row in rows] == list(range(64))
    assert all(len(row) == 9 for row in rows)
    for p, *entries in rows:
        for r, entry in enumerate(entries, segment*8+1):
            if r <= int(p)//4:
                assert entry == "0 @ 0 / 0"
assert len(positions_part.split("### Rounds ")) == 4
print("All result rows, score crossings, profiles, witness outputs and byte coverage validated.")
