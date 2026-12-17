#!/usr/bin/env python3
"""Gate 29, step 7 (ALPS CPU): the seven generators (lineages) of the table on the held-out problems (each has 29,776 held-out programs): pass rate (every test passes) and GPU-seconds per program, per lineage, from gate 2 (verdicts and the gpu_s field of the program records).
    python3 gate29_baselines.py OUT_JSON"""
import collections, glob, json, sys
C = "/path/to/codetlm_root"; split = json.load(open(C + "/gate6/out_v2/split_v2.json")); held = {u for u, s in split.items() if s["role"] == "heldout"}
n = collections.Counter(); p = collections.Counter(); probs = collections.defaultdict(set); probs_hit = collections.defaultdict(set); gs = collections.defaultdict(float); ng = collections.Counter(); model = {}
for fn in sorted(glob.glob(C + "/gate2/verdicts/verdicts_*.jsonl")):
    for line in open(fn):
        r = json.loads(line)
        if r["uid"] in held:
            n[r["lineage"]] += 1; ok = set(r["v"]) == {"p"}; p[r["lineage"]] += ok; probs[r["lineage"]].add(r["uid"])
            if ok: probs_hit[r["lineage"]].add(r["uid"])
for fn in sorted(glob.glob(C + "/gate2/queue/out/*.jsonl")):
    for line in open(fn):
        if '"gpu_s"' not in line: continue
        r = json.loads(line); gs[r["lineage"]] += r["gpu_s"]; ng[r["lineage"]] += 1; model[r["lineage"]] = r.get("model")
res = {l: {"model": model.get(l), "heldout_programs": n[l], "pass_rate": p[l] / n[l], "problems": len(probs[l]), "problems_with_hit": len(probs_hit[l]), "gpu_s_per_program": gs[l] / ng[l]} for l in n}
json.dump(res, open(sys.argv[1], "w"), indent=1); print(json.dumps(res, indent=1))
