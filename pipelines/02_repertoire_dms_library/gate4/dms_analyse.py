#!/usr/bin/env python3
"""Gate 4b. Classify every position of every parent from the full scan, and report.

A position with at least 5 alternatives is `essential` when no alternative passes every test, `neutral` when every alternative passes, and `interface` when some pass and some fail.
Essential positions are split by the verdict pattern of their alternatives: `every test fails` for every alternative, or `some tests pass`.
Writes interface.jsonl (one line per parent: counts and the indices of its positions by class, in the order of the proposal file) and report.md; streams the verdict files.
    python3 dms_analyse.py VERDICT_DIR PROBLEMS_GATE1_ALL.jsonl OUT_DIR
"""
import collections, glob, json, os, statistics, sys
vdir, problems, out = sys.argv[1:4]
os.makedirs(out, exist_ok=True)
ts = {}
for line in open(problems):
    r = json.loads(line); ts[r["uid"]] = r["test_source"]
cls_count = collections.Counter(); ess_pat = collections.Counter(); per_ts = collections.defaultdict(collections.Counter)
n_int, n_pos, n_alt_pass, n_alt = [], [], 0, 0
ops = collections.defaultdict(collections.Counter)
parents = 0; unclassified = 0; passing_alts_interface = []
with open(out + "/interface.jsonl", "w") as f:
    for fn in sorted(glob.glob(vdir + "/dms_verdicts_*.jsonl")):
        for line in open(fn):
            r = json.loads(line); parents += 1
            uid = r["pid"].split("|")[0]
            rec = {"pid": r["pid"], "essential": [], "neutral": [], "interface": [], "other": []}
            for k, vs in enumerate(r["pos"]):
                n_alt += len(vs); n_alt_pass += sum(1 for v in vs if set(v) == {"p"})
                if len(vs) < 5:
                    rec["other"].append(k); unclassified += 1; continue
                npass = sum(1 for v in vs if set(v) == {"p"})
                c = "essential" if npass == 0 else "neutral" if npass == len(vs) else "interface"
                rec[c].append(k); cls_count[c] += 1; per_ts[ts[uid]][c] += 1
                if c == "essential":
                    ess_pat["every test fails" if all("p" not in v for v in vs) else "some tests pass"] += 1
                if c == "interface":
                    passing_alts_interface.append(npass / len(vs))
            n_int.append(len(rec["interface"])); n_pos.append(len(r["pos"]))
            for v in r["typed"]:
                pass
            f.write(json.dumps({**rec, "n_positions": len(r["pos"])}) + "\n")
tot = sum(cls_count.values())
w = ["# Gate 4b: the full scan\n", "Parents: %d. Positions: %d (mean %.1f per parent); classified (5 or more alternatives): %d; not classified: %d. Alternatives: %d, passing every test: %d (%.3f).\n" % (parents, sum(n_pos), statistics.mean(n_pos), tot, unclassified, n_alt, n_alt_pass, n_alt_pass / n_alt)]
w.append("## Position classes\n\n| class | positions | share |\n|---|---|---|")
for c in ("essential", "neutral", "interface"):
    w.append("| %s | %d | %.3f |" % (c, cls_count[c], cls_count[c] / tot))
ne = sum(ess_pat.values())
w.append("\nEssential positions by the verdict pattern of their alternatives: " + ", ".join("%s %d (%.3f)" % (k, v, v / ne) for k, v in ess_pat.most_common()) + ".")
ni = sorted(n_int)
w.append("\nInterface positions per parent: mean %.2f, median %d, 90th percentile %d, maximum %d. Parents with at least 3: %.3f; at least 6: %.3f; at least 10: %.3f. Fraction of the alternatives at an interface position that pass every test: mean %.3f." % (
    statistics.mean(ni), ni[len(ni) // 2], ni[int(len(ni) * 0.9)], ni[-1], sum(1 for x in ni if x >= 3) / len(ni), sum(1 for x in ni if x >= 6) / len(ni), sum(1 for x in ni if x >= 10) / len(ni), statistics.mean(passing_alts_interface)))
w.append("\n## Position classes by source of the tests\n\n| test source | essential | neutral | interface |\n|---|---|---|---|")
for k in sorted(per_ts):
    t = sum(per_ts[k].values())
    w.append("| %s | %.3f | %.3f | %.3f |" % (k, per_ts[k]["essential"] / t, per_ts[k]["neutral"] / t, per_ts[k]["interface"] / t))
open(out + "/report.md", "w").write("\n".join(w) + "\n")
print("\n".join(w))
