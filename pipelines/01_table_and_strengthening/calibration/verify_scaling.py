#!/usr/bin/env python3
"""How verification throughput scales with the number of workers, and what the interpreter flags and resource limits cost.
Workload: reference programs against all their tests (a fixed random sample). Reports test runs per second for each setting."""
import argparse, json, os, random, resource, shutil, subprocess, sys, tempfile, time
from multiprocessing import Pool

FLAGS, LIMITS = ["-I"], True

def init(flags, limits):
    global FLAGS, LIMITS
    FLAGS, LIMITS = flags, limits

def lim(tl):
    def f():
        resource.setrlimit(resource.RLIMIT_AS, (2 << 30, 2 << 30))
        resource.setrlimit(resource.RLIMIT_CPU, (int(tl) + 1, int(tl) + 1))
        resource.setrlimit(resource.RLIMIT_FSIZE, (10_000_000, 10_000_000))
        os.setsid()
    return f

def job(j):
    code, tests, tl = j
    d = tempfile.mkdtemp(prefix="vs_")
    path = os.path.join(d, "p.py")
    open(path, "w").write(code)
    n = 0
    for t in tests:
        try:
            subprocess.run([sys.executable] + FLAGS + [path], input=t["i"], capture_output=True, text=True, timeout=tl, cwd=d, preexec_fn=lim(tl) if LIMITS else None)
        except subprocess.TimeoutExpired:
            pass
        n += 1
    shutil.rmtree(d, ignore_errors=True)
    return n

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--problems", required=True)
    ap.add_argument("--programs", type=int, default=400)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    P = [json.loads(l) for l in open(a.problems)]
    r = random.Random(0)
    W = [(p["refs"][0], p["tests"], p["time_limit"]) for p in r.sample(P, len(P))]
    W = (W * 3)[: a.programs]
    aff = len(os.sched_getaffinity(0))
    print("cpu_count", os.cpu_count(), "affinity", aff, "programs", len(W), flush=True)
    settings = [(n, ["-I"], True) for n in (16, 48, 96, 192, 288) if n <= max(aff, 16)] + [(96, ["-I", "-S"], True), (96, ["-I"], False)]
    out = {"cpu_count": os.cpu_count(), "affinity": aff, "settings": []}
    for n, flags, limits in settings:
        t0 = time.time()
        with Pool(n, initializer=init, initargs=(flags, limits)) as pool:
            runs = sum(pool.imap_unordered(job, W, chunksize=2))
        wall = time.time() - t0
        row = {"workers": n, "flags": " ".join(flags), "limits": limits, "test_runs": runs, "wall_seconds": round(wall, 1), "test_runs_per_second": round(runs / wall, 1), "per_worker": round(runs / wall / n, 2)}
        out["settings"].append(row)
        print(json.dumps(row), flush=True)
    json.dump(out, open(a.out, "w"), indent=1)
