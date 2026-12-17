#!/usr/bin/env python3
"""P8 gate 31: the hits of decoder A on training problems (verdict file of p8_verify_staged.py, training assay) as a queue directory of gate 2 format, new programs only.
A hit that is textually identical (after stripping trailing whitespace) to a program of the same problem already in the table or in an earlier queue is dropped: it adds no reference state.
Writes OUT/out/hits.jsonl ({uid, lineage "decA_<TAG>", draw, code}) and OUT/summary.json.
    python3 p8_hits_queue.py VERDICT_JSONL_GLOB OUT TAG EXISTING_QUEUE_DIR..."""
import glob, hashlib, json, os, sys
pat, out, tag = sys.argv[1:4]; existing = sys.argv[4:]
hs = lambda c: hashlib.md5(c.rstrip().encode()).hexdigest()
hits = {}                                    # uid -> set of codes
for fn in sorted(glob.glob(pat)):
    for l in open(fn):
        r = json.loads(l)
        if r["hits"]: hits.setdefault(r["uid"], set()).update(r["hits"])
seen = set()
for q in existing:
    for fn in sorted(glob.glob(q + "/out/*.jsonl")):
        for l in open(fn):
            if '"code"' not in l: continue
            r = json.loads(l)
            if r["uid"] in hits: seen.add((r["uid"], hs(r["code"])))
os.makedirs(out + "/out", exist_ok=True); n = dup = 0; probs = set()
with open(out + "/out/hits.jsonl", "w") as f:
    for u in sorted(hits):
        for i, c in enumerate(sorted(hits[u])):
            if (u, hs(c)) in seen: dup += 1; continue
            f.write(json.dumps({"uid": u, "lineage": "decA_" + tag, "draw": n, "code": c}) + "\n"); n += 1; probs.add(u)
json.dump({"problems_with_hits": len(hits), "unique_hits": sum(len(v) for v in hits.values()), "duplicates_of_existing": dup, "new_hits": n, "problems_with_new_hits": len(probs)}, open(out + "/summary.json", "w")); print(open(out + "/summary.json").read())
