#!/usr/bin/env python3
"""Benchmark the fork-based verifier against the subprocess verifier: agreement of verdicts, then scaling with workers."""
import argparse, json, os, random, sys, time
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from verify_bench import run_job
from verify_fast import run_job_fast

ap = argparse.ArgumentParser()
ap.add_argument("--problems", required=True)
ap.add_argument("--samples", nargs="*", default=[])
ap.add_argument("--out", required=True)
a = ap.parse_args()
P = {}
for l in open(a.problems):
    p = json.loads(l)
    P[p["id"]] = p
r = random.Random(0)
refs = [("reference", p["id"], p["refs"][0], p["tests"], p["time_limit"]) for p in r.sample(list(P.values()), len(P))]
gen = []
for fn in a.samples:
    for l in open(fn):
        s = json.loads(l)
        if s["id"] in P:
            gen.append(("generated", s["id"], s["code"], P[s["id"]]["tests"], P[s["id"]]["time_limit"]))
r.shuffle(gen)
out = {"cpu_count": os.cpu_count()}

# 1. agreement of verdicts, per test
sub = refs[:100] + gen[:100]
with Pool(96) as pool:
    a_res = pool.map(run_job, sub, chunksize=2)
    b_res = pool.map(run_job_fast, sub, chunksize=2)
tests_total = mism = 0
examples = []
for (k, pid, va), (_, _, vb), job in zip(a_res, b_res, sub):
    for i, (x, y) in enumerate(zip(va, vb)):
        tests_total += 1
        if x != y:
            mism += 1
            if len(examples) < 8:
                examples.append({"kind": k, "problem": pid, "test": i, "subprocess": x, "fork": y})
out["agreement"] = {"programs": len(sub), "tests": tests_total, "mismatches": mism, "agreement": round(1 - mism / tests_total, 4), "examples": examples}
print(json.dumps(out["agreement"]), flush=True)

# 2. scaling of the fork-based verifier on the reference workload
W = (refs * 3)[:400]
out["scaling"] = []
for n in (16, 48, 96, 192, 288):
    t0 = time.time()
    with Pool(n) as pool:
        res = pool.map(run_job_fast, W, chunksize=2)
    wall = time.time() - t0
    runs = sum(len(v) for _, _, v in res)
    row = {"workers": n, "test_runs": runs, "wall_seconds": round(wall, 1), "test_runs_per_second": round(runs / wall, 1), "per_worker": round(runs / wall / n, 2)}
    out["scaling"].append(row)
    print(json.dumps(row), flush=True)
json.dump(out, open(a.out, "w"), indent=1)
