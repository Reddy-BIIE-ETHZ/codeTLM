#!/usr/bin/env python3
"""Figure 2, panel c (draft 1): the assay is checked. Left, the controls of the verifier (share of programs that pass every test): reference programs (should pass), shuffled-token references (should not), and mutants of the reference before and after
the suites were strengthened (should not; a mutant that still passes is equivalent to the reference or a program the suite cannot tell apart from it). Right, the error of the verifier by suite strength: among the declared-break variants that pass every test and could be
checked on fresh inputs, the share that is not equivalent to the reference (a wrong program accepted), with its 95% interval, for the suites as published and strengthened, by the source of the tests. All values are computed from the audited bundle of A1 (version 3):
gate1/controls.jsonl.gz, gate1/strengthen.jsonl.gz, adjudication/verifier_error_strata.json, tables/problems.csv. Source data: source_data/P1/fig2c_assay_controls.csv and fig2c_assay_error_by_suite_strength.csv.
    python3 fig2c.py [A1_BUNDLE_DIR] [OUT_PREFIX]"""
import csv, gzip, json, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import style_biayn as S
S.setup()
import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..", "..")
B = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "..", "data", "A1_bundle_v3", "bundle_v3")
out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "panels", "fig2c")
def wilson(k, n, z=1.96):
    p = k / n; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d; h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d; return c - h, c + h
# ---- controls
P = {r["uid"]: r for r in csv.DictReader(open(B + "/tables/problems.csv"))}
ref_k = ref_n = sh_k = sh_n = mu_k = mu_n = 0
for l in gzip.open(B + "/gate1/controls.jsonl.gz", "rt"):
    r = json.loads(l)
    for x in r["refs"]: ref_n += 1; ref_k += all(v == "pass" for v in x["verdicts"])
    if r["shuffle"]: sh_n += 1; sh_k += all(v == "pass" for v in r["shuffle"])
st_n = st_b = st_a = 0
for l in gzip.open(B + "/gate1/strengthen.jsonl.gz", "rt"):
    r = json.loads(l); st_n += r["mutants"]; st_b += r["survive_before"]; st_a += r["survive_after"]
CONTROLS = [("reference programs", "references that pass every test (all problems that have a reference)", ref_k, ref_n),
            ("shuffled references", "references with shuffled tokens that pass every test", sh_k, sh_n),
            ("mutants, suite as published", "mutants of the first reference that pass every test (the certified problems of the table)", st_b, st_n),
            ("mutants, suite strengthened", "the same mutants after the suites were strengthened", st_a, st_n)]
