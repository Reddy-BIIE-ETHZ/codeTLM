#!/usr/bin/env python3
"""Re-run chosen pairs of a recorded adjudication file and print the equivalence call (gate 5 rule) of the record and of the re-run.
    python3 leg0_pairs_check.py PAIRS_JSONL LINE_INDICES_COMMA_SEPARATED
"""
import json, os, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + "/../sandbox")
import verify_fast
fn, idx = sys.argv[1], {int(x) for x in sys.argv[2].split(",")}
def call(vp, hp, vv, hv):
    us = [i for i in range(len(vp)) if vp[i] in ("pass", "wrong_answer")]
    if not us: return "no usable"
    return "NE" if any(vv[i] in ("runtime_error", "timeout") or hv[i] != hp[i] for i in us) else "eq"
wd = tempfile.mkdtemp(prefix="pc_"); agree = 0; n = 0
for k, line in enumerate(open(fn)):
    if k not in idx: continue
    r = json.loads(line); tt = [{"i": x, "o": ""} for x in r["fresh_inputs"]]; tl = float(r["time_limit"])
    vp, hp = verify_fast.run_tests(r["parent_code"], tt, tl, wd, hashes="text"); vv, hv = verify_fast.run_tests(r["variant_code"], tt, tl, wd, hashes="text")
    rec = call(r["parent_verdicts"], r["parent_output_hashes"], r["variant_verdicts"], r["variant_output_hashes"]); new = call(vp, hp, vv, hv); n += 1; agree += rec == new
    nd = sum(1 for a, b in zip(list(vp) + list(vv), r["parent_verdicts"] + r["variant_verdicts"]) if a != b)
    print("line", k, "record", rec, "re-run", new, "status differences", nd, flush=True)
print("calls agreeing:", agree, "of", n)
