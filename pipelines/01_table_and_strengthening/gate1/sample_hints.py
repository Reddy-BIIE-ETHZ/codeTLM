#!/usr/bin/env python3
"""Print the text around the statement-rule match for a random sample of problems excluded only by `special_judge_hint`, so that each firing of the rule can be read."""
import glob, json, random, re, sys
sys.path.insert(0, "/path/to/codetlm_root/gate1")
from normalise import SPECIAL
n = int(sys.argv[2]); rows = []
for fn in sorted(glob.glob(sys.argv[1] + "/*.jsonl")):
    for line in open(fn):
        r = json.loads(line)
        if r["exclude"] == ["special_judge_hint"]:
            rows.append((r["uid"], r["source"], len(r["refs"]), r["statement"]))
random.Random(7).shuffle(rows)
for uid, s, nr, st in rows[:n]:
    m = SPECIAL.search(st)
    a, b = max(0, m.start() - 160), min(len(st), m.end() + 160)
    print("### %s refs=%d match=%r\n%s\n" % (uid, nr, m.group(), re.sub(r"\s+", " ", st[a:b])))
