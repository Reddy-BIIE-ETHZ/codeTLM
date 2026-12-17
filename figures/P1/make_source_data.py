#!/usr/bin/env python3
"""Source-data tables of Figure 2 and S1 to S7 (package P1), from the A1 audit bundle and the committed result files.
    python3 make_source_data.py BUNDLE_DIR [OUT_DIR]
Every plotted value is a row of a table in OUT_DIR (default codeTLM/source_data/P1). make_figures.py reads only these tables.
"""
import collections, gzip, json, os, re, sys
import numpy as np, pandas as pd

B = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(HERE + "/../..")
OUT = sys.argv[2] if len(sys.argv) > 2 else ROOT + "/source_data/P1"
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(0)
def save(df, name): df.to_csv(OUT + "/" + name, index=False); print(name, len(df))

prob = pd.read_csv(B + "/tables/problems.csv")
prog = pd.read_csv(B + "/tables/programs.csv.gz", dtype={"verdict": str})
prog["passing"] = prog.verdict.map(lambda v: set(v) == {"p"})
# a: problems by source and certification; pass rate of programs by lineage and temperature
a1 = prob.groupby(["source", "certified"]).size().rename("problems").reset_index(); save(a1, "fig2a_problems_by_source.csv")
a2 = prog.groupby(["lineage", "temperature"]).agg(programs=("passing", "size"), passing=("passing", "sum")).reset_index(); a2["pass_share"] = a2.passing / a2.programs; save(a2, "fig2a_programs_by_lineage_temperature.csv")
# b: clonotypes (token 3-gram Jaccard 0.80) among passing and failing programs per problem
rows = []
for line in open(B + "/tables/clonotype_levels.jsonl"):
    r = json.loads(line); t = r["levels"]["token"]["0.80"]; rows.append((r["uid"], t["all"], t["pass"], t["fail"]))
cl = pd.DataFrame(rows, columns=["uid", "clonotypes_all", "clonotypes_passing", "clonotypes_failing"]).merge(prob[["uid", "n_passing_programs", "n_programs"]], on="uid")
cl["has_pass"] = cl.n_passing_programs > 0; cl["has_fail"] = cl.n_passing_programs < cl.n_programs; cl["has_both"] = cl.has_pass & cl.has_fail
save(cl, "fig2b_clonotypes_per_problem.csv")
# c: fraction of tests passed by failing programs, by stratum (suite strength); tests per problem
fp = prog[~prog.passing].copy(); fp["frac"] = fp.verdict.map(lambda v: v.count("p") / len(v))
fp = fp.merge(prob[["uid", "stratum", "mutant_survival"]], on="uid")
bins = np.linspace(0, 1, 11); fp["bin"] = np.digitize(fp.frac, bins[1:-1])
c1 = fp.groupby(["stratum", "bin"]).size().rename("failing_programs").reset_index(); c1["bin_lo"] = bins[c1.bin]; c1["bin_hi"] = bins[c1.bin + 1]; save(c1, "fig2c_failing_fraction_of_tests_passed.csv")
save(prob.groupby(["n_tests_kept"]).size().rename("problems").reset_index(), "fig2c_tests_per_problem.csv")
# d: composition of failing test runs by letter, by lineage
let = collections.defaultdict(collections.Counter)
for lin, v in zip(fp.lineage, fp.verdict):
    for ch in set(v): pass
    let[lin].update(v)
d = pd.DataFrame([{"lineage": l, "letter": k, "runs": n} for l, c in let.items() for k, n in c.items() if k != "p"]); save(d, "fig2d_failing_runs_by_letter.csv")
# e: scan
pc = pd.read_csv(B + "/tables/position_classes.csv.gz")
tot = pc[["n_essential_every_test_fails", "n_essential_some_tests_pass", "n_neutral", "n_interface", "n_unclassified"]].sum()
save(tot.rename("positions").reset_index().rename(columns={"index": "class"}), "fig2e_position_classes.csv")
save(pc.groupby("n_interface").size().rename("parents").reset_index(), "fig2e_interface_positions_per_parent.csv")
# f: focused library, passing share by arm and edit distance with bootstrap over parents; basin change from the cells
bp = pd.read_csv(B + "/tables/gate5_by_parent.csv.gz", dtype={"edit_distance": str})
ks = ["2", "3", "4", "6", "8", "12", "16", "24", "full"]; res = []
for (arm, k), g in bp.groupby(["arm", "edit_distance"]):
    g = g.groupby("pid")[["variants", "passing"]].sum().reset_index(); n = len(g); v = g.variants.values; p = g.passing.values
    est = p.sum() / v.sum(); bs = []
    for _ in range(300):
        i = rng.integers(0, n, n); bs.append(p[i].sum() / v[i].sum())
    res.append({"arm": arm, "edit_distance": k, "parents": n, "variants": int(v.sum()), "passing": int(p.sum()), "pass_share": est, "lo": np.percentile(bs, 2.5), "hi": np.percentile(bs, 97.5)})
