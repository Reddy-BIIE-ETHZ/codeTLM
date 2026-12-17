#!/usr/bin/env python3
"""Progress of the repertoire generation. python3 progress.py ROOT"""
import collections, json, os, sys
root = sys.argv[1]
T = [json.loads(l) for l in open(root + "/tasks.jsonl")]
done = {f[:-5] for f in os.listdir(root + "/done")}
fail = os.listdir(root + "/failed")
by = collections.defaultdict(lambda: [0, 0, 0.0])
for t in T:
    by[t["lineage"]][0] += 1
    if t["id"] in done:
        by[t["lineage"]][1] += 1
        by[t["lineage"]][2] += json.load(open("%s/done/%s.json" % (root, t["id"])))["gpu_seconds"] / 3600
print("tasks done %d of %d, failed %d, GPU-hours recorded %.1f" % (len(done), len(T), len(fail), sum(v[2] for v in by.values())))
for k, v in by.items():
    print("  %-12s %3d / %3d  %.1f GPU-h" % (k, v[1], v[0], v[2]))
