#!/usr/bin/env python3
"""Audit bundle of A1: the gate 4 adjudication by suite-strength stratum (gate4/verifier_error_strata.py) re-run with the same seed and sample size, with every pair recorded
(parent code, variant code, fresh inputs, verdicts and output texts of both) in OUT_DIR/adjudication_pairs_gate4.jsonl.
Original description follows.

Gate 4, addendum. Verifier error by suite-strength stratum.

For every stratum (source of the tests), the declared-break variants are counted, those that pass every test are counted, and up to N of them are adjudicated against their parent
on up to 20 fresh inputs, as in scan_analyse.py. A variant that differs from its parent on a fresh input is a suite error: the suite passed a program that is not equivalent to the parent.
Estimated suite error per declared-break variant = (share passing every test) x (share not equivalent among those that could be adjudicated). Wilson 95% intervals on the second share.
    python3 verifier_error_strata.py PARENTS.jsonl VARIANTS_DIR VERDICT_DIR PROBLEMS_GATE1_ALL.jsonl OUT_DIR [N_PER_STRATUM]
"""
import collections, glob, hashlib, json, math, os, random, sys
sys.path.insert(0, "/path/to/codetlm_root/sandbox"); sys.path.insert(0, "/path/to/codetlm_root/gate1")
import sandbox_pool
from strengthen import candidates

parents_path, vdir, verdir, problems, out = sys.argv[1:6]
N = int(sys.argv[6]) if len(sys.argv) > 6 else 6000
os.makedirs(out, exist_ok=True)
h = lambda s: int(hashlib.blake2b(s.encode(), digest_size=4).hexdigest(), 16)
def apply(code, edits):
    for s, e, r in sorted(edits, key=lambda x: -x[0]):
        code = code[:s] + r + code[e:]
    return code
def wilson(k, n, z=1.96):
    if n == 0: return (0, 0)
    p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n); r = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return ((c - r) / d, (c + r) / d)
P = {}
for line in open(parents_path):
    p = json.loads(line); P["%s|%s|%d" % (p["uid"], p["lineage"], p["draw"])] = p
info, tests = {}, {}
need = {p["uid"] for p in P.values()}
for line in open(problems):
    r = json.loads(line)
    if r["uid"] in need:
        info[r["uid"]] = (r["test_source"], r["mutant_survival"]); tests[r["uid"]] = (r["tests"], r["time_limit"])
Vr = {}
for fn in glob.glob(verdir + "/scan_verdicts_*.jsonl"):
    for line in open(fn):
        r = json.loads(line); Vr[(r["pid"], r["i"])] = r["v"]
brk, passes = collections.Counter(), collections.defaultdict(list)
for fn in glob.glob(vdir + "/variants_*.jsonl"):
    for line in open(fn):
        v = json.loads(line)
        if "edits" not in v or v["declared"] != "break":
            continue
        st = info[P[v["pid"]]["uid"]][0]
        brk[st] += 1
        if set(Vr[(v["pid"], v["i"])]) == {"p"}:
            passes[st].append((v["pid"], v["i"], v["edits"]))
rnd = random.Random(0); sample = {}
for st, lst in passes.items():
    rnd.shuffle(lst); sample[st] = lst[:N]
jobs = []
for st, lst in sample.items():
    for pid, i, edits in lst:
        p = P[pid]; ts, tl = tests[p["uid"]]
        fresh = candidates(ts, random.Random(h(pid + "adj")))[:20]
        if not fresh: continue
        tt = [{"i": x, "o": ""} for x in fresh]
        jobs.append((((pid, i), "p"), p["code"], tt, tl, "text")); jobs.append((((pid, i), "v"), apply(p["code"], edits), tt, tl, "text"))
res = {}
with sandbox_pool.pool(250) as pool:
    for key, v in pool.imap_unordered(sandbox_pool.run_job, jobs, chunksize=8):
        res[key] = v
with open(out + "/adjudication_pairs_gate4.jsonl", "w") as fd:
    for st, lst in sample.items():
        for pid, i, edits in lst:
            if (((pid, i), "p")) not in res: continue
            p = P[pid]; ts, tl = tests[p["uid"]]
            fresh = candidates(ts, random.Random(h(pid + "adj")))[:20]
            (vp, hp), (vv, hv) = res[((pid, i), "p")], res[((pid, i), "v")]
            fd.write(json.dumps({"stratum": st, "pid": pid, "i": i, "uid": p["uid"], "time_limit": tl, "parent_code": p["code"], "variant_code": apply(p["code"], edits), "fresh_inputs": fresh,
                                 "parent_verdicts": vp, "parent_output_hashes": hp, "variant_verdicts": vv, "variant_output_hashes": hv}) + "\n")
rows = []
for st in sorted(brk):
    c = collections.Counter()
    for pid, i, edits in sample.get(st, []):
        if (((pid, i), "p")) not in res: c["no fresh input"] += 1; continue
        (vp, hp), (vv, hv) = res[((pid, i), "p")], res[((pid, i), "v")]
        us = [k for k in range(len(vp)) if vp[k] in ("pass", "wrong_answer")]
        if not us: c["no usable fresh input"] += 1; continue
        c["not equivalent" if any(vv[k] in ("runtime_error", "timeout") or hv[k] != hp[k] for k in us) else "equivalent"] += 1
    adj = c["not equivalent"] + c["equivalent"]
    lo, hi = wilson(c["not equivalent"], adj)
    share = len(passes[st]) / brk[st]
    rows.append({"stratum": st, "break_variants": brk[st], "pass_all": len(passes[st]), "share_pass": share, "sampled": len(sample.get(st, [])), "adjudicated": adj, "not_equivalent": c["not equivalent"],
                 "no_fresh_input": c["no fresh input"] + c["no usable fresh input"], "error_among_adjudicated": (c["not equivalent"] / adj) if adj else None, "ci": [lo, hi],
                 "estimated_suite_error": share * (c["not equivalent"] / adj) if adj else None})
json.dump(rows, open(out + "/verifier_error_strata.json", "w"), indent=1)
w = ["# Verifier error by suite-strength stratum\n", "| test source | declared-break variants | pass every test | share | adjudicated | not equivalent | error among adjudicated (95% interval) | no fresh input | estimated suite error per declared-break variant |\n|---|---|---|---|---|---|---|---|---|"]
for r in rows:
    w.append("| %s | %d | %d | %.3f | %d | %d | %s | %d | %s |" % (r["stratum"], r["break_variants"], r["pass_all"], r["share_pass"], r["adjudicated"], r["not_equivalent"],
             ("%.3f (%.3f to %.3f)" % (r["error_among_adjudicated"], r["ci"][0], r["ci"][1])) if r["adjudicated"] else "n/a", r["no_fresh_input"], ("%.4f" % r["estimated_suite_error"]) if r["estimated_suite_error"] is not None else "n/a"))
open(out + "/verifier_error_strata.md", "w").write("\n".join(w) + "\n")
print("\n".join(w))
