#!/usr/bin/env python3
"""P8 gate 31: from the verdict strings of verify_gate2.py (one letter per test of the full suite) to the training assay and the labels.
Training assay: the tests that are not strengthened (src not strengthened*). Writes OUT/verdicts_NN.jsonl with the string restricted to those tests (all p = positive of the training assay, the format that p8_prep.py and p8_arms.py read),
and OUT/labels.jsonl (uid, lineage, draw, train, audit, share, n_f) and OUT/summary.json. A positive of the training assay that fails a strengthened test is a false pass of the training verifier (the error floor).
    python3 p8_assay.py VERDICT_DIR PROBLEMS_GATE1_ALL.jsonl OUT_DIR"""
import collections, glob, json, os, sys
vd, probs, out = sys.argv[1:4]; os.makedirs(out, exist_ok=True)
files = sorted(glob.glob(vd + "/verdicts_*.jsonl")); need = set()
for fn in files:
    for l in open(fn): need.add(json.loads(l)["uid"])
isS = {}
for l in open(probs):
    r = json.loads(l)
    if r["uid"] in need: isS[r["uid"]] = [t.get("src", "").startswith("strengthened") for t in r["tests"]]
S = collections.defaultdict(collections.Counter); per = collections.defaultdict(collections.Counter); bad = 0; n = 0
with open(out + "/labels.jsonl", "w") as fl:
    for fn in files:
        with open("%s/%s" % (out, os.path.basename(fn)), "w") as fo:
            for l in open(fn):
                r = json.loads(l); v = r["v"]; m = isS[r["uid"]]
                if len(v) != len(m): bad += 1; continue
                vt = "".join(c for c, s in zip(v, m) if not s)
                train = all(c == "p" for c in vt); audit = all(c == "p" for c in v); nf = v.count("f")
                fo.write(json.dumps({"uid": r["uid"], "lineage": r["lineage"], "draw": r["draw"], "v": vt}) + "\n")
                fl.write(json.dumps({"uid": r["uid"], "lineage": r["lineage"], "draw": r["draw"], "train": train, "audit": audit, "share": round(v.count("p") / len(v), 6), "n_f": nf}) + "\n")
                lin = r["lineage"].split("_")[0] if r["lineage"][:2] in ("s1", "s2") else r["lineage"]
                c = S[lin]; c["n"] += 1; c["train"] += train; c["audit"] += audit; c["with_f"] += nf > 0; c["train_not_audit"] += train and not audit
                p = per[r["uid"]]; p["n"] += 1; p["train"] += train; p["audit"] += audit; n += 1
tot = collections.Counter()
for c in S.values(): tot.update(c)
summ = {"programs": n, "length_mismatch": bad, "problems": len(per), "problems_with_train_pass": sum(1 for c in per.values() if c["train"]), "problems_with_audit_pass": sum(1 for c in per.values() if c["audit"]),
        "total": dict(tot), "by_lineage": {k: dict(v) for k, v in sorted(S.items())}}
assert summ["programs"] > 0, "no verdicts found in " + vd; json.dump(summ, open(out + "/summary.json", "w"), indent=1); assert bad == 0, "length mismatch"; print(json.dumps({k: summ[k] for k in ("programs", "problems", "problems_with_train_pass", "problems_with_audit_pass", "total")}))
