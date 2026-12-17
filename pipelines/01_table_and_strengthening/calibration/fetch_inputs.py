#!/usr/bin/env python3
"""Fetch a calibration sample of public problems (CodeContests test and valid splits) on a node with internet access.

Checks every downloaded file size against the hub metadata, then writes problems.jsonl: stdin problems with at least one
Python 3 reference solution and at least three tests, capped at 12 tests per problem.
    python3 fetch_inputs.py problems.jsonl
"""
import collections, json, os, sys
import pyarrow.parquet as pq
from huggingface_hub import HfApi, hf_hub_download

REPO, CAP = "deepmind/code_contests", 12
api = HfApi()
sizes = {f.path: f.size for f in api.list_repo_tree(REPO, repo_type="dataset", path_in_repo="data", expand=True)}
rows = []
for path in sorted(p for p in sizes if os.path.basename(p).startswith(("test-", "valid-"))):
    local = hf_hub_download(REPO, path, repo_type="dataset")
    assert os.path.getsize(local) == sizes[path], "size mismatch for " + path
    split = os.path.basename(path).split("-")[0]
    for r in pq.read_table(local).to_pylist():
        r["_split"] = split
        rows.append(r)

def tests_of(r):
    out = []
    for key in ("public_tests", "private_tests", "generated_tests"):
        t = r.get(key) or {}
        for i, o in zip(t.get("input", []), t.get("output", [])):
            if len(i) <= 200000:
                out.append({"i": i, "o": o, "src": key})
    return out[:CAP]

kept, hist = [], collections.Counter()
for r in rows:
    if r.get("input_file") or r.get("output_file"):
        continue
    sol = r.get("solutions") or {}
    refs = [s for l, s in zip(sol.get("language", []), sol.get("solution", [])) if l == 3][:3]
    tests = tests_of(r)
    if not refs or len(tests) < 3:
        continue
    tl = (r.get("time_limit") or {}).get("seconds") or 4
    kept.append({"id": r["name"], "split": r["_split"], "statement": r["description"], "tests": tests, "refs": refs, "time_limit": float(min(max(tl, 1), 4))})
    hist[len(tests)] += 1
with open(sys.argv[1], "w") as f:
    for p in kept:
        f.write(json.dumps(p) + "\n")
print("rows", len(rows), "kept", len(kept), "tests per problem", dict(sorted(hist.items())))
