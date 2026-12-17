#!/usr/bin/env python3
"""P8 internal check (1 December 2026), part 3: every number planned for Figure 9 panels c and d (pass@k against training FLOPs; cost per hit and verified hits per GPU-second against problem coverage) from the verdict files,
with both weightings of the four strata of E: the population weighting (the share of each stratum among the 1,861 held-out problems; the weighting of p8_frontier_compare.py and p8_llm_compare.py) and the equal weighting (the primary
measure of the scaling audit A5). Intervals: bootstrap over the problems of E within each stratum (1,000 resamples, numpy.random.default_rng(0), the same resamples for every arm and weighting).
Arms: frontier models (verdicts of results/gate31/frontier/verdicts/{sonnet,opus}/verdicts_s0.jsonl, 16 samples per problem), the matched Qwen2.5-Coder-7B (results/gate31/qwen_match/verdicts_qwen7b_s0.jsonl, 100 samples per problem, temperature 0.8,
top-p 0.95, 512 new tokens, the decoder's sampler) and decoder A (27.6 M, round 0, seeds 0 to 2: the verdicts of the A5 bundle, 1,000 samples per problem).
Costs: GPU-seconds per sample of the matched Qwen run are the sum of the `gpu_seconds` of the 52 done records over 46,000 samples; those of decoder A are the generation logs (0.00437, from llm_comparison.json); API costs are the measured tokens times the prices of the ledger row.
FLOPs: 6 x parameters x tokens (Qwen2.5-Coder 5.5 trillion tokens, external input from the technical report; parameters = the size in bytes of the bf16 weights / 2: 1.5 B 3,087,467,144 bytes, 7 B 15,231,233,024 (index total_size), 32 B 65,527,752,704 (index total_size), bundle fu1/qwen_models/; decoder arms: the training tokens times 10 epochs of partB_training_counts.json).
    python3 p8_fig9_numbers.py TABLES_DIR E_JSON SCALING_DIR QWEN_DIR FRONTIER_VERDICTS_DIR DECODER_VERDICT_ROOT OUT_PREFIX"""
import csv, glob, json, os, sys
import numpy as np
tab, ef, scal, qdir, fdir, droot, outp = sys.argv[1:8]
E = json.load(open(ef)); strata = list(E.keys())
def stratum(n): return "easy" if n > 40 else "medium" if n >= 14 else "hard" if n >= 1 else "unsolved"
held = [stratum(int(r["n_passing_programs"])) for r in csv.DictReader(open(tab + "/problems.csv")) if r["role_v2"] == "heldout"]
share = {s: held.count(s) / len(held) for s in strata}; assert len(held) == 1861
def pk(n, c, k):
    if k > n: return float("nan")
    if n - c < k: return 1.0
    p = 1.0
    for i in range(k): p *= (n - c - i) / (n - i)
    return 1 - p
rng = np.random.default_rng(0); NB = 1000; boots = [{s: rng.integers(0, len(E[s]), len(E[s])) for s in strata} for _ in range(NB)]
W = {"population": share, "equal": {s: 0.25 for s in strata}}
def load(fn):
    h = {}
    for l in open(fn):
        r = json.loads(l); h[r["uid"]] = (len(r["cls"]), sum(1 for x in r["cls"] if x == 3))
    assert set(h) == {u for s in strata for u in E[s]}, "verdict file does not cover E"
    ns = {v[0] for v in h.values()}; assert len(ns) == 1, ns
    return ns.pop(), h
def table(h, n, ks):
    out = {"n_samples": n, "problems_with_hit": sum(1 for v in h.values() if v[1] > 0), "hit_samples": sum(v[1] for v in h.values())}
    for k in ks:
        if k > n: continue
        per = {s: np.array([pk(n, h[u][1], k) for u in E[s]]) for s in strata}
        for wn, w in W.items():
            f = lambda idx: sum(w[s] * (per[s].mean() if idx is None else per[s][idx[s]].mean()) for s in strata)
            v = [f(b) for b in boots]
            out["pass@%d_%s" % (k, wn)] = {"value": float(f(None)), "lo": float(np.percentile(v, 2.5)), "hi": float(np.percentile(v, 97.5))}
        out["pass@%d_by_stratum" % k] = {s: float(per[s].mean()) for s in strata}
    return out
