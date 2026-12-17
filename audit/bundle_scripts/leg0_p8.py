#!/usr/bin/env python3
"""Leg 0 of audit A5 for the decoder scaling (items P8S-SA-10 and P8S-SA-11; a copy of leg0_p7.py of A4 that reads BUNDLE_DIR/p8scaling/reexec/ instead of BUNDLE_DIR/p7/reexec/, nothing else changed): re-execute the staged verification of gate 29 on the re-execution sample of the audit bundle and compare it with the recorded classes.
    python3 leg0_p7.py BUNDLE_DIR OUT_CSV [WORKERS] [MAX_PROGRAMS, 0 = all] [EVERY]
Portable in the same way as `leg0_rerun.py`: it imports the fork-based runner `scripts/sandbox/verify_fast.py` (Linux, Python 3.9 or later) and relies on the container or virtual machine of the auditor for isolation
(no network, memory limit, no credentials). Generated programs are executed here; never run this script on a host without that isolation.

Input files of the bundle (written by the preparation of audit A4):
  BUNDLE_DIR/p8scaling/reexec/problems.jsonl   one JSON object per problem, in the order of the uid:
      {"uid": str, "time_limit": float (the problem's own limit, seconds, as stored in problems_gate1_all.jsonl; the verifier of gate 29 caps it at 4.0),
       "tests": [{"i": input text, "o": expected output text, "src": source tag of gate 1}, ...]   (the whole suite in stored order, as read by gate29_verify.py),
       "generated": [{"lineage": "decoderA_s0", "draw": index of the sample among the 1,000 of the problem in `gen_decoderA_s0_*.jsonl`, "code": program text,
                      "recorded_class": 0, 1, 2 or 3 as in `verdicts_s0.jsonl` (`cls`), "class0_kind": "syntax" | "empty" | "" (class 0 only, from the program text),
                      "alps_letters": per-test letters p, w, r, t of a full run without short circuit on ALPS (audit preparation, before the freeze; "" for class 0)}, ...]}
      The schema follows `audit_workspace_A2/bundle/reexec_variants/problems.jsonl` (uid, time_limit, tests, generated with lineage, draw and code); `recorded` of that file (verdict letters) is replaced by the recorded class, because gate 29 stored classes only.
  BUNDLE_DIR/p8scaling/reexec/sanity.jsonl     one JSON object per problem of the sanity set (the first three problems of `results/gate19/pools.json`):
      {"uid", "time_limit", "tests", "n_known_pass": passing programs of the table, "programs": [{"kind": "pass" | "wa" | "broken", "code", "recorded_verdict": verdict string of the table or ""}]}
Staged rule (as `scripts/gate29/gate29_verify.py`): class 0 if the program is empty or does not compile; class 1 if it fails one of the first 3 tests; class 2 if it passes those and fails a later test; class 3 if it passes every test;
the limit per test is min(time_limit, 4.0) s. Each program also runs on all tests without short circuit, giving the letters p, w, r, t per test; the class that follows from those letters is compared with the staged class.
Output: OUT_CSV with `tally` rows first (one per recorded class and for the sanity set), then one `program` row per program (kind, uid, draw, recorded class, staged class, class from the full run, letters, ALPS letters, flags);
the tally is also printed. A difference is counted as `with_t` when the program has a timeout letter in the fresh full run or in `alps_letters` (a timing effect), otherwise as `without_t`."""
import csv, json, os, sys, tempfile
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + "/../sandbox")
import verify_fast
B, OUT = sys.argv[1], sys.argv[2]
WORKERS = int(sys.argv[3]) if len(sys.argv) > 3 else 4
MAXP = int(sys.argv[4]) if len(sys.argv) > 4 and sys.argv[4] != "0" else None
EVERY = int(sys.argv[5]) if len(sys.argv) > 5 else 1
CAP = 4.0
LET = {"pass": "p", "wrong_answer": "w", "runtime_error": "r", "timeout": "t", "worker_failed": "f"}
_wd = None

def compiles(c):
    try: compile(c, "p.py", "exec"); return True
    except BaseException: return False

def class_of_letters(L, n_head=3):
    """The class that the staged rule gives when the letters of all tests are known."""
    if any(x != "p" for x in L[:n_head]): return 1
    return 3 if all(x == "p" for x in L) else 2

def work(job):
    global _wd
    if _wd is None: _wd = tempfile.mkdtemp(prefix="leg0p8_")
    kind, uid, draw, code, tests, tl, extra = job
    if len(code.strip()) == 0: return kind, uid, draw, extra, 0, "empty", ""
    if not compiles(code): return kind, uid, draw, extra, 0, "syntax", ""
    a = verify_fast.run_tests(code, tests[:3], tl, _wd)
    if not all(x == "pass" for x in a): staged = 1
    elif len(tests) <= 3: staged = 3
    else:
        b = verify_fast.run_tests(code, tests[3:], tl, _wd); staged = 3 if all(x == "pass" for x in b) else 2
    full = "".join(LET.get(x, "f") for x in verify_fast.run_tests(code, tests, tl, _wd))
    return kind, uid, draw, extra, staged, "", full

