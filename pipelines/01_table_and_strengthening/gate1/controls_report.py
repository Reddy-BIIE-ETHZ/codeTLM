#!/usr/bin/env python3
"""Gate 1, step 5. Read the controls, add the exclusions they justify, and write the report and the problem file.

Exclusions added here:
  reference_fails    the problem has reference programs and none passes every test: the suite disagrees with every accepted solution
  nondeterministic   the first reference gives different outputs on a second run
  multiple_answers   on some test at least two references fail with two different outputs, so the expected output is not the only valid one
A problem with no reference program is kept and marked uncertified; a generated program that passes every test certifies it.
    python3 controls_report.py PROBLEMS.jsonl CONTROLS.jsonl OUT_DIR
"""
import collections, json, sys

def bins(n):
    return "3-5" if n <= 5 else "6-11" if n <= 11 else "12-23" if n <= 23 else "24-40"

problems_path, controls_path, out = sys.argv[1:4]
C = {}
for line in open(controls_path):
    r = json.loads(line)
    C[r["uid"]] = r
src = collections.defaultdict(collections.Counter)
mut = collections.defaultdict(lambda: [0, 0])
mutsrc = collections.defaultdict(lambda: [0, 0])
verd = collections.Counter()
partial = collections.Counter()
added = {}
for uid, r in C.items():
    s = r["source"]
    src[s]["with_refs"] += 1
    ok_refs = [all(v == "pass" for v in x["verdicts"]) for x in r["refs"]]
    src[s]["refs"] += len(ok_refs); src[s]["refs_pass_all"] += sum(ok_refs)
    for x in r["refs"]:
        verd.update(x["verdicts"])
    reasons = []
    if not any(ok_refs):
        reasons.append("reference_fails")
        nfail = min(sum(1 for v in x["verdicts"] if v != "pass") for x in r["refs"])
        partial["fails_%s" % ("1" if nfail == 1 else "2-3" if nfail <= 3 else "4+")] += 1
    if not r["det_same_hashes"]:
        reasons.append("nondeterministic")
    for t in range(r["n_tests"]):
        hs = {x["hashes"][t] for x in r["refs"] if x["verdicts"][t] != "pass" and x["hashes"][t]}
        if len(hs) >= 2:
            reasons.append("multiple_answers"); break
    added[uid] = reasons
    src[s]["problems_pass_all_refs"] += all(ok_refs)
    src[s]["det_same"] += bool(r["det_same_hashes"])
    if r["shuffle"] is not None:
        src[s]["shuffle_total"] += 1
        src[s]["shuffle_pass"] += all(v == "pass" for v in r["shuffle"])
    for m in r["mutants"]:
        surv = all(v == "pass" for v in m)
        for d, key in ((mut, bins(r["n_tests"])), (mutsrc, s)):
            d[key][0] += 1; d[key][1] += surv
        src[s]["mutants"] += 1; src[s]["mutants_survive"] += surv
kept = collections.Counter(); final = []
with open(out + "/problems_final.jsonl", "w") as f:
    for line in open(problems_path):
        r = json.loads(line)
        r["exclude"] = r["exclude"] + added.get(r["uid"], [])
        r["certified"] = bool(r["refs"]) and not r["exclude"] and all(v == "pass" for v in C[r["uid"]]["refs"][0]["verdicts"]) or (bool(r["refs"]) and not r["exclude"] and any(all(v == "pass" for v in x["verdicts"]) for x in C[r["uid"]]["refs"]))
        r["n_tests_kept"] = len(r["tests"])
        if not r["exclude"]:
            kept[(r["source"], "certified" if r["certified"] else "uncertified_no_reference")] += 1
            f.write(json.dumps(r) + "\n")
with open(out + "/controls_report.md", "w") as f:
    w = lambda s="": f.write(s + "\n")
    w("# Gate 1 controls\n")
    w("## Positive control: reference programs on every test\n")
    w("| source | problems with references | references | references passing every test | problems where every reference passes every test | determinism (same output on a rerun) |\n|---|---|---|---|---|---|")
    for s in sorted(src):
        c = src[s]
        w("| %s | %d | %d | %d (%.3f) | %d (%.3f) | %d (%.3f) |" % (s, c["with_refs"], c["refs"], c["refs_pass_all"], c["refs_pass_all"] / c["refs"], c["problems_pass_all_refs"], c["problems_pass_all_refs"] / c["with_refs"], c["det_same"], c["det_same"] / c["with_refs"]))
    tot = sum(verd.values())
    w("\nTest verdicts of all reference runs: " + ", ".join("%s %d (%.4f)" % (k, v, v / tot) for k, v in verd.most_common()) + ".\n")
    w("Problems where no reference passes every test, by the fewest failing tests of any reference: " + ", ".join("%s %d" % (k, v) for k, v in sorted(partial.items())) + ".\n")
    w("## Negative control A: references with shuffled tokens\n")
    w("| source | programs | passing every test |\n|---|---|---|")
    for s in sorted(src):
        w("| %s | %d | %d |" % (s, src[s]["shuffle_total"], src[s]["shuffle_pass"]))
    w("\n## Negative control B: mutants of the first reference (false-pass rate of the suite)\n")
    w("A mutant that passes every test is equivalent to the reference or is a program the suite cannot tell apart from it.\n")
    w("| stratum | mutants | passing every test | share |\n|---|---|---|---|")
    for k in ("3-5", "6-11", "12-23", "24-40"):
        n, p = mut[k]
        w("| tests %s | %d | %d | %.3f |" % (k, n, p, p / n if n else 0))
    for s in sorted(mutsrc):
        n, p = mutsrc[s]
        w("| source %s | %d | %d | %.3f |" % (s, n, p, p / n))
    w("\n## Exclusions added by the controls\n")
    cnt = collections.Counter(x for v in added.values() for x in v)
    w(", ".join("%s %d" % (k, v) for k, v in sorted(cnt.items())) + ".\n")
    w("## Problem set after gate 1\n")
    w("| source | certified (a reference passes every test) | uncertified (no reference program) |\n|---|---|---|")
    for s in ("code_contests", "taco", "apps"):
        w("| %s | %d | %d |" % (s, kept[(s, "certified")], kept[(s, "uncertified_no_reference")]))
    w("| all | %d | %d |" % (sum(v for (s, k), v in kept.items() if k == "certified"), sum(v for (s, k), v in kept.items() if k != "certified")))
print(open(out + "/controls_report.md").read())
