#!/usr/bin/env python3
"""Gate 3. Counter-selection pools and clonotypes, from the verdict profiles of the repertoire.

Per problem: programs that pass every test (binders), programs that fail (competitors), each failing program typed by the dominant failure letter
(w wrong answer, r runtime error, t timeout) and by whether it passes some tests (partial binder) or none. Clonotypes are found by greedy leader
clustering on Jaccard similarity of token 3-grams at 0.50, 0.70 and 0.80, among all programs, among passing programs and among failing programs.
The parents for the scan are the leaders of the passing clonotypes at 0.80, largest clonotype first, at most 5 per problem. A problem without a
reference program is certified when a generated program passes every test.
    python3 gate3.py QUEUE_DIR VERDICT_DIR PROBLEMS_GATE1_ALL.jsonl OUT_DIR [--allow-missing]
"""
import collections, glob, json, os, random, re, statistics, sys
from multiprocessing import Pool

TH = (0.5, 0.7, 0.8)
MAX_PARENTS = 5

def shingles(code, n=3):
    toks = re.findall(r"[A-Za-z_]\w*|\d+|\S", code)
    return frozenset(zip(*[toks[i:] for i in range(n)])) if len(toks) >= n else frozenset([tuple(toks)])

def jac(x, y):
    u = len(x | y)
    return len(x & y) / u if u else 1.0

def leaders(items, t):
    """items: list of (index, shingle set). Returns list of [leader index, size]."""
    reps = []
    for i, s in items:
        for r in reps:
            if jac(s, r[2]) >= t:
                r[1] += 1
                break
        else:
            reps.append([i, 1, s])
    return [[i, n] for i, n, _ in reps]

def ftype(v):
    c = collections.Counter(x for x in v if x != "p")
    return c.most_common(1)[0][0] if c else "p"

def process(job):
    uid, progs = job  # progs: list of (lineage, draw, temperature, code, v)
    sh = [shingles(p[3]) for p in progs]
    passing = [i for i, p in enumerate(progs) if set(p[4]) == {"p"}]
    failing = [i for i, p in enumerate(progs) if "p" not in set(p[4]) or set(p[4]) != {"p"}]
    failing = [i for i in range(len(progs)) if i not in set(passing)]
    row = {"uid": uid, "n_programs": len(progs), "n_pass": len(passing), "n_fail": len(failing), "clonotypes": {}}
    for t in TH:
        row["clonotypes"]["%.2f" % t] = {"all": len(leaders([(i, sh[i]) for i in range(len(progs))], t)),
                                         "pass": len(leaders([(i, sh[i]) for i in passing], t)), "fail": len(leaders([(i, sh[i]) for i in failing], t))}
    fail_types = collections.Counter(); partial = 0; frac = []
    for i in failing:
        v = progs[i][4]
        fail_types[ftype(v)] += 1
        has_p = "p" in v
        partial += has_p
        frac.append(v.count("p") / len(v))
    row["fail_types"] = dict(fail_types); row["n_partial"] = partial; row["fail_pass_fraction_mean"] = (sum(frac) / len(frac)) if frac else None
    ld = sorted(leaders([(i, sh[i]) for i in passing], 0.8), key=lambda x: -x[1])[:MAX_PARENTS]
    row["parents"] = [{"lineage": progs[i][0], "draw": progs[i][1], "clonotype_size": n} for i, n in ld]
    row["by_lineage_temp"] = {}
    for (lin, temp) in {(p[0], p[2]) for p in progs}:
        idx = [i for i, p in enumerate(progs) if p[0] == lin and p[2] == temp]
        npass = [i for i in idx if i in set(passing)]
        row["by_lineage_temp"]["%s|%s" % (lin, temp)] = {"n": len(idx), "pass": len(npass),
            "clono_all_08": len(leaders([(i, sh[i]) for i in idx], 0.8)), "clono_pass_08": len(leaders([(i, sh[i]) for i in npass], 0.8))}
    parents = [dict(progs[i][:3] and {"lineage": progs[i][0], "draw": progs[i][1], "code": progs[i][3], "clonotype_size": n, "uid": uid}) for i, n in ld]
    return row, parents

def boot(vals, B=1000, seed=0):
    r = random.Random(seed); n = len(vals)
    m = sorted(sum(r.choices(vals, k=n)) / n for _ in range(B))
    return sum(vals) / n, m[int(0.025 * B)], m[int(0.975 * B) - 1]