res = {"stratum_share_heldout": share, "arms": {}}
for name, fn, ks in (("sonnet-5.5", fdir + "/sonnet/verdicts_s0.jsonl", (1, 4, 16)), ("opus-5.5", fdir + "/opus/verdicts_s0.jsonl", (1, 4, 16)), ("qwen2.5-coder-7b-matched", qdir + "/verdicts_qwen7b_s0.jsonl", (1, 4, 16, 100))):
    n, h = load(fn); res["arms"][name] = table(h, n, ks)
# decoder A, round 0, three seeds: mean of the seeds' pass@k (1,000 samples per problem)
dec = {}
for s in (0, 1, 2):
    n, h = load("%s/r0/verdicts_s%d.jsonl" % (droot, s)); dec[s] = table(h, n, (1, 4, 16, 100, 1000))
res["arms"]["decoder-A-27.6M-r0"] = {"seeds": dec, "n_samples": 1000}
# costs
done = [json.load(open(f)) for f in sorted(glob.glob(qdir + "/done/*.json"))]
q_gs = sum(d["gpu_seconds"] for d in done); q_n = sum(d["samples"] for d in done); q_tok = sum(d["new_tokens"] for d in done)
cost = {"qwen_match": {"tasks": len(done), "samples": q_n, "new_tokens": q_tok, "gpu_seconds_busy": q_gs, "gpu_s_per_sample": q_gs / q_n, "new_tokens_per_sample": q_tok / q_n}}
qa = res["arms"]["qwen2.5-coder-7b-matched"]; p1 = qa["pass@1_population"]["value"]
cost["qwen_match"]["hit_rate_samples"] = qa["hit_samples"] / q_n
cost["qwen_match"]["gpu_s_per_hit_per_sample_over_pass1_population"] = cost["qwen_match"]["gpu_s_per_sample"] / p1
cost["qwen_match"]["gpu_s_per_hit_total_over_hit_samples"] = q_gs / qa["hit_samples"]
llm = json.load(open(scal + "/llm_comparison.json")); d0 = [r for r in llm["decoder"] if r["size"] == "mid" and r["fraction"] == "f1"]
assert len(d0) == 1; d0 = d0[0]
cost["decoder_A_27.6M"] = {"gpu_s_per_sample": d0["gpu_s_per_sample"], "pop_pass@1": d0["pop_pass@1"], "gpu_s_per_hit_per_sample_over_pass1": d0["gpu_s_per_sample"] / d0["pop_pass@1"]}
cost["api_frontier"] = {}
for name, tin, tout, pin, pout in (("sonnet-5.5", 5111152, 5349914, 1.0, 5.0), ("opus-5.5", 5111152, 5380167, 2.0, 10.0)):
    hits = res["arms"][name]["hit_samples"]; usd = tin / 1e6 * pin + tout / 1e6 * pout
    cost["api_frontier"][name] = {"tokens_in": tin, "tokens_out": tout, "usd_estimate": usd, "hit_samples": hits, "samples": res["arms"][name]["n_samples"] * 460, "usd_per_hit_sample": usd / hits}
res["cost"] = cost
# curves for panel d: GPU-seconds per problem at k samples against population coverage pass@k
curve = []
for k in (1, 4, 16, 100):
    if "pass@%d_population" % k in qa: curve.append(("qwen2.5-coder-7b-matched", k, k * cost["qwen_match"]["gpu_s_per_sample"], qa["pass@%d_population" % k]["value"], qa["pass@%d_equal" % k]["value"]))
