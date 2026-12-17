#!/usr/bin/env python3
"""Gate 2, step 1. Split the repertoire into tasks and write the statements file.
A task is one lineage, one temperature and one slice of the problems, sized to about one GPU-hour at the rate measured in the lineage screen.
Eight draws per problem per task; two temperatures (0.6 and 1.0), so 16 draws per problem and lineage. Tasks are ordered with the slowest
lineage first so that the short tasks fall at the end of the queue.
    python3 make_tasks.py PROBLEMS_GATE1_ALL.jsonl ROOT
"""
import json, math, os, sys
problems, root = sys.argv[1:3]
L = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "lineages.json")))
os.makedirs(root, exist_ok=True)
uids = []
with open(root + "/statements.jsonl", "w") as f:
    for line in open(problems):
        r = json.loads(line)
        uids.append(r["uid"])
        f.write(json.dumps({"uid": r["uid"], "source": r["source"], "statement": r["statement"]}) + "\n")
tasks = []
for lin, c in L.items():
    shard = max(16, min(400, int(c["rate"] / 8)))
    for ti, temp in enumerate((0.6, 1.0)):
        for k, s in enumerate(range(0, len(uids), shard)):
            tasks.append({"id": "%s_T%d_%03d" % (lin, ti, k), "lineage": lin, "temp_index": ti, "temperature": temp, "start": s, "end": min(s + shard, len(uids)), "k": 8})
with open(root + "/tasks.jsonl", "w") as f:
    for t in tasks:
        f.write(json.dumps(t) + "\n")
by = {}
for t in tasks:
    by.setdefault(t["lineage"], [0, 0])[0] += 1; by[t["lineage"]][1] += (t["end"] - t["start"]) * t["k"]
print("problems", len(uids), "tasks", len(tasks), {k: v for k, v in by.items()}, "samples", sum(v[1] for v in by.values()))
