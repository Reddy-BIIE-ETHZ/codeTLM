#!/usr/bin/env python3
"""Gate 4, step 2. Verdict profiles of the scan variants on the full suite, in the sandbox. Node k of K takes the parents whose id hashes to k.
Output: one line per variant, the parent id, the variant index and the verdict string (p pass, w wrong answer, r runtime error, t timeout, f worker failed).
    python3 scan_verify.py PARENTS.jsonl VARIANTS_DIR PROBLEMS_GATE1_ALL.jsonl OUT_DIR K NODE WORKERS
"""
import collections, glob, hashlib, json, os, sys, time
sys.path.insert(0, "/path/to/codetlm_root/sandbox")
import sandbox_pool

parents_path, vdir, problems, out_dir, K, node, workers = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], int(sys.argv[5]), int(sys.argv[6]), int(sys.argv[7])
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
V = collections.defaultdict(list)
for fn in sorted(glob.glob(vdir + "/variants_*.jsonl")):
    for line in open(fn):
        v = json.loads(line)
        if "edits" in v and v["pid"] in P:
            V[v["pid"]].append(v)
jobs = []
for pid, vs in V.items():
    p = P[pid]; tests, tl = T[p["uid"]]
    for g in range(0, len(vs), 10):
        part = vs[g:g + 10]
        jobs.append(((pid, [v["i"] for v in part]), [apply(p["code"], v["edits"]) for v in part], tests, tl))
print("node", node, "parents", len(V), "variants", sum(len(v) for v in V.values()), "jobs", len(jobs), flush=True)
os.makedirs(out_dir, exist_ok=True); t0 = time.time(); n = 0
with open("%s/scan_verdicts_%02d.jsonl" % (out_dir, node), "w") as f, sandbox_pool.pool(workers) as pool:
    for (pid, ids), res in pool.imap_unordered(sandbox_pool.run_group_job, jobs, chunksize=1):
        for i, v in zip(ids, res):
            f.write(json.dumps({"pid": pid, "i": i, "v": "".join(LETTER[x] for x in v)}) + "\n"); n += 1
        if n % 50000 < len(ids):
            print("verified", n, "%.0f s" % (time.time() - t0), flush=True)
print("finished", n, "variants in %.0f s" % (time.time() - t0))
