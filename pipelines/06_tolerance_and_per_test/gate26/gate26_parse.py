#!/usr/bin/env python3
"""Gate 26 addendum (ALPS, CPU): does each held-out variant parse as Python (the cheapest check of continuous integration)? Writes parse.npz (ok flag in the row order of variants_held_scores.npz).
Interpreter: the committed `results/gate26/parse.npz` was made with Python 3.12.12 (uenv pytorch/v2.9.1:v2), the interpreter that runs the tests (rerun of 29 November 2026, after audit A4). The first run, on the login node, used the system Python 3.6.15, which rejects newer syntax (2,011 of 356,622 flags differ); its flags are kept as `parse_py36.npz` and its tables as `gate26_tables_parse_py36.md`.
    python3 gate26_parse.py SCORES_NPZ OUT_NPZ"""
import glob, json, sys, warnings
import numpy as np
warnings.simplefilter("ignore")
C = "/path/to/codetlm_root"; keys = np.load(sys.argv[1])["key"]; kix = {k: i for i, k in enumerate(keys)}; ok = np.zeros(len(keys), bool); seen = np.zeros(len(keys), bool)
for fn in sorted(glob.glob(C + "/gate11/variants/variants_[0-9]*.jsonl")):
    for line in open(fn):
        r = json.loads(line); k = "%s|%s|%d" % (r["uid"], r["lineage"], r["draw"]); i = kix.get(k)
        if i is None: continue
        seen[i] = True
        try: compile(r["code"], "<variant>", "exec"); ok[i] = True
        except Exception: ok[i] = False
print("seen", seen.sum(), "of", len(keys), "parse ok share", ok[seen].mean()); np.savez_compressed(sys.argv[2], ok=ok, seen=seen)