with open(os.path.join(ROOT, "source_data", "P1", "fig2c_assay_controls.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["control", "definition", "passing_every_test", "n", "share", "ci_lo", "ci_hi"])
    for name, d, k, n in CONTROLS: lo, hi = wilson(k, n); w.writerow([name, d, k, n, "%.4f" % (k / n), "%.4f" % lo, "%.4f" % hi])
# ---- error by suite strength
E = {e["stratum"]: e for e in json.load(open(B + "/adjudication/verifier_error_strata.json"))}
GROUPS = [("generated", "generated", "generated+strengthened"), ("public", "public", None), ("public and private", "public+private", "public+private+strengthened"), ("unlabelled", "unlabelled", "unlabelled+strengthened")]
with open(os.path.join(ROOT, "source_data", "P1", "fig2c_assay_error_by_suite_strength.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["stratum", "test_source", "suite", "declared_break_variants", "pass_every_test", "adjudicated", "not_equivalent", "error_among_adjudicated", "ci_lo", "ci_hi"])
    for g, a, b in GROUPS:
        for key, suite in ((a, "as published"), (b, "strengthened")):
            if key: e = E[key]; w.writerow([key, g, suite, e["break_variants"], e["pass_all"], e["adjudicated"], e["not_equivalent"], "%.4f" % e["error_among_adjudicated"], "%.4f" % e["ci"][0], "%.4f" % e["ci"][1]])
# ---------------------------------------------------------------- figure
FW, FH = 6.3, 2.55      # narrower since 30 November 2026 (it was 7.2 by 2.75 inches); positions in inches
L1, W1, L2, W2, YB, HB = 1.50, 1.50, 1.50 + 1.50 + 0.15 + 0.80, 2.30, 0.27 * FH, 0.60 * FH
fig = plt.figure(figsize=(FW, FH))
ax1 = fig.add_axes([L1 / FW, YB / FH, W1 / FW, HB / FH]); ax2 = fig.add_axes([L2 / FW, YB / FH, W2 / FW, HB / FH])
fig.text(0.0, 0.99, os.environ.get("PANEL_LETTER", "c"), fontsize=11, fontweight="bold", va="top", ha="left")
fig.text((L1 + W1 / 2) / FW, 0.95, "controls", ha="center", va="center", fontsize=8.2); fig.text((L2 + W2 / 2) / FW, 0.95, "error by suite strength", ha="center", va="center", fontsize=8.2)
rows = [("reference programs", "known binders", ref_k / ref_n, False), ("shuffled references", "scrambled binders", sh_k / sh_n, False),
        ("mutants of the reference", "point mutants of a binder", st_b / st_n, False), ("mutants, strengthened suite", "same mutants, stronger assay", st_a / st_n, True)]
for i, (name, mol, v, filled) in enumerate(rows):
    y = len(rows) - 1 - i
    ax1.plot([0, v], [y, y], color="#BDBDBD", lw=0.8, zorder=1)
    ax1.plot([v], [y], "o", ms=5.5, mfc="black" if filled else "white", mec="black", mew=0.9, zorder=3, clip_on=False)
    ax1.text(-0.07, y + 0.13, name, ha="right", va="center", fontsize=7.4); ax1.text(-0.07, y - 0.2, mol, ha="right", va="center", fontsize=6.4, style="italic")
ax1.set_xlim(0, 1); ax1.set_ylim(-0.5, 3.5); ax1.set_yticks([0, 1, 2, 3]); ax1.set_yticklabels([]); ax1.tick_params(axis="y", length=2.5); ax1.tick_params(axis="x", labelsize=7, length=2.5)
ax1.set_xlabel("share that pass every test", fontsize=7.6)
xs = np.arange(len(GROUPS)); off = 0.17
for i, (g, a, b) in enumerate(GROUPS):
    for key, dx, filled in ((a, -off if b else 0.0, False), (b, off, True)):
        if not key: continue
        e = E[key]; v = e["error_among_adjudicated"]; lo, hi = e["ci"]
        ax2.plot([i + dx, i + dx], [lo, hi], color="black", lw=0.9, zorder=2); ax2.plot([i + dx], [v], "o", ms=5.5, mfc="black" if filled else "white", mec="black", mew=0.9, zorder=3)
ax2.set_xticks(xs); ax2.set_xticklabels([g.replace("public and private", "public and\nprivate") for g, _, _ in GROUPS], fontsize=6.8); ax2.set_xlim(-0.55, len(GROUPS) - 0.45); ax2.set_ylim(0, 0.36); ax2.tick_params(axis="y", labelsize=7, length=2.5); ax2.tick_params(axis="x", length=2.5)
ax2.set_ylabel("wrong programs accepted\n(share of passing mutants checked)", fontsize=7.4); ax2.set_xlabel("source of the tests", fontsize=7.6)
# legend: open = suite as published, filled = strengthened
fig.add_artist(plt.Line2D([(L2 + 0.05) / FW], [0.035], marker="o", ms=5.5, mfc="white", mec="black", ls="none")); fig.text((L2 + 0.17) / FW, 0.035, "suite as published", fontsize=7, va="center", ha="left")
fig.add_artist(plt.Line2D([(L2 + 1.2) / FW], [0.035], marker="o", ms=5.5, mfc="black", mec="black", ls="none")); fig.text((L2 + 1.32) / FW, 0.035, "suite strengthened", fontsize=7, va="center", ha="left")
os.makedirs(os.path.dirname(out), exist_ok=True)
fig.savefig(out + ".pdf", facecolor="w", bbox_inches="tight", pad_inches=0.02); fig.savefig(out + ".png", facecolor="w", dpi=300, bbox_inches="tight", pad_inches=0.02); print("written", out)
fig.savefig(out + "_t.pdf", transparent=True, bbox_inches="tight", pad_inches=0.02)    # transparent copy for the vector assembly of Figure 2
print({n: "%d/%d=%.4f" % (k, nn, k / nn) for n, _, k, nn in CONTROLS})
