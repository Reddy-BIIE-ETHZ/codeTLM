#!/usr/bin/env python3
"""Author's check after the A1 follow-up audit (not audit evidence): re-run every program and every adjudication pair that differed in a Leg 0 run, one at a time, REPEATS times,
and record for each test the verdict, the wall-clock time, the exit status and, for adjudication pairs, the normalized output prefix. For each pair the equivalence call (gate 5 rule: usable inputs are
those where the parent passes or gives a wrong answer; not equivalent if on any of them the variant crashes, times out or prints another output) is computed from the record and from each re-run.
Same child limits and same comparison as scripts/sandbox/verify_fast.py; the only addition is the timing and the exit status.
    python3 leg0_detail.py BUNDLE_DIR LEG0_CSV OUT_JSONL [REPEATS]
"""
import ast, csv, json, os, resource, select, signal, sys, tempfile, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + "/../sandbox")
import verify_fast
B, L0, OUT = sys.argv[1:4]; REP = int(sys.argv[4]) if len(sys.argv) > 4 else 3
LET = {"pass": "p", "wrong_answer": "w", "runtime_error": "r", "timeout": "t"}
WD = tempfile.mkdtemp(prefix="l0d_")

def run(code, tests, tl, text):
    try: code_obj = compile(code, "p.py", "exec")
    except BaseException: return [{"v": "runtime_error", "s": 0.0, "exit": "compile"} for _ in tests]
    ip, op = os.path.join(WD, "in"), os.path.join(WD, "out"); out = []
    for t in tests:
        open(ip, "w").write(t["i"]); t0 = time.monotonic(); pid = os.fork()
        if pid == 0: verify_fast._child(code_obj, ip, op, tl)
        pfd = os.pidfd_open(pid); ready, _, _ = select.select([pfd], [], [], tl)
        if not ready:
            try: os.killpg(pid, signal.SIGKILL)
            except ProcessLookupError: pass
            os.waitpid(pid, 0); os.close(pfd); out.append({"v": "timeout", "s": round(time.monotonic() - t0, 3), "exit": "killed at wall limit"}); continue
        _, st, ru = os.wait4(pid, 0); os.close(pfd); el = round(time.monotonic() - t0, 3)
        ex = os.waitstatus_to_exitcode(st)
        rec = {"s": el, "exit": ex, "maxrss_mb": round(ru.ru_maxrss / 1024, 1), "cpu_s": round(ru.ru_utime + ru.ru_stime, 3)}
        if ex != 0: rec["v"] = "runtime_error"; out.append(rec); continue
        toks = open(op, errors="replace").read().split()
        rec["v"] = "pass" if toks == t["o"].split() else "wrong_answer"
        if text: rec["o"] = " ".join(toks)[:200000]
        out.append(rec)
    return out

def ne_call(vp, hp, vv, hv):
    us = [i for i in range(len(vp)) if vp[i] in ("pass", "wrong_answer")]
    if not us: return "no usable input"
    return "not equivalent" if any(vv[i] in ("runtime_error", "timeout") or hv[i] != hp[i] for i in us) else "equivalent"

rows = [r for r in csv.reader(open(L0)) if r and r[0] == "difference"]
gen_keys = {ast.literal_eval(r[2]) for r in rows if r[1] == "gen"}
pair_keys = {}
for r in rows:
    if r[1] != "gen":
        tag = r[1].rsplit("_", 1)[0]; pair_keys.setdefault(tag, set()).add(ast.literal_eval(r[2])[0])
files = {"adj": B + "/reexec/adjudication_pairs.jsonl", "adj5": B + "/adjudication/adjudication_pairs.jsonl", "adj4": B + "/adjudication/adjudication_pairs_gate4.jsonl"}
with open(OUT, "w") as fo:
    for line in open(B + "/reexec/problems.jsonl"):
        r = json.loads(line); tl = float(r["time_limit"]); tests = [{"i": t["i"], "o": t["o"]} for t in r["tests"]]
        for g in r["generated"]:
            k = (r["uid"], g["lineage"], g["draw"])
            if k not in gen_keys: continue
            reps = [run(g["code"], tests, tl, False) for _ in range(REP)]
            fo.write(json.dumps({"kind": "gen", "key": list(k), "time_limit": tl, "recorded": g["recorded"], "reruns": ["".join(LET[x["v"]] for x in rr) for rr in reps],
                                 "recorded_all_pass": set(g["recorded"]) == {"p"}, "rerun_all_pass": [all(x["v"] == "pass" for x in rr) for rr in reps], "tests": reps}) + "\n"); fo.flush()
    for tag, keys in sorted(pair_keys.items()):
        for k, line in enumerate(open(files[tag])):
            if k not in keys: continue
            r = json.loads(line); tt = [{"i": x, "o": ""} for x in r["fresh_inputs"]]; tl = float(r["time_limit"])
            rec_call = ne_call(r["parent_verdicts"], r["parent_output_hashes"], r["variant_verdicts"], r["variant_output_hashes"])
            reps = []
            for _ in range(REP):
                p = run(r["parent_code"], tt, tl, True); v = run(r["variant_code"], tt, tl, True)
                reps.append({"parent": p, "variant": v, "call": ne_call([x["v"] for x in p], [x.get("o", "") for x in p], [x["v"] for x in v], [x.get("o", "") for x in v])})
            diff_tests = sorted({i for rp in reps for side, hv, vv in (("parent", r["parent_output_hashes"], r["parent_verdicts"]), ("variant", r["variant_output_hashes"], r["variant_verdicts"]))
                                 for i, x in enumerate(rp[side]) if x["v"] != vv[i] or x.get("o", "") != hv[i]})
            fo.write(json.dumps({"kind": tag, "line": k, "pid": r["pid"], "bin": r.get("bin"), "time_limit": tl, "recorded_call": rec_call, "rerun_calls": [x["call"] for x in reps],
                                 "tests_differing": diff_tests, "recorded": {"parent": r["parent_verdicts"], "variant": r["variant_verdicts"]},
                                 "recorded_output_at_differing": {str(i): {"parent": r["parent_output_hashes"][i][:300], "variant": r["variant_output_hashes"][i][:300]} for i in diff_tests},
                                 "reruns": [{s: [{**x, "o": x.get("o", "")[:300]} if i in diff_tests else {kk: x[kk] for kk in x if kk != "o"} for i, x in enumerate(rp[s])] for s in ("parent", "variant")} for rp in reps]}) + "\n"); fo.flush()
print("done", OUT)
