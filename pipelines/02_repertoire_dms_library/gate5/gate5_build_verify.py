#!/usr/bin/env python3
"""Gate 5, the focused library. Stage 1. Node k of 64 takes the parents of verdict file k of gate 4b, builds the multi-edit variants, and verifies them on the full suite.

The map comes from gate 4b (position classes and, for every alternative, whether it passed every test alone):
  interface    5 or more alternatives, some pass every test and some do not
  essential    5 or more alternatives, none passes every test; `dead` when no alternative passes even one test
Arms (an edit is a token position and the index of one of its alternatives in the proposal file):
  A  scan-guided   k interface positions, each with an alternative that passed alone
  B  positions     k interface positions, each with any alternative
  C  no map        k positions drawn from every position that has alternatives, any alternative
  D  essential     k-1 interface positions with alternatives that passed alone, plus one dead essential position with any alternative
Ladder of edit distance k (token edits): 2, 3, 4, 6, 8, 12, 16, 24, those not above the interface size of the parent, plus the full interface (k = size) as one more level.
Variants per level: 20 for k up to 4, 40 up to 8, 80 beyond, 10 for the extra full-interface level. A runs on every parent; B, C and D on the parents with blake2b("ctrl|"+id) % 10 == 0.
Output, one line per variant: {"pid","arm","k","full","e":[[position index, alternative index]...],"na": edits that passed alone,"v": verdict string,"j": token 3-gram Jaccard to the parent when every test passes}.
    python3 gate5_build_verify.py PARENTS.jsonl PROPDIR DMS_VERDICT_DIR PROBLEMS_GATE1_ALL.jsonl OUT_DIR NODE WORKERS
Environment: DRYRUN=1 builds and counts the variants without verifying them.
"""
import glob, hashlib, json, os, random, re, sys, time
sys.path.insert(0, "/path/to/codetlm_root/sandbox")

parents_path, pdir, vdir, problems, out_dir, node, workers = sys.argv[1:8]
node, workers = int(node), int(workers)
K = 64
LETTER = {"pass": "p", "wrong_answer": "w", "runtime_error": "r", "timeout": "t", "worker_failed": "f"}
LADDER = (2, 3, 4, 6, 8, 12, 16, 24)
H = lambda s, d=4: int(hashlib.blake2b(s.encode(), digest_size=d).hexdigest(), 16)

def per_level(k, full_extra):
    return 10 if full_extra else 20 if k <= 4 else 40 if k <= 8 else 80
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
    if H(pid) % K == node:
        P[pid] = p
V = {}
for line in open("%s/dms_verdicts_%02d.jsonl" % (vdir, node)):
    r = json.loads(line); V[r["pid"]] = r["pos"]
assert set(V) == set(P), (len(V), len(P))
prop = {}
for fn in sorted(glob.glob(pdir + "/dms_*.jsonl")):
    for line in open(fn):
        v = json.loads(line)
        if v["pid"] in P and "positions" in v:
            prop[v["pid"]] = v["positions"]
assert set(prop) == set(P), (len(prop), len(P))
need = {p["uid"] for p in P.values()}
T = {}
for line in open(problems):
    r = json.loads(line)
    if r["uid"] in need:
        T[r["uid"]] = ([{"i": t["i"], "o": t["o"]} for t in r["tests"]], r["time_limit"])

def build(pid):
    positions, pos_v = prop[pid], V[pid]
    alone = {}                      # (position, alternative) -> passed every test alone
    I, E, allpos, pass_alts = [], [], [], {}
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
        elif npass == 0 and all("p" not in v for v in vs):
            E.append(k)
    levels = [(k, False) for k in LADDER if k <= len(I)]
    if len(I) >= 2 and len(I) not in LADDER:
        levels.append((len(I), True))
    ctrl = H("ctrl|" + pid) % 10 == 0
    out, meta = [], {"pid": pid, "interface": len(I), "dead_essential": len(E), "positions": len(allpos), "control": ctrl}
    for k, full in levels:
        n = per_level(k, full and k not in LADDER)
        for arm in ("A", "B", "C", "D") if ctrl else ("A",):
            if arm == "C" and len(allpos) < k: continue
            if arm == "D" and not E: continue
            rng = random.Random(H("%s|%s|%d" % (pid, arm, k), 8))
            seen, tries = set(), 0
            while len(seen) < n and tries < 6 * n:
                tries += 1
                if arm == "A":
                    ps = rng.sample(I, k); e = [(p, rng.choice(pass_alts[p])) for p in ps]
                elif arm == "B":
                    ps = rng.sample(I, k); e = [(p, rng.randrange(len(positions[p]["alts"]))) for p in ps]
                elif arm == "C":
                    ps = rng.sample(allpos, k); e = [(p, rng.randrange(len(positions[p]["alts"]))) for p in ps]
                else:
                    ps = rng.sample(I, k - 1); e = [(p, rng.choice(pass_alts[p])) for p in ps]
                    q = rng.choice(E); e.append((q, rng.randrange(len(positions[q]["alts"]))))
                key = tuple(sorted(e))
                if key in seen: continue
                seen.add(key)
                out.append((arm, k, full, key, sum(1 for x in key if alone[x])))
    return out, meta

t0 = time.time()
variants = {}; metas = []
for pid in P:
    v, m = build(pid)
    variants[pid] = v; metas.append(m)
total = sum(len(v) for v in variants.values())
by = {}
for v in variants.values():
    for x in v: by[(x[0], x[1])] = by.get((x[0], x[1]), 0) + 1
print("node", node, "parents", len(P), "variants", total, "built in %.0f s" % (time.time() - t0), flush=True)
print("by arm and k:", sorted(by.items()), flush=True)
os.makedirs(out_dir, exist_ok=True)
with open("%s/g5_meta_%02d.jsonl" % (out_dir, node), "w") as f:
    for m in metas: f.write(json.dumps(m) + "\n")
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
with open("%s/g5_verdicts_%02d.jsonl" % (out_dir, node), "w") as f, sandbox_pool.pool(workers) as pool:
    for (pid, arm, k, g), res in pool.imap_unordered(sandbox_pool.run_group_job, jobs(), chunksize=4):
        xs = [x for x in variants[pid] if x[0] == arm and x[1] == k][g:g + GROUP]
        code = P[pid]["code"]; positions = prop[pid]
        for x, r in zip(xs, res):
            v = "".join(LETTER[c] for c in r)
            j = None
            if set(v) == {"p"}:
                vc = apply(code, [(positions[p]["s"], positions[p]["e"], positions[p]["alts"][a]) for p, a in x[3]])
                j = round(jac(sh[pid], shingles(vc)), 4)
            f.write(json.dumps({"pid": pid, "arm": arm, "k": k, "full": x[2], "e": [list(e) for e in x[3]], "na": x[4], "v": v, "j": j}) + "\n")
        n += len(xs)
        if n % 100000 < len(xs):
            print("verified", n, "%.0f s" % (time.time() - t0), flush=True)
print("finished", n, "variants in %.0f s" % (time.time() - t0))
