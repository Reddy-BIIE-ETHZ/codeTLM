#!/usr/bin/env python3
"""Gate 24 of package P6 (CPU, ALPS): inventory of what the problem-level panel (gate 7) and the full single-token scan (gate 4) hold for held-out and training parents. Counts only; no score is computed.
Held-out and training sides are those of split v2 (gate6/out_v2/split_v2.json). A pair or variant is a binder if every test passes, a partial binder if some pass, a non-binder if none passes.
    python3 gate24_inventory.py g7|dms OUT_JSON"""
import collections, glob, json, multiprocessing as mp, sys
C = "/path/to/codetlm_root"; what, out = sys.argv[1:3]
split = json.load(open(C + "/gate6/out_v2/split_v2.json")); side = lambda u: split[u]["role"] if u in split else "unknown"
BANDS = [(-9, 0.6), (0.6, 0.7), (0.7, 0.8), (0.8, 0.9), (0.9, 9)]
def band(c): return next("%g_%g" % (a, b) for a, b in BANDS if a <= c < b)
def cls(v): return "binder" if set(v) == {"p"} else "non" if "p" not in v else "partial"
def g7_one(fn):
    n = collections.Counter(); par = collections.defaultdict(lambda: collections.Counter()); ex = []
    for line in open(fn):
        r = json.loads(line); u = r["pid"].split("|")[0]; t = r["target"]; ps, ts = side(u), side(t); c = cls(r["v"]); b = band(r["cos"]); key = "%s>%s|%s" % (ps, ts, r["role"])
        n[key + "|" + c] += 1; n[key + "|" + b + "|" + c] += 1; n[key + "|pairs"] += 1
        if c != "non": par[u]["%s|%s|%s" % (ps, c, "lt0.8" if r["cos"] < 0.8 else "ge0.8")] += 1
    return dict(n), {u: dict(c) for u, c in par.items()}
def dms_one(fn):
    n = collections.Counter(); L = collections.Counter(); per = {}
    for line in open(fn):
        r = json.loads(line); u = r["pid"].split("|")[0]; s = side(u); c = collections.Counter(); mixed = None; cells = 0; ntest = 0
        for vs in r["pos"]:
            for v in vs:
                k = cls(v); c[k] += 1; ntest = len(v)
                if k == "partial":
                    cells += len(v)
                    if mixed is None: mixed = [[0, 0] for _ in v]
                    for i, x in enumerate(v): mixed[i][0 if x == "p" else 1] += 1
        informative = 0 if mixed is None else sum(1 for a, b in mixed if a > 0 and b > 0)
        n[s + "|variants"] += sum(c.values()); n[s + "|parents"] += 1
        for k in ("binder", "partial", "non"): n["%s|%s" % (s, k)] += c[k]
        n[s + "|partial_cells"] += cells; n[s + "|informative_tests"] += informative; n[s + "|tests"] += ntest; n[s + "|parents_with_partial"] += int(c["partial"] > 0); n[s + "|parents_with_informative_tests"] += int(informative >= 2)
        L[(s, min(ntest, 60))] += 1; per[r["pid"]] = [s, ntest, c["binder"], c["partial"], c["non"], informative]
    return dict(n), {"%s|%d" % k: v for k, v in L.items()}, per
if __name__ == "__main__":
    if what == "g7":
        files = sorted(glob.glob(C + "/gate7/verdicts/g7_verdicts_*.jsonl")); tot = collections.Counter(); par = collections.defaultdict(collections.Counter)
        with mp.Pool(min(len(files), 32)) as p:
            for n, pa in p.imap_unordered(g7_one, files):
                tot.update(n)
                for u, c in pa.items(): par[u].update(c)
        pc = collections.Counter()
        for u, c in par.items():
            for k in c: pc[k] += 1
        json.dump({"pairs": dict(tot), "parents_with_nonnon": dict(pc), "n_parents_with_any": len(par)}, open(out, "w"), indent=1)
    else:
        files = sorted(glob.glob(C + "/gate4/dms_verdicts/dms_verdicts_*.jsonl")); tot = collections.Counter(); L = collections.Counter(); per = {}
        with mp.Pool(min(len(files), 64)) as p:
            for n, l, pe in p.imap_unordered(dms_one, files): tot.update(n); L.update(l); per.update(pe)
        json.dump({"totals": dict(tot), "tests_per_problem_hist": dict(L), "per_parent": per}, open(out, "w"))
    print("written", out)
