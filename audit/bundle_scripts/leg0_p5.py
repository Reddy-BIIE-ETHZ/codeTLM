#!/usr/bin/env python3
"""Leg 0 of audit A4 for package P5 (item P5-SA-12): re-execute the cheap filters of gate 20 on the re-execution sample of the audit bundle and compare with the recorded letters and output hashes of `results/gate20/runs.jsonl`.
    python3 leg0_p5.py BUNDLE_DIR OUT_CSV [WORKERS] [MAX_PROBLEMS, 0 = all] [EVERY]
Portable in the same way as `leg0_rerun.py` and `leg0_p7.py`: it imports the fork-based runner `scripts/sandbox/verify_fast.py` (Linux, Python 3.9 or later) and relies on the container or virtual machine of the auditor for isolation
(no network, memory limit, no credentials). Generated programs are executed here; never run this script on a host without that isolation.
Input: BUNDLE_DIR/p5/reexec/problems.jsonl, one JSON object per problem:
  {"uid", "time_limit" (the problem's own limit, not capped, as `gate20_run.py`), "tests": [{"i", "o", "src"}, ...] (the visible tests of rule A and any extras first, then the first 10 generated inputs with an empty expected output),
   "n_visible", "n_generated", "programs": [{"kind": "pool" | "decoy" | "shuffled", "key", "code", "recorded_letters" (one letter p, w, r or t per test), "recorded_hashes" (one output hash per test), "recorded_n_inputs_run"}, ...]}
Each program runs on all tests of its problem with `verify_fast.run_tests(code, tests, time_limit, workdir, hashes=True)`; the letters and the hash vector are compared with the recorded ones.
A difference is counted as `with_t` when a timeout letter appears in the fresh or the recorded letters (a timing effect), otherwise as `without_t`.
Output: OUT_CSV with `tally` rows first (kind, programs, letters_same, hashes_same, both_same, with_t, without_t), then one `difference` row per program that differs; the tally is also printed."""
import csv, json, os, sys, tempfile
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + "/../sandbox")
import verify_fast
B, OUT = sys.argv[1], sys.argv[2]
WORKERS = int(sys.argv[3]) if len(sys.argv) > 3 else 4
MAXP = int(sys.argv[4]) if len(sys.argv) > 4 and sys.argv[4] != "0" else None
EVERY = int(sys.argv[5]) if len(sys.argv) > 5 else 1
LET = {"pass": "p", "wrong_answer": "w", "runtime_error": "r", "timeout": "t"}
_wd = None
def work(job):
    global _wd
    if _wd is None: _wd = tempfile.mkdtemp(prefix="leg0p5_")
    key, code, tests, tl = job
    v, h = verify_fast.run_tests(code, tests, tl, _wd, hashes=True)
    return key, "".join(LET.get(x, "f") for x in v), list(h)
rows = []; n = 0
for line in open(B + "/p5/reexec/problems.jsonl"):
    n += 1
    if MAXP and n > MAXP: break
    rows.append(json.loads(line))
jobs = []; rec = {}; k = 0
for r in rows:
    tests = [{"i": t["i"], "o": t["o"]} for t in r["tests"]]; tl = float(r["time_limit"])
    for g in r["programs"]:
        k += 1
        if EVERY > 1 and k % EVERY: continue
        key = (r["uid"], g["key"]); rec[key] = g; jobs.append((key, g["code"], tests, tl))
tally = {}; diffs = []
with Pool(WORKERS) as pool:
    for key, L, H in pool.imap_unordered(work, jobs, chunksize=2):
        g = rec[key]; t = tally.setdefault(g["kind"], dict(programs=0, letters_same=0, hashes_same=0, both_same=0, with_t=0, without_t=0))
        sl = L == g["recorded_letters"]; sh = H == list(g["recorded_hashes"]); t["programs"] += 1; t["letters_same"] += sl; t["hashes_same"] += sh; t["both_same"] += sl and sh
        if not (sl and sh):
            if "t" in L or "t" in g["recorded_letters"]: t["with_t"] += 1
            else: t["without_t"] += 1
            diffs.append((key[0], key[1], g["kind"], g["recorded_letters"], L, sh))
with open(OUT, "w", newline="") as fo:
    w = csv.writer(fo); w.writerow(["row", "kind", "programs", "letters_same", "hashes_same", "both_same", "with_t", "without_t"])
    for kind, t in sorted(tally.items()): w.writerow(["tally", kind] + [t[c] for c in ("programs", "letters_same", "hashes_same", "both_same", "with_t", "without_t")])
    w.writerow([]); w.writerow(["difference", "uid", "key", "kind", "recorded_letters", "fresh_letters", "hashes_same"])
    for d in sorted(diffs): w.writerow(["difference"] + list(d))
print({k: v for k, v in sorted(tally.items())}, "differences", len(diffs))
