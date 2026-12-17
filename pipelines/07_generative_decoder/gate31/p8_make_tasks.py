#!/usr/bin/env python3
"""P8 gate 31: tasks of stage 1, round R: new draws of the cached open lineages on the training problems of the strata hard and unsolved of split v3 (7,204 problems).
K draws per temperature (0.6 and 1.0) and lineage, so 2K per problem and lineage; the draw index is offset by DRAW_OFFSET (100 for round 1) so that keys never meet those of the table.
    python3 p8_make_tasks.py PROBLEMS_GATE1_ALL.jsonl SPLIT_V3 ROOT K"""
import json, os, sys
problems, splitf, root, K = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
UIDS = set(json.load(open(os.environ["UIDS"]))) if os.environ.get("UIDS") else None      # rounds 2 and later: the problems that still have fewer than 3 audit hits
L = json.load(open("/path/to/codetlm_root/gate2/lineages.json")); v3 = json.load(open(splitf)); os.makedirs(root, exist_ok=True); uids = []
with open(root + "/statements.jsonl", "w") as f:
    for line in open(problems):
        r = json.loads(line); u = r["uid"]
        if u in v3 and v3[u]["role"] == "train" and v3[u]["stratum"] in ("hard", "unsolved") and (UIDS is None or u in UIDS):
            uids.append(u); f.write(json.dumps({"uid": u, "source": r["source"], "statement": r["statement"]}) + "\n")
json.dump(L, open(root + "/lineages.json", "w"))
tasks = []
for lin, c in L.items():
    shard = max(16, min(400, int(c["rate"] / (2 * K) )))
    for ti, temp in enumerate((0.6, 1.0)):
        for k, s in enumerate(range(0, len(uids), shard)): tasks.append({"id": "%s_T%d_%03d" % (lin, ti, k), "lineage": lin, "temp_index": ti, "temperature": temp, "start": s, "end": min(s + shard, len(uids)), "k": K})
with open(root + "/tasks.jsonl", "w") as f:
    for t in tasks: f.write(json.dumps(t) + "\n")
print("problems", len(uids), "tasks", len(tasks), "samples", sum((t["end"] - t["start"]) * t["k"] for t in tasks))
