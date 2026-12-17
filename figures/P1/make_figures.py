#!/usr/bin/env python3
"""Figure 2 (panels a to g) and S1 to S7 of package P1, from the source-data tables in codeTLM/source_data/P1/.
    python3 make_figures.py [OUT_DIR]
Axes and legends only: no titles that interpret, no annotations of conclusions. The captions are in the package document."""
import os, sys
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + "/..")
import style; from style import C, ARM
style.setup()
ROOT = os.path.abspath(HERE + "/../.."); S = ROOT + "/source_data/P1/"; OUT = sys.argv[1] if len(sys.argv) > 1 else HERE
R = lambda n, **k: pd.read_csv(S + n, **k)
KS = ["2", "3", "4", "6", "8", "12", "16", "24", "full"]
LIN = {"qwen32b": "Qwen2.5-Coder 32B", "phi4": "Phi-4", "yicoder9b": "Yi-Coder 9B", "granite8b": "Granite 8B", "qwen7b": "Qwen2.5-Coder 7B", "deepseek67b": "DeepSeek-Coder 6.7B", "qwen15b": "Qwen2.5-Coder 1.5B"}

fig = plt.figure(figsize=style.A4); gs = fig.add_gridspec(5, 2, hspace=0.75, wspace=0.55, left=0.17, right=0.97, top=0.97, bottom=0.05)
# a
ax = fig.add_subplot(gs[0, 0]); style.label(ax, "a")
a1 = R("fig2a_problems_by_source.csv"); piv = a1.pivot_table(index="source", columns="certified", values="problems", aggfunc="sum").fillna(0)
bot = np.zeros(len(piv))
for col, colr, nm in ((True, C["blue"], "certified by a reference program"), (False, C["sky"], "not certified")):
    if col in piv.columns: ax.bar(piv.index, piv[col], bottom=bot, color=colr, label=nm, width=0.6); bot += piv[col].values
ax.set_ylabel("problems"); ax.legend(loc="upper left", fontsize=5.5)
ax.set_ylim(0, 9500)
ax = fig.add_subplot(gs[0, 1]); a2 = R("fig2a_programs_by_lineage_temperature.csv"); order = a2.groupby("lineage").pass_share.mean().sort_values().index
w = 0.38
for i, (t, colr) in enumerate(((0.6, C["sky"]), (1.0, C["blue"]))):
    d = a2[a2.temperature == t].set_index("lineage").loc[order]; ax.barh(np.arange(len(order)) + (i - 0.5) * w, d.pass_share, height=w, color=colr, label="temperature %.1f" % t)
ax.set_yticks(range(len(order))); ax.set_yticklabels([LIN.get(l, l) for l in order]); ax.set_xlabel("programs passing every test"); ax.legend()
# b
ax = fig.add_subplot(gs[1, 0]); style.label(ax, "b"); cl = R("fig2b_clonotypes_per_problem.csv")
bins = np.arange(0, 114, 4)
ax.hist(cl[cl.has_pass].clonotypes_passing, bins=bins, color=C["blue"], alpha=0.85, label="passing programs (problems with at least one)")
ax.hist(cl[cl.has_fail].clonotypes_failing, bins=bins, color=C["orange"], alpha=0.6, label="failing programs")
ax.set_xlabel("clonotypes per problem (token 3-gram Jaccard 0.80)"); ax.set_ylabel("problems"); ax.legend(loc="upper center", fontsize=5.5)
# c
ax = fig.add_subplot(gs[1, 1]); c1 = R("fig2c_failing_fraction_of_tests_passed.csv")
strata = c1.groupby("stratum").failing_programs.sum().sort_values(ascending=False).index[:6]
for i, s in enumerate(strata):
    d = c1[c1.stratum == s].sort_values("bin"); ax.plot((d.bin_lo + d.bin_hi) / 2, d.failing_programs / d.failing_programs.sum(), marker="o", ms=2, label=s, color=list(C.values())[i])
ax.set_xlabel("fraction of tests passed by a failing program"); ax.set_ylabel("share of failing programs"); ax.legend(fontsize=5.5)
# d
ax = fig.add_subplot(gs[2, 0]); style.label(ax, "d"); d = R("fig2d_failing_runs_by_letter.csv"); pv = d.pivot_table(index="lineage", columns="letter", values="runs", aggfunc="sum").fillna(0); pv = pv.div(pv.sum(1), axis=0).loc[order]
names = {"w": "wrong answer", "r": "runtime error", "t": "timeout", "f": "worker failure"}; bot = np.zeros(len(pv))
for ch, colr in (("w", C["blue"]), ("r", C["orange"]), ("t", C["red"]), ("f", C["grey"])):
    if ch in pv.columns: ax.barh(range(len(pv)), pv[ch], left=bot, color=colr, label=names[ch], height=0.6); bot += pv[ch].values
