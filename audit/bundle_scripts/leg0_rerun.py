#!/usr/bin/env python3
"""Leg 0 of the audit: re-execute the verifier on the re-execution sample of the audit bundle and compare with the recorded verdicts.

Portable: it imports the fork-based runner `scripts/sandbox/verify_fast.py` (Linux, Python 3.9 or later) directly and relies on the container or virtual machine of the auditor for isolation
(no network, memory limit, no credentials). The committed sandbox with `bwrap` is specific to ALPS and is not needed here.
    python3 leg0_rerun.py BUNDLE_DIR OUT_CSV [WORKERS] [MAX_PROBLEMS, 0 = all] [EVERY]
Compared: (1) the generated programs of `reexec/problems.jsonl` against their recorded verdict letters (p pass, w wrong answer, r runtime error, t timeout);
(2) the reference programs against the control record of gate 1; (3) the pairs of `reexec/adjudication_pairs.jsonl` and, in bundle version 3, of `adjudication/adjudication_pairs.jsonl` (gate 5) and `adjudication/adjudication_pairs_gate4.jsonl` (gate 4): verdicts and output texts of parent and variant on the fresh inputs.
(4) the controls of gate 1 regenerated from the uid: determinism (verdicts and output hashes of the first reference run again), the shuffled-token negative control and the four mutants (recorded verdicts).
Writes one CSV row per comparison class and one row per difference, and prints the tally.
"""
import csv, glob, json, os, sys, tempfile
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + "/../sandbox"); sys.path.insert(0, HERE)
import verify_fast
from gate1_controls_portable import seed, shuffled, mutants
import random
B, OUT = sys.argv[1], sys.argv[2]
WORKERS = int(sys.argv[3]) if len(sys.argv) > 3 else 4
MAXP = int(sys.argv[4]) if len(sys.argv) > 4 and sys.argv[4] != "0" else None
EVERY = int(sys.argv[5]) if len(sys.argv) > 5 else 1   # take every EVERY-th pair of the adjudication files, to shorten a run
LET = {"pass": "p", "wrong_answer": "w", "runtime_error": "r", "timeout": "t"}
_wd = None
def work(job):
    global _wd
    if _wd is None: _wd = tempfile.mkdtemp(prefix="leg0_")
    kind, key, code, tests, tl, hashes = job
    res = verify_fast.run_tests(code, tests, tl, _wd, hashes=hashes)
    return kind, key, res

def jobs():
    n = 0
    for line in open(B + "/reexec/problems.jsonl"):
        r = json.loads(line); n += 1
        if MAXP and n > MAXP: break
        tl = float(r["time_limit"]); tests = [{"i": t["i"], "o": t["o"]} for t in r["tests"]]
        for g in r["generated"]: yield ("gen", (r["uid"], g["lineage"], g["draw"], g["recorded"]), g["code"], tests, tl, False)
        refs = r.get("refs") or []
        if isinstance(refs, str): refs = json.loads(refs.replace("'", '"')) if refs.startswith("[") else [refs]
        cr = r.get("control_record") or {}
        for i, code in enumerate(refs[: len(cr.get("refs", []))]): yield ("ref", (r["uid"], i, cr["refs"][i]["verdicts"]), code, tests, tl, False)
        # controls of gate 1, regenerated from the uid: determinism (first reference again, verdicts and output hashes), shuffled-token negative control, four mutants (verdicts as recorded)
        if refs and cr.get("refs"):
            n0 = len(cr["refs"][0]["verdicts"])
            yield ("det", (r["uid"], cr["refs"][0]["verdicts"], cr["refs"][0]["hashes"]), refs[0], tests[:n0], tl, True)
            if cr.get("shuffle") is not None:
                sh = shuffled(refs[0], random.Random(seed(r["uid"], "shuffle")))
                if sh: yield ("shuf", (r["uid"], cr["shuffle"]), sh, tests[:len(cr["shuffle"])], tl, False)
            for j, m in enumerate(mutants(refs[0], random.Random(seed(r["uid"], "mutant")))):
                if j < len(cr.get("mutants", [])): yield ("mut", (r["uid"], j, cr["mutants"][j]), m, tests[:len(cr["mutants"][j])], tl, False)
    files = [("adj", B + "/reexec/adjudication_pairs.jsonl")] + [("adj5", f) for f in glob.glob(B + "/adjudication/adjudication_pairs.jsonl")] + [("adj4", f) for f in glob.glob(B + "/adjudication/adjudication_pairs_gate4.jsonl")]
    for tag, fn in files:
        for k, line in enumerate(open(fn)):
            if MAXP and k >= MAXP * 6: break
            if EVERY > 1 and k % EVERY: continue
            r = json.loads(line); tt = [{"i": x, "o": ""} for x in r["fresh_inputs"]]; tl = float(r["time_limit"])
            yield (tag + "_p", (k, r["parent_verdicts"], r["parent_output_hashes"]), r["parent_code"], tt, tl, "text")
            yield (tag + "_v", (k, r["variant_verdicts"], r["variant_output_hashes"]), r["variant_code"], tt, tl, "text")