def jobs():
    n = 0
    for line in open(B + "/p8scaling/reexec/problems.jsonl"):
        r = json.loads(line); tl = min(float(r["time_limit"]), CAP); tests = [{"i": t["i"], "o": t["o"]} for t in r["tests"]]
        for g in r["generated"]:
            n += 1
            if MAXP and n > MAXP: return
            if EVERY > 1 and n % EVERY: continue
            yield ("gen", r["uid"], g["draw"], g["code"], tests, tl, {"rec": g["recorded_class"], "k0": g.get("class0_kind", ""), "alps": g.get("alps_letters", "")})
    fn = B + "/p8scaling/reexec/sanity.jsonl"
    if os.path.exists(fn) and not MAXP:
        for line in open(fn):
            r = json.loads(line); tl = min(float(r["time_limit"]), CAP); tests = [{"i": t["i"], "o": t["o"]} for t in r["tests"]]
            for j, g in enumerate(r["programs"]):
                yield ("sanity", r["uid"], j, g["code"], tests, tl, {"kind": g["kind"], "n_known_pass": r["n_known_pass"], "rec": g.get("recorded_verdict", "")})

if __name__ == "__main__":
    rows = []
    with Pool(WORKERS) as pool:
        for res in pool.imap_unordered(work, jobs(), chunksize=1): rows.append(res)
    rows.sort(key=lambda r: (r[0], r[1], r[2]))
    tally = {c: {"n": 0, "same": 0, "diff_with_t": 0, "diff_without_t": 0, "full_vs_staged_differ": 0} for c in range(4)}
    san = {}; out_rows = []; unfinished = 0
    for kind, uid, draw, ex, staged, k0, full in rows:
        if kind == "gen":
            rec = ex["rec"]; t = tally[rec]; t["n"] += 1; fresh_t = "t" in full; alps_t = "t" in ex["alps"]
            if staged == rec: t["same"] += 1; note = ""
            elif fresh_t or alps_t: t["diff_with_t"] += 1; note = "difference with a timeout letter"
            else: t["diff_without_t"] += 1; note = "difference"
            from_full = class_of_letters(full) if full else 0
            if full and from_full != staged: t["full_vs_staged_differ"] += 1; note = (note + "; " if note else "") + "full-run class %d differs from staged class" % from_full
            alps_same = (ex["alps"] == full) if (ex["alps"] and full) else ""
            out_rows.append(["program", "gen", uid, draw, rec, staged, from_full if full else "", full, ex["alps"], alps_same, ex["k0"], k0, note])
        else:
            d = san.setdefault(uid, {"n_known_pass": ex["n_known_pass"], "pass_accepted": 0, "pass_total": 0, "wa_accepted": 0, "wa_total": 0, "broken_accepted": 0, "broken_total": 0})
            acc = staged == 3; kd = ex["kind"]
            if kd == "pass": d["pass_total"] += 1; d["pass_accepted"] += acc
            elif kd == "wa": d["wa_total"] += 1; d["wa_accepted"] += acc
            else: d["broken_total"] += 1; d["broken_accepted"] += acc
            out_rows.append(["program", "sanity", uid, draw, kd, staged, class_of_letters(full) if full else "", full, "", "", "", k0, "" if acc == (kd == "pass") else "unexpected verdict"])
    with open(OUT, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["row", "kind_or_class", "uid_or_n", "draw_or_same", "recorded", "staged_class", "class_from_full_run", "letters_full_run", "alps_letters", "alps_equal_to_fresh", "recorded_class0_kind", "fresh_class0_kind", "note"])
        for c in range(4):
            t = tally[c]; w.writerow(["tally", "recorded_class_%d" % c, t["n"], t["same"], "", "", "", "", "", "", "", "", "with_t=%d; without_t=%d; full_vs_staged=%d" % (t["diff_with_t"], t["diff_without_t"], t["full_vs_staged_differ"])])
        for uid, d in sorted(san.items()):
            w.writerow(["tally", "sanity", uid, "", "", "", "", "", "", "", "", "", json.dumps(d)])
        for r in out_rows: w.writerow(r)
    ntot = sum(t["n"] for t in tally.values()); dwt = sum(t["diff_with_t"] for t in tally.values()); dwo = sum(t["diff_without_t"] for t in tally.values())
    for c in range(4):
        t = tally[c]; print("recorded class %d: %d programs, %d same, %d differ with a timeout letter, %d differ without, %d where the full run gives another class than the staged run" % (c, t["n"], t["same"], t["diff_with_t"], t["diff_without_t"], t["full_vs_staged_differ"]))
    print("all: %d programs, %d differences with a timeout letter (%.2f%%), %d without" % (ntot, dwt, 100.0 * dwt / max(ntot, 1), dwo))
    for uid, d in sorted(san.items()): print("sanity", uid, d)
