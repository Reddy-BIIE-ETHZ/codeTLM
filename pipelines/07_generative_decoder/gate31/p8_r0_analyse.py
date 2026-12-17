import json, math, numpy as np, os, sys
R = "results/gate31/r0"
E = json.load(open(f"{R}/E.json"))
strat = {u: s for s, us in E.items() for u in us}
K = 1000
def passk(c, k): return 1.0 if K - c < k else 1 - math.comb(K - c, k) / math.comb(K, k)
out = {"tlm": {}, "dec": {}}
# TLM: per-problem arrays for the held (E problems with a passing program) set
tl = {}
for s in range(3):
    held = json.load(open(f"{R}/s{s}/held_problems.json"))
    z = np.load(f"{R}/s{s}/perproblem_full_s{s}_e3.npz")
    for st in ["easy", "medium", "hard"]:
        idx = [i for i, u in enumerate(held) if strat.get(u) == st]
        for m in ["l3", "solved1", "calls", "solved1_random", "calls_random", "shuf_solved1", "shuf_l3"]:
            tl.setdefault((st, m), []).append(float(np.nanmean(z[m][idx])) if idx else float("nan"))
        tl.setdefault((st, "n"), []).append(len(idx))
        tl.setdefault((st, "n_l3"), []).append(int(np.isfinite(z["l3"][idx]).sum()))
for (st, m), v in tl.items():
    out["tlm"][f"{st}:{m}"] = {"seeds": v, "mean": float(np.mean(v)), "sd": float(np.std(v, ddof=1)) if len(v) > 1 else None}
# decoder: pass@k per stratum
for s in range(3):
    pp = {}
    for l in open(f"{R}/verdicts_s{s}.jsonl"):
        r = json.loads(l); c = sum(1 for x in r["cls"] if x == 3)
        pp[r["uid"]] = {k: passk(c, k) for k in (1, 10, 100)} | {"c": c, "novel_hits": len(r.get("hits", [])), "unique": r.get("unique")}
    for st in E:
        us = [u for u in E[st] if u in pp]
        for k in (1, 10, 100):
            out["dec"].setdefault(f"{st}:pass@{k}", []).append(float(np.mean([pp[u][k] for u in us])))
        out["dec"].setdefault(f"{st}:n", []).append(len(us))
        out["dec"].setdefault(f"{st}:frac_any", []).append(float(np.mean([pp[u]["c"] > 0 for u in us])))
summ = {k: {"seeds": v, "mean": float(np.mean(v)), "sd": float(np.std(v, ddof=1))} for k, v in out["dec"].items()}
out["dec"] = summ
json.dump(out, open(f"{R}/r0_summary.json", "w"), indent=1)
for k, v in out["tlm"].items(): print("TLM", k, round(v["mean"], 4), None if v["sd"] is None else round(v["sd"], 4))
for k, v in out["dec"].items(): print("DEC", k, round(v["mean"], 4), round(v["sd"], 4))
