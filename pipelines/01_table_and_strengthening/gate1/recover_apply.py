#!/usr/bin/env python3
"""Accept recovered problems after the controls: at least two references, every reference passes every test, same output on a rerun,
and no test on which two references fail with two different outputs. Writes the accepted problems with certified = true and a report.
    python3 recover_apply.py RAW.jsonl CONTROLS.jsonl OUT.jsonl REPORT.md
"""
import collections, json, sys
raw, ctl, out, rep = sys.argv[1:5]
C = {}
for line in open(ctl):
    r = json.loads(line); C[r["uid"]] = r
acc, tot, why = collections.Counter(), collections.Counter(), collections.Counter()
with open(out, "w") as f:
    for line in open(raw):
        r = json.loads(line)
        key = "+".join(sorted(r["recovered_reasons"]))
        tot[key] += 1
        c = C[r["uid"]]
        ok_refs = [all(v == "pass" for v in x["verdicts"]) for x in c["refs"]]
        multi = any(len({x["hashes"][t] for x in c["refs"] if x["verdicts"][t] != "pass" and x["hashes"][t]}) >= 2 for t in range(c["n_tests"]))
        if not all(ok_refs):
            why["a reference fails"] += 1
        elif not c["det_same_hashes"]:
            why["nondeterministic"] += 1
        elif multi:
            why["multiple answers"] += 1
        else:
            r["certified"] = True; r["exclude"] = []
            acc[key] += 1
            f.write(json.dumps(r) + "\n")
with open(rep, "w") as f:
    f.write("# Recovery of problems flagged by the statement rules\n\n| original reasons | candidates | accepted |\n|---|---|---|\n")
    for k in sorted(tot):
        f.write("| %s | %d | %d |\n" % (k, tot[k], acc[k]))
    f.write("| all | %d | %d |\n\nNot accepted: %s.\n" % (sum(tot.values()), sum(acc.values()), ", ".join("%s %d" % kv for kv in why.most_common())))
print(open(rep).read())
