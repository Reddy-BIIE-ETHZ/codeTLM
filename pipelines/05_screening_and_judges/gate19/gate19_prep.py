#!/usr/bin/env python3
"""Gate 19 of package P5, step 1: pools, visible examples, decoys and the candidate files of the one-body reference. Everything is fixed here, before any selector is scored.
Pools: the held-out problems of split v2 that have at least one correct program (every test passes) among their 112 programs (1,150 problems, 128,800 programs). A pool of size N is the first N programs of the problem in the order of
blake2b-4 of `p5pool|` and the program key, so the pools of 8, 16, 32, 64 and 112 are nested. A program is correct if its verdict string is all `p`. The kind of a failing program is `wa` (no crash, no timeout, at least one wrong output) or `other`, as in gate 12.
Visible examples (decision of the expert, 28 November 2026): the first two tests of the suite in stored order, excluding the strengthened tests (rule A); the tests tagged `public_tests` (at most two), where the problem has them, are the second variant (rule B).
Non-cognate decoys: for each pool problem, 20 programs drawn from the pools of other held-out problems in other clusters, excluding any pair that gate 7 found to pass (hidden positives), by blake2b-4 of `p5dec|`, the problem and the program key.
Shuffled decoy: for each pool problem, its first correct program (in the pool order) with its tokens shuffled as in the gate 1 control (seed = blake2b-4 of the uid and `p5shuf`).
Writes pools.json, visible.json, decoys.json, shuffled/shuf.jsonl (for feature extraction), cand/cand_NN.jsonl and cand/statements.json (for gate12_score.py: the programs of kind `other`, the decoys and the shuffled decoys).
    python3 gate19_prep.py OUT_DIR   (paths of the scratch file system of ALPS are fixed below)"""
import collections, glob, hashlib, io, json, os, random, sys, tokenize
C = "/path/to/codetlm_root"; OUT = sys.argv[1]; os.makedirs(OUT + "/cand", exist_ok=True); os.makedirs(OUT + "/shuffled", exist_ok=True)
H = lambda s: int(hashlib.blake2b(s.encode(), digest_size=4).hexdigest(), 16)
split = json.load(open(C + "/gate6/out_v2/split_v2.json")); held = {u for u, s in split.items() if s["role"] == "heldout"}
verd = {}
for fn in sorted(glob.glob(C + "/gate2/verdicts/verdicts_*.jsonl")):
    for line in open(fn):
        r = json.loads(line)
        if r["uid"] in held: verd["%s|%s|%d" % (r["uid"], r["lineage"], r["draw"])] = r["v"]
byp = collections.defaultdict(list)
for k, v in verd.items(): byp[k.split("|")[0]].append(k)
pool_p = {u: sorted(ks, key=lambda k: H("p5pool|" + k)) for u, ks in byp.items() if any(set(verd[k]) == {"p"} for k in ks)}
print("held-out problems", len(byp), "with a correct program", len(pool_p), "programs", sum(len(v) for v in pool_p.values()), flush=True)
def kind(v): return "pass" if set(v) == {"p"} else "wa" if ("r" not in v and "t" not in v and "w" in v) else "other"
need = {k for ks in pool_p.values() for k in ks}
code = {}
for fn in sorted(glob.glob(C + "/gate2/queue/out/*.jsonl")):
    for line in open(fn):
        r = json.loads(line); k = "%s|%s|%d" % (r["uid"], r["lineage"], r["draw"])
        if k in need: code[k] = r["code"]
