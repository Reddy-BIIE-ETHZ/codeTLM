#!/usr/bin/env python3
"""Leg 0 of audit A2: re-execute the verifier on the sample of variants and parents of the A2 bundle (`reexec_variants/problems.jsonl`) and compare every verdict letter with the recorded one.

Portable, as `leg0_rerun.py`: imports the fork-based runner `scripts/sandbox/verify_fast.py` (Linux, Python 3.9 or later) and relies on the container or virtual machine of the auditor for isolation
(no network, memory limit, no credentials); `leg0_container.sh` style: python3 -I leg0_variants.py BUNDLE_DIR OUT_CSV [WORKERS]
Compared: the letters (p pass, w wrong answer, r runtime error, t timeout) of each variant and each parent against the recorded string, and the class of each variant (passes every test, or not).
Writes one CSV row per comparison class (tally), one row per difference, and prints the tally.
"""
import csv, json, os, sys, tempfile
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + "/../sandbox")
import verify_fast
B, OUT = sys.argv[1], sys.argv[2]; WORKERS = int(sys.argv[3]) if len(sys.argv) > 3 else 4
LET = {"pass": "p", "wrong_answer": "w", "runtime_error": "r", "timeout": "t"}
_wd = None
def work(job):
    global _wd
    if _wd is None: _wd = tempfile.mkdtemp(prefix="leg0v_")
    kind, key, code, tests, tl = job
    return kind, key, verify_fast.run_tests(code, tests, tl, _wd, hashes=False)
def jobs():
    for line in open(B + "/reexec_variants/problems.jsonl"):
        r = json.loads(line); tl = float(r["time_limit"]); tests = [{"i": t["i"], "o": t["o"]} for t in r["tests"]]
        for g in r["generated"]: yield ("variant_" + g["kind"] + "_" + g["class"], (r["uid"], g["lineage"], g["draw"], g["recorded"]), g["code"], tests, tl)
        for p in r.get("parents", []): yield ("parent", (r["uid"], p["lineage"], p["draw"], p["recorded"]), p["code"], tests, tl)
tally = {}; diffs = []; cls = [0, 0]
with Pool(WORKERS) as pool:
    for kind, key, res in pool.imap_unordered(work, jobs(), chunksize=2):
        got = "".join(LET[v] for v in res); rec = key[3]; same = got == rec
        t = tally.setdefault(kind, [0, 0, 0, 0]); t[0] += len(rec); t[1] += sum(1 for a, b in zip(got, rec) if a != b); t[2] += not same; t[3] += 1
        if kind.startswith("variant_"):
            cls[0] += 1; cls[1] += (set(got) == {"p"}) != (set(rec) == {"p"})
        if not same: diffs.append((kind, "|".join(map(str, key[:3])), rec, got, "timeout" if ("t" in rec or "t" in got) else "other"))
with open(OUT, "w", newline="") as f:
    w = csv.writer(f); w.writerow(["row", "kind", "programs_with_a_difference", "verdicts_compared", "verdict_differences", "programs"])
    for kind, (n, d, p, m) in sorted(tally.items()): w.writerow(["tally", kind, p, n, d, m])
    w.writerow(["class", "variants", cls[1], cls[0], "", ""])
    for d in diffs: w.writerow(["difference"] + [str(x) for x in d])
for kind, (n, d, p, m) in sorted(tally.items()): print("%s: %d programs, %d verdicts compared, %d differ, %d programs with a difference" % (kind, m, n, d, p))
print("class of variants (passes every test, or not) different from the recorded one: %d of %d" % (cls[1], cls[0]))