if __name__ == "__main__":
    queue, vdir, problems, out = sys.argv[1:5]
    allow = "--allow-missing" in sys.argv
    os.makedirs(out, exist_ok=True)
    V = {}
    for fn in sorted(glob.glob(vdir + "/verdicts_*.jsonl")):
        for line in open(fn):
            r = json.loads(line); V[(r["uid"], r["lineage"], r["draw"])] = r["v"]
    by = collections.defaultdict(list); missing = n_total = 0
    for fn in sorted(glob.glob(queue + "/out/*.jsonl")):
        for line in open(fn):
            s = json.loads(line); n_total += 1
            v = V.get((s["uid"], s["lineage"], s["draw"]))
            if v is None:
                missing += 1; continue
            by[s["uid"]].append((s["lineage"], s["draw"], s["temperature"], s["code"], v))
    print("programs", n_total, "without a verdict", missing, "problems with programs", len(by), flush=True)
    if missing and not allow:
        sys.exit("verdicts missing for %d programs" % missing)
    info = {}
    for line in open(problems):
        r = json.loads(line)
        info[r["uid"]] = {"certified_ref": r["certified"], "test_source": r["test_source"], "source": r["source"], "n_tests": len(r["tests"]), "mutant_survival": r["mutant_survival"]}
    with Pool(64) as pool:
        res = pool.map(process, list(by.items()), chunksize=8)
    rows = [r for r, _ in res]
    with open(out + "/problems.jsonl", "w") as f:
        for r in rows:
            r.update(info[r["uid"]]); f.write(json.dumps(r) + "\n")
    with open(out + "/parents.jsonl", "w") as f:
        for _, ps in res:
            for p in ps:
                f.write(json.dumps(p) + "\n")
    # report
    N = len(rows)
    w = []
    add = lambda s="": w.append(s)
    add("# Gate 3: counter-selection pools and clonotypes\n")
    both = [1.0 if r["n_pass"] and r["n_fail"] else 0.0 for r in rows]
    anyp = [1.0 if r["n_pass"] else 0.0 for r in rows]
    add("Problems with programs: %d. Programs: %d." % (N, sum(r["n_programs"] for r in rows)))
    m, lo, hi = boot(both); add("Problems with at least one passing and one failing program: %.3f (%.3f to %.3f)." % (m, lo, hi))
    m, lo, hi = boot(anyp); add("Problems with at least one passing program: %.3f (%.3f to %.3f)." % (m, lo, hi))
    unc = [r for r in rows if not r["certified_ref"]]
    add("Problems with no reference program: %d, certified by a generated program that passes every test: %d (%.3f)." % (len(unc), sum(1 for r in unc if r["n_pass"]), (sum(1 for r in unc if r["n_pass"]) / len(unc)) if unc else 0))
    add("\n## Clonotypes per problem, mean (95% interval over problems)\n")
    add("| threshold | among all programs | among passing programs | among failing programs |\n|---|---|---|---|")
    for t in TH:
        k = "%.2f" % t; cells = []
        for g in ("all", "pass", "fail"):
            m, lo, hi = boot([float(r["clonotypes"][k][g]) for r in rows]); cells.append("%.2f (%.2f to %.2f)" % (m, lo, hi))
        add("| %s | %s |" % (k, " | ".join(cells)))
    add("\n## By lineage and temperature (token 3-gram Jaccard 0.80)\n")
    add("| lineage | temperature | programs | pass rate | problems solved | clonotypes per problem | passing clonotypes per problem |\n|---|---|---|---|---|---|---|")
    agg = collections.defaultdict(lambda: [0, 0, 0, 0, 0, 0])
    for r in rows:
        for k, d in r["by_lineage_temp"].items():
            a = agg[k]; a[0] += d["n"]; a[1] += d["pass"]; a[2] += 1 if d["pass"] else 0; a[3] += 1; a[4] += d["clono_all_08"]; a[5] += d["clono_pass_08"]
    for k in sorted(agg):
        a = agg[k]; lin, temp = k.split("|")
        add("| %s | %s | %d | %.3f | %.3f | %.2f | %.2f |" % (lin, temp, a[0], a[1] / a[0], a[2] / a[3], a[4] / a[3], a[5] / a[3]))
    add("\n## Counter-selection pool: composition of the failing programs\n")
    ft = collections.Counter(); part = nf = 0
    for r in rows:
        ft.update(r["fail_types"]); part += r["n_partial"]; nf += r["n_fail"]
    tot = sum(ft.values())
    add("Failing programs: %d. By dominant failure: %s. Partial binders (pass some tests, fail others): %d (%.3f)." % (nf, ", ".join("%s %d (%.3f)" % (k, v, v / tot) for k, v in ft.most_common()), part, part / nf if nf else 0))
    add("\n## Display: fraction of tests passed by failing programs, by source of the tests\n")
    add("| test source | problems | mean fraction of tests passed by a failing program |\n|---|---|---|")
    byts = collections.defaultdict(list)
    for r in rows:
        if r["fail_pass_fraction_mean"] is not None: byts[r["test_source"]].append(r["fail_pass_fraction_mean"])
    for k in sorted(byts):
        add("| %s | %d | %.3f |" % (k, len(byts[k]), sum(byts[k]) / len(byts[k])))
    npar = sum(len(r["parents"]) for r in rows)
    add("\n## Parents for the scan\n")
    add("Problems with at least one parent: %d. Parents: %d (at most %d per problem). Mean passing clonotypes at 0.80 per problem with a parent: %.2f." % (sum(1 for r in rows if r["parents"]), npar, MAX_PARENTS, statistics.mean([r["clonotypes"]["0.80"]["pass"] for r in rows if r["parents"]] or [0])))
    open(out + "/report.md", "w").write("\n".join(w) + "\n")
    print("\n".join(w))
