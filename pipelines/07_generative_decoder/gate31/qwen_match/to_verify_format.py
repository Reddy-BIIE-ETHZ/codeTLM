#!/usr/bin/env python3
"""P8 internal check (1 December 2026): groups the 46,000 samples of the matched Qwen2.5-Coder-7B run (results/gate31/qwen_match/out/*.jsonl, as written by qwen_worker.py) by problem into the input format of
scripts/gate29/gate29_verify.py: one row per problem {uid, pop "E", seed 0, programs [100 programs]}, programs ordered by (task id, draw). Asserts 460 problems x 100 samples and that every task of tasks.jsonl is present.
    python3 to_verify_format.py ROOT OUT_JSONL"""
import json, sys, collections
root, out = sys.argv[1:3]; tasks = [json.loads(l) for l in open(root + "/tasks.jsonl")]; by = collections.defaultdict(list)
for t in sorted(tasks, key=lambda t: t["id"]):
    rows = [json.loads(l) for l in open("%s/out/%s.jsonl" % (root, t["id"]))]; assert len(rows) == (t["end"] - t["start"]) * t["k"], t["id"]
    for r in sorted(rows, key=lambda r: (r["uid"], r["draw"])): by[r["uid"]].append(r["code"])
assert len(by) == 460 and all(len(v) == 100 for v in by.values()), (len(by), {len(v) for v in by.values()})
E_uids = None
with open(out, "w") as f:
    for u, v in by.items(): f.write(json.dumps({"uid": u, "pop": "E", "seed": 0, "programs": v}) + "\n")
print("written", out, len(by), "problems x", 100)
