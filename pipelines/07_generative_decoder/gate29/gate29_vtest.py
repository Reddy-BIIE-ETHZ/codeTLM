#!/usr/bin/env python3
"""Sanity test of gate29_verify.py: known passing programs of three held-out problems of the table, and the same programs with a broken line, written as a generation file."""
import glob, json, sys
C = "/path/to/codetlm_root"; out = sys.argv[1]; split = json.load(open(C + "/gate6/out_v2/split_v2.json")); pools = json.load(open(C + "/gate19/pools.json"))[:3]; need = {k: p["uid"] for p in pools for j, k in enumerate(p["keys"][:112]) if p["kind"][j] == "pass"}
bad = {k: p["uid"] for p in pools for j, k in enumerate(p["keys"][:112]) if p["kind"][j] == "wa"}; code = {}
for fn in sorted(glob.glob(C + "/gate2/queue/out/*.jsonl")):
    for line in open(fn):
        if '"code"' not in line: continue
        r = json.loads(line); k = "%s|%s|%d" % (r["uid"], r["lineage"], r["draw"])
        if k in need or k in bad: code[k] = r["code"]
rows = []
for p in pools:
    good = [code[k] for k in need if need[k] == p["uid"]]; wa = [code[k] for k in bad if bad[k] == p["uid"]][:10]; rows.append({"uid": p["uid"], "pop": "test", "seed": 0, "programs": good + wa + ["def f(:\n pass"], "n_good": len(good), "n_wrong": len(wa)})
open(out, "w").write("\n".join(json.dumps(r) for r in rows) + "\n"); print([(r["uid"], r["n_good"], r["n_wrong"]) for r in rows])
