#!/usr/bin/env python3
"""Audit bundle of A1, adjudication sample of gate 5 with the pair-level records. Same sampling and same procedure as gate5_adjudicate.py (read that file for the definitions), with N, ND and NC small, and every pair written out:
the parent code, the variant code, the fresh inputs, and the verdicts and output hashes of parent and variant on each input, so that an auditor can re-run the pairs and compare.
With N=3000, ND=1500, NC=2000 and EXCLUDE_S3=1 the sample is that of the original adjudication (same reservoir seed, same files), so the re-run repeats it with every pair recorded.
With ONLY_S3=1 the reservoir is drawn from the files of stage 3 alone (the stage the original adjudication did not cover).
    python3 build_bundle_A1_adjud.py PARENTS.jsonl PROPDIR VERDICT_DIR PROBLEMS_GATE1_ALL.jsonl OUT_DIR [N] [ND] [NC]
"""
import collections, glob, hashlib, json, math, os, random, sys
sys.path.insert(0, "/path/to/codetlm_root/sandbox"); sys.path.insert(0, "/path/to/codetlm_root/gate1")
import sandbox_pool
from strengthen import candidates

parents_path, pdir, vdir, problems, out = sys.argv[1:6]
N = int(sys.argv[6]) if len(sys.argv) > 6 else 100
ND = int(sys.argv[7]) if len(sys.argv) > 7 else 100
NC = int(sys.argv[8]) if len(sys.argv) > 8 else 100
os.makedirs(out, exist_ok=True)
BINS = (2, 3, 4, 6, 8, 12, 16, 24)
h = lambda s: int(hashlib.blake2b(s.encode(), digest_size=4).hexdigest(), 16)
def apply(code, edits):
    for s, e, r in sorted(edits, key=lambda x: -x[0]):
        code = code[:s] + r + code[e:]
    return code
def wilson(k, n, z=1.96):
    if n == 0: return (0.0, 0.0)
    p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n); r = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return ((c - r) / d, (c + r) / d)

rnd = random.Random(0)
res_s = {}      # bin -> reservoir
seen = collections.Counter()
for fn in sorted(glob.glob(vdir + "/g5*_verdicts_*.jsonl")):
    if os.environ.get("EXCLUDE_S3") and "g5s3" in fn: continue   # the original adjudication of 25 November ran before stage 3 was written
    if os.environ.get("ONLY_S3") and "g5s3" not in fn: continue   # adjudication of stage 3 alone (A1 closure, 27 November 2026)
    for line in open(fn):
        r = json.loads(line)
        if r["arm"] not in ("A", "D") or set(r["v"]) != {"p"}:
            continue
        b = "D" if r["arm"] == "D" else (r["k"] if (r["k"] in BINS and not r["full"]) else "full")
        cap = ND if b == "D" else N
        seen[b] += 1
        rec = (r["pid"], r["e"], r["k"], r["j"])
        res = res_s.setdefault(b, [])
        if len(res) < cap:
            res.append(rec)
        else:
            j = rnd.randrange(seen[b])
            if j < cap: res[j] = rec
print("passing variants seen per bin", dict(seen), flush=True)
P = {}
for line in open(parents_path):
    p = json.loads(line); P["%s|%s|%d" % (p["uid"], p["lineage"], p["draw"])] = p
control = rnd.sample(sorted(P), min(NC, len(P)))
need = {x[0] for lst in res_s.values() for x in lst} | set(control)
prop = {}
for fn in sorted(glob.glob(pdir + "/dms_*.jsonl")):
    for line in open(fn):
        v = json.loads(line)
        if v["pid"] in need and "positions" in v:
            prop[v["pid"]] = v["positions"]
uids = {P[pid]["uid"] for pid in need}
tests, tsrc = {}, {}
for line in open(problems):
    r = json.loads(line)
    if r["uid"] in uids:
        tests[r["uid"]] = (r["tests"], r["time_limit"]); tsrc[r["uid"]] = r["test_source"]
items = []      # (id, bin, pid, code of variant, j)
for b, lst in res_s.items():
    for n, (pid, e, k, j) in enumerate(lst):
        pos = prop[pid]
        items.append(((b, n), b, pid, apply(P[pid]["code"], [(pos[p]["s"], pos[p]["e"], pos[p]["alts"][a]) for p, a in e]), j))
