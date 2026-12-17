#!/usr/bin/env python3
"""Gate 23, step 2 (on ALPS, login node): the program texts of the sample and the statements. Usage: python3 gate23_extract.py keys.json OUT.json"""
import glob, json, sys
C = "/path/to/codetlm_root"; kk = json.load(open(sys.argv[1])); need = set(kk["keys"]); code = {}
for fn in sorted(glob.glob(C + "/gate2/queue/out/*.jsonl")):
    for line in open(fn):
        if '"code"' not in line: continue
        r = json.loads(line); k = "%s|%s|%d" % (r["uid"], r["lineage"], r["draw"])
        if k in need: code[k] = r["code"]
stm = json.load(open(C + "/gate19/cand/statements.json")); st = {u: stm[u] for u in kk["uids"]}
print("programs", len(code), "of", len(need), "statements", len(st)); assert len(code) == len(need)
json.dump({"code": code, "statements": st}, open(sys.argv[2], "w"))
