#!/usr/bin/env python3
"""P8 gate 31 copy of gate29_verify.py with the training assay: the strengthened tests are dropped from the suite (the hits are read again on the full suite afterwards). Original: Gate 29, step 5 (ALPS CPU, sandbox): verifies the generated programs against the tests of their problems, staged and short-circuited: (0) the program must compile; (A) the first 3 tests of the suite (a program that fails one is rejected);
(B) the remaining tests for the programs that pass A. A program is a hit if it passes every test of the suite, as in the table (time limit per test: the problem's, at most 4 s). Identical programs of a problem are run once.
Writes OUT/verdicts_{tag}.jsonl: per problem uid, pop, cls per sample (0 does not compile, 1 rejected at A, 2 rejected at B, 3 passes every test), the texts of the hits, the number of unique programs.
    python3 gate29_verify.py GEN_JSONL_GLOB OUT_JSONL WORKERS"""
import glob, hashlib, json, os, sys, time
C = "/path/to/codetlm_root"; sys.path.insert(0, C + "/sandbox"); import sandbox_pool
pat, out, workers = sys.argv[1], sys.argv[2], int(sys.argv[3]); TL_CAP = 4.0
gens = []
for fn in sorted(glob.glob(pat)):
    for line in open(fn): gens.append(json.loads(line))
need = {g["uid"] for g in gens}; tests_of = {}
for line in open(C + "/gate1/final/problems_gate1_all.jsonl"):
    r = json.loads(line)
    if r["uid"] in need: tests_of[r["uid"]] = ([t for t in r["tests"] if not t.get("src", "").startswith("strengthened")], min(float(r["time_limit"]), TL_CAP))
def compiles(c):
    try: compile(c, "p.py", "exec"); return True
    except BaseException: return False
uniq = {}; jobsA = []
for gi, g in enumerate(gens):
    T, tl = tests_of[g["uid"]]
    for p in set(g["programs"]):
        if len(p.strip()) == 0: uniq[(gi, p)] = 0
        elif not compiles(p): uniq[(gi, p)] = 0
        else: jobsA.append(((gi, p), p, T[:3], tl))
print("samples", sum(len(g["programs"]) for g in gens), "unique programs", sum(len(set(g["programs"])) for g in gens), "to run (compile)", len(jobsA), flush=True); t0 = time.time()
jobsB = []
with sandbox_pool.pool(workers) as pool:
    for key, v in pool.imap_unordered(sandbox_pool.run_job, jobsA, chunksize=8):
        ok = all(x == "pass" for x in v)
        if not ok: uniq[key] = 1
        else:
            T, tl = tests_of[gens[key[0]]["uid"]]
            if len(T) <= 3: uniq[key] = 3
            else: jobsB.append((key, key[1], T[3:], tl))
    print("stage A done %.0f s, stage B programs %d" % (time.time() - t0, len(jobsB)), flush=True)
    for key, v in pool.imap_unordered(sandbox_pool.run_job, jobsB, chunksize=1): uniq[key] = 3 if all(x == "pass" for x in v) else 2
print("verification done %.0f s" % (time.time() - t0), flush=True)
with open(out, "w") as fo:
    for gi, g in enumerate(gens):
        cls = [uniq[(gi, p)] for p in g["programs"]]; hits = sorted({p for p in g["programs"] if uniq[(gi, p)] == 3})
        fo.write(json.dumps({"uid": g["uid"], "pop": g["pop"], "seed": g["seed"], "cls": cls, "hits": hits, "unique": len(set(g["programs"]))}) + "\n")
print("written", out)
