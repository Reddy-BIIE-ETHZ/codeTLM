#!/usr/bin/env python3
"""P8 part 2, internal check (1 December 2026): decoder A (the arms of the scaling plan) against the open generators of the table on held-out problems, as functions of inference compute and of training compute, and an extrapolation of the decoder's trend to the level of the generators.
Population: the 1,861 held-out problems of split v2 (whole clusters). The generators of the table (7 models, 16 samples per problem: 8 at temperature 0.6 and 8 at 1.0) are measured on all of them, without any stratification (no selection bias). The decoder arms are measured on E (460 problems in four strata of difficulty, strata set by the passing programs among the 112 of the table); their pass@k is re-weighted to the population by the share of each stratum among the 1,861 (stratified estimator: sum over strata of share x mean pass@k of the E problems of the stratum). The strata come from the table, not from the decoder, so the estimator is unbiased for the decoder; it is NOT used for the generators, whose samples define the strata.
    python3 p8_llm_compare.py TABLES_DIR VERDICT_ROOT COUNTS_JSON E_JSON OUT_JSON"""
import csv, gzip, json, math, sys
import numpy as np
from scipy.optimize import curve_fit
tab, vroot, countsf, ef, outf = sys.argv[1:6]
E = json.load(open(ef)); strata = list(E.keys()); counts = json.load(open(countsf)); K = 1000
def stratum(n): return "easy" if n > 40 else "medium" if n >= 14 else "hard" if n >= 1 else "unsolved"
held = {}
for r in csv.DictReader(open(tab + "/problems.csv")):
    if r["role_v2"] == "heldout": held[r["uid"]] = stratum(int(r["n_passing_programs"]))
share = {s: sum(1 for v in held.values() if v == s) / len(held) for s in strata}
def pk(n, c, k):
    if n - c < k: return 1.0
    p = 1.0
    for i in range(k): p *= (n - c - i) / (n - i)
    return 1 - p
# generators of the table, all held-out problems
cnt = {}; gpu = {}; tok = {}; info = {}
for row in csv.DictReader(gzip.open(tab + "/programs.csv.gz", "rt")):
    u = row["uid"]
    if u not in held: continue
    l = row["lineage"]; c = cnt.setdefault((l, u), [0, 0]); c[0] += 1; c[1] += (set(row["verdict"]) == {"p"})
    gpu.setdefault(l, []).append(float(row["gpu_s"])); tok.setdefault(l, []).append(int(row["new_tokens"])); info[l] = (row["model"], row["temperature"])
gen = {}
for l in sorted(info):
    d = {"model": info[l][0], "temperature": info[l][1], "gpu_s_per_sample": float(np.mean(gpu[l])), "new_tokens": float(np.mean(tok[l]))}
    for k in (1, 4, 16):
        per = {s: [] for s in strata}
        for (a, u), (n, c) in cnt.items():
            if a == l: per[held[u]].append(pk(n, c, k))
        d["pass@%d" % k] = float(np.mean([x for s in strata for x in per[s]])); d["pass@%d_by_stratum" % k] = {s: float(np.mean(per[s])) for s in strata}
    d["n_problems"] = len({u for (a, u) in cnt if a == l}); gen[l] = d
# decoder arms: population-weighted pass@k
GEN_S = {"small": 0.00216, "mid": 0.00437, "large": 0.01050}       # GPU-s per sample, from the generation logs: seed 0, shard 0, 115 problems x 1,000 samples in 248, 502 and 1,208 s on one GPU
TRAIN_S = {("small", "f1"): 522, ("mid", "f1"): 1115, ("large", "f1"): 2785}   # GPU-s of the training of seed 0 (logs)
NP = {"small": 7514368.0, "mid": 27631104.0, "large": 91836672.0}
ARMS = [("mid", "f0.0625", "rscale_f0.0625"), ("mid", "f0.125", "rscale_f0.125"), ("mid", "f0.25", "rscale_f0.25"), ("mid", "f0.5", "rscale_f0.5"), ("mid", "f1", "r0"),
        ("small", "f0.25", "rscale_size_small_f0.25"), ("large", "f0.25", "rscale_size_large_f0.25"), ("small", "f1", "rscale_size_small_f1"), ("large", "f1", "rscale_size_large_f1")]
