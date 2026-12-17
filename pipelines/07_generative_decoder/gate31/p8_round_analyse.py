#!/usr/bin/env python3
"""P8 gate 31: the reading of E for the arms of one round. For each arm: TLM (level 3, solved at the first call, calls; per stratum with a held-out passing program, three seeds) and decoder A (pass@1, 10, 100, share of problems with a hit; per stratum, three seeds),
and the equal-weight mean over strata of the two primary measures (level 3 over easy, medium, hard; pass@100 over the four strata) with its spread over seeds. Reads E from gate 30. Writes ROOT/r{R}_summary.json.
    python3 p8_round_analyse.py ROUND ARMS_COMMA [ROOT]"""
import json, math, numpy as np, os, sys
R = sys.argv[1]; arms = sys.argv[2].split(","); C = "/path/to/codetlm_root"; G = sys.argv[3] if len(sys.argv) > 3 else C + "/gate31"
E = json.load(open(C + "/gate30/E.json")); strat = {u: s for s, us in E.items() for u in us}; K = 1000
def passk(c, k): return 1.0 if K - c < k else 1 - math.comb(K - c, k) / math.comb(K, k)
def stats(v): v = [x for x in v]; return {"seeds": v, "mean": float(np.mean(v)), "sd": float(np.std(v, ddof=1)) if len(v) > 1 else None}
out = {}
for arm in arms:
    o = {"tlm": {}, "dec": {}}; td = "%s/r%s_tlm_%s" % (G, R, arm); dd = "%s/r%s_dec_%s/genE" % (G, R, arm)
    if os.path.isdir(td):
        tl = {}; eq = {m: [[] for _ in range(3)] for m in ("l3", "solved1")}
        for s in range(3):
            held = json.load(open("%s/s%d/held_problems.json" % (td, s))); z = np.load("%s/s%d/perproblem_full_s%d_e3.npz" % (td, s, s))
            for st in ["easy", "medium", "hard"]:
                idx = [i for i, u in enumerate(held) if strat.get(u) == st]
                for m in ["l3", "solved1", "calls", "solved1_random", "calls_random", "shuf_l3"]: tl.setdefault("%s:%s" % (st, m), []).append(float(np.nanmean(z[m][idx])) if idx else float("nan"))
                tl.setdefault("%s:n_l3" % st, []).append(int(np.isfinite(z["l3"][idx]).sum()))
                for m in eq: eq[m][s].append(tl["%s:%s" % (st, m)][-1])
        for k, v in tl.items(): o["tlm"][k] = stats(v)
        for m in eq: o["tlm"]["eqmean:" + m] = stats([float(np.mean(x)) for x in eq[m]])
    if os.path.isdir(dd):
        dec = {}; eqp = [[] for _ in range(3)]
        for s in range(3):
            fn = "%s/verdicts_s%d.jsonl" % (dd, s)
            if not os.path.exists(fn): continue
            pp = {}
            for l in open(fn):
                r = json.loads(l); c = sum(1 for x in r["cls"] if x == 3); pp[r["uid"]] = {k: passk(c, k) for k in (1, 10, 100)} | {"c": c}
            for st in E:
                us = [u for u in E[st] if u in pp]
                for k in (1, 10, 100): dec.setdefault("%s:pass@%d" % (st, k), []).append(float(np.mean([pp[u][k] for u in us])))
                dec.setdefault("%s:frac_any" % st, []).append(float(np.mean([pp[u]["c"] > 0 for u in us])))
            eqp[s] = [dec["%s:pass@100" % st][-1] for st in E]
        for k, v in dec.items(): o["dec"][k] = stats(v)
        if all(len(x) == len(E) for x in eqp): o["dec"]["eqmean:pass@100"] = stats([float(np.mean(x)) for x in eqp])
    out[arm] = o
json.dump(out, open("%s/r%s_summary.json" % (G, R), "w"), indent=1)
for arm, o in out.items():
    for grp in ("tlm", "dec"):
        for k, v in o[grp].items():
            if k.startswith("eqmean") or k.endswith(("pass@100", "frac_any")) or k.endswith(":l3"): print(arm, grp, k, round(v["mean"], 4), None if v["sd"] is None else round(v["sd"], 4))
