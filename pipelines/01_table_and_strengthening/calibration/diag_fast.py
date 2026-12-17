import json, os, sys, collections, tempfile, random
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ["VF_DEBUG"] = "1"
from verify_bench import run_job
import verify_fast

def dbg(job):
    kind, pid, code, tests, tl = job
    if verify_fast._WORKDIR is None:
        verify_fast._WORKDIR = tempfile.mkdtemp(prefix="vf_", dir="/tmp")
    d = verify_fast._WORKDIR
    out = []
    for t in tests:
        e = os.path.join(d, "out.err")
        if os.path.exists(e): os.remove(e)
        v = verify_fast.run_tests(code, [t], tl, d)[0]
        err = open(e).read().strip().splitlines()[-2:] if os.path.exists(e) else []
        out.append((v, err))
    return out

P = {}
for l in open(sys.argv[1]):
    p = json.loads(l); P[p["id"]] = p
gen = []
for l in open(sys.argv[2]):
    s = json.loads(l)
    if s["id"] in P: gen.append(("g", s["id"], s["code"], P[s["id"]]["tests"][:4], P[s["id"]]["time_limit"]))
random.Random(0).shuffle(gen); gen = gen[:80]
with Pool(8) as pool:
    ra = pool.map(run_job, gen, chunksize=1)
    rb = pool.map(dbg, gen, chunksize=1)
c = collections.Counter(); errs = collections.Counter()
for (_, _, va), vb in zip(ra, rb):
    for x, (y, e) in zip(va, vb):
        c[f"{x}->{y}"] += 1
        if x != y and y == "runtime_error": errs[" | ".join(e)] += 1
print(dict(c))
for k, v in errs.most_common(8): print(v, k)
