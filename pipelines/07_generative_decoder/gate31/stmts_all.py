#!/usr/bin/env python3
"""P8 gate 31: the statements of every problem of split v3 in four shards (input of gate29_featurize.py). python3 stmts_all.py OUT_DIR"""
import hashlib, json, os, sys
C = "/path/to/codetlm_root"; out = sys.argv[1]; os.makedirs(out, exist_ok=True); v3 = json.load(open(C + "/gate30/split_v3.json"))
H4 = lambda x: int(hashlib.blake2b(x.encode(), digest_size=4).hexdigest(), 16); fh = [open("%s/statements_%d.jsonl" % (out, k), "w") for k in range(4)]; n = 0
for line in open(C + "/gate1/final/problems_gate1_all.jsonl"):
    r = json.loads(line)
    if r["uid"] in v3: fh[H4(r["uid"]) % 4].write(json.dumps({"uid": r["uid"], "statement": r["statement"]}) + "\n"); n += 1
for f in fh: f.close()
print("statements", n)