dec = []
for sz, fr, d in ARMS:
    c = counts[fr]; row = {"size": sz, "fraction": fr, "params": NP[sz], "train_tokens": c["train_tokens"], "train_programs": c["train_programs"], "train_problems": c["train_problems"], "flops": 6 * NP[sz] * c["train_tokens"] * 10}
    hits = []
    for s in range(3):
        h = {}
        for l in open("%s/%s/verdicts_s%d.jsonl" % (vroot, d, s)):
            r = json.loads(l); h[r["uid"]] = sum(1 for x in r["cls"] if x == 3)
        hits.append(h)
    for k in (1, 4, 16, 100, 1000):
        pool = []
        for h in hits:
            pool.append(sum(share[s] * np.mean([pk(K, h[u], k) for u in E[s]]) for s in strata))
        row["pop_pass@%d" % k] = float(np.mean(pool)); row["pop_pass@%d_sd" % k] = float(np.std(pool, ddof=1))
    row["easy_pass@16"] = float(np.mean([np.mean([pk(K, h[u], 16) for u in E["easy"]]) for h in hits])); row["easy_pass@100"] = float(np.mean([np.mean([pk(K, h[u], 100) for u in E["easy"]]) for h in hits]))
    row["gpu_s_per_sample"] = GEN_S[sz]; dec.append(row)
# extrapolation along the tokens of the mid-size arms: three forms on population pass@16
mid = [r for r in dec if r["size"] == "mid"]; x = np.array([r["train_tokens"] for r in mid], float); lx = np.log2(x)
ext = {}
for target_name in ("qwen15b", "qwen7b", "qwen32b", "yicoder9b", "phi4"):
    tgt = gen[target_name]["pass@16"]; res = {"target_pass@16": tgt}
    y = np.array([r["pop_pass@16"] for r in mid])
    b, a = np.polyfit(lx, y, 1); res["linear_in_log2_tokens"] = {"slope_per_doubling": float(b), "doublings_needed": float((tgt - y[-1]) / b), "x_more_tokens": float(2 ** ((tgt - y[-1]) / b))}
    b2, a2 = np.polyfit(np.log(x), np.log(y), 1); res["power_law_log_log"] = {"exponent": float(b2), "x_more_tokens": float((tgt / y[-1]) ** (1 / b2))}
    lg = np.log(y / (1 - y)); b3, a3 = np.polyfit(lx, lg, 1); res["logistic_in_log2_tokens"] = {"logit_slope_per_doubling": float(b3), "doublings_needed": float((math.log(tgt / (1 - tgt)) - lg[-1]) / b3), "x_more_tokens": float(2 ** ((math.log(tgt / (1 - tgt)) - lg[-1]) / b3))}
    ext[target_name] = res
json.dump({"stratum_share": share, "n_heldout": len(held), "generators": gen, "decoder": dec, "extrapolation": ext}, open(outf, "w"), indent=1)
print("share of held-out problems by stratum", {s: round(v, 4) for s, v in share.items()}, "n", len(held))
print("generator\tpass@1\tpass@4\tpass@16\tGPU-s/sample\tnew tokens")
for l, d in gen.items(): print("%s\t%.4f\t%.4f\t%.4f\t%.3f\t%.0f" % (l, d["pass@1"], d["pass@4"], d["pass@16"], d["gpu_s_per_sample"], d["new_tokens"]))
print("decoder arm\ttokens\tFLOPs\tpop pass@1\t@4\t@16\t@100\t@1000\tGPU-s/sample")
for r in dec: print("%s %s\t%.2e\t%.2e\t%.5f\t%.5f\t%.4f\t%.4f\t%.4f\t%.5f" % (r["size"], r["fraction"], r["train_tokens"], r["flops"], r["pop_pass@1"], r["pop_pass@4"], r["pop_pass@16"], r["pop_pass@100"], r["pop_pass@1000"], r["gpu_s_per_sample"]))
for t, v in ext.items(): print(t, json.dumps(v))
