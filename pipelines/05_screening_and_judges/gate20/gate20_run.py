#!/usr/bin/env python3
"""Gate 20 of package P5: the cheap filters. Every program of the pools of gate 19, the 20 non-cognate decoys of each problem and its shuffled decoy (keys `D|uid|key` and `S|uid`, run on the inputs of the problem they are decoys for) are run in the sandbox on (a) the visible examples (rule A, and the extra tests of rule B) with their expected outputs and (b) generated inputs (integer perturbations of the visible inputs of rule A,
made with the `candidates` function of scripts/gate1/strengthen.py copied verbatim, seed blake2b-4 of the uid and `p5gen`, without any reference accepting them, so no expected output exists). For each run the verdict letter (against the expected output where there is one) and the hash of the output tokens are stored;
the filters are built from them by gate21_analyse.py. The first 10 of the 20 generated inputs are the nested subset used when the calibration projects the cost above the budget.
Calibration: the first CAL programs are run first with all 20 inputs, the rate is measured, and the billed GPU-hours of the whole run (4 per node-hour, with 10% overhead) are projected; if they exceed BUDGET the rest is run with the first 10 inputs and the choice is written to meta.json.
    python3 gate20_run.py G19_DIR OUT_DIR WORKERS            (environment: BUDGET in billed GPU-hours, default 4.0; CAL, default 3000; LIMIT for a smoke test)"""
import hashlib, json, os, random, re, sys, time
C = "/path/to/codetlm_root"
sys.path.insert(0, C + "/sandbox"); import sandbox_pool
g19, out, workers = sys.argv[1], sys.argv[2], int(sys.argv[3]); os.makedirs(out, exist_ok=True)
BUDGET = float(os.environ.get("BUDGET", "4.0")); CAL = int(os.environ.get("CAL", "3000")); LIMIT = int(os.environ["LIMIT"]) if os.environ.get("LIMIT") else None
H = lambda s: int(hashlib.blake2b(s.encode(), digest_size=4).hexdigest(), 16)
INT = re.compile(r"(?<![\d.])-?\d{1,18}(?![\d.])")
def candidates(tests, rnd, CAND=60):      # verbatim from scripts/gate1/strengthen.py
    out, seen = [], {t["i"] for t in tests}
    pool = [t["i"] for t in tests if 0 < len(t["i"]) <= 20000]
    if not pool: return out
    for _ in range(CAND * 3):
        if len(out) >= CAND: break
        text = rnd.choice(pool); toks = list(INT.finditer(text))
        if len(toks) < 2: continue
        op = rnd.randrange(3); lines = text.split("\n")
        if op == 0:
            m = rnd.choice(toks[1:]); v = int(m.group()) + rnd.choice([-3, -2, -1, 1, 2, 3]); new = text[:m.start()] + str(v) + text[m.end():]
        elif op == 1:
            li = [i for i, l in enumerate(lines) if len(INT.findall(l)) >= 2]
            if not li: continue
            i = rnd.choice(li); ms = list(INT.finditer(lines[i])); a, b = rnd.sample(range(len(ms)), 2); parts = [m.group() for m in ms]; parts[a], parts[b] = parts[b], parts[a]
            res, last = [], 0
            for m, p in zip(ms, parts): res.append(lines[i][last:m.start()] + p); last = m.end()
            lines[i] = "".join(res) + lines[i][last:]; new = "\n".join(lines)
        else:
            top = max(int(m.group()) for m in toks[1:]); m = rnd.choice(toks[1:]); new = text[:m.start()] + str(top) + text[m.end():]
        if new not in seen: seen.add(new); out.append(new)
    return out
pools = json.load(open(g19 + "/pools.json")); vis = json.load(open(g19 + "/visible.json"))
tests_of = {}
for line in open(C + "/gate1/final/problems_gate1_all.jsonl"):
    r = json.loads(line)
    if r["uid"] in vis: tests_of[r["uid"]] = r["tests"]
