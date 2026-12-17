#!/usr/bin/env python3
"""Gate 29, step 6a (ALPS CPU): the unique generated programs of the 300 problems of the gate 23 sample, as records for feature extraction (gate8_extract.py, kind programs).
    python3 gate29_rerank_prep.py GEN_GLOB SAMPLE_JSON OUT_DIR"""
import glob, json, os, sys
pat, samp, out = sys.argv[1:4]; os.makedirs(out + "/records", exist_ok=True); S = set(json.load(open(samp))["sample"]); fh = [open("%s/records/rec_%d.jsonl" % (out, k), "w") for k in range(8)]; n = 0; maps = {}
for fn in sorted(glob.glob(pat)):
    for line in open(fn):
        g = json.loads(line)
        if g["uid"] not in S or g["pop"] != "held": continue
        uniq = {}; m = []
        for p in g["programs"]:
            if p not in uniq: uniq[p] = len(uniq)
            m.append(uniq[p])
        maps[g["uid"]] = m
        for p, i in uniq.items(): fh[n % 8].write(json.dumps({"uid": g["uid"], "lineage": "gen", "draw": i, "code": p}) + "\n"); n += 1
for f in fh: f.close()
json.dump(maps, open(out + "/sample_to_unique.json", "w")); print("problems", len(maps), "unique programs", n)
