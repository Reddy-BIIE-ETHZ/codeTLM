#!/usr/bin/env python3
"""Per-test verdicts for screen samples, using the fork-based runner of the calibration (standard input from a file, limits, no short circuit).
The reference program of every problem is run with the samples; a problem whose reference fails a test is not certified and is left out of the analysis."""
import argparse, glob, json, os, sys, time
from multiprocessing import Pool
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "calibration"))
from verify_fast import run_job_fast as run_job

ap = argparse.ArgumentParser()
ap.add_argument("--problems", required=True)
ap.add_argument("--samples", nargs="+", required=True)
ap.add_argument("--workers", type=int, default=288)
ap.add_argument("--out", required=True)
a = ap.parse_args()
P = {}
for l in open(a.problems):
    p = json.loads(l)
    P[p["id"]] = p
jobs, keys = [], []
for fn in a.samples:
    for l in open(fn):
        s = json.loads(l)
        p = P[s["id"]]
        jobs.append(((s["lineage"], s["id"], s["sample"]), s["id"], s["code"], p["tests"], p["time_limit"]))
for pid, p in P.items():
    jobs.append(((("reference", pid, 0)), pid, p["refs"][0], p["tests"], p["time_limit"]))
t0 = time.time()
with Pool(a.workers) as pool:
    res = list(pool.imap_unordered(run_job, jobs, chunksize=1))
with open(a.out, "w") as f:
    for key, pid, v in res:
        f.write(json.dumps({"key": list(key), "id": pid, "verdicts": v}) + "\n")
print("verified", len(res), "programs in %.0f s" % (time.time() - t0))
