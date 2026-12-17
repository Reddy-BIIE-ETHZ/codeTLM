#!/usr/bin/env python3
"""Verification throughput benchmark with a positive and a negative control.

Runs every program against every test of its problem, with no short circuit, in fresh interpreters with resource limits.
Workloads: reference solutions (positive control, expected to pass), token-shuffled references (negative control, expected
to fail) and generated programs. Reports test runs per second and program-suite runs per second.
"""
import argparse, glob, json, os, random, resource, shutil, subprocess, sys, tempfile, time
from multiprocessing import Pool

def limits(tl):
    def f():
        resource.setrlimit(resource.RLIMIT_AS, (2 << 30, 2 << 30))
        resource.setrlimit(resource.RLIMIT_CPU, (int(tl) + 1, int(tl) + 1))
        resource.setrlimit(resource.RLIMIT_FSIZE, (10_000_000, 10_000_000))
        os.setsid()
    return f

def run_job(job):
    kind, pid, code, tests, tl = job
    d = tempfile.mkdtemp(prefix="vb_")
    path = os.path.join(d, "p.py")
    open(path, "w").write(code)
    verdicts = []
    for t in tests:
        try:
            r = subprocess.run([sys.executable, "-I", path], input=t["i"], capture_output=True, text=True, timeout=tl, cwd=d, preexec_fn=limits(tl))
            if r.returncode != 0:
                verdicts.append("runtime_error")
            else:
                verdicts.append("pass" if r.stdout.split() == t["o"].split() else "wrong_answer")
        except subprocess.TimeoutExpired:
            verdicts.append("timeout")
    shutil.rmtree(d, ignore_errors=True)
    return kind, pid, verdicts

def run_job_file(job):
    """As run_job, with standard input redirected from a file, as judges do. A program that sizes its read with os.fstat(0).st_size needs this."""
    kind, pid, code, tests, tl = job
    d = tempfile.mkdtemp(prefix="vb_")
    path, inp = os.path.join(d, "p.py"), os.path.join(d, "in.txt")
    open(path, "w").write(code)
    verdicts = []
    for t in tests:
        open(inp, "w").write(t["i"])
        try:
            with open(inp, "rb") as fin:
                r = subprocess.run([sys.executable, "-I", path], stdin=fin, capture_output=True, text=True, timeout=tl, cwd=d, preexec_fn=limits(tl))
            if r.returncode != 0:
                verdicts.append("runtime_error")
            else:
                verdicts.append("pass" if r.stdout.split() == t["o"].split() else "wrong_answer")
        except subprocess.TimeoutExpired:
            verdicts.append("timeout")
    shutil.rmtree(d, ignore_errors=True)
    return kind, pid, verdicts

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--problems", required=True)
    ap.add_argument("--samples", nargs="*", default=[])
    ap.add_argument("--workers", type=int, default=48)
    ap.add_argument("--repeat", type=int, default=3)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    P = {}
    for l in open(a.problems):
        p = json.loads(l)
        P[p["id"]] = p
    rng = random.Random(0)
    jobs = []
    for p in P.values():
        for ref in p["refs"]:
            jobs.append(("reference", p["id"], ref, p["tests"], p["time_limit"]))
    refs = [j for j in jobs if j[0] == "reference"]
    for j in rng.sample(refs, min(150, len(refs))):
        toks = j[2].split()
        rng.shuffle(toks)
        jobs.append(("shuffled", j[1], " ".join(toks), j[3], j[4]))
    for fn in a.samples:
        for l in open(fn):
            s = json.loads(l)
            if s["id"] in P:
                jobs.append(("generated", s["id"], s["code"], P[s["id"]]["tests"], P[s["id"]]["time_limit"]))
    work = jobs * a.repeat
    t0 = time.time()
    with Pool(a.workers) as pool:
        res = list(pool.imap_unordered(run_job, work, chunksize=4))
    wall = time.time() - t0
    per = {}
    for kind, pid, v in res:
        d = per.setdefault(kind, {"programs": 0, "tests": 0, "all_pass": 0, "status": {}})
        d["programs"] += 1
        d["tests"] += len(v)
        d["all_pass"] += all(x == "pass" for x in v)
        for x in v:
            d["status"][x] = d["status"].get(x, 0) + 1
    for d in per.values():
        d["all_pass_share"] = round(d["all_pass"] / d["programs"], 4)
    total_tests = sum(d["tests"] for d in per.values())
    out = {"workers": a.workers, "repeat": a.repeat, "wall_seconds": round(wall, 1), "program_suite_runs": len(res), "test_runs": total_tests,
           "test_runs_per_second": round(total_tests / wall, 1), "program_suite_runs_per_second": round(len(res) / wall, 1),
           "mean_tests_per_program": round(total_tests / len(res), 2), "by_kind": per}
    json.dump(out, open(a.out, "w"), indent=1)
    print(json.dumps(out, indent=1))
