#!/usr/bin/env python3
"""Gate 1, step 7. Merge the new tests into the problem file, label every problem with a suite-strength stratum and report the gain.

Strength stratum of a problem after gate 1: the number of tests (original plus new) and whether any test came from a generator
(`generated_tests` in CodeContests, `strengthened`). The file written, problems_gate1.jsonl, holds every included problem with
`tests` = original tests then new tests, `n_tests_original`, `n_tests_new`, `certified` and `stratum`.
    python3 strengthen_report.py PROBLEMS_FINAL.jsonl STRENGTHEN.jsonl OUT_DIR
"""
import collections, json, sys

def bins(n):
    return "3-5" if n <= 5 else "6-11" if n <= 11 else "12-23" if n <= 23 else "24-40"

problems, st, out = sys.argv[1:4]
S = {}
for line in open(st):
    r = json.loads(line); S[r["uid"]] = r
rows = collections.defaultdict(lambda: [0, 0, 0, 0])
newcount = collections.Counter(); ref1 = 0; total_new = 0; with_new = 0; certified = 0; all_ = 0
strata = collections.Counter()
with open(out + "/problems_gate1.jsonl", "w") as f:
    for line in open(problems):
        r = json.loads(line)
        all_ += 1
        r["n_tests_original"] = len(r["tests"]); r["n_tests_new"] = 0
        s = S.get(r["uid"])
        if s:
            certified += 1
            r["tests"] = r["tests"] + s["new_tests"]; r["n_tests_new"] = len(s["new_tests"])
            total_new += len(s["new_tests"]); with_new += bool(s["new_tests"])
            ref1 += sum(1 for t in s["new_tests"] if t["src"] == "strengthened_ref1")
            b = bins(s["n_tests"])
            rows[b][0] += s["mutants"]; rows[b][1] += s["survive_before"]; rows[b][2] += s["survive_after"]; rows[b][3] += 1
            newcount[min(len(s["new_tests"]), 20)] += 1
        r["stratum"] = "tests %s, %s" % (bins(len(r["tests"])), "certified" if r["certified"] else "uncertified")
        strata[r["stratum"]] += 1
        f.write(json.dumps(r) + "\n")
with open(out + "/strengthen_report.md", "w") as f:
    w = lambda x="": f.write(x + "\n")
    w("# Gate 1, suite strengthening\n")
    w("Certified problems: %d. Problems that received at least one new test: %d (%.3f). New tests in all: %d, of which %d rest on a single reference.\n" % (certified, with_new, with_new / certified, total_new, ref1))
    w("New tests per problem (capped at 20): " + ", ".join("%d: %d" % (k, v) for k, v in sorted(newcount.items())) + ".\n")
    w("## False-pass rate of the suite, mutants of the first reference that passed the original suite\n")
    w("| original tests | problems | mutants | passing every test, before | share | passing every test, after | share |\n|---|---|---|---|---|---|---|")
    tm = tb = ta = 0
    for k in ("3-5", "6-11", "12-23", "24-40"):
        m, b, a, n = rows[k]
        tm += m; tb += b; ta += a
        w("| %s | %d | %d | %d | %.3f | %d | %.3f |" % (k, n, m, b, b / m if m else 0, a, a / m if m else 0))
    w("| all | %d | %d | %d | %.3f | %d | %.3f |" % (certified, tm, tb, tb / tm, ta, ta / tm))
    w("\nA mutant that still passes after strengthening is equivalent to the reference or lies outside what perturbing integers reaches.\n")
    w("## Problems by stratum after gate 1\n")
    w("| stratum | problems |\n|---|---|")
    for k, v in sorted(strata.items()):
        w("| %s | %d |" % (k, v))
    w("\nAll included problems: %d." % all_)
print(open(out + "/strengthen_report.md").read())