ax.set_yticks(range(len(pv))); ax.set_yticklabels([LIN.get(l, l) for l in pv.index]); ax.set_xlabel("share of failing test runs"); ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.28), ncol=3, fontsize=5.5)
# e
sub = gs[2, 1].subgridspec(2, 1, hspace=0.95, height_ratios=[1.3, 1])
ax = fig.add_subplot(sub[0]); style.label(ax, "e"); e1 = R("fig2e_position_classes.csv"); nm = {"n_essential_every_test_fails": "essential, every test fails", "n_essential_some_tests_pass": "essential, some tests pass", "n_neutral": "neutral", "n_interface": "interface", "n_unclassified": "unclassified (<5 alternatives)"}
cols = [C["red"], C["orange"], C["green"], C["blue"], C["grey"]]
ax.barh(range(len(e1)), e1.positions / e1.positions.sum(), color=cols, height=0.6); ax.set_yticks(range(len(e1))); ax.set_yticklabels([nm[c] for c in e1["class"]], fontsize=5.5); ax.set_xlabel("share of the positions scanned"); ax.invert_yaxis()
ax2 = fig.add_subplot(sub[1]); e2 = R("fig2e_interface_positions_per_parent.csv"); ax2.bar(e2.n_interface.clip(upper=100), e2.parents, color=C["blue"], width=1.0)
ax2.set_xlabel("interface positions per parent (100 = 100 or more)"); ax2.set_ylabel("parents")
# f
ax = fig.add_subplot(gs[3, 0]); style.label(ax, "f"); f1 = R("fig2f_passing_share_by_arm_and_edit_distance.csv", dtype={"edit_distance": str})
for arm, colr in ARM.items():
    d = f1[f1.arm == arm].set_index("edit_distance").reindex([k for k in KS if k in set(f1[f1.arm == arm].edit_distance)])
    if len(d): x = [KS.index(k) for k in d.index]; ax.plot(x, d.pass_share, marker="o", ms=2.5, color=colr, label={"A": "A, scan-guided", "B": "B, positions only", "C": "C, no map", "D": "D, essential position"}[arm]); ax.fill_between(x, d.lo, d.hi, color=colr, alpha=0.2, lw=0)
ax.set_xticks(range(len(KS))); ax.set_xticklabels(KS); ax.set_xlabel("edits per variant (full = whole interface)"); ax.set_ylabel("variants passing every test"); ax.legend()
ax = fig.add_subplot(gs[3, 1]); f2 = R("fig2f_basin_change.csv", dtype={"edit_distance": str})
d = f2[f2.arm == "A"].set_index("edit_distance").reindex(KS); x = range(len(KS))
for t, ls in (("0.8", "-"), ("0.7", "--"), ("0.5", ":")): ax.plot(x, d["basin_share_below_" + t], ls=ls, marker="o", ms=2.5, color=ARM["A"], label="below Jaccard %s" % t)
ax.set_xticks(range(len(KS))); ax.set_xticklabels(KS); ax.set_xlabel("edits per variant (arm A)"); ax.set_ylabel("passing variants below the threshold"); ax.legend()
# g
ax = fig.add_subplot(gs[4, 0]); style.label(ax, "g"); g = R("fig2g_nearest_training_problem.csv")
ax.hist(g.nearest_train_cosine_tlm, bins=np.linspace(0, 1, 51), color=C["blue"], alpha=0.8, label="TLM encoder"); ax.hist(g.nearest_train_cosine_bge, bins=np.linspace(0, 1, 51), color=C["orange"], alpha=0.6, label="bge-base-en-v1.5")
ax.axvline(0.70, color=C["blue"], lw=0.7, ls="--"); ax.axvline(0.90, color=C["orange"], lw=0.7, ls="--")
ax.set_xlabel("largest cosine of a held-out problem to a training problem"); ax.set_ylabel("held-out problems"); ax.legend()
ax = fig.add_subplot(gs[4, 1]); t3 = R("figS3_leakage_by_threshold_v2.csv")
for enc, colr in (("tlm", C["blue"]), ("bge", C["orange"])):
    d = t3[t3.encoder == enc].sort_values("threshold"); ax.plot(d.threshold, d.share_heldout_above, marker="o", ms=3, color=colr, label="TLM encoder" if enc == "tlm" else "bge-base-en-v1.5")
ax.axhline(0.10, color=C["black"], lw=0.6, ls=":"); ax.set_xlabel("threshold on the cosine"); ax.set_ylabel("held-out problems at or above"); ax.legend()
fig.savefig(OUT + "/fig2.pdf"); fig.savefig(OUT + "/fig2.png", dpi=150); plt.close(fig)