for k in (1, 4, 16, 100, 1000):
    pv = np.mean([dec[s]["pass@%d_population" % k]["value"] for s in dec]); ev = np.mean([dec[s]["pass@%d_equal" % k]["value"] for s in dec])
    curve.append(("decoder-A-27.6M-r0", k, k * d0["gpu_s_per_sample"], float(pv), float(ev)))
res["coverage_vs_gpu_seconds_per_problem"] = [{"arm": a, "k": k, "gpu_s_per_problem": g, "coverage_population": p, "coverage_equal": e} for a, k, g, p, e in curve]
# training FLOPs
cnt = json.load(open(scal + "/partB_training_counts.json"))
QP = {"1.5b": 3087467144 / 2, "7b": 15231233024 / 2, "32b": 65527752704 / 2}
fl = {"qwen2.5-coder-1.5b": 6 * QP["1.5b"] * 5.5e12, "qwen2.5-coder-7b": 6 * QP["7b"] * 5.5e12, "qwen2.5-coder-32b": 6 * QP["32b"] * 5.5e12,
      "decoder-A-27.6M, all data": 6 * 27631104 * cnt["f1"]["train_tokens"] * 10, "decoder-A-91.8M, all data": 6 * [c for c in json.load(open(scal + "/partB_size_axis.json"))["cells"] if c["size"] == "large" and c["fraction"] == "f1"][0]["params"] * cnt["f1"]["train_tokens"] * 10}
res["training_flops"] = fl
json.dump(res, open(outp + ".json", "w"), indent=1)
L = ["# Numbers for Figure 9c and 9d (generated by p8_fig9_numbers.py)", "", "Intervals: 95% bootstrap over the problems of E within each stratum (1,000 resamples, seed 0). Population weights: " + ", ".join("%s %.4f" % kv for kv in share.items()) + ".", "",
     "| Arm | samples per problem | k | pass@k population-weighted (95%) | pass@k equal-weight (95%) | problems with a hit of 460 |", "|---|---|---|---|---|---|"]
for name, a in res["arms"].items():
    if "seeds" in a: continue
    for k in (1, 4, 16, 100):
        if "pass@%d_population" % k in a:
            p, e = a["pass@%d_population" % k], a["pass@%d_equal" % k]
            L.append("| %s | %d | %d | %.4f (%.4f to %.4f) | %.4f (%.4f to %.4f) | %d |" % (name, a["n_samples"], k, p["value"], p["lo"], p["hi"], e["value"], e["lo"], e["hi"], a["problems_with_hit"]))
for k in (1, 4, 16, 100, 1000):
    p = [dec[s]["pass@%d_population" % k]["value"] for s in dec]; e = [dec[s]["pass@%d_equal" % k]["value"] for s in dec]
    L.append("| decoder-A-27.6M-r0 (mean of 3 seeds; seeds %s) | 1000 | %d | %.4f | %.4f | %.1f |" % (", ".join("%.4f" % v for v in p), k, np.mean(p), np.mean(e), np.mean([dec[s]["problems_with_hit"] for s in dec])))
L += ["", "## Costs", "", "```", json.dumps(cost, indent=1), "```", "", "## Coverage against GPU-seconds per problem", "", "| Arm | k | GPU-s per problem | coverage, population-weighted | coverage, equal-weight |", "|---|---|---|---|---|"]
for r in res["coverage_vs_gpu_seconds_per_problem"]: L.append("| %s | %d | %.3f | %.4f | %.4f |" % (r["arm"], r["k"], r["gpu_s_per_problem"], r["coverage_population"], r["coverage_equal"]))
L += ["", "## Training FLOPs (6 N D)", "", "| Model | FLOPs |", "|---|---|"] + ["| %s | %.3e |" % kv for kv in fl.items()]
open(outp + ".md", "w").write("\n".join(L) + "\n"); print("\n".join(L))