suite = {}                  # uid -> (list of tests to run, n_a, n_b_extra, n_gen)
for u, v in vis.items():
    T = tests_of[u]; a = [T[i] for i in v["rule_a"]]; bx = [T[i] for i in v["rule_b"] if i not in v["rule_a"]]
    gen = [{"i": t, "o": ""} for t in candidates(a, random.Random(H(u + "p5gen")))[:20]]
    suite[u] = (a + bx + gen, len(a), len(bx), len(gen), v["time_limit"])
json.dump({u: {"n_a": s[1], "n_b_extra": s[2], "n_gen": s[3]} for u, s in suite.items()}, open(out + "/suite_shape.json", "w"))
json.dump({u: [t["i"] for t in s[0][s[1] + s[2]:]] for u, s in suite.items()}, open(out + "/generated_inputs.json", "w"))
print("problems", len(suite), "with 20 generated inputs", sum(1 for s in suite.values() if s[3] == 20), "none", sum(1 for s in suite.values() if s[3] == 0), flush=True)
need = {k for p in pools for k in p["keys"]}; code = {}
import glob
for fn in sorted(glob.glob(C + "/gate2/queue/out/*.jsonl")):
    for line in open(fn):
        r = json.loads(line); k = "%s|%s|%d" % (r["uid"], r["lineage"], r["draw"])
        if k in need: code[k] = r["code"]
decoys = json.load(open(g19 + "/decoys.json")); shuf = {json.loads(l)["uid"]: json.loads(l)["code"] for l in open(g19 + "/shuffled/shuf.jsonl")}
for u, ks in decoys.items():
    for k in ks: code["D|%s|%s" % (u, k)] = code[k]
for u, c in shuf.items(): code["S|" + u] = c
keys = [(p["uid"], k) for p in pools for k in p["keys"]] + [(u, "D|%s|%s" % (u, k)) for u, ks in decoys.items() for k in ks] + [(u, "S|" + u) for u in shuf]
if LIMIT: keys = keys[:LIMIT]
print("programs", len(keys), flush=True)
LET = {"pass": "p", "wrong_answer": "w", "runtime_error": "r", "timeout": "t", "worker_failed": "f"}
def job(uk, ngen):
    u, k = uk; tests, na, nb, ng, tl = suite[u]; tt = tests[:na + nb + min(ng, ngen)]
    return (k, code[k], tt, tl, True)
done = {}
fn_out = out + "/runs.jsonl"
if os.path.exists(fn_out):
    for line in open(fn_out): r = json.loads(line); done[r["key"]] = r
todo = [uk for uk in keys if uk[1] not in done]; print("already done", len(done), "to do", len(todo), flush=True)
meta = {"budget": BUDGET, "cal": CAL, "n_gen_used": 20}
f = open(fn_out, "a")
def run(batch, ngen):
    n = 0
    with sandbox_pool.pool(workers) as P:
        for k, res in P.imap_unordered(sandbox_pool.run_job, [job(uk, ngen) for uk in batch], chunksize=4):
            vs, hs = res; f.write(json.dumps({"key": k, "v": "".join(LET.get(x, "f") for x in vs), "h": hs, "ngen": ngen}) + "\n"); n += 1
            if n % 5000 == 0: f.flush(); print("done", n, "of", len(batch), "%.0f s" % (time.time() - t0), flush=True)
    f.flush()
t0 = time.time(); cal = todo[:CAL]
if cal:
    run(cal, 20); dt = time.time() - t0; rate = len(cal) / dt
    proj_nodeh = (len(todo) / rate) / 3600 * 1.1; proj_gpuh = 4 * proj_nodeh
    meta.update({"cal_programs": len(cal), "cal_seconds": round(dt, 1), "rate_programs_per_s": round(rate, 2), "projected_billed_gpu_h_20_inputs": round(proj_gpuh, 2)})
    ngen = 20 if proj_gpuh <= BUDGET else 10
    meta["n_gen_used"] = ngen; print("calibration", meta, flush=True)
    t0 = time.time(); run(todo[len(cal):], ngen)
    meta["total_seconds_after_calibration"] = round(time.time() - t0, 1)
json.dump(meta, open(out + "/meta.json", "w"), indent=1); print("finished", meta)
