#!/usr/bin/env python3
"""Gate 7. The neighbour-problem panel. Every parent program runs against the tests of its 20 nearest problems by statement cosine (the TLM encoder, gate 6) and of 20 random problems;
the parent's own problem is left out and the random problems exclude the nearest ones. Node k of K takes the pairs whose target problem hashes to k. Output, one line per pair:
{"pid","target","role" (near or rand),"rank" (1 to 20 for near, 0 for rand),"cos","j" (word 3-gram Jaccard of the statements, near only),"v" (verdict letters per test)}
    python3 gate7_run.py PARENTS.jsonl PROBLEMS_GATE1_ALL.jsonl GATE6_OUT_DIR OUT_DIR K NODE WORKERS
"""
import collections, hashlib, json, os, random, sys, time
import numpy as np
sys.path.insert(0, "/path/to/codetlm_root/sandbox")
parents_path, problems_path, g6, out_dir, K, node, workers = sys.argv[1:8]
K, node, workers = int(K), int(node), int(workers)
LETTER = {"pass": "p", "wrong_answer": "w", "runtime_error": "r", "timeout": "t", "worker_failed": "f"}
H = lambda s, d=4: int(hashlib.blake2b(s.encode(), digest_size=d).hexdigest(), 16)
uids = json.load(open(g6 + "/uids.json")); ix = {u: i for i, u in enumerate(uids)}
E = np.load(g6 + "/embeddings_standardised_fp16.npy").astype(np.float32)
nn = {}
for line in open(g6 + "/neighbours.jsonl"):
    r = json.loads(line); nn[r["uid"]] = r["nn"]
P = {}
for line in open(parents_path):
    p = json.loads(line); P["%s|%s|%d" % (p["uid"], p["lineage"], p["draw"])] = p
pairs = collections.defaultdict(list)       # target -> [(pid, role, rank, cos, j)]
for pid, p in P.items():
    own = p["uid"]; near = nn[own][:20]; excl = {own} | {u for u, _, _ in near}
    for rank, (u, c, j) in enumerate(near, 1):
        if H(u) % K == node: pairs[u].append((pid, "near", rank, c, j))
    rng = random.Random(H(pid + "|g7", 8)); got = []
    while len(got) < 20:
        u = uids[rng.randrange(len(uids))]
        if u in excl or u in got: continue
        got.append(u)
        if H(u) % K == node:
            pairs[u].append((pid, "rand", 0, round(float(E[ix[own]] @ E[ix[u]]), 4), None))
need = set(pairs)
T = {}
for line in open(problems_path):
    r = json.loads(line)
    if r["uid"] in need:
        T[r["uid"]] = ([{"i": t["i"], "o": t["o"]} for t in r["tests"]], r["time_limit"])
total = sum(len(v) for v in pairs.values())
print("node", node, "targets", len(pairs), "pairs", total, flush=True)
if os.environ.get("DRYRUN"): sys.exit(0)
import sandbox_pool
GROUP = 10
def jobs():
    for u, lst in pairs.items():
        tests, tl = T[u]
        for g in range(0, len(lst), GROUP):
            yield ((u, g), [P[x[0]]["code"] for x in lst[g:g + GROUP]], tests, tl)
os.makedirs(out_dir, exist_ok=True); n = 0; t0 = time.time()
with open("%s/g7_verdicts_%02d.jsonl" % (out_dir, node), "w") as f, sandbox_pool.pool(workers) as pool:
    for (u, g), res in pool.imap_unordered(sandbox_pool.run_group_job, jobs(), chunksize=4):
        for x, r in zip(pairs[u][g:g + GROUP], res):
            f.write(json.dumps({"pid": x[0], "target": u, "role": x[1], "rank": x[2], "cos": x[3], "j": x[4], "v": "".join(LETTER[c] for c in r)}) + "\n")
        n += len(res)
        if n % 20000 < len(res): print("verified", n, "%.0f s" % (time.time() - t0), flush=True)
print("finished", n, "pairs in %.0f s" % (time.time() - t0))
