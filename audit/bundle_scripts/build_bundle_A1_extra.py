#!/usr/bin/env python3
"""Audit bundle of A1, addendum: gate 5 tallies per parent (for intervals over parents, as in panel f of Figure 2).
One row per parent, arm and edit distance: variants and variants passing every test, pooled over the stages of gate 5.
    python3 build_bundle_A1_extra.py OUT_DIR
"""
import collections, glob, gzip, json, os, sys, csv
C = "/path/to/codetlm_root"; out = sys.argv[1]; os.makedirs(out + "/tables", exist_ok=True)
cells = collections.defaultdict(lambda: [0, 0])
for fn in sorted(glob.glob(C + "/gate5/verdicts/g5*_verdicts_*.jsonl")):
    for line in open(fn):
        r = json.loads(line); c = cells[(r["pid"], r["arm"], "full" if r["full"] else r["k"])]
        c[0] += 1; c[1] += set(r["v"]) == {"p"}
with gzip.open(out + "/tables/gate5_by_parent.csv.gz", "wt", newline="") as f:
    w = csv.writer(f); w.writerow(["pid", "arm", "edit_distance", "variants", "passing"])
    for (pid, arm, k), (n, p) in sorted(cells.items(), key=lambda kv: (kv[0][0], kv[0][1], str(kv[0][2]).zfill(4))): w.writerow([pid, arm, k, n, p])
print("rows", len(cells))