f1 = pd.DataFrame(res); f1["o"] = f1.edit_distance.map({k: i for i, k in enumerate(ks)}); save(f1.sort_values(["arm", "o"]).drop(columns="o"), "fig2f_passing_share_by_arm_and_edit_distance.csv")
ce = pd.read_csv(B + "/tables/gate5_cells.csv", dtype={"edit_distance": str}).groupby(["arm", "edit_distance"]).sum(numeric_only=True).reset_index()
for t in ("0.8", "0.7", "0.5"): ce["basin_share_below_" + t] = ce["pass_jaccard_below_" + t] / ce.passing.replace(0, np.nan)
ce["o"] = ce.edit_distance.map({k: i for i, k in enumerate(ks)}); save(ce.sort_values(["arm", "o"]).drop(columns="o"), "fig2f_basin_change.csv")
# g: leakage, nearest training problem of each held-out problem (split v2), in the TLM encoder and the independent encoder
uids = json.load(open(B + "/embeddings/uids.json")); Eq = np.load(B + "/embeddings/embeddings_standardised_fp16.npy").astype(np.float32); Eb = np.load(B + "/embeddings/embeddings_bge_fp16.npy").astype(np.float32)
role = dict(zip(prob.uid, prob.role_v2)); h = np.array([role[u] == "heldout" for u in uids])
g = pd.DataFrame({"uid": np.array(uids)[h], "nearest_train_cosine_tlm": (Eq[h] @ Eq[~h].T).max(1), "nearest_train_cosine_bge": (Eb[h] @ Eb[~h].T).max(1)}); save(g, "fig2g_nearest_training_problem.csv")
thr = [{"encoder": "bge", "threshold": t, "share_heldout_above": float((g.nearest_train_cosine_bge >= t).mean())} for t in (0.95, 0.92, 0.90, 0.88, 0.86, 0.85)] + [{"encoder": "tlm", "threshold": t, "share_heldout_above": float((g.nearest_train_cosine_tlm >= t).mean())} for t in (0.70, 0.65, 0.60)]
save(pd.DataFrame(thr), "figS3_leakage_by_threshold_v2.csv")
# S2: library composition and clonotype counts at thresholds
lv = []
for line in open(B + "/tables/clonotype_levels.jsonl"):
    r = json.loads(line)
    for lvl, d_ in r["levels"].items():
        for th, c in d_.items(): lv.append({"level": lvl, "threshold": float(th), "all": c["all"], "passing": c["pass"], "failing": c["fail"]})
save(pd.DataFrame(lv).groupby(["level", "threshold"]).mean().reset_index(), "figS2_clonotypes_by_threshold.csv")
# S7: neighbour-problem panel
b7 = pd.read_csv(B + "/tables/gate7_bins.csv"); b7["share_passing_all"] = b7.runs_passing_all_tests / b7.runs; save(b7, "figS7_neighbour_panel.csv")
# S1 and S5 from the committed results
save(pd.DataFrame(json.load(open(ROOT + "/results/gate4/verifier_error_strata.json"))), "figS1_verifier_error_strata.csv")
sm = json.load(open(ROOT + "/results/gate4/summary.json")); save(pd.DataFrame([{"group": k, "item": i, "count": n} for k in sm for i, n in sm[k].items()]), "figS5_scan_summary.csv")
# S6: cost by gate from the ledger
led = pd.read_csv(ROOT + "/ledger/spend_ledger.csv"); led = led[(led.kind == "GPU billed") & led.package.str.startswith("P1")]
save(led.groupby("package").amount.sum().reset_index().rename(columns={"amount": "gpu_hours_billed"}), "figS6_cost_by_gate.csv")
# S4: inclusion funnel from the tally
t = open(ROOT + "/results/gate1/inclusion_tally.md").read(); m = re.search(r"\| all \| (\d+) \| (\d+) \| (\d+) \| (\d+) \| (\d+) \| (\d+) \| (\d+) \| (\d+) \|", t)
funnel = [("records", 50053), ("after the inclusion rules", 25130), ("after deduplication", 12208), ("after the controls", 10516), ("for generation (with recovered problems)", 11065)]
save(pd.DataFrame(funnel, columns=["stage", "problems"]), "figS4_inclusion_funnel.csv")
