#!/usr/bin/env python3
"""P8 gate 31 grid 2 (decoder A): pass@1, 10, 100 and the share of problems with a hit on E, per stratum, three seeds, and the equal-weight mean of pass@100 over the four strata with its spread over seeds, for the arms rgrid2_NAME (genE inside) and the reference arms
(round 0: r0/genE; round 1 arm LD: r1_dec_LD/genE). Reads E from gate 30. Writes rgrid2_summary.json.
    python3 p8_dec_grid_analyse.py"""
import json, math, numpy as np, os
C = "/path/to/codetlm_root"; G = C + "/gate31"; E = json.load(open(C + "/gate30/E.json")); K = 1000
ARMS = [("r0 (c0, r=0)", G + "/r0/genE"), ("c0_r025", G + "/rgrid2_c0_r025/genE"), ("c0_r05", G + "/rgrid2_c0_r05/genE"), ("c0_r1", G + "/rgrid2_c0_r1/genE"), ("c0_r2", G + "/rgrid2_c0_r2/genE"),
        ("LD (c1, r=0)", G + "/r1_dec_LD/genE"), ("c1_r025", G + "/rgrid2_c1_r025/genE"), ("c1_r05", G + "/rgrid2_c1_r05/genE"), ("c1_r1", G + "/rgrid2_c1_r1/genE"), ("c1_r2", G + "/rgrid2_c1_r2/genE")]
def passk(c, k):      # 1 - C(K-c, k) / C(K, k), as a product (the login node has Python 3.6, without math.comb)
    if K - c < k: return 1.0
    p = 1.0
    for i in range(k): p *= (K - c - i) / (K - i)
    return 1 - p
out = {}
for name, d in ARMS:
    per = {st: {"pass@1": [], "pass@10": [], "pass@100": [], "frac_any": []} for st in E}; eq = []
    for s in range(3):
        fn = "%s/verdicts_s%d.jsonl" % (d, s)
        if not os.path.exists(fn): continue
        pp = {}
        for l in open(fn):
            r = json.loads(l); c = sum(1 for x in r["cls"] if x == 3); pp[r["uid"]] = c
        for st in E:
            us = [u for u in E[st] if u in pp]
            for k in (1, 10, 100): per[st]["pass@%d" % k].append(float(np.mean([passk(pp[u], k) for u in us])))
            per[st]["frac_any"].append(float(np.mean([pp[u] > 0 for u in us])))
        eq.append(float(np.mean([per[st]["pass@100"][-1] for st in E])))
    out[name] = {"strata": per, "eq_pass@100": eq, "eq_mean": float(np.mean(eq)) if eq else None, "eq_sd": float(np.std(eq, ddof=1)) if len(eq) > 1 else None}
json.dump(out, open(G + "/rgrid2_summary.json", "w"), indent=1)
ref0 = out["r0 (c0, r=0)"]; ref1 = out["LD (c1, r=0)"]
print("arm\tn seeds\teq pass@100 (sd)\tdiff from ref\tper stratum pass@100 (easy medium hard unsolved)")
for name, _ in ARMS:
    o = out[name]
    if o["eq_mean"] is None: print(name, "missing"); continue
    ref = ref0 if name.startswith(("r0", "c0")) else ref1
    print("%s\t%d\t%.4f (%.4f)\t%+.4f\t%s" % (name, len(o["eq_pass@100"]), o["eq_mean"], o["eq_sd"], o["eq_mean"] - ref["eq_mean"], " ".join("%.4f" % np.mean(o["strata"][st]["pass@100"]) for st in E)))
print("strata order", list(E.keys()), "ref sd c0 %.5f c1 %.5f" % (ref0["eq_sd"], ref1["eq_sd"]))
