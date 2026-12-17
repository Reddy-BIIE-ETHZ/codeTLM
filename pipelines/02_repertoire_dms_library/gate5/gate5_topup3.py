#!/usr/bin/env python3
"""Gate 5, the focused library. Stage 3, the second top-up.

Adds variants at the cells where the pooled minority share was still below 0.30 after stage 2 (0.297 at 2 edits, 0.287 at 24, 0.282 at the whole interface). The stage 2 sizes counted the passing variants needed and not the failing variants that come with each draw; these rates solve (P + p x) / (N + x) = 0.30. Earlier text: failing variants at 2, 3 and 4 edits from arms B and C, passing variants at 24 edits
and at the whole interface from arm A. RATES is the number of extra draws per eligible parent and cell (the stage 1 deficit divided by the eligible parents and, for B and C, by two); the fractional part is rounded at random
by a hash of the parent. The seed of a draw is a hash of parent, arm, edit distance and the string "s2"; a variant already present in stage 1 is skipped.
Job j of 16 takes the verdict-file indices n of stage 1 (parents with blake2b(id) % 64 == n) with n % 16 == j. Output g5s2_verdicts_JJ.jsonl in the format of stage 1.
    python3 gate5_topup.py PARENTS.jsonl PROPDIR DMS_VERDICT_DIR PROBLEMS_GATE1_ALL.jsonl STAGE1_DIR OUT_DIR JOB WORKERS
Environment: DRYRUN=1 builds and counts the variants without verifying them.
"""
import glob, hashlib, json, os, random, re, sys, time
sys.path.insert(0, "/path/to/codetlm_root/sandbox")

parents_path, pdir, vdir, problems, s1dir, out_dir, job, workers = sys.argv[1:9]
job, workers = int(job), int(workers)
NODES = {n for n in range(64) if n % 16 == job}
RATES = {("B", 2): 0.69, ("C", 2): 0.69, ("A", 24): 21.9, ("A", "full"): 4.6}
LETTER = {"pass": "p", "wrong_answer": "w", "runtime_error": "r", "timeout": "t", "worker_failed": "f"}
LADDER = (2, 3, 4, 6, 8, 12, 16, 24)
H = lambda s, d=4: int(hashlib.blake2b(s.encode(), digest_size=d).hexdigest(), 16)

def apply(code, edits):
    for s, e, r in sorted(edits, key=lambda x: -x[0]):
        code = code[:s] + r + code[e:]
    return code
def shingles(code, n=3):
    toks = re.findall(r"[A-Za-z_]\w*|\d+|\S", code)
    return frozenset(zip(*[toks[i:] for i in range(n)])) if len(toks) >= n else frozenset([tuple(toks)])
def jac(x, y):
    u = len(x | y)
    return len(x & y) / u if u else 1.0

P = {}
for line in open(parents_path):
    p = json.loads(line); pid = "%s|%s|%d" % (p["uid"], p["lineage"], p["draw"])
    if H(pid) % 64 in NODES:
        P[pid] = p
V = {}
for n in sorted(NODES):
    for line in open("%s/dms_verdicts_%02d.jsonl" % (vdir, n)):
        r = json.loads(line); V[r["pid"]] = r["pos"]
assert set(V) == set(P), (len(V), len(P))
prop = {}
for fn in sorted(glob.glob(pdir + "/dms_*.jsonl")):
    for line in open(fn):
        v = json.loads(line)
        if v["pid"] in P and "positions" in v:
            prop[v["pid"]] = v["positions"]
assert set(prop) == set(P), (len(prop), len(P))
existing = set()
for n in sorted(NODES):
    for line in open("%s/g5_verdicts_%02d.jsonl" % (s1dir, n)):
        r = json.loads(line)
        existing.add((r["pid"], r["arm"], r["k"], tuple(sorted(map(tuple, r["e"])))))
for line in open("%s/g5s2_verdicts_%02d.jsonl" % (s1dir, job)):
    r = json.loads(line)
    existing.add((r["pid"], r["arm"], r["k"], tuple(sorted(map(tuple, r["e"])))))
need = {p["uid"] for p in P.values()}
T = {}
for line in open(problems):
    r = json.loads(line)
    if r["uid"] in need:
        T[r["uid"]] = ([{"i": t["i"], "o": t["o"]} for t in r["tests"]], r["time_limit"])

