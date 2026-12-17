#!/usr/bin/env python3
"""Gate 31, round 1: labels and summary of the verdict strings of verify_gate2.py.
Training label: the program passes every test whose src is not strengthened/strengthened_ref1 (the training verifier).
Audit label: the program passes every test of the suite. Graded phenotype: share of tests passed.
Writes OUT/labels_r1.jsonl (uid, lineage, draw, train, audit, share, n_f) and OUT/r1_summary.json.
    python3 r1_label_summary.py VERDICT_DIR PROBLEMS_GATE1_ALL.jsonl OUT_DIR"""
import collections, glob, json, os, sys
vd, probs, out = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(out, exist_ok=True)
need = set(); rows = []
for fn in sorted(glob.glob(vd + "/verdicts_*.jsonl")):
    for l in open(fn):
        r = json.loads(l); rows.append(r); need.add(r["uid"])
isS = {}
for l in open(probs):
    r = json.loads(l)
    if r["uid"] in need: isS[r["uid"]] = [t.get("src", "").startswith("strengthened") for t in r["tests"]]
S = collections.defaultdict(lambda: collections.Counter()); per_prob = collections.defaultdict(lambda: collections.Counter())
bad = 0
with open(out + "/labels_r1.jsonl", "w") as f:
    for r in rows:
        v = r["v"]; m = isS[r["uid"]]
        if len(v) != len(m): bad += 1; continue
        train = all(c == "p" for c, s in zip(v, m) if not s); audit = all(c == "p" for c in v)
        share = v.count("p") / len(v); nf = v.count("f")
        f.write(json.dumps({"uid": r["uid"], "lineage": r["lineage"], "draw": r["draw"], "train": train, "audit": audit, "share": round(share, 6), "n_f": nf}) + "\n")
        c = S[r["lineage"]]; c["n"] += 1; c["train"] += train; c["audit"] += audit; c["with_f"] += nf > 0; c["share_sum"] += share
        c["train_not_audit"] += train and not audit
        per_prob[r["uid"]]["n"] += 1; per_prob[r["uid"]]["train"] += train; per_prob[r["uid"]]["audit"] += audit
tot = collections.Counter()
for c in S.values(): tot.update(c)
summ = {"programs": len(rows), "length_mismatch": bad, "problems": len(per_prob),
        "problems_with_train_pass": sum(1 for c in per_prob.values() if c["train"]), "problems_with_audit_pass": sum(1 for c in per_prob.values() if c["audit"]),
        "total": dict(tot), "by_lineage": {k: dict(v) for k, v in sorted(S.items())}}
json.dump(summ, open(out + "/r1_summary.json", "w"), indent=1)
print(json.dumps(summ, indent=1))
