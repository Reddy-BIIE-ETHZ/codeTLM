#!/usr/bin/env python3
"""Gate 17 of P4, step 0: the keys of the programs that the heads use (programs of the problems that have at least one passing program: 787,136), written to KEEP_JSON. Run on ALPS.
    python3 gate17_keys.py KEEP_JSON"""
import collections, glob, json, sys
C = "/path/to/codetlm_root"
rows = []; ps = collections.Counter()
for fn in sorted(glob.glob(C + "/gate2/verdicts/verdicts_*.jsonl")):
    for line in open(fn):
        r = json.loads(line); ok = set(r["v"]) == {"p"}; rows.append(("%s|%s|%d" % (r["uid"], r["lineage"], r["draw"]), r["uid"])); ps[r["uid"]] += ok
keep = [k for k, u in rows if ps[u] > 0]
json.dump(keep, open(sys.argv[1], "w")); print("programs", len(rows), "kept", len(keep))
