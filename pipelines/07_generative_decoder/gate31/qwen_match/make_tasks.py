#!/usr/bin/env python3
"""P8 internal check (1 December 2026): Qwen2.5-Coder-7B (base) on the 460 problems of E with the sampler of the decoder (temperature 0.8, top-p 0.95, 512 new tokens), 100 samples per problem.
Writes ROOT/statements.jsonl (the statements of E, order of E_uids.json) and ROOT/tasks.jsonl: 4 shards of 115 problems x 13 draw tasks (12 of 8 draws and one of 4 = 100 draws per problem).
    python3 make_tasks.py GATE2_STATEMENTS E_UIDS_JSON ROOT"""
import json, os, sys
stm, euf, root = sys.argv[1:4]; E = json.load(open(euf)); os.makedirs(root, exist_ok=True)
S = {}
for l in open(stm):
    r = json.loads(l)
    if r["uid"] in set(E): S[r["uid"]] = r
assert len(S) == len(E) == 460, (len(S), len(E))
with open(root + "/statements.jsonl", "w") as f:
    for u in E: f.write(json.dumps(S[u]) + "\n")
tasks = []
for sh in range(4):
    for ti in range(13):
        tasks.append({"id": "qwen7b_T08_s%d_%02d" % (sh, ti), "lineage": "qwen7b", "temp_index": ti, "temperature": 0.8, "start": sh * 115, "end": (sh + 1) * 115, "k": 8 if ti < 12 else 4})
with open(root + "/tasks.jsonl", "w") as f:
    for t in tasks: f.write(json.dumps(t) + "\n")
print("tasks", len(tasks), "samples", sum((t["end"] - t["start"]) * t["k"] for t in tasks))
