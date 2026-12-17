#!/usr/bin/env python3
"""Gate 30 (ALPS login node): the calibration problems for the cost of generation with the Claude models: 20 training-side problems of split v3 (10 unsolved, 10 hard), by the smallest blake2b-4 of `p8cal|uid`, with their statements. Never from E.
    python3 gate30_calib_prep.py SPLIT_V3 OUT_JSON"""
import hashlib, json, sys
C = "/path/to/codetlm_root"; H4 = lambda x: int(hashlib.blake2b(x.encode(), digest_size=4).hexdigest(), 16)
v3 = json.load(open(sys.argv[1])); pick = []
for st in ("unsolved", "hard"): pick += sorted((u for u, v in v3.items() if v["role"] == "train" and v["stratum"] == st), key=lambda u: H4("p8cal|" + u))[:10]
S = {}
for line in open(C + "/gate1/final/problems_gate1_all.jsonl"):
    r = json.loads(line)
    if r["uid"] in pick: S[r["uid"]] = {"statement": r["statement"], "stratum": v3[r["uid"]]["stratum"], "n_tests": len(r["tests"])}
json.dump({u: S[u] for u in pick}, open(sys.argv[2], "w")); print(len(S), "problems")
