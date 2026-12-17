#!/usr/bin/env python3
"""Gate 4b addendum (for Figure 2 panel d and its supplement): what the full scan recovered, per alternative.
Every alternative (a single-token replacement at one position of a reference binder) is a binder if it passes every test of its problem, a partial binder if it passes some tests and fails others, and a non-binder if it passes none.
Counts overall and by test source (the seven strata of gate 4), in parallel over the 64 verdict files; the typed variants are not counted. Reads the verdict files of dms_verify.py (`pos`: per position, the list of verdict strings of its alternatives).
    python3 dms_alt_split.py VERDICT_DIR PROBLEMS_GATE1_ALL.jsonl OUT_JSON"""
import collections, glob, json, multiprocessing as mp, sys
vdir, problems, out = sys.argv[1:4]
ts = {}
for line in open(problems):
    r = json.loads(line); ts[r["uid"]] = r["test_source"]
def one(fn):
    c = collections.defaultdict(lambda: [0, 0, 0]); n_par = 0
    for line in open(fn):
        r = json.loads(line); n_par += 1; t = ts[r["pid"].split("|")[0]]
        for vs in r["pos"]:
            for v in vs:
                k = 0 if set(v) == {"p"} else 2 if "p" not in v else 1
                c[t][k] += 1; c["all"][k] += 1
    return dict(c), n_par
if __name__ == "__main__":
    files = sorted(glob.glob(vdir + "/dms_verdicts_*.jsonl"))
    tot = collections.defaultdict(lambda: [0, 0, 0]); parents = 0
    with mp.Pool(min(len(files), 64)) as pool:
        for c, n in pool.imap_unordered(one, files):
            parents += n
            for t, v in c.items():
                for k in range(3): tot[t][k] += v[k]
    res = {"parents": parents, "files": len(files), "alternatives": {t: {"binder": v[0], "partial binder": v[1], "non-binder": v[2], "total": sum(v)} for t, v in tot.items()}}
    json.dump(res, open(out, "w"), indent=1)
    a = res["alternatives"]["all"]; print("parents", parents, "alternatives", a["total"], {k: "%.4f" % (a[k] / a["total"]) for k in ("binder", "partial binder", "non-binder")})