def small(name, w=8.27, h=3.2, ncols=1):
    f, axs = plt.subplots(1, ncols, figsize=(w, h), squeeze=False); f.subplots_adjust(left=0.1, right=0.97, bottom=0.18, top=0.92, wspace=0.35); return f, axs[0]
def done(f, name): f.savefig(OUT + "/" + name + ".pdf"); f.savefig(OUT + "/" + name + ".png", dpi=150); plt.close(f)
# S1
f, (ax1, ax2) = small("S1", ncols=2); s1 = R("st1_verifier_error_strata.csv")
ax1.bar(range(len(s1)), s1.error_among_adjudicated, color=C["blue"], width=0.6)
ax1.set_xticks(range(len(s1))); ax1.set_xticklabels(s1.stratum, rotation=30, ha="right"); ax1.set_ylabel("variants that pass every test and differ on fresh inputs")
ax2.bar(range(len(s1)), s1.estimated_suite_error, color=C["orange"], width=0.6); ax2.set_xticks(range(len(s1))); ax2.set_xticklabels(s1.stratum, rotation=30, ha="right"); ax2.set_ylabel("estimated suite error (all declared-break variants)")
done(f, "figS1")
# S2
f, (ax1, ax2) = small("S2", ncols=2); s2 = R("figS2_clonotypes_by_threshold.csv")
for lvl, colr in (("token", C["blue"]), ("names", C["orange"]), ("tree", C["green"])):
    d = s2[s2.level == lvl].sort_values("threshold"); ax1.plot(d.threshold, d["all"], marker="o", color=colr, label=lvl); ax2.plot(d.threshold, d.passing, marker="o", color=colr, label=lvl)
ax1.set_xlabel("Jaccard threshold"); ax1.set_ylabel("clonotypes per problem, all programs"); ax1.legend(); ax2.set_xlabel("Jaccard threshold"); ax2.set_ylabel("clonotypes per problem, passing programs"); ax2.legend()
done(f, "figS2")
# S3
f, (ax1,) = small("S3"); 
for enc, colr in (("tlm", C["blue"]), ("bge", C["orange"])):
    d = t3[t3.encoder == enc].sort_values("threshold"); ax1.plot(d.threshold, d.share_heldout_above, marker="o", color=colr, label="TLM encoder" if enc == "tlm" else "bge-base-en-v1.5")
ax1.axhline(0.10, color=C["black"], lw=0.6, ls=":"); ax1.set_xlabel("threshold on the cosine"); ax1.set_ylabel("held-out problems at or above"); ax1.legend(); done(f, "figS3")
# S4
f, (ax1,) = small("S4"); s4 = R("figS4_inclusion_funnel.csv"); ax1.barh(range(len(s4)), s4.problems, color=C["blue"], height=0.6); ax1.set_yticks(range(len(s4))); ax1.set_yticklabels(s4.stage); ax1.invert_yaxis(); ax1.set_xlabel("records or problems"); f.subplots_adjust(left=0.3); done(f, "figS4")
# S5
f, (ax1,) = small("S5"); s5 = R("figS5_scan_summary.csv"); ax1.barh(range(len(s5)), s5["count"], color=C["blue"], height=0.6); ax1.set_yticks(range(len(s5))); ax1.set_yticklabels(s5.group + ": " + s5["item"]); ax1.invert_yaxis(); ax1.set_xlabel("count"); f.subplots_adjust(left=0.38); done(f, "figS5")
# S6
f, (ax1,) = small("S6"); s6 = R("figS6_cost_by_gate.csv"); ax1.bar(range(len(s6)), s6.gpu_hours_billed, color=C["blue"], width=0.6); ax1.set_xticks(range(len(s6))); ax1.set_xticklabels(s6.package.str.replace("P1 ", ""), rotation=30, ha="right"); ax1.set_ylabel("GPU-hours billed"); ax1.set_yscale("log"); done(f, "figS6")
# S7
f, (ax1, ax2) = small("S7", ncols=2); s7 = R("figS7_neighbour_panel.csv")
for ax, kind in ((ax1, "rank"), (ax2, "cos")):
    d = s7[s7.kind == kind]; ax.barh(range(len(d)), d.share_passing_all, color=C["blue"], height=0.6); ax.set_yticks(range(len(d))); ax.set_yticklabels(d.bin); ax.invert_yaxis(); ax.set_xlabel("program-problem pairs passing every test")
f.subplots_adjust(left=0.2, wspace=0.9); done(f, "figS7")
print("figures written to", OUT)
