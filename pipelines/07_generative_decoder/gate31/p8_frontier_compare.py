#!/usr/bin/env python3
"""P8 internal check (1 December 2026), part 2: frontier models (Sonnet 5.5, Opus 5.5; 16 samples per problem on E) and Qwen2.5-Coder-7B matched to the decoder's sampler (100 samples per problem on E) against decoder A, all measured on the 460 problems of E and re-weighted to the 1,861 held-out problems by the share of each stratum (as p8_llm_compare.py: the strata come from the table, not from any of these models).
Interval: bootstrap over the problems of E within each stratum (1,000 resamples, seed 0).
    python3 p8_frontier_compare.py TABLES_DIR E_JSON OUT_JSON NAME=VERDICTS_JSONL [NAME=VERDICTS_JSONL ...]"""
import csv, json, sys
import numpy as np
tab, ef, outf = sys.argv[1:4]; arms = [a.split("=", 1) for a in sys.argv[4:]]
E = json.load(open(ef)); strata = list(E.keys())
def stratum(n): return "easy" if n > 40 else "medium" if n >= 14 else "hard" if n >= 1 else "unsolved"
held = [stratum(int(r["n_passing_programs"])) for r in csv.DictReader(open(tab + "/problems.csv")) if r["role_v2"] == "heldout"]
share = {s: held.count(s) / len(held) for s in strata}
def pk(n, c, k):
    if k > n: return float("nan")
    if n - c < k: return 1.0
    p = 1.0
    for i in range(k): p *= (n - c - i) / (n - i)
    return 1 - p
rng = np.random.default_rng(0); NB = 1000; boots = [{s: rng.integers(0, len(E[s]), len(E[s])) for s in strata} for _ in range(NB)]
out = {}
for name, fn in arms:
    h = {}
    for l in open(fn):
        r = json.loads(l); h[r["uid"]] = (len(r["cls"]), sum(1 for x in r["cls"] if x == 3))
    n = {v[0] for v in h.values()}; assert len(n) == 1, n; n = n.pop(); res = {"n_samples": n}
    for k in (1, 4, 16, 100):
        if k > n: continue
        per = {s: np.array([pk(n, h[u][1], k) for u in E[s]]) for s in strata}
        pop = lambda idx: sum(share[s] * (per[s].mean() if idx is None else per[s][idx[s]].mean()) for s in strata)
        v = [pop(b) for b in boots]; res["pass@%d" % k] = {"pop": float(pop(None)), "lo": float(np.percentile(v, 2.5)), "hi": float(np.percentile(v, 97.5)), "by_stratum": {s: float(per[s].mean()) for s in strata}}
    res["problems_with_hit"] = sum(1 for u in h if h[u][1] > 0); out[name] = res
json.dump({"share": share, "arms": out}, open(outf, "w"), indent=1)
for name, r in out.items(): print(name, "n", r["n_samples"], {k: "%.4f (%.4f to %.4f)" % (v["pop"], v["lo"], v["hi"]) for k, v in r.items() if k.startswith("pass@")}, "problems with a hit", r["problems_with_hit"], "of 460")
