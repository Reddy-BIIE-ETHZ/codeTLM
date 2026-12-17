#!/usr/bin/env python3
"""Job E. (1) Verdict agreement between the subprocess (stdin from a file) and fork verifiers at low concurrency, tallied by verdict pair.
(2) Positive control with the fork verifier on every problem. (3) Throughput on a workload large enough that the longest program does not set the wall time."""
import argparse, collections, json, os, random, sys, time
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from verify_bench import run_job, run_job_file
from verify_fast import run_job_fast

def timed(job):
    t0 = time.time()
    res = run_job_fast(job)
    return res, time.time() - t0

ap = argparse.ArgumentParser()
ap.add_argument("--problems", required=True)
ap.add_argument("--samples", nargs="*", default=[])
ap.add_argument("--out", required=True)
a = ap.parse_args()
P = {}
for l in open(a.problems):
    p = json.loads(l); P[p["id"]] = p
refs = [("reference", p["id"], p["refs"][0], p["tests"], p["time_limit"]) for p in P.values()]
gen = []
for fn in a.samples:
    for l in open(fn):
        s = json.loads(l)
        if s["id"] in P:
            gen.append(("generated", s["id"], s["code"], P[s["id"]]["tests"], P[s["id"]]["time_limit"]))
random.Random(0).shuffle(gen)
out = {}

# 1. agreement at 8 workers, tallied by verdict pair
sub = refs[:60] + gen[:60]
with Pool(8) as pool:
    ra = pool.map(run_job_file, sub, chunksize=1)
    rb = pool.map(run_job_fast, sub, chunksize=1)
pairs = collections.Counter()
for (_, _, va), (_, _, vb) in zip(ra, rb):
    for x, y in zip(va, vb):
        pairs[f"{x}->{y}"] += 1
n = sum(pairs.values())
out["agreement_8_workers"] = {"programs": len(sub), "tests": n, "pairs": dict(pairs), "agreement": round(sum(v for k, v in pairs.items() if k.split("->")[0] == k.split("->")[1]) / n, 4)}
print(json.dumps(out["agreement_8_workers"]), flush=True)

# 2. positive control, fork verifier, 96 workers, all references
t0 = time.time()
with Pool(96) as pool:
    res = pool.map(timed, refs, chunksize=1)
wall = time.time() - t0
verd = collections.Counter(v for (r, _), in [(x,) for x in res] for v in r[2])
full = sum(1 for (r, _) in res if all(v == "pass" for v in r[2]))
durs = sorted(d for _, d in res)
out["positive_control_fork"] = {"problems": len(refs), "problems_all_tests_pass": full, "share": round(full / len(refs), 4), "test_verdicts": dict(verd), "wall_seconds": round(wall, 1),
                                "program_seconds_p50_p90_max": [round(durs[len(durs)//2], 2), round(durs[int(len(durs)*0.9)], 2), round(durs[-1], 2)],
                                "failing_problems": [r[1] for (r, _) in res if not all(v == "pass" for v in r[2])][:20]}
print(json.dumps(out["positive_control_fork"]), flush=True)

# 3. throughput, a large workload of passing reference programs (the problems whose tests all pass), repeated
good = {r[1] for (r, _) in res if all(v == "pass" for v in r[2])}
W0 = [j for j in refs if j[1] in good]
W = W0 * 20
random.Random(1).shuffle(W)
out["throughput"] = []
for n_w in (48, 96, 192, 288):
    t0 = time.time()
    with Pool(n_w) as pool:
        runs = sum(len(r[2]) for r in pool.imap_unordered(run_job_fast, W, chunksize=1))
    wall = time.time() - t0
    row = {"workers": n_w, "programs": len(W), "test_runs": runs, "wall_seconds": round(wall, 1), "test_runs_per_second": round(runs / wall, 1)}
    out["throughput"].append(row)
    print(json.dumps(row), flush=True)
json.dump(out, open(a.out, "w"), indent=1)
