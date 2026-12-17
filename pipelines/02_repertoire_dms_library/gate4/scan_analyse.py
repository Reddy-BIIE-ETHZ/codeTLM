#!/usr/bin/env python3
"""Gate 4, step 3. The tolerance map, the operators against their declared effects, and the adjudication of the disagreements.

Tolerance of a position (parent, position): among its tested alternatives, `intolerant` if none passes every test, `tolerant` if at least half do, `mixed` otherwise;
positions with fewer than 5 alternatives are not classified. Intolerant positions are split by the verdict pattern of their alternatives: `every test fails` when
every alternative fails every test, `some tests pass` otherwise.
Adjudication: variants whose operator declared `break` and that nevertheless pass every test (up to 20,000, sampled) are run against their parent on up to 20 fresh inputs
(integer perturbations of the problem's own inputs, kept when the parent exits normally). If the outputs differ on any fresh input the variant is not equivalent to the parent and
the suite passed a wrong program (verifier error); otherwise it is equivalent on these inputs, or the suite and the fresh inputs both miss the difference.
    python3 scan_analyse.py PARENTS.jsonl VARIANTS_DIR VERDICT_DIR PROBLEMS_GATE1_ALL.jsonl OUT_DIR
"""
import collections, glob, hashlib, json, os, random, sys
sys.path.insert(0, "/path/to/codetlm_root/sandbox"); sys.path.insert(0, "/path/to/codetlm_root/gate1")
import sandbox_pool
from strengthen import candidates

parents_path, vdir, verdir, problems, out = sys.argv[1:6]
os.makedirs(out, exist_ok=True)
h = lambda s: int(hashlib.blake2b(s.encode(), digest_size=4).hexdigest(), 16)
def apply(code, edits):
    for s, e, r in sorted(edits, key=lambda x: -x[0]):
        code = code[:s] + r + code[e:]
    return code
P = {}
for line in open(parents_path):
    p = json.loads(line); P["%s|%s|%d" % (p["uid"], p["lineage"], p["draw"])] = p
Vr = {}
for fn in glob.glob(verdir + "/scan_verdicts_*.jsonl"):
    for line in open(fn):
        r = json.loads(line); Vr[(r["pid"], r["i"])] = r["v"]
Var = {}
for fn in glob.glob(vdir + "/variants_*.jsonl"):
    for line in open(fn):
        v = json.loads(line)
        if "edits" in v:
            Var[(v["pid"], v["i"])] = v
missing = [k for k in Var if k not in Vr]
print("variants", len(Var), "with a verdict", len(Var) - len(missing), flush=True)
pos = collections.defaultdict(list)
ops = collections.defaultdict(lambda: collections.Counter())
dis = []
for k, v in Var.items():
    s = Vr.get(k)
    if s is None:
        continue
    allp, nop = set(s) == {"p"}, "p" not in s
    if v["kind"] == "lm":
        pos[(v["pid"], v["pos"])].append(s)
    ops[(v["kind"], v["declared"])]["n"] += 1
    ops[(v["kind"], v["declared"])]["all_pass"] += allp
    ops[(v["kind"], v["declared"])]["none_pass"] += nop
    ops[(v["kind"], v["declared"])]["partial"] += (not allp and not nop)
    if (v["declared"] == "break" or os.environ.get("ADJ_ALL")) and allp:  # ADJ_ALL is for testing the adjudication path
        dis.append(k)
tol = collections.Counter(); intol = collections.Counter(); per_parent = collections.defaultdict(collections.Counter)
for (pid, pi), ss in pos.items():
    if len(ss) < 5:
        continue
    npass = sum(1 for s in ss if set(s) == {"p"})
    c = "intolerant" if npass == 0 else "tolerant" if npass * 2 >= len(ss) else "mixed"
    tol[c] += 1; per_parent[pid][c] += 1
    if c == "intolerant":
        intol["every test fails" if all("p" not in s for s in ss) else "some tests pass"] += 1
rep = ["# Gate 4: the scan\n"]
rep.append("Parents with variants: %d. Variants: %d, with a verdict %d." % (len({k[0] for k in Var}), len(Var), len(Var) - len(missing)))
n = sum(tol.values())
rep.append("\n## Tolerance map\n\nClassified positions: %d. " % n + ", ".join("%s %d (%.3f)" % (k, v, v / n) for k, v in tol.most_common()) + ".")
ni = sum(intol.values())
if ni:
    rep.append("Intolerant positions by verdict pattern of their alternatives: " + ", ".join("%s %d (%.3f)" % (k, v, v / ni) for k, v in intol.most_common()) + ".")
rep.append("\n## Operators against their declared effects\n\n| operator | declared | variants | pass every test | pass none | pass some |\n|---|---|---|---|---|---|")
for (kind, d), c in sorted(ops.items()):
    rep.append("| %s | %s | %d | %d (%.3f) | %d (%.3f) | %d (%.3f) |" % (kind, d, c["n"], c["all_pass"], c["all_pass"] / c["n"], c["none_pass"], c["none_pass"] / c["n"], c["partial"], c["partial"] / c["n"]))
# adjudication
random.Random(0).shuffle(dis); dis = dis[:20000]
need = {P[k[0]]["uid"] for k in dis}
T = {}
for line in open(problems):
    r = json.loads(line)
    if r["uid"] in need:
        T[r["uid"]] = (r["tests"], r["time_limit"])
jobs = []
for k in dis:
    p = P[k[0]]; tests, tl = T[p["uid"]]
    fresh = candidates(tests, random.Random(h(k[0] + "adj")))[:20]
    if not fresh: continue
    tt = [{"i": x, "o": ""} for x in fresh]
    jobs.append(((k, "parent"), p["code"], tt, tl, "text")); jobs.append(((k, "variant"), apply(p["code"], Var[k]["edits"]), tt, tl, "text"))
res = {}
with sandbox_pool.pool(250) as pool:
    for key, v in pool.imap_unordered(sandbox_pool.run_job, jobs, chunksize=8):
        res[key] = v
verdict = collections.Counter()
for k in dis:
    if (k, "parent") not in res: verdict["no fresh input"] += 1; continue
    (vp, hp), (vv, hv) = res[(k, "parent")], res[(k, "variant")]
    usable = [i for i in range(len(vp)) if vp[i] in ("pass", "wrong_answer")]
    if not usable: verdict["no usable fresh input"] += 1; continue
    differ = any(vv[i] in ("runtime_error", "timeout") or hv[i] != hp[i] for i in usable)
    verdict["not equivalent (suite error)" if differ else "equivalent on fresh inputs"] += 1
rep.append("\n## Adjudication of variants declared `break` that pass every test\n")
nd = sum(verdict.values())
rep.append("Sampled: %d. " % nd + ", ".join("%s %d (%.3f)" % (k, v, v / nd) for k, v in verdict.most_common() if nd) + ".")
open(out + "/report.md", "w").write("\n".join(rep) + "\n")
json.dump({"tolerance": tol, "intolerant_pattern": intol, "adjudication": verdict}, open(out + "/summary.json", "w"), indent=1)
with open(out + "/tolerance_map.jsonl", "w") as f:
    for (pid, pi), ss in pos.items():
        f.write(json.dumps({"pid": pid, "pos": pi, "alternatives": len(ss), "passing": sum(1 for s in ss if set(s) == {"p"})}) + "\n")
print("\n".join(rep))
