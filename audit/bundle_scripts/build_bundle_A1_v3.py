#!/usr/bin/env python3
"""Audit bundle of A1, version 3: the additions decided on 27 November 2026 for the NOT AVAILABLE items.
Starts from a copy of version 2 (BUNDLE_V2 -> OUT) and adds:
  originals/      the original verdict files of gates 2, 4, 4b, 5 and 7, the problem file of gate 1, the parent file of gate 3 and the interface map of gate 4b, each gzip-compressed;
                  their sha256 before compression are in HASHES.txt, so an auditor can decompress, hash and rebuild every table from them
  gate1/          controls.jsonl and strengthen.jsonl (the full control, mutant and strengthening records), gzip-compressed
  tables/programs.csv.gz is rewritten with the GPU seconds of each program (column gpu_s) and the model and task of each record
  adjudication/   the two adjudications re-run with every pair recorded (copied from ADJ_DIR when present)
    python3 build_bundle_A1_v3.py BUNDLE_V2 OUT [ADJ_DIR]
"""
import csv, glob, gzip, json, os, shutil, sys, time
from concurrent.futures import ThreadPoolExecutor
C = "/path/to/codetlm_root"
v2, out = sys.argv[1:3]; adj = sys.argv[3] if len(sys.argv) > 3 else None
t0 = time.time()
def log(*a): print("%.0f s" % (time.time() - t0), *a, flush=True)
if os.path.exists(out): shutil.rmtree(out)
shutil.copytree(v2, out)
for d in ("originals", "gate1", "adjudication"): os.makedirs(out + "/" + d, exist_ok=True)
def gz(src, dst):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    with open(src, "rb") as a, gzip.open(dst, "wb", compresslevel=6) as b: shutil.copyfileobj(a, b, 1 << 24)
    return dst
jobs = []
for pat, sub in (("gate2/verdicts/*.jsonl", "gate2_verdicts"), ("gate4/verdicts/*.jsonl", "gate4_verdicts"), ("gate4/dms_verdicts/*.jsonl", "gate4b_verdicts"), ("gate5/verdicts/*.jsonl", "gate5_verdicts"),
                 ("gate7/verdicts/*.jsonl", "gate7_verdicts"), ("gate1/final/problems_gate1_all.jsonl", "gate1"), ("gate3/out/parents.jsonl", "gate3"), ("gate4/dms_out/interface.jsonl", "gate4b")):
    for f in sorted(glob.glob(C + "/" + pat)): jobs.append((f, "%s/originals/%s/%s.gz" % (out, sub, os.path.basename(f))))
for f in ("gate1/controls.jsonl", "gate1/final/strengthen.jsonl"): jobs.append((C + "/" + f, "%s/gate1/%s.gz" % (out, os.path.basename(f))))
with ThreadPoolExecutor(48) as ex: list(ex.map(lambda j: gz(*j), jobs))
log("compressed", len(jobs), "files")
with gzip.open(out + "/tables/programs.csv.gz", "wt", newline="") as f:
    w = csv.writer(f); w.writerow(["uid", "lineage", "model", "temperature", "draw", "new_tokens", "hit_budget", "gpu_s", "task", "verdict"])
    ver = {}
    for fn in sorted(glob.glob(C + "/gate2/verdicts/verdicts_*.jsonl")):
        for line in open(fn):
            r = json.loads(line); ver[(r["uid"], r["lineage"], r["draw"])] = r["v"]
    for fn in sorted(glob.glob(C + "/gate2/queue/out/*.jsonl")):
        for line in open(fn):
            r = json.loads(line)
            w.writerow([r["uid"], r["lineage"], r.get("model"), r["temperature"], r["draw"], r["new_tokens"], r["hit_budget"], r.get("gpu_s"), r.get("task"), ver[(r["uid"], r["lineage"], r["draw"])]])
log("programs table with gpu_s")
if adj and os.path.isdir(adj):
    for f in glob.glob(adj + "/*"): shutil.copy(f, out + "/adjudication/")
log("done")