tally = {}; diffs = []; SHUF = [0, 0]
with Pool(WORKERS) as pool:
    for kind, key, res in pool.imap_unordered(work, jobs(), chunksize=4):
        t = tally.setdefault(kind, [0, 0, 0])
        if kind == "gen":
            got = "".join(LET[v] for v in res); rec = key[3]; same = got == rec; t[0] += len(rec); t[1] += sum(1 for a, b in zip(got, rec) if a != b); t[2] += not same
            if not same: diffs.append((kind, key[:3], rec, got))
        elif kind == "det":
            v, h = res; same = list(v) == list(key[1]) and list(h) == list(key[2]); t[0] += len(key[1]); t[1] += sum(1 for a, b in zip(v, key[1]) if a != b) + sum(1 for a, b in zip(h, key[2]) if a != b); t[2] += not same
            if not same: diffs.append((kind, key[:1], "|".join(map(str, key[1])), "|".join(map(str, v))))
        elif kind in ("shuf", "mut"):
            exp = key[-1]; same = list(res) == list(exp); t[0] += len(exp); t[1] += sum(1 for a, b in zip(res, exp) if a != b); t[2] += not same
            if kind == "shuf": SHUF[0] += 1; SHUF[1] += all(x == "pass" for x in res)      # how many shuffled programs pass every test (the harness must report failure)
            if not same: diffs.append((kind, key[:-1], "".join(LET[x] for x in exp), "".join(LET[x] for x in res)))
        elif kind == "ref":
            res = list(res)[: len(key[2])]   # the control record of gate 1 covers the original tests, which come first; the strengthened tests follow
            same = res == list(key[2]); t[0] += len(key[2]); t[1] += sum(1 for a, b in zip(res, key[2]) if a != b); t[2] += not same
            if not same: diffs.append((kind, key[:2], "".join(LET[v] for v in key[2]), "".join(LET[v] for v in res)))
        else:
            v, h = res; same = list(v) == list(key[1]) and list(h) == list(key[2]); t[0] += len(key[1]); t[1] += sum(1 for a, b in zip(v, key[1]) if a != b) + sum(1 for a, b in zip(h, key[2]) if a != b); t[2] += not same
            if not same: diffs.append((kind, key[:1], "|".join(map(str, key[1])), "|".join(map(str, v))))
with open(OUT, "w", newline="") as f:
    w = csv.writer(f); w.writerow(["row", "kind", "programs_or_pairs_different", "verdicts_compared", "verdict_differences"])
    for kind, (n, d, p) in sorted(tally.items()): w.writerow(["tally", kind, p, n, d])
    for d in diffs: w.writerow(["difference"] + [str(x) for x in d])
for kind, (n, d, p) in sorted(tally.items()): print("%s: %d verdicts compared, %d differ, %d programs or pairs with a difference" % (kind, n, d, p))
print("shuffled-token negative controls run: %d, passing every test: %d" % tuple(SHUF))
