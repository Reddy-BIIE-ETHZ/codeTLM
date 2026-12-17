#!/usr/bin/env python3
"""Gate 12 of package P3, step 1: the candidates of the one-body references.
Held-out problems of split v2: every passing program and every wrong-answer failing program (no crash and no timeout on any test, at least one wrong output) of gate 2, with the statement of the problem,
and every variant of a held-out parent (variants_meta.jsonl of gate 11, role heldout). Writes cand_NN.jsonl (key, uid, code, kind) and statements.json for the held-out problems.
    python3 gate12_prep.py SPLIT_V2 GATE2_VERDICTS GATE2_QUEUE_OUT PROBLEMS_ALL VARIANTS_DIR OUT_DIR
"""
import glob, hashlib, json, os, sys, collections
split_path, vdir, qdir, probs_path, vardir, out = sys.argv[1:7]
os.makedirs(out, exist_ok=True)
H = lambda s: int(hashlib.blake2b(s.encode(), digest_size=4).hexdigest(), 16)
held = {u for u, s in json.load(open(split_path)).items() if s["role"] == "heldout"}
kind = {}
for fn in sorted(glob.glob(vdir + "/verdicts_*.jsonl")):
    for line in open(fn):
        r = json.loads(line)
        if r["uid"] not in held: continue
        v = r["v"]
        if set(v) == {"p"}: k = "pass"
        elif "r" not in v and "t" not in v and "w" in v: k = "wa"
        else: continue
        kind[(r["uid"], r["lineage"], r["draw"])] = k
print("held-out programs kept", len(kind), collections.Counter(kind.values()), flush=True)
NF = 8; files = [open("%s/cand_%02d.jsonl" % (out, i), "w") for i in range(NF)]; n = 0
for fn in sorted(glob.glob(qdir + "/*.jsonl")):
    for line in open(fn):
        r = json.loads(line); k = (r["uid"], r["lineage"], r["draw"])
        if k in kind:
            key = "%s|%s|%d" % k; files[H(key) % NF].write(json.dumps({"key": key, "uid": r["uid"], "code": r["code"], "kind": kind[k]}) + "\n"); n += 1
print("programs written", n, flush=True)
meta = {}
for line in open(vardir + "/variants_meta.jsonl"):
    m = json.loads(line)
    if m["role"] == "heldout": meta[m["key"]] = m
nv = 0
for fn in sorted(glob.glob(vardir + "/variants_[0-9]*.jsonl")):
    for line in open(fn):
        r = json.loads(line); key = "%s|%s|%d" % (r["uid"], r["lineage"], r["draw"])
        if key in meta:
            files[H(key) % NF].write(json.dumps({"key": key, "uid": r["uid"], "code": r["code"], "kind": "variant"}) + "\n"); nv += 1
print("variants written", nv, flush=True)
for f in files: f.close()
st = {}
for line in open(probs_path):
    r = json.loads(line)
    if r["uid"] in held: st[r["uid"]] = r["statement"]
json.dump(st, open(out + "/statements.json", "w")); print("statements", len(st))