for n, pid in enumerate(control):
    items.append((("control", n), "control", pid, P[pid]["code"], 1.0))
jobs = []
for key, b, pid, vcode, j in items:
    ts, tl = tests[P[pid]["uid"]]
    fresh = candidates(ts, random.Random(h(pid + "adj")))[:20]
    if not fresh: continue
    tt = [{"i": x, "o": ""} for x in fresh]
    jobs.append(((key, "p"), P[pid]["code"], tt, tl, "text")); jobs.append(((key, "v"), vcode, tt, tl, "text"))
print("pairs", len(jobs) // 2, flush=True)
res = {}
with sandbox_pool.pool(250) as pool:
    for key, v in pool.imap_unordered(sandbox_pool.run_job, jobs, chunksize=8):
        res[key] = v
with open(out + "/adjudication_pairs.jsonl", "w") as fdump:
    fresh_by = {}
    for ((key, _), pcode, tt, tl, _m) in jobs[::2]:
        fresh_by[key] = [t["i"] for t in tt]
    for key, b, pid, vcode, j in items:
        if (key, "p") not in res: continue
        (vp, hp), (vv, hv) = res[(key, "p")], res[(key, "v")]
        fdump.write(json.dumps({"key": [str(key[0]), key[1]], "bin": str(b), "pid": pid, "uid": P[pid]["uid"], "time_limit": tests[P[pid]["uid"]][1], "parent_code": P[pid]["code"], "variant_code": vcode,
                                "fresh_inputs": fresh_by[key], "parent_verdicts": vp, "parent_output_hashes": hp, "variant_verdicts": vv, "variant_output_hashes": hv}) + "\n")
rows = collections.defaultdict(collections.Counter)
for key, b, pid, vcode, j in items:
    strata = [str(b)]
    if b not in ("control", "D"):
        strata += ["A, Jaccard below 0.8" if j < 0.8 else "A, Jaccard from 0.8", "A, tests: " + tsrc[P[pid]["uid"]]]
    if (key, "p") not in res:
        for s in strata: rows[s]["no fresh input"] += 1
        continue
    (vp, hp), (vv, hv) = res[(key, "p")], res[(key, "v")]
    us = [i for i in range(len(vp)) if vp[i] in ("pass", "wrong_answer")]
    if not us:
        for s in strata: rows[s]["no usable fresh input"] += 1
        continue
    ne = any(vv[i] in ("runtime_error", "timeout") or hv[i] != hp[i] for i in us)
    for s in strata: rows[s]["not equivalent" if ne else "equivalent"] += 1
order = [str(b) for b in BINS] + ["full", "D", "control", "A, Jaccard below 0.8", "A, Jaccard from 0.8"] + sorted(s for s in rows if s.startswith("A, tests"))
w = ["# Gate 5: false-pass rate of the verifier by edit-distance stratum\n",
     "Passing variants of arm A (levels in edits; full = the whole interface), passing variants of arm D, and the parent against itself (control). Passing variants seen: " + ", ".join("%s %d" % (k, v) for k, v in sorted(seen.items(), key=lambda kv: str(kv[0]))) + ".\n",
     "| stratum | sampled | adjudicated | not equivalent | share not equivalent (95% interval) | no fresh input |\n|---|---|---|---|---|---|"]
out_rows = []
for s in order:
    c = rows.get(s)
    if not c: continue
    adj = c["not equivalent"] + c["equivalent"]; lo, hi = wilson(c["not equivalent"], adj)
    noin = c["no fresh input"] + c["no usable fresh input"]
    w.append("| %s | %d | %d | %d | %s | %d |" % (s, adj + noin, adj, c["not equivalent"], ("%.3f (%.3f to %.3f)" % (c["not equivalent"] / adj, lo, hi)) if adj else "n/a", noin))
    out_rows.append({"stratum": s, "sampled": adj + noin, "adjudicated": adj, "not_equivalent": c["not equivalent"], "no_input": noin, "ci": [lo, hi]})
open(out + "/adjudication_sample.md", "w").write("\n".join(w) + "\n")
json.dump({"rows": out_rows, "seen": {str(k): v for k, v in seen.items()}}, open(out + "/adjudication_sample.json", "w"), indent=1)
print("\n".join(w))
