# Continuation brief (fresh session, same repo)

A previous session on this repository was interrupted twice by client-side turn interruptions (not
by anything you did). Salvaged work you may reuse ONLY after checking it against this brief:
`run.py`, `tables.py`, `.work/kernel.cpp` (a native exact-counting kernel), `.work/kernel` (binary),
`results/tables_u3.json` (u = 3 tables, both scalings), `.work/*_done.json`. The background `exact`
run from that session was stuck and has been killed; nothing of yours is running.

## Hard constraints (the reason the earlier turns died)
- NEVER run a command longer than ~5 seconds in the foreground exec. Start every long computation
  with `nohup <cmd> > .work/<name>.log 2>&1 < /dev/null &` and poll it with short `tail`/`ps` execs,
  optionally with `sleep 4` between polls. Write a per-cell done-file so partial progress survives.
- Commit after each completed item.

## Remaining items (in order)
1. u = 4 exact tables: all 2^32 states, both scalings, every bit b of the changed word, r = 1..5,
   with the native kernel (`--selftest` of arxw.py must print OK first). Run in the background with
   ≤ 8 threads; if the projected wall time exceeds 40 minutes, restrict to r = 1..4 and say so in
   RESULTS.md. → results/tables_u4.json.
2. u = 5 (class counting if affordable, otherwise 2^26 sampled states with the binomial standard
   error of p_max) and u = 6, 7, 8 (2^24 sampled) → results/tables_u5.json … tables_u8.json.
3. Width-curve fits p_max(u) ≈ 2^(−c·u + k) per (r, b) over u = 3..8, with residuals; list the (r, b)
   whose p_max does not decrease with u.
4. Projection-set check at r = 2 (`ARX.projection`): p_max against |P1| + |P0| and the overlap;
   check the formula 2^(−(|P1| + |P0| + 1)) and report every case where it fails and why.
5. Base-block dependence at r = 3, u = 4: three base blocks; total variation distance between the
   three offset distributions.
6. Reference check of the enumeration code on a seeded random table at u = 4 (as in PROMPT.md task 7).
7. RESULTS.md (one table per u: r, b, −log2 p_max, support, −log2 P2, entropy, c; every number
   labelled exact / sampled) and REPORT.md (five sentences on the scaling of p_max with u).

Everything else in PROMPT.md (the object, the statistics, the deliverable formats) stands.
