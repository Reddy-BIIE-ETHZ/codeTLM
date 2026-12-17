#!/usr/bin/env python3
"""P8 gate 31: the references of a source (programs that pass the training assay) as a jsonl of {uid, lineage, draw, code}.
    python3 p8_refs.py QUEUE_DIR ASSAY_DIR OUT_JSONL"""
import glob, json, sys
q, a, out = sys.argv[1:4]; ok = set()
for l in open(a + "/labels.jsonl"):
    r = json.loads(l)
    if r["train"]: ok.add((r["uid"], r["lineage"], r["draw"]))
n = 0
with open(out, "w") as f:
    for fn in sorted(glob.glob(q + "/out/*.jsonl")):
        for l in open(fn):
            if '"code"' not in l: continue
            r = json.loads(l)
            if (r["uid"], r["lineage"], r["draw"]) in ok: f.write(json.dumps({k: r[k] for k in ("uid", "lineage", "draw", "code")}) + "\n"); n += 1
assert n == len(ok), (n, len(ok)); print("references", n)
