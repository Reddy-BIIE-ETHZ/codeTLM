#!/usr/bin/env python3
"""Count problems per source and per exclusion reason, and the included set. python3 tally_reasons.py NORM_DIR"""
import collections, glob, json, sys
src = collections.defaultdict(lambda: collections.Counter())
combo = collections.Counter()
ref = collections.Counter()
for fn in sorted(glob.glob(sys.argv[1] + "/*.jsonl")):
    for line in open(fn):
        r = json.loads(line)
        s = r["source"]
        src[s]["records"] += 1
        for e in r["exclude"]:
            src[s][e] += 1
        if not r["exclude"]:
            src[s]["included"] += 1
            if r["refs"]:
                src[s]["included_with_python_ref"] += 1
            ref[(s, min(len(r["refs"]), 5))] += 1
        combo[tuple(sorted(r["exclude"]))] += 1
cols = ["records", "not_stdio", "too_few_tests", "interactive", "special_judge_hint", "float_output", "no_statement", "included", "included_with_python_ref"]
print("| source | " + " | ".join(cols) + " |\n|" + "---|" * (len(cols) + 1))
tot = collections.Counter()
for s in sorted(src):
    print("| %s | " % s + " | ".join(str(src[s][c]) for c in cols) + " |")
    tot.update(src[s])
print("| all | " + " | ".join(str(tot[c]) for c in cols) + " |")
print("\nMost common reason sets:")
for k, v in combo.most_common(12):
    print(v, list(k))