def build(pid):
    positions, pos_v = prop[pid], V[pid]
    alone = {}
    I, allpos, pass_alts = [], [], {}
    for k, vs in enumerate(pos_v):
        if not positions[k]["alts"]:
            continue
        allpos.append(k)
        for j, v in enumerate(vs):
            alone[(k, j)] = set(v) == {"p"}
        if len(vs) < 5:
            continue
        npass = sum(1 for v in vs if set(v) == {"p"})
        if 0 < npass < len(vs):
            I.append(k); pass_alts[k] = [j for j, v in enumerate(vs) if set(v) == {"p"}]
    levels = {k: False for k in LADDER if k <= len(I)}
    full_k = None
    if len(I) >= 2 and len(I) not in LADDER:
        levels[len(I)] = True; full_k = len(I)
    ctrl = H("ctrl|" + pid) % 10 == 0
    out = []
    for (arm, label), rate in RATES.items():
        k = full_k if label == "full" else label
        if k is None or k not in levels: continue
        if arm in ("B", "C") and not ctrl: continue
        if arm == "C" and len(allpos) < k: continue
        n = int(rate) + (1 if (H("%s|%s|%s|frac" % (pid, arm, label)) % 10000) / 10000 < rate - int(rate) else 0)
        rng = random.Random(H("%s|%s|%d|s3" % (pid, arm, k), 8))
        seen, tries = set(), 0
        while len(seen) < n and tries < 6 * n + 10:
            tries += 1
            if arm == "A":
                ps = rng.sample(I, k); e = [(p, rng.choice(pass_alts[p])) for p in ps]
            elif arm == "B":
                ps = rng.sample(I, k); e = [(p, rng.randrange(len(positions[p]["alts"]))) for p in ps]
            else:
                ps = rng.sample(allpos, k); e = [(p, rng.randrange(len(positions[p]["alts"]))) for p in ps]
            key = tuple(sorted(e))
            if key in seen or (pid, arm, k, key) in existing: continue
            seen.add(key)
            out.append((arm, k, levels[k], key, sum(1 for x in key if alone[x])))
    return out

t0 = time.time()
variants = {pid: build(pid) for pid in P}
total = sum(len(v) for v in variants.values())
by = {}
for v in variants.values():
    for x in v: by[(x[0], x[1], x[2])] = by.get((x[0], x[1], x[2]), 0) + 1
print("job", job, "parents", len(P), "variants", total, "built in %.0f s" % (time.time() - t0), flush=True)
print("by arm, k, full:", sorted(by.items(), key=lambda kv: (kv[0][0], kv[0][1])), flush=True)
os.makedirs(out_dir, exist_ok=True)
if os.environ.get("DRYRUN"):
    sys.exit(0)

import sandbox_pool
GROUP = 10
def jobs():
    for pid, vs in variants.items():
        code = P[pid]["code"]; tests, tl = T[P[pid]["uid"]]; positions = prop[pid]
        buckets = {}
        for x in vs: buckets.setdefault((x[0], x[1]), []).append(x)
        for (arm, k), xs in buckets.items():
            for g in range(0, len(xs), GROUP):
                chunk = xs[g:g + GROUP]
                codes = [apply(code, [(positions[p]["s"], positions[p]["e"], positions[p]["alts"][a]) for p, a in x[3]]) for x in chunk]
                yield ((pid, arm, k, g), codes, tests, tl)
sh = {pid: shingles(P[pid]["code"]) for pid in P}
n = 0; t0 = time.time()
with open("%s/g5s3_verdicts_%02d.jsonl" % (out_dir, job), "w") as f, sandbox_pool.pool(workers) as pool:
    for (pid, arm, k, g), res in pool.imap_unordered(sandbox_pool.run_group_job, jobs(), chunksize=4):
        xs = [x for x in variants[pid] if x[0] == arm and x[1] == k][g:g + GROUP]
        code = P[pid]["code"]; positions = prop[pid]
        for x, r in zip(xs, res):
            v = "".join(LETTER[c] for c in r)
            j = None
            if set(v) == {"p"}:
                vc = apply(code, [(positions[p]["s"], positions[p]["e"], positions[p]["alts"][a]) for p, a in x[3]])
                j = round(jac(sh[pid], shingles(vc)), 4)
            f.write(json.dumps({"pid": pid, "arm": arm, "k": k, "full": x[2], "e": [list(e) for e in x[3]], "na": x[4], "v": v, "j": j, "stage": 3}) + "\n")
        n += len(xs)
        if n % 20000 < len(xs):
            print("verified", n, "%.0f s" % (time.time() - t0), flush=True)
print("finished", n, "variants in %.0f s" % (time.time() - t0))
