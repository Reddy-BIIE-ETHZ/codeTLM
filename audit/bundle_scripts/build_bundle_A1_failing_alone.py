#!/usr/bin/env python3
"""Audit bundle of A1, addendum after the audit: gate 5 counts by the number of edits that failed alone.
One row per stage, arm, edit distance and number of edits in the variant that did not pass every test when made alone (k - na): variants, and variants passing every test.
This is the table needed to check the rescue statement of the gate 5 report (an edit that fails alone is rescued by its partners in a small share of combinations).
    python3 build_bundle_A1_failing_alone.py OUT_DIR
"""
import collections, csv, glob, json, os, sys
C = "/path/to/codetlm_root"; out = sys.argv[1]; os.makedirs(out + "/tables", exist_ok=True)
cells = collections.defaultdict(lambda: [0, 0])
for fn in sorted(glob.glob(C + "/gate5/verdicts/g5*_verdicts_*.jsonl")):
    stage = "s3" if "g5s3" in fn else "s2" if "g5s2" in fn else "s1"
    for line in open(fn):
        r = json.loads(line); c = cells[(stage, r["arm"], "full" if r["full"] else str(r["k"]), r["k"] - r["na"])]
        c[0] += 1; c[1] += set(r["v"]) == {"p"}
with open(out + "/tables/gate5_by_failing_alone.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["stage", "arm", "edit_distance", "edits_failing_alone", "variants", "passing"])
    for k in sorted(cells, key=lambda k: (k[0], k[1], k[2].zfill(4), k[3])): w.writerow(list(k) + cells[k])
print("rows", len(cells))
