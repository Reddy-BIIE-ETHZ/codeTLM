#!/usr/bin/env python3
"""Gate 12b of package P3, step 1: the pairs of the specification test (wrong-specification discrimination) and the candidates of the one-body likelihood given the wrong statement.
Pairs: every run of gate 7 in which a program p of a held-out problem A (split v2) that passes every test of A was run against the tests of another problem B, with B not in the hidden-positive list of A
(the problems whose tests any program of A passes, or whose programs pass the tests of A, from all gate 7 runs) and p not passing every test of B.
kind 0: p fails every test of B; kind 1: p passes some tests of B and fails at least one. Writes pairs.jsonl (pid, target, role, rank, cos, kind, bsplit), cand_NN.jsonl (key pid>>B, uid B, code) and statements.json for the targets.
    python3 gate12b_prep.py SPLIT_V2 GATE2_VERDICTS GATE2_QUEUE_OUT GATE7_VERDICTS PROBLEMS_ALL OUT_DIR
"""
import collections, glob, hashlib, json, os, sys
split_path, vdir, qdir, g7dir, probs_path, out = sys.argv[1:7]
os.makedirs(out, exist_ok=True)
H = lambda s: int(hashlib.blake2b(s.encode(), digest_size=4).hexdigest(), 16)
split = json.load(open(split_path)); role = {u: s["role"] for u, s in split.items()}
hidden = collections.defaultdict(set); runs = []
for fn in sorted(glob.glob(g7dir + "/g7_verdicts_*.jsonl")):
    for line in open(fn):
        r = json.loads(line); a = r["pid"].split("|")[0]
        if r["target"] != a and set(r["v"]) == {"p"}: hidden[a].add(r["target"]); hidden[r["target"]].add(a)
        if role.get(a) == "heldout" and r["target"] != a: runs.append(r)
print("gate 7 runs of held-out problems", len(runs), flush=True)
passkey = set()
for fn in sorted(glob.glob(vdir + "/verdicts_*.jsonl")):
    for line in open(fn):
        r = json.loads(line)
        if role.get(r["uid"]) == "heldout" and set(r["v"]) == {"p"}: passkey.add("%s|%s|%d" % (r["uid"], r["lineage"], r["draw"]))
pairs = []; drop = collections.Counter()
for r in runs:
    a = r["pid"].split("|")[0]; v = r["v"]
    if r["pid"] not in passkey: drop["program does not pass its own problem"] += 1; continue
    if r["target"] in hidden[a]: drop["target in the hidden-positive list of A"] += 1; continue
    if set(v) == {"p"}: drop["passes the target"] += 1; continue
    pairs.append({"pid": r["pid"], "target": r["target"], "role": r["role"], "rank": r["rank"], "cos": r["cos"], "kind": 0 if "p" not in v else 1, "bsplit": role[r["target"]]})
print("pairs", len(pairs), "dropped", dict(drop), flush=True)
c = collections.Counter((p["kind"], p["bsplit"]) for p in pairs); print("by kind and split of B", dict(c))
want = {p["pid"] for p in pairs}; code = {}
for fn in sorted(glob.glob(qdir + "/*.jsonl")):
    for line in open(fn):
        r = json.loads(line); k = "%s|%s|%d" % (r["uid"], r["lineage"], r["draw"])
        if k in want: code[k] = r["code"]
assert len(code) == len(want), (len(code), len(want))
with open(out + "/pairs.jsonl", "w") as f:
    for p in pairs: f.write(json.dumps(p) + "\n")
NF = 8; files = [open("%s/cand_%02d.jsonl" % (out, i), "w") for i in range(NF)]
for p in pairs:
    key = p["pid"] + ">>" + p["target"]; files[H(key) % NF].write(json.dumps({"key": key, "uid": p["target"], "code": code[p["pid"]], "kind": "spec"}) + "\n")
for f in files: f.close()
tg = {p["target"] for p in pairs}; st = {}
for line in open(probs_path):
    r = json.loads(line)
    if r["uid"] in tg: st[r["uid"]] = r["statement"]
assert len(st) == len(tg)
json.dump(st, open(out + "/statements.json", "w")); print("programs", len(want), "targets", len(tg), "statements", len(st))
