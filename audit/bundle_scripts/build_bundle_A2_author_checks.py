#!/usr/bin/env python3
"""Turns the outputs of the second runs (gate8_extract.py on the 200 sampled programs, gate12_score.py on 200 candidates and 200 pairs) into the files of `author_checks/` of the A2 bundle.
    python3 build_bundle_A2_author_checks.py BUNDLE_DIR"""
import glob, hashlib, json, os, shutil, sys
import numpy as np
B = sys.argv[1] + "/author_checks"
keys = json.load(open(B + "/g8_out/keys_000.json")); F = np.load(B + "/g8_out/feats_000.npy"); L = [10, 14, 18, 22]
sample = [json.loads(l)["key"] for l in open(sys.argv[1] + "/features/programs_sample.jsonl")]
row = {k: i for i, k in enumerate(keys)}; assert set(sample) == set(keys), "second run does not cover the sample"
idx = [row[k] for k in sample]
np.savez(B + "/programs_sample_rerun.npz", keys=np.array(sample), layer14_mean=F[idx, 0, L.index(14)], layer18_mean=F[idx, 0, L.index(18)])
shutil.copy(B + "/g12_out/scores_000.jsonl", B + "/gate12_rescore_sample.jsonl"); shutil.copy(B + "/g12b_out/scores_000.jsonl", B + "/gate12b_rescore_sample.jsonl")
for d in ("g8_out", "g12_out", "g12b_out"): shutil.rmtree(B + "/" + d)
print("author checks:", len(sample), "programs;", sum(1 for _ in open(B + "/gate12_rescore_sample.jsonl")), "candidates;", sum(1 for _ in open(B + "/gate12b_rescore_sample.jsonl")), "pairs")
def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 24), b""): h.update(b)
    return h.hexdigest()
with open(sys.argv[1] + "/HASHES_ALPS.txt", "a") as f:
    f.write("# files of author_checks written after the first hashing\n")
    for p in sorted(glob.glob(B + "/*")):
        if os.path.isfile(p): f.write("%s  %s\n" % (sha(p), os.path.relpath(p, sys.argv[1])))
