#!/usr/bin/env python3
"""Gate 4b. Verdict profiles of the full scan on the full suite, in the sandbox. Node k of K takes the parents whose id hashes to k.
Each position is one group (its alternatives against the suite), the typed variants form groups of 20. Output, one line per parent:
{"pid", "pos": [verdict strings for the alternatives of each position, in order], "typed": [verdict strings]}  (p pass, w wrong answer, r runtime error, t timeout, f worker failed).
    python3 dms_verify.py PARENTS.jsonl PROPOSALS_DIR PROBLEMS_GATE1_ALL.jsonl OUT_DIR K NODE WORKERS
"""
import collections, glob, hashlib, json, os, sys, time
sys.path.insert(0, "/path/to/codetlm_root/sandbox")
import sandbox_pool

parents_path, pdir, problems, out_dir, K, node, workers = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], int(sys.argv[5]), int(sys.argv[6]), int(sys.argv[7])
LETTER = {"pass": "p", "wrong_answer": "w", "runtime_error": "r", "timeout": "t", "worker_failed": "f"}
h = lambda s: int(hashlib.blake2b(s.encode(), digest_size=4).hexdigest(), 16)
def apply(code, edits):
    for s, e, r in sorted(edits, key=lambda x: -x[0]):
        code = code[:s] + r + code[e:]
    return code
P = {}
for line in open(parents_path):
    p = json.loads(line); pid = "%s|%s|%d" % (p["uid"], p["lineage"], p["draw"])
    if h(pid) % K == node:
        P[pid] = p
need = {p["uid"] for p in P.values()}
T = {}
for line in open(problems):
    r = json.loads(line)
    if r["uid"] in need:
        T[r["uid"]] = ([{"i": t["i"], "o": t["o"]} for t in r["tests"]], r["time_limit"])
prop = {}
for fn in sorted(glob.glob(pdir + "/dms_*.jsonl")):
    for line in open(fn):
        v = json.loads(line)
        if v["pid"] in P and "positions" in v:
            prop[v["pid"]] = v
def jobs():
    for pid, v in prop.items():
        code = P[pid]["code"]; tests, tl = T[P[pid]["uid"]]
        for k, pos in enumerate(v["positions"]):
            if pos["alts"]:
                yield ((pid, "pos", k), [apply(code, [(pos["s"], pos["e"], a)]) for a in pos["alts"]], tests, tl)
        ty = v["typed"]
        for g in range(0, len(ty), 20):
            yield ((pid, "typed", g), [apply(code, t["edits"]) for t in ty[g:g + 20]], tests, tl)
total = sum(sum(len(p["alts"]) for p in v["positions"]) + len(v["typed"]) for v in prop.values())
print("node", node, "parents", len(prop), "variants", total, flush=True)
os.makedirs(out_dir, exist_ok=True)
res = collections.defaultdict(dict); t0 = time.time(); n = 0
with sandbox_pool.pool(workers) as pool:
    for (pid, kind, k), vs in pool.imap_unordered(sandbox_pool.run_group_job, jobs(), chunksize=4):
        res[pid][(kind, k)] = ["".join(LETTER[x] for x in v) for v in vs]
        n += len(vs)
        if n % 500000 < len(vs):
            print("verified", n, "%.0f s" % (time.time() - t0), flush=True)
with open("%s/dms_verdicts_%02d.jsonl" % (out_dir, node), "w") as f:
    for pid, v in prop.items():
        r = res[pid]
        f.write(json.dumps({"pid": pid, "pos": [r.get(("pos", k), []) for k in range(len(v["positions"]))],
                            "typed": [x for g in range(0, len(v["typed"]), 20) for x in r.get(("typed", g), [])]}) + "\n")
print("finished", n, "variants in %.0f s" % (time.time() - t0))
