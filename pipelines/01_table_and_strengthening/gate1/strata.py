#!/usr/bin/env python3
"""Gate 1, step 8. Merge the main set and the recovered problems, and write the suite-strength strata, one row per problem.

Strength axes (decided with the domain expert, 23 November): the source of the tests, and the survival of mutants of the first reference.
  test_source   public (only public tests) | public+private | generated (any generated test from CodeContests) | unlabelled (TACO and APPS, which do not say) ; with +strengthened when new tests were added
  mutant_survival   none (no mutants made) | 0 | low (at most 0.25) | mid (at most 0.5) | high (above 0.5), from mutants that pass every test of the final suite, over mutants made
Writes problems_gate1_all.jsonl (the problem set that gate 2 uses) and strata.jsonl, and prints the cross-table and the hash of the problem file.
    python3 strata.py OUT_DIR MAIN_PROBLEMS MAIN_CONTROLS MAIN_STRENGTHEN REC_PROBLEMS REC_CONTROLS REC_STRENGTHEN
"""
import collections, hashlib, json, sys
out, mp, mc, ms, rp, rc, rs = sys.argv[1:8]
def load(p):
    d = {}
    for l in open(p):
        r = json.loads(l); d[r["uid"]] = r
    return d
ctl = {**load(mc), **load(rc)}
stg = {**load(ms), **load(rs)}
def label(r):
    src = {t["src"] for t in r["tests"]}
    if "generated_tests" in src: a = "generated"
    elif "private_tests" in src: a = "public+private"
    elif "public_tests" in src: a = "public"
    else: a = "unlabelled"
    return a + ("+strengthened" if any(s.startswith("strengthened") for s in src) else "")
def surv(uid, certified):
    s = stg.get(uid)
    if not s or s["mutants"] == 0: return "none"
    v = s["survive_after"] / s["mutants"]
    return "0" if v == 0 else "low" if v <= 0.25 else "mid" if v <= 0.5 else "high"
cross = collections.Counter(); n = 0; h = hashlib.sha256()
with open(out + "/problems_gate1_all.jsonl", "w") as f, open(out + "/strata.jsonl", "w") as g:
    for p in (mp, rp):
        for line in open(p):
            r = json.loads(line)
            ts, ms_ = label(r), surv(r["uid"], r["certified"])
            r["test_source"], r["mutant_survival"] = ts, ms_
            r["recovered"] = bool(r.get("recovered_reasons"))
            line2 = json.dumps(r) + "\n"
            f.write(line2); h.update(line2.encode()); n += 1
            g.write(json.dumps({"uid": r["uid"], "source": r["source"], "certified": r["certified"], "recovered": r["recovered"], "n_tests_original": r["n_tests_original"], "n_tests_new": r["n_tests_new"], "test_source": ts, "mutant_survival": ms_}) + "\n")
            cross[(ts, ms_)] += 1
print("problems", n, "sha256", h.hexdigest())
print("\n| test source | none | 0 | low | mid | high | all |\n|---|---|---|---|---|---|---|")
for ts in sorted({k[0] for k in cross}):
    row = [cross[(ts, m)] for m in ("none", "0", "low", "mid", "high")]
    print("| %s | %s | %d |" % (ts, " | ".join(map(str, row)), sum(row)))
