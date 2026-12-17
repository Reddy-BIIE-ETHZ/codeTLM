#!/usr/bin/env python3
"""Gate 26 repair (ALPS login node, CPU): the one-body join of gate26_score.py used a filter that matched no line ('"|v' instead of '|v'). This script joins the gate 12 scores of the held-out variants to the rows of variants_held_scores.npz and writes onebody.npz (cond, unc, ntok in the row order of that file).
    python3 gate26_onebody.py SCORES_NPZ OUT_NPZ"""
import glob, json, sys
import numpy as np
C = "/path/to/codetlm_root"; keys = np.load(sys.argv[1])["key"]; kix = {k: i for i, k in enumerate(keys)}
cond = np.full(len(keys), np.nan, np.float32); unc = cond.copy(); nt = cond.copy(); n = 0
for fn in sorted(glob.glob(C + "/gate12/scores/scores_*.jsonl")):
    for line in open(fn):
        if "|vscan" not in line and "|vlib" not in line: continue
        r = json.loads(line); i = kix.get(r["key"])
        if i is not None: cond[i], unc[i], nt[i] = r["cond"], r["unc"], r["n"]; n += 1
print("one-body found", n, "of", len(keys)); np.savez_compressed(sys.argv[2], cond=cond, unc=unc, ntok=nt)
