#!/usr/bin/env python3
"""Exit 1 unless every task of the queue has a done record and a complete output file. python3 check_complete.py ROOT"""
import json, os, sys
root = sys.argv[1]
T = [json.loads(l) for l in open(root + "/tasks.jsonl")]
missing = [t["id"] for t in T if not os.path.exists("%s/done/%s.json" % (root, t["id"])) or not os.path.exists("%s/out/%s.jsonl" % (root, t["id"]))]
bad = []
for t in T:
    if t["id"] in missing: continue
    n = sum(1 for _ in open("%s/out/%s.jsonl" % (root, t["id"])))
    if n != (t["end"] - t["start"]) * t["k"]:
        bad.append((t["id"], n))
print("tasks", len(T), "missing", len(missing), "wrong size", len(bad), missing[:5], bad[:5])
sys.exit(0 if not missing and not bad else 1)
