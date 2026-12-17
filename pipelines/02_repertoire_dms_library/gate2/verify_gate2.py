#!/usr/bin/env python3
"""Gate 2, step 2. Per-test verdicts of every generated program on the full strengthened suite of its problem, in the sandbox.

Node k of K takes the problems whose uid hashes to k. Programs of one problem are sent in groups of 8 so that the suite crosses the channel once per group and no group is long.
No short circuit: every program runs every test, so that the verdict vector is a profile over tests. The vector is stored as a string, one letter per test:
p pass, w wrong answer, r runtime error, t timeout, f worker failed.
    python3 verify_gate2.py QUEUE_DIR PROBLEMS_GATE1_ALL.jsonl OUT_DIR K NODE WORKERS
"""
import collections, glob, hashlib, json, os, sys, time
sys.path.insert(0, "/path/to/codetlm_root/sandbox")
import sandbox_pool

queue, problems, out_dir, K, node, workers = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6])
LETTER = {"pass": "p", "wrong_answer": "w", "runtime_error": "r", "timeout": "t", "worker_failed": "f"}
mine = lambda uid: int(hashlib.blake2b(uid.encode(), digest_size=4).hexdigest(), 16) % K == node
P = {}
for line in open(problems):
    r = json.loads(line)
    if mine(r["uid"]):
        P[r["uid"]] = {"tests": [{"i": t["i"], "o": t["o"]} for t in r["tests"]], "tl": r["time_limit"]}
by = collections.defaultdict(list)
for fn in sorted(glob.glob(queue + "/out/*.jsonl")):
    for line in open(fn):
        s = json.loads(line)
        if s["uid"] in P:
            by[s["uid"]].append((s["lineage"], s["draw"], s["code"]))
print("node", node, "problems", len(P), "programs", sum(len(v) for v in by.values()), flush=True)
jobs = []
for uid, lst in by.items():
    for g in range(0, len(lst), 8):
        part = lst[g:g + 8]
        jobs.append(((uid, [(l, d) for l, d, _ in part]), [c for _, _, c in part], P[uid]["tests"], P[uid]["tl"]))
os.makedirs(out_dir, exist_ok=True)
t0 = time.time(); n = 0
with open("%s/verdicts_%02d.jsonl" % (out_dir, node), "w") as f, sandbox_pool.pool(workers) as pool:
    for (uid, ids), res in pool.imap_unordered(sandbox_pool.run_group_job, jobs, chunksize=1):
        for (lin, draw), v in zip(ids, res):
            f.write(json.dumps({"uid": uid, "lineage": lin, "draw": draw, "v": "".join(LETTER[x] for x in v)}) + "\n")
            n += 1
        if n % 20000 < len(ids):
            print("verified", n, "%.0f s" % (time.time() - t0), flush=True)
print("finished", n, "programs in %.0f s" % (time.time() - t0))
