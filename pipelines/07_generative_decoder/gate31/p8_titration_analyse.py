#!/usr/bin/env python3
"""P8 gate 31 titration and staging: level 3 on E (equal-weight mean over the easy, medium and hard strata) for a set of TLM arms, per epoch, three seeds, and the paired difference of each arm from a reference arm of the same prefix (the seeds share problems and splits, so seeds pair).
    python3 p8_titration_analyse.py PREFIX ARMS_COMMA REFERENCE_ARM EPOCHS_COMMA [MEASURE]    (arms are the folders G/PREFIX_tlm_ARM; MEASURE l3 or solved1)
Writes G/PREFIX_titration.json and prints a table."""
import json, numpy as np, os, sys
C = "/path/to/codetlm_root"; G = C + "/gate31"
prefix, arms, ref, eps = sys.argv[1], sys.argv[2].split(","), sys.argv[3], [int(x) for x in sys.argv[4].split(",")]; meas = sys.argv[5] if len(sys.argv) > 5 else "l3"
E = json.load(open(C + "/gate30/E.json")); strat = {u: s for s, us in E.items() for u in us}
def eq(arm, ep):
    out = []
    for s in range(3):
        d = "%s/%s_tlm_%s/s%d" % (G, prefix, arm, s); fn = "%s/perproblem_full_s%d_e%d.npz" % (d, s, ep)
        if not os.path.exists(fn): return None
        held = json.load(open(d + "/held_problems.json")); z = np.load(fn)
        out.append(float(np.mean([np.nanmean(z[meas][[i for i, u in enumerate(held) if strat.get(u) == st]]) for st in ("easy", "medium", "hard")])))
    return out
res = {}
for a in arms:
    for e in eps:
        v = eq(a, e)
        if v is not None: res[(a, e)] = v
print("arm", *["e%d" % e for e in eps], sep="\t")
for a in arms:
    print(a, *[("%.4f (%.4f)" % (np.mean(res[(a, e)]), np.std(res[(a, e)], ddof=1))) if (a, e) in res else "-" for e in eps], sep="\t")
print("paired difference from", ref, "(mean over seeds; spread of the reference over seeds in brackets)")
for a in arms:
    if a == ref: continue
    row = []
    for e in eps:
        if (a, e) in res and (ref, e) in res:
            d = np.array(res[(a, e)]) - np.array(res[(ref, e)]); row.append("%+.4f (ref sd %.4f)" % (d.mean(), np.std(res[(ref, e)], ddof=1)))
        else: row.append("-")
    print(a, *row, sep="\t")
json.dump({"%s|%d" % k: v for k, v in res.items()}, open("%s/%s_titration_%s.json" % (G, prefix, meas), "w"), indent=1)