print("code found", len(code), flush=True)
pools = [{"uid": u, "cluster": split[u]["cluster"], "keys": ks, "verdict": [verd[k] for k in ks], "kind": [kind(verd[k]) for k in ks], "n_correct": sum(1 for k in ks if set(verd[k]) == {"p"})} for u, ks in sorted(pool_p.items())]
json.dump(pools, open(OUT + "/pools.json", "w"))
# visible examples
stm, vis = {}, {}
for line in open(C + "/gate1/final/problems_gate1_all.jsonl"):
    r = json.loads(line); u = r["uid"]
    if u not in pool_p: continue
    stm[u] = r["statement"]; ts = r["tests"]
    a = [i for i, t in enumerate(ts) if not t["src"].startswith("strengthened")][:2]; b = [i for i, t in enumerate(ts) if t["src"] == "public_tests"][:2]
    vis[u] = {"rule_a": a, "rule_b": b, "n_tests": len(ts), "time_limit": r["time_limit"]}
json.dump(vis, open(OUT + "/visible.json", "w")); json.dump(stm, open(OUT + "/cand/statements.json", "w"))
print("visible rule A defined for", sum(1 for v in vis.values() if len(v["rule_a"]) == 2), "problems with two tests; rule B for", sum(1 for v in vis.values() if v["rule_b"]), flush=True)
# hidden positives (gate 7)
hidden = collections.defaultdict(set)
for fn in sorted(glob.glob(C + "/gate7/verdicts/g7_verdicts_*.jsonl")):
    for line in open(fn):
        r = json.loads(line); a = r["pid"].split("|")[0]
        if r["target"] != a and set(r["v"]) == {"p"}: hidden[a].add(r["target"]); hidden[r["target"]].add(a)
# decoys
allk = [(k, u) for u, ks in pool_p.items() for k in ks]
decoys = {}
for u in pool_p:
    rnd = random.Random(H("p5dec|" + u)); cl = split[u]["cluster"]; out = []
    cand = sorted((k, w) for k, w in allk if w != u and split[w]["cluster"] != cl and w not in hidden[u] and u not in hidden[w])
    cand.sort(key=lambda kw: H("p5dec|%s|%s" % (u, kw[0])))
    decoys[u] = [k for k, _ in cand[:20]]
json.dump(decoys, open(OUT + "/decoys.json", "w"))
# shuffled decoys
def shuffled(c, rnd):
    try: toks = [t for t in tokenize.generate_tokens(io.StringIO(c).readline) if t.type in (tokenize.NAME, tokenize.OP, tokenize.NUMBER, tokenize.STRING)]
    except Exception: return None
    s = [t.string for t in toks]; rnd.shuffle(s); return " ".join(s)
shuf = {}
for u, ks in pool_p.items():
    first = next(k for k in ks if set(verd[k]) == {"p"}); s = shuffled(code[first], random.Random(H(u + "p5shuf")))
    if s: shuf[u] = s
with open(OUT + "/shuffled/shuf.jsonl", "w") as f:
    for u, s in sorted(shuf.items()): f.write(json.dumps({"uid": u, "lineage": "shuf", "draw": 0, "code": s}) + "\n")
print("shuffled decoys", len(shuf), flush=True)
# candidates of the one-body reference
NF = 8; files = [open("%s/cand/cand_%02d.jsonl" % (OUT, i), "w") for i in range(NF)]; n = collections.Counter()
for p in pools:
    for k, kd in zip(p["keys"], p["kind"]):
        if kd == "other": key = k; files[H(key) % NF].write(json.dumps({"key": key, "uid": p["uid"], "code": code[k], "kind": "other"}) + "\n"); n["other"] += 1
for u, ks in decoys.items():
    for k in ks:
        key = "D|%s|%s" % (u, k); files[H(key) % NF].write(json.dumps({"key": key, "uid": u, "code": code[k], "kind": "decoy"}) + "\n"); n["decoy"] += 1
for u, s in shuf.items():
    key = "S|%s" % u; files[H(key) % NF].write(json.dumps({"key": key, "uid": u, "code": s, "kind": "shuffled"}) + "\n"); n["shuffled"] += 1
for f in files: f.close()
print("candidates for the one-body reference", dict(n), flush=True)
print("pools by kind", collections.Counter(k for p in pools for k in p["kind"]))
